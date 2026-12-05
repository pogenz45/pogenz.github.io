from __future__ import annotations

"""Analytical 2-Bone IK Skeletal Stickman Engine with Quadratic Bezier Limbs,
Historical Costumes, Eye-Tracking, Emotes, and WordBoundary Lip-Sync.

Synthesizes MIT-licensed concepts from:
- kaomei/stickman-video-director (2-Bone analytical IK rig, world-space motion)
- atharv01h/Stickman-Studio (Quadratic Bezier organic limbs, multi-beat choreography,
  alive eyes/lip-sync, 2x supersampled anti-aliasing)
- cth9191/animate (deterministic line boil on 2s, closed-form spring physics)
"""

import math
from typing import Any

from PIL import Image, ImageDraw

from .schemas import ActorTrack


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def ease_in_out_cubic(t: float) -> float:
    t = clamp(t)
    if t < 0.5:
        return 4.0 * t * t * t
    return 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0


def spring_step(t: float, stiffness: float = 190.0, damping: float = 15.5) -> float:
    if t <= 0.0:
        return 0.0
    if t >= 1.5:
        return 1.0
    w0 = math.sqrt(max(1.0, stiffness))
    zeta = clamp(damping / (2.0 * w0), 0.25, 0.95)
    wd = w0 * math.sqrt(max(1e-6, 1.0 - zeta * zeta))
    val = 1.0 - math.exp(-zeta * w0 * t) * (math.cos(wd * t) + (zeta * w0 / wd) * math.sin(wd * t))
    return clamp(val, 0.0, 1.18)


def det_noise(seed: int, boil_idx: int) -> float:
    x = math.sin(seed * 12.9898 + boil_idx * 78.233) * 43758.5453
    return (x - math.floor(x)) * 2.0 - 1.0


def wobble_pt(pt: tuple[float, float], seed: int, boil_idx: int, amt: float) -> tuple[float, float]:
    if amt <= 0.0:
        return pt
    return (
        pt[0] + det_noise(seed * 2 + 1, boil_idx) * amt,
        pt[1] + det_noise(seed * 2 + 2, boil_idx) * amt,
    )


def solve_2bone_ik(
    root: tuple[float, float],
    target: tuple[float, float],
    l1: float,
    l2: float,
    bend_dir: float = 1.0,
) -> tuple[tuple[float, float], tuple[float, float]]:
    """Analytical 2-Bone Inverse Kinematics solver.

    Returns (joint_mid, effector_clamped) ensuring exact bone lengths l1 & l2
    with anatomically consistent bend direction (elbow/knee).
    """
    rx, ry = root
    tx, ty = target
    dx = tx - rx
    dy = ty - ry
    raw_dist = math.hypot(dx, dy)
    min_d = abs(l1 - l2) + 2.0
    max_d = (l1 + l2) - 0.5
    dist = clamp(raw_dist, min_d, max_d)

    if raw_dist < 1e-4:
        ux, uy = 0.0, 1.0
    else:
        ux, uy = dx / raw_dist, dy / raw_dist

    ex = rx + ux * dist
    ey = ry + uy * dist

    # Law of cosines for shoulder/hip angle
    cos_a = clamp((l1 * l1 + dist * dist - l2 * l2) / max(1e-5, 2.0 * l1 * dist), -1.0, 1.0)
    sin_a = math.sqrt(max(0.0, 1.0 - cos_a * cos_a))
    # Perpendicular unit vector controlled by bend_dir
    px = -uy * bend_dir
    py = ux * bend_dir
    jx = rx + (ux * cos_a + px * sin_a) * l1
    jy = ry + (uy * cos_a + py * sin_a) * l1
    return (jx, jy), (ex, ey)


def _sample_quad_bezier(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    steps: int = 8,
) -> list[tuple[float, float]]:
    pts: list[tuple[float, float]] = []
    for i in range(steps + 1):
        u = i / steps
        om = 1.0 - u
        x = om * om * p0[0] + 2.0 * om * u * p1[0] + u * u * p2[0]
        y = om * om * p0[1] + 2.0 * om * u * p1[1] + u * u * p2[1]
        pts.append((x, y))
    return pts


def _draw_organic_limb(
    draw: ImageDraw.ImageDraw,
    p0: tuple[float, float],
    joint: tuple[float, float],
    p2: tuple[float, float],
    color: tuple[int, int, int, int],
    width: int,
    *,
    boil_idx: int = 0,
    boil_amt: float = 0.0,
    seed: int = 1,
) -> None:
    """Draw smooth organic curved limb through IK joint using Quadratic Bezier + rounded caps."""
    q0 = wobble_pt(p0, seed, boil_idx, boil_amt)
    qj = wobble_pt(joint, seed + 5, boil_idx, boil_amt)
    q2 = wobble_pt(p2, seed + 11, boil_idx, boil_amt)
    # Blend exact joint with curve control point so knees/elbows stay crisp yet supple
    ctrl = (
        qj[0] * 1.12 - (q0[0] + q2[0]) * 0.06,
        qj[1] * 1.12 - (q0[1] + q2[1]) * 0.06,
    )
    pts = _sample_quad_bezier(q0, ctrl, q2, steps=8)
    draw.line(pts, fill=color, width=width, joint="curve")
    r = width * 0.5
    for pt in (q0, qj, q2):
        draw.ellipse([pt[0] - r, pt[1] - r, pt[0] + r, pt[1] + r], fill=color)


def _draw_cutout_sleeve(
    draw: ImageDraw.ImageDraw,
    p0: tuple[float, float],
    p1: tuple[float, float],
    w0: float,
    w1: float,
    fill: tuple[int, int, int, int],
    outline: tuple[int, int, int, int],
) -> None:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    d = math.hypot(dx, dy)
    if d < 1.0:
        return
    nx, ny = -dy / d, dx / d
    poly = [
        (p0[0] + nx * w0, p0[1] + ny * w0),
        (p1[0] + nx * w1, p1[1] + ny * w1),
        (p1[0] - nx * w1, p1[1] - ny * w1),
        (p0[0] - nx * w0, p0[1] - ny * w0),
    ]
    draw.polygon(poly, fill=fill)
    draw.line(poly + [poly[0]], fill=outline, width=max(2, int(w1 * 0.22)))


COSTUME_PALETTES: dict[str, dict[str, Any]] = {
    "general_vn": {
        "tunic": (196, 36, 36),       # Chiến bào đỏ thẫm
        "trim": (245, 198, 56),       # Viền giáp vàng
        "cape": (152, 22, 28),        # Áo choàng bay
        "pants": (42, 46, 58),
        "head_fill": (252, 248, 240),
        "ink": (22, 18, 20),
        "hat": "general_helm",
    },
    "soldier_vn": {
        "tunic": (162, 54, 42),
        "trim": (214, 174, 96),
        "cape": None,
        "pants": (54, 48, 44),
        "head_fill": (250, 244, 234),
        "ink": (24, 20, 18),
        "hat": "conical_helm",
    },
    "enemy_general": {
        "tunic": (46, 58, 92),        # Giáp xanh tím đậm đối lập hoàn toàn
        "trim": (198, 208, 224),
        "cape": (30, 36, 62),
        "pants": (28, 32, 46),
        "head_fill": (236, 238, 244),
        "ink": (16, 18, 26),
        "hat": "enemy_crown_helm",
    },
    "enemy_soldier": {
        "tunic": (64, 74, 98),
        "trim": (148, 160, 180),
        "cape": None,
        "pants": (34, 38, 50),
        "head_fill": (232, 236, 242),
        "ink": (20, 22, 30),
        "hat": "iron_cap",
    },
    "scholar": {
        "tunic": (42, 114, 118),
        "trim": (238, 206, 128),
        "cape": None,
        "pants": (38, 46, 52),
        "head_fill": (252, 248, 240),
        "ink": (26, 22, 20),
        "hat": "scholar_cap",
    },
    "villager": {
        "tunic": (132, 92, 62),
        "trim": (188, 152, 112),
        "cape": None,
        "pants": (68, 54, 42),
        "head_fill": (250, 242, 230),
        "ink": (30, 22, 18),
        "hat": "headband",
    },
}


def compute_actor_world_pos(
    actor: ActorTrack,
    t_local: float,
    duration: float,
    ground_y: float,
) -> tuple[float, float, int]:
    """Compute actor's current World (x, y) and facing direction at t_local."""
    u = clamp(t_local / max(0.25, duration))
    if actor.action in ("walk_to", "run_to", "march_charge", "row_boat"):
        eased = u if actor.action == "march_charge" else ease_in_out_cubic(u)
        wx = actor.start_x + (actor.end_x - actor.start_x) * eased
    else:
        # Gentle arrival settle in first 35% of scene if start_x != end_x
        move_u = ease_in_out_cubic(clamp(t_local / max(0.6, min(1.8, duration * 0.45))))
        wx = actor.start_x + (actor.end_x - actor.start_x) * move_u

    facing = actor.facing
    if abs(actor.end_x - actor.start_x) > 8.0 and t_local < duration * 0.85:
        facing = 1 if (actor.end_x > actor.start_x) else -1
    wy = ground_y + actor.ground_offset_y
    return wx, wy, facing


def _solve_actor_skeleton(
    actor: ActorTrack,
    cx: float,
    ground_y: float,
    scale: float,
    facing: int,
    t: float,
    speech_energy: float,
) -> dict[str, Any]:
    """Compute anatomically locked skeleton joints via 2-Bone IK for all historical actions."""
    t_p = t + actor.phase_offset
    f = float(facing)

    # Constant bone lengths proportional to scale (never stretches!)
    upper_leg = 54.0 * scale
    lower_leg = 54.0 * scale
    upper_arm = 44.0 * scale
    lower_arm = 44.0 * scale
    torso_len = 86.0 * scale
    head_r = 34.0 * scale

    hip_h = 98.0 * scale
    lean = 6.0 * f * scale
    squash_x = 1.0
    squash_y = 1.0
    jump_y = 0.0
    dust_events: list[tuple[float, float]] = []

    # Default grounded foot targets
    l_foot_t = (cx - 22.0 * f * scale, ground_y)
    r_foot_t = (cx + 24.0 * f * scale, ground_y)
    # Default relaxed hand targets
    l_hand_t = (cx - 32.0 * f * scale, ground_y - hip_h - 14.0 * scale)
    r_hand_t = (cx + 46.0 * f * scale, ground_y - hip_h - 22.0 * scale)

    action = actor.action

    if action in ("walk_to", "march_charge"):
        speed = 6.8 if action == "walk_to" else 8.8
        cyc = t_p * speed
        stride = (38.0 if action == "walk_to" else 44.0) * scale
        lift = 22.0 * scale
        bob = abs(math.sin(cyc)) * 8.0 * scale
        hip_h = 96.0 * scale + bob
        lean = (12.0 if action == "walk_to" else 18.0) * f * scale
        s1, c1 = math.sin(cyc), math.cos(cyc)
        l_foot_t = (cx + f * stride * s1, ground_y - max(0.0, c1) * lift)
        r_foot_t = (cx - f * stride * s1, ground_y - max(0.0, -c1) * lift)
        if abs(c1) < 0.25:
            dust_events.append((l_foot_t[0] if s1 < 0 else r_foot_t[0], ground_y))
        if action == "march_charge":
            # Forward weapon-ready charge arms!
            l_hand_t = (cx + f * 32.0 * scale, ground_y - hip_h - 48.0 * scale + math.sin(cyc) * 6.0 * scale)
            r_hand_t = (cx + f * 68.0 * scale, ground_y - hip_h - 62.0 * scale - math.sin(cyc) * 6.0 * scale)
        else:
            l_hand_t = (cx - f * 28.0 * s1 * scale, ground_y - hip_h - 18.0 * scale)
            r_hand_t = (cx + f * 30.0 * s1 * scale + f * 12.0 * scale, ground_y - hip_h - 22.0 * scale)

    elif action == "run_to":
        cyc = t_p * 12.0
        stride = 58.0 * scale
        lift = 36.0 * scale
        s1, c1 = math.sin(cyc), math.cos(cyc)
        jump_y = abs(s1) * 14.0 * scale
        hip_h = 92.0 * scale + jump_y
        lean = 28.0 * f * scale
        l_foot_t = (cx + f * stride * s1, ground_y - max(0.0, c1) * lift - jump_y * 0.3)
        r_foot_t = (cx - f * stride * s1, ground_y - max(0.0, -c1) * lift - jump_y * 0.3)
        l_hand_t = (cx - f * 48.0 * s1 * scale, ground_y - hip_h - 32.0 * scale)
        r_hand_t = (cx + f * 52.0 * s1 * scale, ground_y - hip_h - 36.0 * scale)
        dust_events.append((cx - f * 28.0 * scale, ground_y))

    elif action == "hammer_stake":
        # Multi-beat heavy hammering cycle: Anticipation (raise high) -> Fast Slam -> Impact squash!
        phase = (t_p * 1.45) % 1.0
        if phase < 0.45:
            # Anticipation: lift hammer overhead, lean back slightly
            u = ease_in_out_cubic(phase / 0.45)
            lean = (8.0 - 18.0 * u) * f * scale
            hip_h = (96.0 + 6.0 * u) * scale
            hx = cx + f * (26.0 - 34.0 * u) * scale
            hy = ground_y - hip_h - (45.0 + 75.0 * u) * scale
        elif phase < 0.62:
            # Slam downward fast!
            u = clamp((phase - 0.45) / 0.17) ** 2
            lean = (-10.0 + 36.0 * u) * f * scale
            hip_h = (102.0 - 18.0 * u) * scale
            hx = cx + f * (-8.0 + 78.0 * u) * scale
            hy = ground_y - hip_h - (120.0 - 115.0 * u) * scale
        else:
            # Impact recoil & settle
            u = clamp((phase - 0.62) / 0.38)
            bounce = math.sin(u * math.pi) * 6.0
            lean = (26.0 - 18.0 * u) * f * scale
            hip_h = (84.0 + 12.0 * u) * scale
            squash_x = 1.0 + (1.0 - u) * 0.08
            squash_y = 1.0 - (1.0 - u) * 0.06
            hx = cx + f * (70.0 - 44.0 * u) * scale
            hy = ground_y - hip_h - (5.0 + 40.0 * u + bounce) * scale
            if u < 0.25:
                dust_events.append((cx + f * 72.0 * scale, ground_y))
        l_foot_t = (cx - 34.0 * f * scale, ground_y)
        r_foot_t = (cx + 36.0 * f * scale, ground_y)
        r_hand_t = (hx, hy)
        l_hand_t = (hx - f * 14.0 * scale, hy + 8.0 * scale)

    elif action == "point_map":
        # Lean forward thoughtfully, right arm extends precisely via IK to map point!
        sway = math.sin(t_p * 2.4) * 5.0 * scale
        lean = 16.0 * f * scale + sway * 0.3
        hip_h = 96.0 * scale - speech_energy * 3.0 * scale
        l_hand_t = (cx - f * 20.0 * scale, ground_y - hip_h - 16.0 * scale)
        tap = math.sin(t_p * 5.5) * 9.0 * scale + speech_energy * 10.0 * scale
        r_hand_t = (cx + f * 84.0 * scale, ground_y - hip_h - 32.0 * scale - tap)

    elif action == "sword_command":
        # Dramatic general command: raise sword forward/up with heroic cape wind!
        swing = math.sin(t_p * 3.8) * 14.0 * scale
        lean = 14.0 * f * scale
        hip_h = 98.0 * scale + math.sin(t_p * 3.2) * 3.0 * scale
        l_foot_t = (cx - 34.0 * f * scale, ground_y)
        r_foot_t = (cx + 38.0 * f * scale, ground_y)
        l_hand_t = (cx - f * 26.0 * scale, ground_y - hip_h - 14.0 * scale)
        r_hand_t = (cx + f * 78.0 * scale, ground_y - hip_h - 86.0 * scale + swing)

    elif action == "panic_jump":
        # Anticipation -> Airborne frantic shock jump -> Landing squash!
        cyc = (t_p * 2.4) % 1.0
        if cyc < 0.22:
            u = cyc / 0.22
            hip_h = (96.0 - 20.0 * u) * scale
            squash_x = 1.0 + 0.12 * u
            squash_y = 1.0 - 0.10 * u
            jump_y = 0.0
        elif cyc < 0.78:
            u = (cyc - 0.22) / 0.56
            arc = math.sin(u * math.pi)
            jump_y = arc * 48.0 * scale
            hip_h = 98.0 * scale + jump_y
            squash_x = 1.0 - 0.08 * arc
            squash_y = 1.0 + 0.10 * arc
        else:
            u = (cyc - 0.78) / 0.22
            hip_h = (82.0 + 14.0 * u) * scale
            squash_x = 1.0 + (1.0 - u) * 0.12
            squash_y = 1.0 - (1.0 - u) * 0.10
            if u < 0.35:
                dust_events.append((cx, ground_y))
        lean = -12.0 * f * scale
        l_foot_t = (cx - 28.0 * f * scale, ground_y - jump_y * 0.85)
        r_foot_t = (cx + 26.0 * f * scale, ground_y - jump_y * 0.72)
        flail = math.sin(t_p * 18.0) * 14.0 * scale
        l_hand_t = (cx - f * 48.0 * scale, ground_y - hip_h - 92.0 * scale + flail)
        r_hand_t = (cx + f * 52.0 * scale, ground_y - hip_h - 96.0 * scale - flail)

    elif action == "raise_flag":
        # Heroic victory pose: plant flag staff firmly with both hands, triumphant bounce
        lift = spring_step(max(0.0, t), stiffness=140.0, damping=13.0)
        lean = 8.0 * f * scale
        hip_h = 98.0 * scale + math.sin(t_p * 3.0) * 3.0 * scale
        l_foot_t = (cx - 32.0 * f * scale, ground_y)
        r_foot_t = (cx + 36.0 * f * scale, ground_y)
        staff_x = cx + f * 46.0 * scale
        l_hand_t = (staff_x - f * 6.0 * scale, ground_y - hip_h - (36.0 + 18.0 * lift) * scale)
        r_hand_t = (staff_x, ground_y - hip_h - (58.0 + 34.0 * lift) * scale)

    elif action == "cheer_victory":
        hop = abs(math.sin(t_p * 5.2)) * 20.0 * scale
        hip_h = 98.0 * scale + hop
        l_foot_t = (cx - 26.0 * f * scale, ground_y - hop * 0.7)
        r_foot_t = (cx + 26.0 * f * scale, ground_y - hop * 0.7)
        wave = math.sin(t_p * 10.0) * 14.0 * scale
        l_hand_t = (cx - f * 56.0 * scale, ground_y - hip_h - 104.0 * scale + wave)
        r_hand_t = (cx + f * 56.0 * scale, ground_y - hip_h - 104.0 * scale - wave)

    elif action == "row_boat":
        cyc = t_p * 5.2
        lean = (12.0 + math.sin(cyc) * 18.0) * f * scale
        hip_h = 84.0 * scale
        l_foot_t = (cx - 20.0 * f * scale, ground_y)
        r_foot_t = (cx + 26.0 * f * scale, ground_y)
        ox = cx + f * (48.0 + math.sin(cyc) * 26.0) * scale
        oy = ground_y - hip_h - (22.0 + math.cos(cyc) * 18.0) * scale
        r_hand_t = (ox, oy)
        l_hand_t = (ox - f * 18.0 * scale, oy + 6.0 * scale)

    elif action == "salute":
        lean = 4.0 * f * scale
        hip_h = 98.0 * scale + math.sin(t_p * 2.5) * 2.5 * scale
        l_hand_t = (cx - f * 24.0 * scale, ground_y - hip_h - 12.0 * scale)
        r_hand_t = (cx + f * 22.0 * scale, ground_y - hip_h - 92.0 * scale)

    else:
        # Expressive talking/storytelling gestures synced to speech_energy!
        bob = math.sin(t_p * 3.6) * 4.0 * scale + speech_energy * 4.5 * scale
        hip_h = 98.0 * scale - bob * 0.4
        lean = (6.0 + speech_energy * 8.0) * f * scale
        gest_y = math.sin(t_p * 4.8) * 14.0 * scale + speech_energy * 24.0 * scale
        gest_x = math.cos(t_p * 3.2) * 12.0 * scale + speech_energy * 18.0 * scale
        l_hand_t = (cx - f * (28.0 - gest_x * 0.3) * scale, ground_y - hip_h - (26.0 + gest_y * 0.4) * scale)
        r_hand_t = (cx + f * (56.0 + gest_x) * scale, ground_y - hip_h - (42.0 + gest_y) * scale)

    hip = (cx, ground_y - hip_h)
    shoulder = (cx + lean, hip[1] - torso_len * squash_y)
    head_c = (shoulder[0] + lean * 0.12, shoulder[1] - head_r * squash_y - 8.0 * scale)

    # Solve knees & elbows via exact 2-Bone IK!
    # Knees bend forward in facing direction; elbows bend backward/down naturally
    l_knee, l_foot = solve_2bone_ik((hip[0] - 8.0 * f * scale, hip[1]), l_foot_t, upper_leg, lower_leg, bend_dir=-f)
    r_knee, r_foot = solve_2bone_ik((hip[0] + 8.0 * f * scale, hip[1]), r_foot_t, upper_leg, lower_leg, bend_dir=-f)
    l_elbow, l_hand = solve_2bone_ik((shoulder[0] - 18.0 * f * scale, shoulder[1] + 6.0 * scale), l_hand_t, upper_arm, lower_arm, bend_dir=f)
    r_elbow, r_hand = solve_2bone_ik((shoulder[0] + 18.0 * f * scale, shoulder[1] + 6.0 * scale), r_hand_t, upper_arm, lower_arm, bend_dir=f)

    return {
        "hip": hip,
        "shoulder": shoulder,
        "head_c": head_c,
        "head_r": head_r,
        "squash_x": squash_x,
        "squash_y": squash_y,
        "l_knee": l_knee,
        "l_foot": l_foot,
        "r_knee": r_knee,
        "r_foot": r_foot,
        "l_elbow": l_elbow,
        "l_hand": l_hand,
        "r_elbow": r_elbow,
        "r_hand": r_hand,
        "dust_events": dust_events,
    }


def _draw_hand_prop(
    draw: ImageDraw.ImageDraw,
    prop_name: str,
    hand: tuple[float, float],
    elbow: tuple[float, float],
    facing: int,
    scale: float,
    t: float,
) -> None:
    if not prop_name or prop_name == "none":
        return
    f = float(facing)
    hx, hy = hand
    # Weapon/prop direction follows forearm extension slightly upward
    dx = hx - elbow[0]
    dy = hy - elbow[1]
    d = max(1.0, math.hypot(dx, dy))
    ux, uy = dx / d, dy / d

    if prop_name == "sword":
        tip = (hx + (f * 0.72 + ux * 0.35) * 98.0 * scale, hy + (-0.65 + uy * 0.35) * 98.0 * scale)
        hilt_a = (hx - 12.0 * scale, hy + 10.0 * scale)
        hilt_b = (hx + 12.0 * scale, hy - 10.0 * scale)
        draw.line([hand, tip], fill=(226, 234, 244, 255), width=max(5, int(9 * scale)))
        draw.line([hand, tip], fill=(255, 255, 255, 190), width=max(2, int(3 * scale)))
        draw.line([hilt_a, hilt_b], fill=(235, 186, 52, 255), width=max(4, int(7 * scale)))

    elif prop_name == "spear":
        butt = (hx - f * 48.0 * scale, hy + 28.0 * scale)
        tip = (hx + f * 128.0 * scale, hy - 58.0 * scale)
        draw.line([butt, tip], fill=(122, 78, 42, 255), width=max(4, int(7 * scale)))
        # Metallic spearhead + crimson tassel
        draw.polygon(
            [
                (tip[0] + f * 24.0 * scale, tip[1] - 11.0 * scale),
                (tip[0] - f * 6.0 * scale, tip[1] - 10.0 * scale),
                (tip[0] - f * 2.0 * scale, tip[1] + 9.0 * scale),
            ],
            fill=(232, 238, 246, 255),
            outline=(36, 40, 52, 255),
        )
        wave = math.sin(t * 10.0) * 8.0 * scale
        draw.line([(tip[0] - f * 12.0 * scale, tip[1] + 4.0 * scale), (tip[0] - f * 28.0 * scale, tip[1] + 22.0 * scale + wave)], fill=(214, 38, 38, 255), width=max(3, int(5 * scale)))

    elif prop_name == "war_flag":
        bot = (hx, hy + 96.0 * scale)
        top = (hx, hy - 155.0 * scale)
        draw.line([bot, top], fill=(128, 86, 46, 255), width=max(5, int(8 * scale)))
        # Fluttering animated silk battle banner!
        w1 = math.sin(t * 7.5) * 14.0 * scale
        w2 = math.sin(t * 7.5 - 1.4) * 20.0 * scale
        flag_pts = [
            (top[0], top[1] + 6.0 * scale),
            (top[0] - f * 68.0 * scale, top[1] + 10.0 * scale + w1),
            (top[0] - f * 138.0 * scale, top[1] + 24.0 * scale + w2),
            (top[0] - f * 116.0 * scale, top[1] + 54.0 * scale + w2 * 0.8),
            (top[0] - f * 138.0 * scale, top[1] + 84.0 * scale + w2),
            (top[0] - f * 64.0 * scale, top[1] + 78.0 * scale + w1),
            (top[0], top[1] + 86.0 * scale),
        ]
        draw.polygon(flag_pts, fill=(210, 34, 34, 245), outline=(245, 198, 56, 255))
        # Golden star/sun emblem on banner
        em_x = top[0] - f * 52.0 * scale
        em_y = top[1] + 46.0 * scale + w1 * 0.6
        er = 13.0 * scale
        draw.ellipse([em_x - er, em_y - er, em_x + er, em_y + er], fill=(252, 212, 64, 255))

    elif prop_name == "hammer":
        head = (hx + f * 48.0 * scale, hy - 34.0 * scale)
        draw.line([hand, head], fill=(116, 74, 40, 255), width=max(5, int(8 * scale)))
        draw.rounded_rectangle(
            [head[0] - 24.0 * scale, head[1] - 18.0 * scale, head[0] + 24.0 * scale, head[1] + 18.0 * scale],
            radius=max(3, int(5 * scale)),
            fill=(96, 64, 38, 255),
            outline=(32, 22, 16, 255),
            width=max(2, int(3 * scale)),
        )

    elif prop_name == "pointer_stick":
        tip = (hx + f * 96.0 * scale, hy + 42.0 * scale)
        draw.line([hand, tip], fill=(154, 102, 54, 255), width=max(3, int(5 * scale)))
        draw.ellipse([tip[0] - 5 * scale, tip[1] - 5 * scale, tip[0] + 5 * scale, tip[1] + 5 * scale], fill=(236, 64, 48, 255))

    elif prop_name == "torch":
        top = (hx + f * 18.0 * scale, hy - 68.0 * scale)
        draw.line([hand, top], fill=(108, 68, 36, 255), width=max(5, int(8 * scale)))
        flk = math.sin(t * 22.0) * 6.0 * scale
        draw.ellipse([top[0] - 24 * scale, top[1] - 32 * scale, top[0] + 24 * scale, top[1] + 16 * scale], fill=(255, 148, 24, 95))
        draw.polygon(
            [(top[0] - 13 * scale, top[1]), (top[0] + flk, top[1] - 34 * scale), (top[0] + 13 * scale, top[1])],
            fill=(255, 198, 46, 245),
        )

    elif prop_name == "scroll":
        draw.rounded_rectangle(
            [hx - 22 * scale, hy - 14 * scale, hx + 26 * scale, hy + 18 * scale],
            radius=4,
            fill=(246, 232, 198, 255),
            outline=(122, 84, 44, 255),
            width=max(2, int(3 * scale)),
        )


def _draw_hat(
    draw: ImageDraw.ImageDraw,
    hat_type: str,
    head_c: tuple[float, float],
    head_r: float,
    facing: int,
    pal: dict[str, Any],
    scale: float,
    t: float,
) -> None:
    hx, hy = head_c
    f = float(facing)
    trim = (*pal["trim"], 255)
    tunic = (*pal["tunic"], 255)
    ink = (*pal["ink"], 255)

    if hat_type == "general_helm":
        # Vietnamese historical general helmet with golden crest & crimson plume
        dome = [
            (hx - head_r * 1.15, hy - head_r * 0.22),
            (hx - head_r * 0.78, hy - head_r * 1.18),
            (hx, hy - head_r * 1.48),
            (hx + head_r * 0.78, hy - head_r * 1.18),
            (hx + head_r * 1.15, hy - head_r * 0.22),
        ]
        draw.polygon(dome, fill=trim, outline=ink)
        draw.line([(hx - head_r * 1.18, hy - head_r * 0.22), (hx + head_r * 1.18, hy - head_r * 0.22)], fill=tunic, width=max(4, int(7 * scale)))
        # Flowing plume at crest
        w = math.sin(t * 9.0) * 10.0 * scale
        draw.polygon(
            [
                (hx, hy - head_r * 1.48),
                (hx - f * 26.0 * scale, hy - head_r * 1.75 + w),
                (hx - f * 48.0 * scale, hy - head_r * 1.25 + w * 1.3),
                (hx - f * 12.0 * scale, hy - head_r * 1.25),
            ],
            fill=tunic,
        )
    elif hat_type == "conical_helm":
        # Nón dấu / mũ lính Việt cổ
        cone = [
            (hx - head_r * 1.25, hy - head_r * 0.30),
            (hx, hy - head_r * 1.45),
            (hx + head_r * 1.25, hy - head_r * 0.30),
        ]
        draw.polygon(cone, fill=trim, outline=ink)
    elif hat_type == "enemy_crown_helm":
        # Steel horned/winged general helmet (visually distinct from Vietnamese general!)
        dome = [
            (hx - head_r * 1.12, hy - head_r * 0.25),
            (hx - head_r * 0.95, hy - head_r * 1.10),
            (hx, hy - head_r * 1.35),
            (hx + head_r * 0.95, hy - head_r * 1.10),
            (hx + head_r * 1.12, hy - head_r * 0.25),
        ]
        draw.polygon(dome, fill=tunic, outline=trim)
        # Winged side fins
        draw.polygon([(hx - head_r * 0.95, hy - head_r * 0.7), (hx - head_r * 1.55, hy - head_r * 1.35), (hx - head_r * 0.72, hy - head_r * 1.0)], fill=trim)
        draw.polygon([(hx + head_r * 0.95, hy - head_r * 0.7), (hx + head_r * 1.55, hy - head_r * 1.35), (hx + head_r * 0.72, hy - head_r * 1.0)], fill=trim)
    elif hat_type == "iron_cap":
        draw.chord([hx - head_r * 1.1, hy - head_r * 1.2, hx + head_r * 1.1, hy + head_r * 0.45], start=180, end=360, fill=tunic, outline=trim, width=max(2, int(3 * scale)))
    elif hat_type == "scholar_cap":
        draw.rectangle([hx - head_r * 0.95, hy - head_r * 1.25, hx + head_r * 0.95, hy - head_r * 0.40], fill=(32, 36, 44, 255), outline=trim, width=2)
    elif hat_type == "headband":
        draw.line([(hx - head_r * 1.02, hy - head_r * 0.35), (hx + head_r * 1.02, hy - head_r * 0.35)], fill=tunic, width=max(5, int(8 * scale)))


def _draw_emote(
    draw: ImageDraw.ImageDraw,
    emote: str,
    head_c: tuple[float, float],
    head_r: float,
    facing: int,
    scale: float,
    t: float,
) -> None:
    if not emote or emote == "none":
        return
    bob = math.sin(t * 9.0) * 5.0 * scale
    ex = head_c[0] + facing * head_r * 1.25
    ey = head_c[1] - head_r * 1.35 + bob
    if emote == "exclaim":
        draw.rounded_rectangle([ex - 5 * scale, ey - 24 * scale, ex + 5 * scale, ey + 2 * scale], radius=3, fill=(239, 68, 68, 255))
        draw.ellipse([ex - 6 * scale, ey + 8 * scale, ex + 6 * scale, ey + 20 * scale], fill=(239, 68, 68, 255))
    elif emote == "sweat":
        drop_y = ey + (t * 28.0 * scale) % (20.0 * scale)
        draw.polygon([(ex, drop_y - 16 * scale), (ex - 9 * scale, drop_y + 4 * scale), (ex + 9 * scale, drop_y + 4 * scale)], fill=(96, 196, 255, 235))
        draw.ellipse([ex - 9 * scale, drop_y - 2 * scale, ex + 9 * scale, drop_y + 12 * scale], fill=(96, 196, 255, 235))
    elif emote == "spark":
        for i in range(6):
            ang = i * (math.pi / 3.0) + t * 2.5
            r1, r2 = 8 * scale, (20 + math.sin(t * 10 + i) * 4) * scale
            draw.line([(ex + math.cos(ang) * r1, ey + math.sin(ang) * r1), (ex + math.cos(ang) * r2, ey + math.sin(ang) * r2)], fill=(255, 214, 0, 245), width=max(3, int(4 * scale)))


def draw_ik_actor(
    draw: ImageDraw.ImageDraw,
    actor: ActorTrack,
    screen_x: float,
    screen_ground_y: float,
    scale: float,
    facing: int,
    t_local: float,
    *,
    boil_idx: int = 0,
    boil_on_2s: bool = True,
    speech_energy: float = 0.0,
    viseme: str = "closed",
    look_screen_pt: tuple[float, float] | None = None,
) -> dict[str, Any]:
    """Render one complete articulated 2-Bone IK Stickman with costume, cape, eyes, lip-sync & hand prop."""
    pal = COSTUME_PALETTES.get(actor.costume, COSTUME_PALETTES["general_vn"])
    boil_amt = (1.6 * scale) if boil_on_2s else 0.0
    limb_w = max(5, int(12.5 * scale))
    ink_rgba = (*pal["ink"], 255)
    tunic_rgba = (*pal["tunic"], 255)
    trim_rgba = (*pal["trim"], 255)
    pants_rgba = (*pal["pants"], 255)

    sk = _solve_actor_skeleton(actor, screen_x, screen_ground_y, scale, facing, t_local, speech_energy)
    hip = sk["hip"]
    shoulder = sk["shoulder"]
    head_c = sk["head_c"]
    head_r = sk["head_r"]
    sx, sy = sk["squash_x"], sk["squash_y"]
    f = float(facing)

    # Ground contact shadow
    sh_w = 56.0 * scale
    sh_h = 12.0 * scale
    draw.ellipse([screen_x - sh_w, screen_ground_y - sh_h * 0.5, screen_x + sh_w, screen_ground_y + sh_h * 0.5], fill=(0, 0, 0, 82))

    # Footstep dust puffs for walking/running/hammering
    for dx, dy in sk["dust_events"]:
        for k in range(3):
            r = (6.0 + k * 4.0) * scale
            px = dx - f * (10.0 + k * 14.0) * scale
            py = dy - (4.0 + k * 5.0) * scale
            draw.ellipse([px - r, py - r, px + r, py + r], fill=(228, 214, 188, max(35, 110 - k * 28)))

    # Flowing animated cape behind torso for generals!
    if pal.get("cape"):
        cape_c = (*pal["cape"], 235)
        flutter1 = math.sin(t_local * 7.2 + actor.phase_offset) * 14.0 * scale
        flutter2 = math.sin(t_local * 7.2 - 1.3 + actor.phase_offset) * 20.0 * scale
        cape_pts = [
            (shoulder[0] - f * 12.0 * scale, shoulder[1] + 4.0 * scale),
            (shoulder[0] - f * 58.0 * scale, shoulder[1] + 44.0 * scale + flutter1),
            (hip[0] - f * 84.0 * scale, hip[1] + 58.0 * scale + flutter2),
            (hip[0] - f * 18.0 * scale, hip[1] + 42.0 * scale + flutter1 * 0.5),
        ]
        draw.polygon(cape_pts, fill=cape_c)

    # Back arm + back leg (drawn behind torso for crisp 2.5D depth!)
    _draw_organic_limb(draw, (hip[0] - 8.0 * f * scale, hip[1]), sk["l_knee"], sk["l_foot"], ink_rgba, limb_w, boil_idx=boil_idx, boil_amt=boil_amt, seed=11)
    _draw_cutout_sleeve(draw, (hip[0] - 8.0 * f * scale, hip[1]), sk["l_knee"], 11.5 * scale, 9.0 * scale, pants_rgba, ink_rgba)
    _draw_organic_limb(draw, (shoulder[0] - 14.0 * f * scale, shoulder[1] + 6.0 * scale), sk["l_elbow"], sk["l_hand"], ink_rgba, limb_w, boil_idx=boil_idx, boil_amt=boil_amt, seed=21)
    _draw_cutout_sleeve(draw, (shoulder[0] - 14.0 * f * scale, shoulder[1] + 6.0 * scale), sk["l_elbow"], 12.0 * scale, 9.0 * scale, tunic_rgba, ink_rgba)

    # Front leg
    _draw_organic_limb(draw, (hip[0] + 8.0 * f * scale, hip[1]), sk["r_knee"], sk["r_foot"], ink_rgba, limb_w, boil_idx=boil_idx, boil_amt=boil_amt, seed=31)
    _draw_cutout_sleeve(draw, (hip[0] + 8.0 * f * scale, hip[1]), sk["r_knee"], 11.5 * scale, 9.0 * scale, pants_rgba, ink_rgba)

    # Stylized historical armor / tunic torso with waist belt trim
    tw_top = 28.0 * scale * sx
    tw_bot = 34.0 * scale * sx
    torso_poly = [
        (shoulder[0] - tw_top, shoulder[1] - 4.0 * scale),
        (shoulder[0] + tw_top, shoulder[1] - 4.0 * scale),
        (hip[0] + tw_bot, hip[1] + 16.0 * scale),
        (hip[0] - tw_bot, hip[1] + 16.0 * scale),
    ]
    if boil_amt > 0.0:
        torso_poly = [wobble_pt(pt, 41 + i * 5, boil_idx, boil_amt * 0.7) for i, pt in enumerate(torso_poly)]
    draw.polygon(torso_poly, fill=tunic_rgba)
    draw.line(torso_poly + [torso_poly[0]], fill=ink_rgba, width=max(2, int(3.5 * scale)))
    # Golden sash / belt trim
    belt_y = hip[1] - 4.0 * scale
    draw.line([(hip[0] - tw_bot * 0.92, belt_y), (hip[0] + tw_bot * 0.92, belt_y)], fill=trim_rgba, width=max(4, int(7.5 * scale)))
    # Shoulder armor pauldrons for generals
    if "general" in actor.costume:
        pr = 15.0 * scale
        draw.ellipse([shoulder[0] - tw_top - pr * 0.4, shoulder[1] - pr * 0.5, shoulder[0] - tw_top + pr * 1.1, shoulder[1] + pr * 0.8], fill=trim_rgba, outline=ink_rgba, width=2)
        draw.ellipse([shoulder[0] + tw_top - pr * 1.1, shoulder[1] - pr * 0.5, shoulder[0] + tw_top + pr * 0.4, shoulder[1] + pr * 0.8], fill=trim_rgba, outline=ink_rgba, width=2)

    # Front arm + hand-carried prop
    _draw_organic_limb(draw, (shoulder[0] + 14.0 * f * scale, shoulder[1] + 6.0 * scale), sk["r_elbow"], sk["r_hand"], ink_rgba, limb_w, boil_idx=boil_idx, boil_amt=boil_amt, seed=51)
    _draw_cutout_sleeve(draw, (shoulder[0] + 14.0 * f * scale, shoulder[1] + 6.0 * scale), sk["r_elbow"], 12.0 * scale, 9.0 * scale, tunic_rgba, ink_rgba)
    _draw_hand_prop(draw, actor.hand_prop, sk["r_hand"], sk["r_elbow"], facing, scale, t_local)

    # Head with Squash & Stretch
    hc = wobble_pt(head_c, 61, boil_idx, boil_amt * 0.5)
    rx, ry = head_r * sx, head_r * sy
    draw.ellipse([hc[0] - rx, hc[1] - ry, hc[0] + rx, hc[1] + ry], fill=(*pal["head_fill"], 255), outline=ink_rgba, width=max(3, int(4.5 * scale)))

    # Eye-tracking offsets (eyes look toward target or facing direction!)
    gx = f * 4.5 * scale
    gy = 0.0
    if look_screen_pt is not None:
        ldx = look_screen_pt[0] - hc[0]
        ldy = look_screen_pt[1] - hc[1]
        ld = max(1.0, math.hypot(ldx, ldy))
        gx = (ldx / ld) * 5.5 * scale
        gy = (ldy / ld) * 3.5 * scale

    blink = ((t_local + actor.phase_offset) % 3.6) > 3.46
    ex_l = hc[0] + f * 3.0 * scale - 11.0 * scale
    ex_r = hc[0] + f * 3.0 * scale + 11.0 * scale
    ey = hc[1] - 4.0 * scale

    if blink:
        for ex in (ex_l, ex_r):
            draw.line([(ex - 6 * scale, ey), (ex + 6 * scale, ey)], fill=ink_rgba, width=max(2, int(3.5 * scale)))
    else:
        ew = 6.2 * scale if actor.emotion != "shocked" else 8.2 * scale
        for ex in (ex_l, ex_r):
            # White sclera + dark tracking pupil + crisp catchlight!
            draw.ellipse([ex - ew, ey - ew, ex + ew, ey + ew], fill=(255, 255, 255, 255), outline=ink_rgba, width=max(2, int(2.5 * scale)))
            pr = ew * 0.52
            px_p = ex + gx * 0.55
            py_p = ey + gy * 0.55
            draw.ellipse([px_p - pr, py_p - pr, px_p + pr, py_p + pr], fill=ink_rgba)
            draw.ellipse([px_p - pr * 0.5, py_p - pr * 0.5, px_p, py_p], fill=(255, 255, 255, 230))

        # Expressive eyebrows by emotion!
        bw = max(2, int(3.5 * scale))
        if actor.emotion in ("fierce", "focused"):
            draw.line([(ex_l - 7 * scale, ey - 12 * scale), (ex_l + 6 * scale, ey - 8 * scale)], fill=ink_rgba, width=bw)
            draw.line([(ex_r - 6 * scale, ey - 8 * scale), (ex_r + 7 * scale, ey - 12 * scale)], fill=ink_rgba, width=bw)
        elif actor.emotion in ("worried", "shocked"):
            draw.line([(ex_l - 7 * scale, ey - 8 * scale), (ex_l + 6 * scale, ey - 13 * scale)], fill=ink_rgba, width=bw)
            draw.line([(ex_r - 6 * scale, ey - 13 * scale), (ex_r + 7 * scale, ey - 8 * scale)], fill=ink_rgba, width=bw)

    # Multi-shape Lip-Sync Mouth driven by WordBoundary viseme!
    mx = hc[0] + f * 3.0 * scale
    my = hc[1] + 13.0 * scale
    if actor.emotion == "shocked" or viseme == "round_oh":
        mr_x, mr_y = 6.5 * scale, 8.5 * scale
        draw.ellipse([mx - mr_x, my - mr_y * 0.6, mx + mr_x, my + mr_y], fill=(168, 42, 48, 255), outline=ink_rgba, width=max(2, int(2.5 * scale)))
    elif viseme == "wide_ah":
        draw.chord([mx - 10 * scale, my - 4 * scale, mx + 10 * scale, my + 11 * scale], start=0, end=180, fill=(168, 42, 48, 255), outline=ink_rgba, width=max(2, int(2.5 * scale)))
    elif viseme == "small_open":
        draw.ellipse([mx - 6 * scale, my - 2 * scale, mx + 6 * scale, my + 6 * scale], fill=(168, 42, 48, 255), outline=ink_rgba, width=max(2, int(2.5 * scale)))
    elif actor.emotion in ("proud", "smug"):
        draw.arc([mx - 10 * scale, my - 5 * scale, mx + 10 * scale, my + 8 * scale], start=10, end=170, fill=ink_rgba, width=max(2, int(3 * scale)))
    elif actor.emotion == "fierce":
        draw.line([(mx - 9 * scale, my + 3 * scale), (mx + 9 * scale, my + 1 * scale)], fill=ink_rgba, width=max(2, int(3.5 * scale)))
    else:
        draw.line([(mx - 7 * scale, my + 2 * scale), (mx + 7 * scale, my + 2 * scale)], fill=ink_rgba, width=max(2, int(3 * scale)))

    # Historical Helmet / Hat + Emotion VFX
    _draw_hat(draw, pal.get("hat", "none"), hc, head_r, facing, pal, scale, t_local)
    _draw_emote(draw, actor.emote, hc, head_r, facing, scale, t_local)

    return sk
