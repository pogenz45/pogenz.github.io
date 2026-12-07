from __future__ import annotations

import math
from pathlib import Path
import subprocess
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .audio_engine import build_project_audio
from .config import (
    CODE_ENGINE_STYLES,
    COVER_INTRO_SECONDS,
    RATIO_DIMENSIONS,
    TIKTOK_COVER_TIMESTAMP_MS,
    StylePreset,
    resolve_font_path,
)
from .schemas import CharacterProfile, StickmanProject, StickmanShot


def _clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def _ease_out_cubic(t: float) -> float:
    t = _clamp(t)
    return 1.0 - (1.0 - t) ** 3


def _spring_step(t: float, stiffness: float = 185.0, damping: float = 15.5) -> float:
    """Closed-form underdamped spring (cth9191/animate craft.md: springs over easing for mass)."""
    if t <= 0.0:
        return 0.0
    if t >= 1.5:
        return 1.0
    w0 = math.sqrt(max(1.0, stiffness))
    zeta = min(0.95, max(0.25, damping / (2.0 * w0)))
    wd = w0 * math.sqrt(max(1e-6, 1.0 - zeta * zeta))
    decay = math.exp(-zeta * w0 * t)
    val = 1.0 - decay * (math.cos(wd * t) + (zeta * w0 / wd) * math.sin(wd * t))
    return max(0.0, min(1.18, val))


def _smooth_manim(u: float) -> float:
    """Manim-style sigmoid easing (inflection=10, smooth on 1s for S8_MATH_STAGE)."""
    u = _clamp(u)
    s0 = 1.0 / (1.0 + math.exp(5.0))
    s1 = 1.0 / (1.0 + math.exp(-5.0))
    raw = 1.0 / (1.0 + math.exp(-10.0 * (u - 0.5)))
    return _clamp((raw - s0) / (s1 - s0))


def _det_noise(seed: int, boil_idx: int) -> float:
    """Deterministic pseudo-random scalar in [-1.0, 1.0] keyed by (seed, boil_idx)."""
    x = math.sin(seed * 12.9898 + boil_idx * 78.233) * 43758.5453
    return (x - math.floor(x)) * 2.0 - 1.0


def _wobble_pt(
    pt: tuple[float, float],
    seed: int,
    boil_idx: int,
    amt: float,
) -> tuple[float, float]:
    if amt <= 0.0:
        return pt
    dx = _det_noise(seed * 2 + 1, boil_idx) * amt
    dy = _det_noise(seed * 2 + 2, boil_idx) * amt
    return (pt[0] + dx, pt[1] + dy)


def _draw_wobbly_polyline(
    draw: ImageDraw.ImageDraw,
    pts: list[tuple[float, float]],
    color: tuple[int, int, int, int],
    width: int,
    boil_idx: int,
    amt: float,
    seed: int = 1,
) -> None:
    if amt <= 0.0 or len(pts) < 2:
        draw.line(pts, fill=color, width=width)
        return
    out: list[tuple[float, float]] = []
    for i in range(len(pts) - 1):
        p0, p1 = pts[i], pts[i + 1]
        mid = ((p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5)
        out.append(_wobble_pt(p0, seed + i * 7, boil_idx, amt))
        out.append(_wobble_pt(mid, seed + i * 7 + 3, boil_idx, amt * 0.85))
    out.append(_wobble_pt(pts[-1], seed + len(pts) * 7, boil_idx, amt))
    draw.line(out, fill=color, width=width)


def _draw_cut_paper_polygon(
    draw: ImageDraw.ImageDraw,
    pts: list[tuple[float, float]],
    fill: tuple[int, int, int, int],
    outline: tuple[int, int, int, int] | None = None,
    shadow_offset: tuple[float, float] = (5.0, 7.0),
    boil_idx: int = 0,
    tear_amt: float = 2.0,
    seed: int = 11,
) -> None:
    """Draw a torn-edge cut-paper shape with soft drop shadow (cth9191/animate Cut Paper MIT)."""
    torn: list[tuple[float, float]] = []
    n = len(pts)
    for i in range(n):
        p0 = pts[i]
        p1 = pts[(i + 1) % n]
        torn.append(_wobble_pt(p0, seed + i * 13, boil_idx, tear_amt))
        for k in (0.33, 0.67):
            q = (p0[0] + (p1[0] - p0[0]) * k, p0[1] + (p1[1] - p0[1]) * k)
            torn.append(_wobble_pt(q, seed + i * 13 + int(k * 10), boil_idx, tear_amt * 0.9))
    sh_pts = [(x + shadow_offset[0], y + shadow_offset[1]) for (x, y) in torn]
    draw.polygon(sh_pts, fill=(32, 22, 16, 46))
    draw.polygon(torn, fill=fill)
    if outline:
        draw.line(torn + [torn[0]], fill=outline, width=2)


def _make_base_background(w: int, h: int, preset: StylePreset) -> Image.Image:
    """Create rich atmospheric base background tailored strictly to each visual style."""
    # S8_MATH_STAGE honors Manim/cth9191 math style strictly: flat near-black stage, zero grain, zero gradient!
    if preset.style_id == "S8_MATH_STAGE":
        img = Image.new("RGB", (w, h), preset.bg_top)
        draw = ImageDraw.Draw(img, "RGBA")
        # Faint Manim NumberPlane (#29ABCA at subtle alpha) + major axes + tick marks
        grid_step = max(56, min(w, h) // 12)
        sub_step = max(28, grid_step // 2)
        cx_g = w // 2
        cy_g = int(h * (0.46 if h > w else 0.50))
        for gx in range(cx_g % sub_step, w, sub_step):
            is_maj = ((gx - cx_g) % grid_step) == 0
            col = (41, 171, 202, 54 if is_maj else 22)
            draw.line([(gx, 0), (gx, h)], fill=col, width=1)
        for gy in range(cy_g % sub_step, h, sub_step):
            is_maj = ((gy - cy_g) % grid_step) == 0
            col = (41, 171, 202, 54 if is_maj else 22)
            draw.line([(0, gy), (w, gy)], fill=col, width=1)
        # Clean coordinate axes (#BBBBBB subtle) + ticks
        ax_col = (187, 187, 187, 105)
        draw.line([(int(w * 0.06), cy_g), (int(w * 0.94), cy_g)], fill=ax_col, width=2)
        draw.line([(cx_g, int(h * 0.14)), (cx_g, int(h * 0.82))], fill=ax_col, width=2)
        # Arrow tips on axes
        draw.polygon([(int(w * 0.94), cy_g), (int(w * 0.94) - 12, cy_g - 6), (int(w * 0.94) - 12, cy_g + 6)], fill=ax_col)
        draw.polygon([(cx_g, int(h * 0.14)), (cx_g - 6, int(h * 0.14) + 12), (cx_g + 6, int(h * 0.14) + 12)], fill=ax_col)
        for tx in range(cx_g - grid_step * 5, cx_g + grid_step * 6, grid_step):
            if int(w * 0.08) < tx < int(w * 0.92):
                draw.line([(tx, cy_g - 6), (tx, cy_g + 6)], fill=ax_col, width=2)
        for ty in range(cy_g - grid_step * 5, cy_g + grid_step * 6, grid_step):
            if int(h * 0.16) < ty < int(h * 0.80):
                draw.line([(cx_g - 6, ty), (cx_g + 6, ty)], fill=ax_col, width=2)
        return img

    y = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    top = np.array(preset.bg_top, dtype=np.float32)
    bot = np.array(preset.bg_bottom, dtype=np.float32)
    grad = top * (1.0 - y) + bot * y
    arr = np.broadcast_to(grad[:, None, :], (h, w, 3)).copy()

    # Radial spotlight behind stage center
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx = w * 0.5
    cy = h * (0.48 if h > w else 0.50)
    rad = max(w, h) * 0.48
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / rad
    glow_mask = np.clip(1.0 - dist, 0.0, 1.0) ** 2.2
    accent = np.array(preset.accent_primary, dtype=np.float32)
    glow_strength = 0.14 if not preset.light_mode else 0.05
    arr = np.clip(arr + glow_mask[:, :, None] * accent * glow_strength, 0, 255)

    # Subtle vignette on dark cinema themes
    edge_dist = np.sqrt(((xx - w * 0.5) / (w * 0.55)) ** 2 + ((yy - h * 0.5) / (h * 0.55)) ** 2)
    vig = np.clip(1.0 - 0.32 * np.maximum(0.0, edge_dist - 0.55), 0.58, 1.0)
    if not preset.light_mode:
        arr *= vig[:, :, None]

    # Deterministic subtle paper grain for tactile hand-drawn styles (S5/S6/S7)
    if preset.paper_grain:
        rng_g = np.random.default_rng(101)
        grain = rng_g.normal(0.0, 4.2, (h, w, 1)).astype(np.float32)
        arr = np.clip(arr + grain, 0, 255)

    # Subtle scanlines for Retro CRT
    if preset.scanlines:
        arr[::4, :, :] *= 0.84

    img = Image.fromarray(arr.astype(np.uint8), mode="RGB")
    draw = ImageDraw.Draw(img, "RGBA")

    if preset.style_id == "S2_MINIMAL_WHITEBOARD":
        step = max(44, w // 22)
        for gx in range(0, w, step):
            draw.line([(gx, 0), (gx, h)], fill=(180, 175, 165, 42), width=1)
        for gy in range(0, h, step):
            draw.line([(0, gy), (w, gy)], fill=(180, 175, 165, 42), width=1)
    elif preset.style_id == "S4_SURVIVAL_CLOCK":
        # Silhouetted dark city skyline on horizon
        horizon_y = int(h * (0.64 if h > w else 0.78))
        rng = np.random.default_rng(7)
        bx = 0
        while bx < w:
            bw = int(rng.integers(max(45, w // 18), max(95, w // 9)))
            bh = int(rng.integers(int(h * 0.07), int(h * 0.22)))
            draw.rectangle([bx, horizon_y - bh, bx + bw - 6, h], fill=(14, 10, 16, 235))
            for wy in range(horizon_y - bh + 16, horizon_y - 14, 24):
                for wx in range(bx + 10, bx + bw - 20, 18):
                    if rng.random() > 0.68:
                        draw.rectangle([wx, wy, wx + 8, wy + 12], fill=(251, 191, 36, 120))
            bx += bw
    elif preset.style_id == "S5_PREHISTORIC_CAVE":
        rng = np.random.default_rng(19)
        for _ in range(180):
            px = int(rng.integers(0, w))
            py = int(rng.integers(0, h))
            r = int(rng.integers(2, 6))
            draw.ellipse([px - r, py - r, px + r, py + r], fill=(120, 82, 46, 48))
        draw.polygon([(0, 0), (int(w * 0.28), 0), (0, int(h * 0.14))], fill=(72, 46, 28, 160))
        draw.polygon([(w, 0), (int(w * 0.72), 0), (w, int(h * 0.14))], fill=(72, 46, 28, 160))
    elif preset.style_id == "S6_CROSSHATCH_INK":
        # Crosshatch Ink Sketchbook (cth9191/animate MIT): light top-left, diagonal hatch shading bottom-right
        ink_light = (58, 36, 23, 30)
        ink_mid = (58, 36, 23, 48)
        # Sketchbook notebook frame + terracotta plan rule
        pad_x = int(w * 0.04)
        pad_y = int(h * 0.04)
        draw.rectangle([pad_x, pad_y, w - pad_x, h - pad_y], outline=(58, 36, 23, 65), width=2)
        draw.line([(pad_x + int(w * 0.05), pad_y), (pad_x + int(w * 0.05), h - pad_y)], fill=(212, 56, 44, 52), width=2)
        # Diagonal crosshatch corner shading (bottom-right & top-right subtle)
        step = max(16, w // 48)
        for offset in range(-h, w, step):
            x0, y0 = int(w * 0.56) + offset, h
            x1, y1 = w, int(h * 0.56) + offset
            draw.line([(x0, y0), (x1, y1)], fill=ink_light, width=1)
        for offset in range(0, int(w * 0.45), step + 4):
            draw.line([(w - offset, h), (w, h - offset)], fill=ink_mid, width=1)
        # Warm wood desk strip along lower stage ground
        desk_y = int(h * (0.64 if h > w else 0.76))
        draw.rectangle([0, desk_y, w, h], fill=(214, 164, 102, 72))
        for gx in range(0, w, 26):
            draw.line([(gx, desk_y), (gx - 18, h)], fill=(58, 36, 23, 24), width=1)
    elif preset.style_id == "S7_CUT_PAPER":
        # Torn Cut-Paper Collage (cth9191/animate MIT): layered colour paper bands + drop shadows + dots/stripes
        sky_h = int(h * (0.36 if h > w else 0.40))
        _draw_cut_paper_polygon(
            draw,
            [(0, 0), (w, 0), (w, sky_h), (w * 0.65, sky_h + 18), (w * 0.30, sky_h - 14), (0, sky_h + 10)],
            fill=(207, 226, 238, 220),  # Sky paper #cfe2ee
            shadow_offset=(0.0, 9.0),
            boil_idx=0,
            tear_amt=3.0,
            seed=21,
        )
        # Subtle diagonal paper stripes in sky band
        for sx in range(-sky_h, w, 36):
            draw.line([(sx, 0), (sx + sky_h, sky_h)], fill=(255, 255, 255, 42), width=4)
        # Mid-ground mint/teal paper hill
        ground_y = int(h * (0.63 if h > w else 0.74))
        _draw_cut_paper_polygon(
            draw,
            [(0, ground_y - 26), (w * 0.35, ground_y - 44), (w * 0.72, ground_y - 18), (w, ground_y - 36), (w, h), (0, h)],
            fill=(169, 217, 198, 200),  # Mint paper #a9d9c6
            shadow_offset=(0.0, -5.0),
            boil_idx=0,
            tear_amt=3.5,
            seed=33,
        )
        # Foreground warm cream/wood floor strip with polka dots
        _draw_cut_paper_polygon(
            draw,
            [(0, ground_y + 16), (w * 0.50, ground_y + 6), (w, ground_y + 20), (w, h), (0, h)],
            fill=(243, 234, 214, 235),  # Cream paper #f3ead6
            shadow_offset=(0.0, -4.0),
            boil_idx=0,
            tear_amt=2.5,
            seed=47,
        )
        for dx in range(36, w, 64):
            for dy in range(ground_y + 42, h - 20, 64):
                draw.ellipse([dx - 4, dy - 4, dx + 4, dy + 4], fill=(217, 164, 65, 58))
        # Cut-paper decorative bunting flags at upper corners (background life!)
        flag_cols = [(246, 207, 85, 215), (243, 163, 191, 215), (63, 159, 154, 215), (236, 122, 79, 215)]
        for i in range(4):
            fx = int(w * (0.04 + i * 0.065))
            fy = int(h * (0.045 + i * 0.008))
            draw.polygon([(fx, fy), (fx + 38, fy + 6), (fx + 16, fy + 38)], fill=flag_cols[i % len(flag_cols)])

    return img


def _draw_thick_limb(
    draw: ImageDraw.ImageDraw,
    p1: tuple[float, float],
    p2: tuple[float, float],
    color: tuple[int, int, int, int],
    width: int,
    *,
    boil_idx: int = 0,
    boil_amt: float = 0.0,
    seed: int = 1,
) -> None:
    if boil_amt > 0.0:
        q1 = _wobble_pt(p1, seed, boil_idx, boil_amt)
        q2 = _wobble_pt(p2, seed + 5, boil_idx, boil_amt)
        mid = ((q1[0] + q2[0]) * 0.5, (q1[1] + q2[1]) * 0.5)
        qm = _wobble_pt(mid, seed + 11, boil_idx, boil_amt * 0.8)
        draw.line([q1, qm, q2], fill=color, width=width)
        r = width * 0.5
        draw.ellipse([q1[0] - r, q1[1] - r, q1[0] + r, q1[1] + r], fill=color)
        draw.ellipse([q2[0] - r, q2[1] - r, q2[0] + r, q2[1] + r], fill=color)
        return
    draw.line([p1, p2], fill=color, width=width)
    r = width * 0.5
    draw.ellipse([p1[0] - r, p1[1] - r, p1[0] + r, p1[1] + r], fill=color)
    draw.ellipse([p2[0] - r, p2[1] - r, p2[0] + r, p2[1] + r], fill=color)


def _draw_tapered_cutout_segment(
    draw: ImageDraw.ImageDraw,
    p1: tuple[float, float],
    p2: tuple[float, float],
    w1: float,
    w2: float,
    fill: tuple[int, int, int, int],
    outline: tuple[int, int, int, int],
    *,
    boil_idx: int = 0,
    boil_amt: float = 0.0,
    seed: int = 1,
) -> None:
    """Articulated cutout sleeve / trouser segment rotating around joint (Video 1 Pops cutout rig)."""
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    dist = math.hypot(dx, dy)
    if dist < 1.0:
        return
    nx = -dy / dist
    ny = dx / dist
    poly = [
        (p1[0] + nx * w1, p1[1] + ny * w1),
        (p2[0] + nx * w2, p2[1] + ny * w2),
        (p2[0] - nx * w2, p2[1] - ny * w2),
        (p1[0] - nx * w1, p1[1] - ny * w1),
    ]
    if boil_amt > 0.0:
        poly = [_wobble_pt(pt, seed + i * 3, boil_idx, boil_amt * 0.85) for i, pt in enumerate(poly)]
    draw.polygon(poly, fill=fill)
    draw.line(poly + [poly[0]], fill=outline, width=max(2, int(w2 * 0.18)))


def _draw_stickman(
    draw: ImageDraw.ImageDraw,
    cx: float,
    ground_y: float,
    scale: float,
    pose: str,
    emotion: str,
    t_local: float,
    preset: StylePreset,
    char: CharacterProfile,
    *,
    boil_idx: int = 0,
    speech_pulse: float = 0.0,
) -> None:
    """Draw expressive, articulated stickman with cutout sleeves/trousers, line boil on 2s, & speech pulse."""
    boil_amt = (2.1 * scale) if preset.boil_on_2s else 0.0
    bob = math.sin(t_local * 4.2) * (5.5 * scale) - speech_pulse * (4.5 * scale)
    sway = math.sin(t_local * 2.4) * (4.0 * scale)

    # Ground shadow
    sh_w = 88 * scale
    sh_h = 18 * scale
    sh_alpha = 95 if not preset.light_mode else 55
    draw.ellipse(
        [cx - sh_w, ground_y - sh_h * 0.5, cx + sh_w, ground_y + sh_h * 0.5],
        fill=(0, 0, 0, sh_alpha),
    )

    # Pose geometry offsets (normalized to unit stickman height ~340 * scale)
    lean = 0.0
    hip_y = ground_y - 135 * scale + bob
    shoulder_y = hip_y - 110 * scale
    head_r = 44 * scale
    limb_w = max(8, int(17 * scale))

    # Default limb angles / targets relative to shoulder & hip
    l_foot = (cx - 38 * scale, ground_y - 4 * scale)
    r_foot = (cx + 40 * scale, ground_y - 4 * scale)
    l_knee = (cx - 24 * scale, (hip_y + ground_y) * 0.52)
    r_knee = (cx + 26 * scale, (hip_y + ground_y) * 0.52)

    l_elbow = (cx - 56 * scale, shoulder_y + 52 * scale)
    l_hand = (cx - 66 * scale, shoulder_y + 104 * scale)
    r_elbow = (cx + 58 * scale, shoulder_y + 48 * scale)
    r_hand = (cx + 76 * scale, shoulder_y + 92 * scale)

    if pose == "dodging_bullet":
        lean = -48 * scale
        hip_y = ground_y - 120 * scale + bob * 0.5
        shoulder_y = hip_y - 98 * scale
        l_foot = (cx - 72 * scale, ground_y - 4 * scale)
        r_foot = (cx + 58 * scale, ground_y - 4 * scale)
        l_knee = (cx - 46 * scale, ground_y - 68 * scale)
        r_knee = (cx + 38 * scale, ground_y - 78 * scale)
        l_elbow = (cx + lean - 54 * scale, shoulder_y + 38 * scale)
        l_hand = (cx + lean - 82 * scale, shoulder_y + 78 * scale)
        r_elbow = (cx + lean + 64 * scale, shoulder_y + 12 * scale)
        r_hand = (cx + lean + 115 * scale, shoulder_y - 14 * scale + math.sin(t_local * 8) * 6 * scale)
    elif pose == "aura_powerup":
        pulse = math.sin(t_local * 9.0) * 6 * scale
        hip_y = ground_y - 152 * scale + pulse * 0.6
        shoulder_y = hip_y - 112 * scale
        l_foot = (cx - 58 * scale, ground_y - 14 * scale)
        r_foot = (cx + 58 * scale, ground_y - 14 * scale)
        l_knee = (cx - 44 * scale, (hip_y + ground_y) * 0.5)
        r_knee = (cx + 44 * scale, (hip_y + ground_y) * 0.5)
        l_elbow = (cx - 78 * scale, shoulder_y + 16 * scale)
        l_hand = (cx - 108 * scale, shoulder_y - 26 * scale + pulse)
        r_elbow = (cx + 78 * scale, shoulder_y + 16 * scale)
        r_hand = (cx + 108 * scale, shoulder_y - 26 * scale - pulse)
    elif pose == "running":
        cycle = t_local * 11.0
        lean = 34 * scale
        s1 = math.sin(cycle)
        c1 = math.cos(cycle)
        l_knee = (cx + 38 * scale * s1, ground_y - 72 * scale)
        l_foot = (cx + 68 * scale * s1 - 12 * scale, ground_y - 10 * scale - max(0.0, c1) * 28 * scale)
        r_knee = (cx - 38 * scale * s1, ground_y - 72 * scale)
        r_foot = (cx - 68 * scale * s1 - 12 * scale, ground_y - 10 * scale - max(0.0, -c1) * 28 * scale)
        l_elbow = (cx + lean - 46 * scale * s1, shoulder_y + 42 * scale)
        l_hand = (cx + lean - 78 * scale * s1, shoulder_y + 14 * scale)
        r_elbow = (cx + lean + 46 * scale * s1, shoulder_y + 42 * scale)
        r_hand = (cx + lean + 82 * scale * s1, shoulder_y + 12 * scale)
    elif pose == "pointing":
        r_elbow = (cx + 68 * scale, shoulder_y + 6 * scale)
        r_hand = (cx + 138 * scale, shoulder_y - 24 * scale + math.sin(t_local * 6) * 5 * scale)
        l_elbow = (cx - 56 * scale, shoulder_y + 44 * scale)
        l_hand = (cx - 34 * scale, hip_y - 8 * scale)
    elif pose == "thinking":
        r_elbow = (cx + 64 * scale, shoulder_y + 42 * scale)
        r_hand = (cx + 22 * scale, shoulder_y - 16 * scale + bob * 0.4)
        l_elbow = (cx - 58 * scale, shoulder_y + 52 * scale)
        l_hand = (cx + 8 * scale, shoulder_y + 54 * scale)
    elif pose == "shocked":
        jump = abs(math.sin(t_local * 7.0)) * 12 * scale
        hip_y -= jump
        shoulder_y -= jump
        l_elbow = (cx - 72 * scale, shoulder_y - 6 * scale)
        l_hand = (cx - 48 * scale, shoulder_y - 54 * scale)
        r_elbow = (cx + 72 * scale, shoulder_y - 6 * scale)
        r_hand = (cx + 48 * scale, shoulder_y - 54 * scale)
    elif pose == "celebrating":
        wave = math.sin(t_local * 8.0) * 14 * scale
        l_elbow = (cx - 72 * scale, shoulder_y - 22 * scale)
        l_hand = (cx - 98 * scale, shoulder_y - 88 * scale + wave)
        r_elbow = (cx + 72 * scale, shoulder_y - 22 * scale)
        r_hand = (cx + 98 * scale, shoulder_y - 88 * scale - wave)
    elif pose == "working_laptop":
        lean = 18 * scale
        l_elbow = (cx + 24 * scale, shoulder_y + 54 * scale)
        l_hand = (cx + 82 * scale, shoulder_y + 64 * scale + math.sin(t_local * 14) * 4 * scale)
        r_elbow = (cx + 42 * scale, shoulder_y + 48 * scale)
        r_hand = (cx + 98 * scale, shoulder_y + 58 * scale - math.sin(t_local * 14) * 4 * scale)
    elif pose == "standing_cliff":
        lean = 10 * scale
        l_elbow = (cx - 44 * scale, shoulder_y + 48 * scale)
        l_hand = (cx - 28 * scale, hip_y + 6 * scale)
        r_elbow = (cx + 46 * scale, shoulder_y + 48 * scale)
        r_hand = (cx + 30 * scale, hip_y + 6 * scale)

    hip = (cx + sway * 0.35, hip_y)
    shoulder = (cx + lean + sway * 0.6, shoulder_y)
    head_c = (shoulder[0] + lean * 0.12, shoulder[1] - head_r - 12 * scale)

    stick_rgba = (*preset.stick_color, 255)
    outline_rgba = (255, 255, 255, 190) if not preset.light_mode else (*preset.stick_color, 255)
    if preset.style_id == "S8_MATH_STAGE":
        outline_rgba = (88, 196, 221, 240)

    # S7_CUT_PAPER: soft offset paper drop shadow behind the whole stickman silhouette
    if preset.style_id == "S7_CUT_PAPER":
        sh_dx, sh_dy = 7 * scale, 8 * scale
        sh_col = (36, 24, 16, 48)
        for a, b in ((hip, l_knee), (l_knee, l_foot), (hip, r_knee), (r_knee, r_foot), (shoulder, l_elbow), (l_elbow, l_hand), (shoulder, r_elbow), (r_elbow, r_hand)):
            _draw_thick_limb(draw, (a[0] + sh_dx, a[1] + sh_dy), (b[0] + sh_dx, b[1] + sh_dy), sh_col, limb_w + 4)
        draw.ellipse(
            [head_c[0] + sh_dx - head_r, head_c[1] + sh_dy - head_r, head_c[0] + sh_dx + head_r, head_c[1] + sh_dy + head_r],
            fill=sh_col,
        )

    # Subtle outer rim on dark cinema canvas so black stickman pops crisply
    if not preset.light_mode and preset.style_id == "S1_IFVERSE_NOIR":
        rim_w = limb_w + 5
        rim_c = (*preset.accent_primary, 95)
        for a, b in ((hip, l_knee), (l_knee, l_foot), (hip, r_knee), (r_knee, r_foot), (shoulder, l_elbow), (l_elbow, l_hand), (shoulder, r_elbow), (r_elbow, r_hand)):
            _draw_thick_limb(draw, a, b, rim_c, rim_w)

    # Legs (lower calves + articulated upper trouser cuffs when wearing hoodie)
    _draw_thick_limb(draw, hip, l_knee, stick_rgba, limb_w, boil_idx=boil_idx, boil_amt=boil_amt, seed=10)
    _draw_thick_limb(draw, l_knee, l_foot, stick_rgba, limb_w, boil_idx=boil_idx, boil_amt=boil_amt, seed=20)
    _draw_thick_limb(draw, hip, r_knee, stick_rgba, limb_w, boil_idx=boil_idx, boil_amt=boil_amt, seed=30)
    _draw_thick_limb(draw, r_knee, r_foot, stick_rgba, limb_w, boil_idx=boil_idx, boil_amt=boil_amt, seed=40)

    # Forearms (lower arms always stick limbs emerging cleanly from articulated upper sleeves)
    _draw_thick_limb(draw, shoulder, l_elbow, stick_rgba, limb_w, boil_idx=boil_idx, boil_amt=boil_amt, seed=50)
    _draw_thick_limb(draw, l_elbow, l_hand, stick_rgba, limb_w, boil_idx=boil_idx, boil_amt=boil_amt, seed=60)
    _draw_thick_limb(draw, shoulder, r_elbow, stick_rgba, limb_w, boil_idx=boil_idx, boil_amt=boil_amt, seed=70)
    _draw_thick_limb(draw, r_elbow, r_hand, stick_rgba, limb_w, boil_idx=boil_idx, boil_amt=boil_amt, seed=80)

    # Torso or Stylized Articulated Cutout Hoodie (signature @IfverseTales + Video 1 cutout sleeves!)
    hoodie_rgb = char.hoodie_color or preset.default_hoodie
    if hoodie_rgb and char.accessory == "hoodie":
        hc = (*hoodie_rgb, 255)
        h_dark = (max(0, hoodie_rgb[0] - 48), max(0, hoodie_rgb[1] - 48), max(0, hoodie_rgb[2] - 48), 255)
        # Articulated upper trouser cuffs rotating with hip -> knee
        if preset.cutout_sleeves:
            pant_col = (34, 42, 58, 255) if not preset.light_mode else (68, 72, 86, 255)
            pant_out = (18, 22, 32, 255)
            l_hip_joint = (hip[0] - 14 * scale, hip[1] + 6 * scale)
            r_hip_joint = (hip[0] + 14 * scale, hip[1] + 6 * scale)
            _draw_tapered_cutout_segment(draw, l_hip_joint, l_knee, 16 * scale, 13 * scale, pant_col, pant_out, boil_idx=boil_idx, boil_amt=boil_amt, seed=91)
            _draw_tapered_cutout_segment(draw, r_hip_joint, r_knee, 16 * scale, 13 * scale, pant_col, pant_out, boil_idx=boil_idx, boil_amt=boil_amt, seed=95)

        torso_poly = [
            (shoulder[0] - 42 * scale, shoulder[1] - 6 * scale),
            (shoulder[0] + 42 * scale, shoulder[1] - 6 * scale),
            (hip[0] + 46 * scale, hip[1] + 18 * scale),
            (hip[0] - 46 * scale, hip[1] + 18 * scale),
        ]
        if preset.style_id == "S7_CUT_PAPER":
            _draw_cut_paper_polygon(draw, torso_poly, fill=hc, outline=h_dark, shadow_offset=(5 * scale, 6 * scale), boil_idx=boil_idx, tear_amt=1.8 * scale, seed=101)
        else:
            if boil_amt > 0.0:
                torso_poly = [_wobble_pt(pt, 101 + i * 5, boil_idx, boil_amt * 0.8) for i, pt in enumerate(torso_poly)]
            draw.polygon(torso_poly, fill=hc)
            draw.line(torso_poly + [torso_poly[0]], fill=h_dark, width=max(3, int(4 * scale)))

        # Crosshatch ink shading inside torso for S6_CROSSHATCH_INK
        if preset.style_id == "S6_CROSSHATCH_INK":
            for hi in range(-2, 4):
                hx0 = shoulder[0] + (hi * 12 - 10) * scale
                hy0 = shoulder[1] + 10 * scale
                hx1 = hip[0] + (hi * 12 + 12) * scale
                hy1 = hip[1] + 12 * scale
                draw.line([(hx0, hy0), (hx1, hy1)], fill=(58, 36, 23, 68), width=max(1, int(2 * scale)))

        # Articulated cutout upper sleeves rotating naturally around shoulder -> elbow
        if preset.cutout_sleeves:
            l_sh_joint = (shoulder[0] - 32 * scale, shoulder[1] + 8 * scale)
            r_sh_joint = (shoulder[0] + 32 * scale, shoulder[1] + 8 * scale)
            _draw_tapered_cutout_segment(draw, l_sh_joint, l_elbow, 17 * scale, 13 * scale, hc, h_dark, boil_idx=boil_idx, boil_amt=boil_amt, seed=111)
            _draw_tapered_cutout_segment(draw, r_sh_joint, r_elbow, 17 * scale, 13 * scale, hc, h_dark, boil_idx=boil_idx, boil_amt=boil_amt, seed=117)

        # Hoodie front pocket & drawstrings
        draw.rounded_rectangle(
            [hip[0] - 26 * scale, hip[1] - 24 * scale, hip[0] + 26 * scale, hip[1] + 6 * scale],
            radius=int(8 * scale),
            fill=h_dark,
        )
        draw.line(
            [(shoulder[0] - 10 * scale, shoulder[1] + 2 * scale), (shoulder[0] - 12 * scale, shoulder[1] + 42 * scale)],
            fill=(255, 255, 255, 210),
            width=max(2, int(3 * scale)),
        )
        draw.line(
            [(shoulder[0] + 10 * scale, shoulder[1] + 2 * scale), (shoulder[0] + 12 * scale, shoulder[1] + 42 * scale)],
            fill=(255, 255, 255, 210),
            width=max(2, int(3 * scale)),
        )
    else:
        _draw_thick_limb(draw, shoulder, hip, stick_rgba, int(limb_w * 1.25), boil_idx=boil_idx, boil_amt=boil_amt, seed=90)

    # Optional white gloves (B4 Survival Thriller signature!)
    if char.white_gloves or preset.white_gloves:
        gr = 16 * scale
        for hx, hy in (l_hand, r_hand):
            draw.ellipse([hx - gr, hy - gr, hx + gr, hy + gr], fill=(250, 250, 252, 255), outline=(20, 20, 24, 255), width=3)

    # Optional prehistoric caveman club (S5 signature)
    if char.accessory == "caveman_club" or preset.style_id == "S5_PREHISTORIC_CAVE":
        club_tip = (r_hand[0] + 62 * scale, r_hand[1] - 58 * scale)
        _draw_wobbly_polyline(draw, [r_hand, club_tip], (104, 62, 32, 255), max(10, int(18 * scale)), boil_idx, boil_amt, seed=125)
        cr = 22 * scale
        draw.ellipse([club_tip[0] - cr, club_tip[1] - cr, club_tip[0] + cr, club_tip[1] + cr], fill=(92, 54, 28, 255), outline=(36, 22, 14, 255), width=4)

    # Head with crisp silhouette border (subtle wobble on 2s for hand-drawn styles)
    hc_w = _wobble_pt(head_c, 140, boil_idx, boil_amt * 0.55)
    if not preset.light_mode and char.glow_eyes and preset.style_id != "S8_MATH_STAGE":
        draw.ellipse(
            [hc_w[0] - head_r - 8, hc_w[1] - head_r - 8, hc_w[0] + head_r + 8, hc_w[1] + head_r + 8],
            fill=(*preset.accent_primary, 45),
        )
    draw.ellipse(
        [hc_w[0] - head_r, hc_w[1] - head_r, hc_w[0] + head_r, hc_w[1] + head_r],
        fill=(*preset.head_fill, 255),
        outline=outline_rgba,
        width=max(4, int(5 * scale)),
    )

    # Expressive Eyes (blink gently every ~3.4s) + subtle speech mouth indicator on character styles
    blink = (t_local % 3.4) > 3.26
    eye_c = (*preset.eye_color, 255)
    ex_off = 14 * scale
    ey = hc_w[1] - 3 * scale
    if blink:
        draw.line([(hc_w[0] - ex_off - 7 * scale, ey), (hc_w[0] - ex_off + 7 * scale, ey)], fill=eye_c, width=max(3, int(4 * scale)))
        draw.line([(hc_w[0] + ex_off - 7 * scale, ey), (hc_w[0] + ex_off + 7 * scale, ey)], fill=eye_c, width=max(3, int(4 * scale)))
    elif emotion == "shocked":
        er = 10 * scale
        draw.ellipse([hc_w[0] - ex_off - er, ey - er, hc_w[0] - ex_off + er, ey + er], fill=eye_c)
        draw.ellipse([hc_w[0] + ex_off - er, ey - er, hc_w[0] + ex_off + er, ey + er], fill=eye_c)
        draw.ellipse([hc_w[0] - 8 * scale, ey + 14 * scale, hc_w[0] + 8 * scale, ey + 28 * scale], outline=eye_c, width=max(3, int(4 * scale)))
    elif emotion == "intense" or emotion == "focused":
        draw.polygon(
            [
                (hc_w[0] - ex_off - 12 * scale, ey - 6 * scale),
                (hc_w[0] - ex_off + 10 * scale, ey - 1 * scale),
                (hc_w[0] - ex_off + 8 * scale, ey + 7 * scale),
                (hc_w[0] - ex_off - 10 * scale, ey + 4 * scale),
            ],
            fill=eye_c,
        )
        draw.polygon(
            [
                (hc_w[0] + ex_off + 12 * scale, ey - 6 * scale),
                (hc_w[0] + ex_off - 10 * scale, ey - 1 * scale),
                (hc_w[0] + ex_off - 8 * scale, ey + 7 * scale),
                (hc_w[0] + ex_off + 10 * scale, ey + 4 * scale),
            ],
            fill=eye_c,
        )
    else:
        er = 7.5 * scale
        draw.ellipse([hc_w[0] - ex_off - er, ey - er, hc_w[0] - ex_off + er, ey + er], fill=eye_c)
        draw.ellipse([hc_w[0] + ex_off - er, ey - er, hc_w[0] + ex_off + er, ey + er], fill=eye_c)
        if emotion == "smug":
            draw.arc(
                [hc_w[0] - 14 * scale, ey + 8 * scale, hc_w[0] + 16 * scale, ey + 24 * scale],
                start=10,
                end=165,
                fill=eye_c,
                width=max(3, int(4 * scale)),
            )

    # Expressive speaking indicator for light/storybook/cut-paper/crosshatch faces when words are actively spoken
    if preset.light_mode and speech_pulse > 0.35 and emotion != "shocked":
        mr = (4.5 + speech_pulse * 4.5) * scale
        draw.ellipse([hc_w[0] - mr, ey + 15 * scale, hc_w[0] + mr, ey + 15 * scale + mr * 1.15], fill=eye_c)


def _draw_prop(
    draw: ImageDraw.ImageDraw,
    prop: str,
    prop_label: str,
    px: float,
    py: float,
    scale: float,
    t_local: float,
    duration: float,
    preset: StylePreset,
    font_bold: ImageFont.FreeTypeFont,
    font_mono: ImageFont.FreeTypeFont,
    *,
    boil_idx: int = 0,
    speech_pulse: float = 0.0,
) -> None:
    """Draw animated story props & micro-diagrams with spring physics, Manim colour coding, or cut-paper craft."""
    if preset.style_id == "S8_MATH_STAGE":
        prog = _smooth_manim(min(1.0, t_local / max(0.7, min(1.3, duration * 0.42))))
    elif preset.spring_motion:
        prog = _spring_step(t_local, stiffness=185.0, damping=15.5)
    else:
        prog = _ease_out_cubic(min(1.0, t_local / max(0.8, min(1.8, duration * 0.5))))

    prog_clamped = _clamp(prog, 0.0, 1.15)
    scale = scale * (1.0 + 0.025 * speech_pulse)
    acc = (*preset.accent_primary, 255)
    acc2 = (*preset.accent_secondary, 255)
    boil_amt = (1.6 * scale) if preset.boil_on_2s else 0.0

    if prop == "bullet_time":
        bx = px - 140 * scale + min(1.08, prog_clamped) * 225 * scale
        by = py + math.sin(t_local * 5) * 6 * scale
        for i in range(6):
            sy = by - 55 * scale + i * 22 * scale
            draw.line([(bx - 210 * scale - i * 18, sy), (bx - 25 * scale, sy)], fill=(*preset.accent_primary, 120), width=4)
        for r_idx in range(3):
            rr = (28 + r_idx * 22 + (t_local * 30) % 18) * scale
            draw.ellipse([bx - rr * 0.45, by - rr, bx + rr * 0.45, by + rr], outline=(*preset.accent_primary, 180 - r_idx * 45), width=4)
        draw.rounded_rectangle([bx - 42 * scale, by - 16 * scale, bx + 20 * scale, by + 16 * scale], radius=8, fill=(250, 204, 21, 255))
        draw.polygon([(bx + 18 * scale, by - 16 * scale), (bx + 54 * scale, by), (bx + 18 * scale, by + 16 * scale)], fill=(255, 240, 140, 255))

    elif prop == "aura_rings":
        for i in range(4):
            r = (75 + i * 48 + ((t_local * 65) % 48)) * scale * max(0.35, min(1.12, prog_clamped))
            alpha = max(35, int(210 - i * 45))
            draw.ellipse([px - r, py - r, px + r, py + r], outline=(*preset.accent_primary, alpha), width=max(4, int(7 * scale)))
        for i in range(10):
            ang = i * 0.628 + t_local * 1.4
            sx = px + math.cos(ang) * (110 + (i % 3) * 38) * scale
            sy = py + 110 * scale - ((t_local * 140 + i * 35) % (240 * scale))
            sr = 6 * scale
            draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(*preset.accent_primary, 210))

    elif prop == "countdown_clock":
        pop = max(0.2, min(1.12, prog_clamped))
        cw, ch = 360 * scale * pop, 118 * scale * pop
        if preset.style_id == "S7_CUT_PAPER":
            draw.rounded_rectangle(
                [px - cw * 0.5 + 8 * scale, py - ch * 0.5 + 10 * scale, px + cw * 0.5 + 8 * scale, py + ch * 0.5 + 10 * scale],
                radius=int(20 * scale),
                fill=(32, 22, 16, 48),
            )
        box_fill = (16, 12, 18, 235) if not preset.light_mode else (36, 26, 22, 235)
        draw.rounded_rectangle(
            [px - cw * 0.5, py - ch * 0.5, px + cw * 0.5, py + ch * 0.5],
            radius=int(20 * scale),
            fill=box_fill,
            outline=acc,
            width=5,
        )
        blink_alpha = 255 if int(t_local * 2.5) % 2 == 0 else 190
        label = prop_label or "42Y 08:21:13"
        bbox = font_mono.getbbox(label)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        num_c = (248, 65, 65, blink_alpha) if preset.style_id != "S8_MATH_STAGE" else (247, 217, 111, blink_alpha)
        draw.text((px - tw * 0.5, py - th * 0.62), label, font=font_mono, fill=num_c)

    elif prop == "speed_meter":
        r = 115 * scale
        if preset.style_id == "S8_MATH_STAGE":
            # Manim unit-circle + sweeping radius vector & live readout
            draw.ellipse([px - r, py - r, px + r, py + r], fill=(41, 171, 202, 26), outline=(88, 196, 221, 220), width=max(3, int(4 * scale)))
            theta = _clamp(prog, 0.0, 1.0) * math.pi * 1.35 + t_local * 0.5
            vx = px + math.cos(theta) * r
            vy = py - math.sin(theta) * r
            # Drop lines: cos (red) & sin (green)
            draw.line([(px, py), (vx, py)], fill=(252, 98, 85, 235), width=max(4, int(5 * scale)))
            draw.line([(vx, py), (vx, vy)], fill=(131, 193, 103, 235), width=max(4, int(5 * scale)))
            draw.line([(px, py), (vx, vy)], fill=(247, 217, 111, 255), width=max(4, int(6 * scale)))
            draw.ellipse([vx - 9 * scale, vy - 9 * scale, vx + 9 * scale, vy + 9 * scale], fill=(247, 217, 111, 255))
            lbl = prop_label or f"θ = {math.degrees(theta % (2 * math.pi)):.0f}°"
            bbox = font_mono.getbbox(lbl)
            draw.text((px - (bbox[2] - bbox[0]) * 0.5, py + r + 16 * scale), lbl, font=font_mono, fill=(247, 217, 111, 255))
        else:
            draw.arc([px - r, py - r, px + r, py + r], start=180, end=360, fill=(140, 150, 170, 160), width=int(18 * scale))
            sweep = int(180 + _clamp(prog_clamped, 0.0, 1.08) * 162)
            draw.arc([px - r, py - r, px + r, py + r], start=180, end=min(358, sweep), fill=acc, width=int(18 * scale))
            ang_rad = math.radians(min(358, sweep))
            nx = px + math.cos(ang_rad) * (r * 0.82)
            ny = py + math.sin(ang_rad) * (r * 0.82)
            draw.line([(px, py), (nx, ny)], fill=(239, 68, 68, 255), width=max(5, int(8 * scale)))
            draw.ellipse([px - 12 * scale, py - 12 * scale, px + 12 * scale, py + 12 * scale], fill=acc)
            if prop_label:
                bbox = font_bold.getbbox(prop_label)
                draw.text((px - (bbox[2] - bbox[0]) * 0.5, py + 24 * scale), prop_label, font=font_bold, fill=(*preset.text_highlight, 255))

    elif prop == "bar_chart":
        bw = 44 * scale
        gap = 22 * scale
        vals = [0.22 * min(1.0, prog_clamped * 1.2), 0.34 * min(1.0, prog_clamped * 1.1), 0.48 * min(1.0, prog_clamped), 0.95 * min(1.06, prog_clamped)]
        base_y = py + 95 * scale
        start_x = px - (len(vals) * (bw + gap) - gap) * 0.5
        manim_cols = [(252, 98, 85), (131, 193, 103), (88, 196, 221), (247, 217, 111)]
        for idx, val in enumerate(vals):
            bh = max(16 * scale, val * 195 * scale)
            bx = start_x + idx * (bw + gap)
            if preset.style_id == "S8_MATH_STAGE":
                mc = manim_cols[idx % len(manim_cols)]
                draw.rectangle([bx, base_y - bh, bx + bw, base_y], fill=(*mc, 75), outline=(*mc, 255), width=max(3, int(4 * scale)))
            elif preset.style_id == "S7_CUT_PAPER":
                c = acc if idx == len(vals) - 1 else (63, 159, 154, 230)
                _draw_cut_paper_polygon(
                    draw,
                    [(bx, base_y - bh), (bx + bw, base_y - bh), (bx + bw, base_y), (bx, base_y)],
                    fill=c,
                    shadow_offset=(4 * scale, 5 * scale),
                    boil_idx=boil_idx,
                    tear_amt=1.4 * scale,
                    seed=210 + idx * 9,
                )
            else:
                c = acc if idx == len(vals) - 1 else (120, 128, 145, 190)
                draw.rounded_rectangle([bx, base_y - bh, bx + bw, base_y], radius=8, fill=c)
        _draw_wobbly_polyline(
            draw,
            [(start_x - 16, base_y), (start_x + len(vals) * (bw + gap), base_y)],
            (*preset.text_primary, 190),
            4,
            boil_idx,
            boil_amt,
            seed=250,
        )
        if prop_label:
            bbox = font_bold.getbbox(prop_label)
            draw.text((px - (bbox[2] - bbox[0]) * 0.5, base_y + 14 * scale), prop_label, font=font_bold, fill=(*preset.text_highlight, 255))

    elif prop == "lightbulb":
        r = 56 * scale * max(0.3, min(1.12, prog_clamped))
        for i in range(8):
            ang = i * (math.pi / 4.0) + t_local * 0.8
            r1 = r + 14 * scale
            r2 = r + (34 + 10 * math.sin(t_local * 6 + i)) * scale
            draw.line(
                [(px + math.cos(ang) * r1, py + math.sin(ang) * r1), (px + math.cos(ang) * r2, py + math.sin(ang) * r2)],
                fill=acc,
                width=max(4, int(6 * scale)),
            )
        draw.ellipse([px - r, py - r, px + r, py + r], fill=(254, 240, 138, 255), outline=(*preset.stick_color, 255), width=5)
        draw.rounded_rectangle([px - 26 * scale, py + r - 8 * scale, px + 26 * scale, py + r + 28 * scale], radius=6, fill=(100, 116, 139, 255))

    elif prop == "brain_iq":
        r = 72 * scale * max(0.3, min(1.12, prog_clamped))
        draw.ellipse([px - r, py - r * 0.78, px + r * 0.25, py + r * 0.78], fill=(*preset.accent_primary, 75), outline=acc, width=5)
        draw.ellipse([px - r * 0.25, py - r * 0.78, px + r, py + r * 0.78], fill=(*preset.accent_secondary, 75), outline=acc2, width=5)
        if prop_label:
            bbox = font_bold.getbbox(prop_label)
            draw.text((px - (bbox[2] - bbox[0]) * 0.5, py - (bbox[3] - bbox[1]) * 0.55), prop_label, font=font_bold, fill=(*preset.text_primary, 255))

    elif prop == "lightning":
        s_pop = scale * max(0.35, min(1.15, prog_clamped))
        pts = [
            (px + 25 * s_pop, py - 125 * s_pop),
            (px - 38 * s_pop, py - 18 * s_pop),
            (px + 12 * s_pop, py - 18 * s_pop),
            (px - 28 * s_pop, py + 125 * s_pop),
            (px + 48 * s_pop, py + 8 * s_pop),
            (px - 2 * s_pop, py + 8 * s_pop),
        ]
        flash = 255 if int(t_local * 10) % 3 != 0 else 170
        draw.polygon(pts, fill=(255, 224, 48, flash), outline=(255, 255, 255, 220))

    elif prop == "cliffhanger_card":
        pop = max(0.25, min(1.12, prog_clamped))
        cw, ch = 360 * scale * pop, 110 * scale * pop
        if preset.style_id == "S7_CUT_PAPER":
            _draw_cut_paper_polygon(
                draw,
                [(px - cw * 0.5, py - ch * 0.5), (px + cw * 0.5, py - ch * 0.5), (px + cw * 0.5, py + ch * 0.5), (px - cw * 0.5, py + ch * 0.5)],
                fill=acc,
                shadow_offset=(6 * scale, 8 * scale),
                boil_idx=boil_idx,
                tear_amt=2.2 * scale,
                seed=310,
            )
        else:
            draw.rounded_rectangle(
                [px - cw * 0.5, py - ch * 0.5, px + cw * 0.5, py + ch * 0.5],
                radius=int(24 * scale),
                fill=acc,
            )
        lbl = prop_label or "PART 2?"
        bbox = font_bold.getbbox(lbl)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        text_c = (16, 16, 20, 255) if not preset.light_mode else (255, 255, 255, 255)
        draw.text((px - tw * 0.5, py - th * 0.62), lbl, font=font_bold, fill=text_c)


def _fit_font(
    font: ImageFont.FreeTypeFont,
    text: str,
    max_width: float,
    min_size: int = 24,
) -> ImageFont.FreeTypeFont:
    """Auto-shrink font size cleanly if text exceeds safe-zone max_width."""
    bbox = font.getbbox(text)
    tw = bbox[2] - bbox[0]
    if tw <= max_width or tw <= 0:
        return font
    font_path = getattr(font, "path", None)
    base_size = getattr(font, "size", 48)
    if not font_path:
        return font
    target_size = max(min_size, int(base_size * (max_width / tw) * 0.96))
    return ImageFont.truetype(str(font_path), target_size)


def _draw_centered_text_with_outline(
    draw: ImageDraw.ImageDraw,
    text: str,
    cx: float,
    y: float,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
    outline: tuple[int, int, int, int],
    stroke: int = 4,
    max_width: float | None = None,
) -> float:
    fitted = _fit_font(font, text, max_width) if max_width else font
    bbox = fitted.getbbox(text)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = cx - tw * 0.5
    draw.text((x, y), text, font=fitted, fill=fill, stroke_width=stroke, stroke_fill=outline)
    return th


def _norm_token(tok: str) -> str:
    return "".join(ch for ch in tok.lower() if ch.isalnum())


def _resolve_active_word_state(
    word_timings: list[dict] | None,
    t_local: float,
    focus_keywords: list[str] | None = None,
) -> tuple[str, float, float]:
    """Return (active_word_text, word_progress_0_to_1, speech_pulse_0_to_1) at t_local."""
    if not word_timings:
        return "", 0.0, 0.0
    n = len(word_timings)
    focus_set = {_norm_token(k) for k in (focus_keywords or []) if _norm_token(k)}
    for idx, w in enumerate(word_timings):
        st = float(w.get("start_local", w.get("start", 0.0)))
        en = float(w.get("end_local", w.get("end", st + 0.1)))
        if st <= t_local <= en:
            tok = str(w.get("text", ""))
            span = max(0.04, en - st)
            local_u = _clamp((t_local - st) / span)
            pulse = math.sin(math.pi * local_u)
            nt = _norm_token(tok)
            if nt and (nt in focus_set or any(ch.isdigit() for ch in nt)):
                pulse = min(1.0, pulse * 1.45)
            return tok, (idx + 0.5) / max(1, n), pulse
    # Before first word or after last word
    first_st = float(word_timings[0].get("start_local", word_timings[0].get("start", 0.0)))
    if t_local < first_st:
        return "", 0.0, 0.0
    return "", 1.0, 0.0


def _draw_word_synced_caption_line(
    draw: ImageDraw.ImageDraw,
    line: str,
    cx: float,
    y: float,
    font: ImageFont.FreeTypeFont,
    base_fill: tuple[int, int, int, int],
    highlight_fill: tuple[int, int, int, int],
    outline: tuple[int, int, int, int],
    stroke: int,
    max_width: float,
    *,
    active_word: str,
    line_word_start_idx: int,
    total_caption_words: int,
    word_progress: float,
    bg_pill_fill: tuple[int, int, int, int] | None = None,
) -> float:
    """Render one caption line with word-level karaoke highlight synced to spoken Edge-TTS WordBoundary."""
    fitted = _fit_font(font, line, max_width)
    full_bbox = fitted.getbbox(line)
    full_w = full_bbox[2] - full_bbox[0]
    full_h = full_bbox[3] - full_bbox[1]
    start_x = cx - full_w * 0.5

    if bg_pill_fill is not None:
        pad_x, pad_y = 18, 8
        draw.rounded_rectangle(
            [start_x - pad_x, y - pad_y, start_x + full_w + pad_x, y + full_h + pad_y + 4],
            radius=12,
            fill=bg_pill_fill,
        )

    words = line.split()
    if not words or (not active_word and word_progress <= 0.0):
        draw.text((start_x, y), line, font=fitted, fill=base_fill, stroke_width=stroke, stroke_fill=outline)
        return full_h

    norm_active = _norm_token(active_word)
    prog_word_idx = int(round(word_progress * max(0, total_caption_words - 1)))
    space_w = fitted.getlength(" ") if hasattr(fitted, "getlength") else 14.0
    cur_x = start_x

    for local_i, word in enumerate(words):
        global_i = line_word_start_idx + local_i
        is_exact = bool(norm_active and _norm_token(word) == norm_active)
        is_cursor = (global_i == prog_word_idx) and (0.0 < word_progress < 0.999)
        fill_c = highlight_fill if (is_exact or is_cursor) else base_fill
        draw.text((cur_x, y), word, font=fitted, fill=fill_c, stroke_width=stroke, stroke_fill=outline)
        w_adv = fitted.getlength(word) if hasattr(fitted, "getlength") else (fitted.getbbox(word)[2] - fitted.getbbox(word)[0])
        cur_x += w_adv + space_w

    return full_h


def render_shot_frame(
    project: StickmanProject,
    shot: StickmanShot,
    t_local: float,
    shot_duration: float,
    t_global: float,
    total_duration: float,
    base_bg: Image.Image,
    fonts: dict[str, ImageFont.FreeTypeFont],
    width: int,
    height: int,
    *,
    word_timings: list[dict] | None = None,
    silence_lead: float = 0.0,
    frame_idx: int = 0,
    fps: int = 30,
) -> Image.Image:
    """Render one crisp 30fps frame with spring physics, line boil on 2s, word-sync & Story Grammar continuity."""
    preset = CODE_ENGINE_STYLES[project.style_id]
    frame = base_bg.copy()
    draw = ImageDraw.Draw(frame, "RGBA")

    is_portrait = height > width
    is_square = width == height
    scale = (width / 1080.0) if is_portrait else (height / 720.0)

    # Boil-on-2s quantization for hand-drawn styles (craft.md: TT = B * 2 / FPS)
    boil_idx = (frame_idx // 2) if preset.boil_on_2s else 0
    if preset.boil_on_2s:
        step_sec = 2.0 / max(1, fps)
        t_anim = math.floor(t_local / step_sec) * step_sec
    else:
        t_anim = t_local

    # Spoken word-level sync state ("chia mốc theo miệng")
    active_word, word_progress, speech_pulse = _resolve_active_word_state(
        word_timings, t_local, getattr(shot, "focus_keywords", None)
    )
    in_pre_twist_silence = silence_lead >= 0.15 and t_local < silence_lead
    t_post_silence = max(0.0, t_local - silence_lead)

    # Camera shake offset (lands right out of silence on Twist!)
    shake_x = 0.0
    shake_y = 0.0
    if shot.camera_motion == "shake" and not in_pre_twist_silence and t_post_silence < 0.75:
        decay = 1.0 - (t_post_silence / 0.75)
        shake_x = math.sin(t_post_silence * 52.0) * 14.0 * decay * scale
        shake_y = math.cos(t_post_silence * 44.0) * 10.0 * decay * scale

    # Ambient floating particles on dark cinema themes (never on S8_MATH_STAGE!)
    if not preset.light_mode and preset.style_id != "S8_MATH_STAGE":
        for i in range(24):
            px = ((i * 137 + t_global * (22 + (i % 4) * 9)) % (width + 40)) - 20
            py = ((i * 97 + t_global * (16 + (i % 3) * 7)) % (height + 40)) - 20
            r = 2.0 + (i % 3) * 1.2
            draw.ellipse([px - r, py - r, px + r, py + r], fill=(255, 255, 255, 45))

    # Optional custom background/prop PNG image if provided by user/AI
    if shot.custom_image_path:
        p = Path(shot.custom_image_path)
        if p.exists():
            try:
                overlay = Image.open(p).convert("RGBA")
                max_w = int(width * 0.44)
                max_h = int(height * 0.34)
                overlay.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
                ox = int(width * 0.52 - overlay.width * 0.5)
                oy = int(height * 0.30)
                frame.paste(overlay, (ox, oy), overlay)
            except Exception:
                pass

    # Stage positions (ratio-aware, preserving The One Constant hero anchor!)
    if is_portrait:
        hero_cx = width * 0.36 + shake_x
        hero_ground = height * 0.635 + shake_y
        prop_x = width * 0.65 + shake_x
        prop_y = height * 0.445 + shake_y
        if shot.prop in ("aura_rings",):
            hero_cx = width * 0.48 + shake_x
            prop_x = hero_cx
            prop_y = hero_ground - 190 * scale
        elif shot.prop == "cliffhanger_card":
            hero_cx = width * 0.48 + shake_x
            prop_x = width * 0.48
            prop_y = height * 0.335
        hero_scale = scale * 1.12
    elif is_square:
        hero_cx = width * 0.34 + shake_x
        hero_ground = height * 0.72 + shake_y
        prop_x = width * 0.67 + shake_x
        prop_y = height * 0.48 + shake_y
        hero_scale = scale * 0.85
    else:
        hero_cx = width * 0.33 + shake_x
        hero_ground = height * 0.76 + shake_y
        prop_x = width * 0.68 + shake_x
        prop_y = height * 0.48 + shake_y
        if shot.prop == "aura_rings":
            hero_cx = width * 0.50 + shake_x
            prop_x = hero_cx
            prop_y = hero_ground - 150 * scale
        hero_scale = scale * 0.82

    # Story Grammar: "The End Is The Start Changed" — subtle transformed callback halo on closing cliffhanger
    if (
        getattr(project, "end_mirrors_start", True)
        and shot.role == "cliffhanger"
        and len(project.shots) >= 2
    ):
        cb_r = (145 + math.sin(t_anim * 3.0) * 12) * hero_scale
        draw.ellipse(
            [hero_cx - cb_r, hero_ground - 165 * hero_scale - cb_r, hero_cx + cb_r, hero_ground - 165 * hero_scale + cb_r],
            outline=(*preset.accent_primary, 75),
            width=max(3, int(5 * scale)),
        )

    # Payoff impact ring burst right out of silence on Twist!
    if silence_lead >= 0.15 and 0.0 <= t_post_silence < 0.34:
        u_hit = t_post_silence / 0.34
        burst_r = (85 + u_hit * 340) * scale
        burst_a = int(210 * (1.0 - u_hit))
        draw.ellipse(
            [hero_cx - burst_r, hero_ground - 160 * hero_scale - burst_r, hero_cx + burst_r, hero_ground - 160 * hero_scale + burst_r],
            outline=(*preset.accent_primary, burst_a),
            width=max(4, int(10 * scale * (1.0 - u_hit * 0.6))),
        )

    # Subtle ground horizon line
    line_alpha = 65 if not preset.light_mode else 95
    draw.line(
        [(int(width * 0.08), int(hero_ground + 4)), (int(width * 0.92), int(hero_ground + 4))],
        fill=(*preset.text_primary, line_alpha),
        width=max(2, int(3 * scale)),
    )

    # Draw Aura behind hero if aura_rings, else prop beside hero
    t_prop = 0.08 if in_pre_twist_silence else t_post_silence
    if shot.prop == "aura_rings":
        _draw_prop(
            draw, shot.prop, shot.prop_label, prop_x, prop_y, hero_scale, t_prop, shot_duration, preset,
            fonts["prop"], fonts["mono"], boil_idx=boil_idx, speech_pulse=speech_pulse,
        )
        _draw_stickman(
            draw, hero_cx, hero_ground, hero_scale, shot.pose, shot.emotion, t_anim, preset, project.character,
            boil_idx=boil_idx, speech_pulse=0.0 if in_pre_twist_silence else speech_pulse,
        )
    else:
        _draw_stickman(
            draw, hero_cx, hero_ground, hero_scale, shot.pose, shot.emotion, t_anim, preset, project.character,
            boil_idx=boil_idx, speech_pulse=0.0 if in_pre_twist_silence else speech_pulse,
        )
        if shot.prop and shot.prop != "none":
            _draw_prop(
                draw, shot.prop, shot.prop_label, prop_x, prop_y, hero_scale, t_prop, shot_duration, preset,
                fonts["prop"], fonts["mono"], boil_idx=boil_idx, speech_pulse=speech_pulse,
            )

    # Pre-twist silence tension veil (brief dramatic hush before payoff!)
    if in_pre_twist_silence:
        draw.rectangle([0, 0, width, height], fill=(8, 8, 12, 42))

    # Story Grammar "The One Constant" iris/anchor opening cue on shot entry (non-math styles)
    if t_local < 0.20 and shot.shot_id > 1 and preset.style_id != "S8_MATH_STAGE":
        u_iris = _ease_out_cubic(t_local / 0.20)
        iris_r = (90 + u_iris * max(width, height) * 0.62)
        iris_a = int(110 * (1.0 - u_iris))
        if iris_a > 8:
            draw.ellipse(
                [hero_cx - iris_r, hero_ground - 150 * hero_scale - iris_r, hero_cx + iris_r, hero_ground - 150 * hero_scale + iris_r],
                outline=(*preset.accent_primary, iris_a),
                width=max(3, int(6 * scale)),
            )

    # Progress bar (clean top bar inside Safe Zone)
    prog_y = int(height * (0.088 if is_portrait else 0.04))
    bar_l = int(width * 0.08)
    bar_r = int(width * (0.82 if is_portrait else 0.92))
    bar_h = max(6, int(7 * scale))
    ratio_done = _clamp(t_global / max(0.1, total_duration))
    draw.rounded_rectangle([bar_l, prog_y, bar_r, prog_y + bar_h], radius=4, fill=(*preset.text_primary, 45))
    draw.rounded_rectangle(
        [bar_l, prog_y, int(bar_l + (bar_r - bar_l) * ratio_done), prog_y + bar_h],
        radius=4,
        fill=(*preset.accent_primary, 240),
    )

    # Top Sub-Badge & Punchy Headline (Safe Zone: y = 11%..23% in portrait, spring settle!)
    text_cx = width * (0.48 if is_portrait else 0.50)
    safe_text_max_w = width * (0.76 if is_portrait else 0.88)
    outline_c = (8, 10, 16, 245) if not preset.light_mode else (255, 255, 255, 235)
    head_spring = _smooth_manim(min(1.0, t_post_silence / 0.35)) if preset.style_id == "S8_MATH_STAGE" else _spring_step(t_post_silence, stiffness=210.0, damping=18.0)
    slide_offset_y = (1.0 - min(1.04, head_spring)) * (22.0 * scale)

    badge_text = (shot.sub_badge or project.series_tag or "").strip().upper()
    if badge_text:
        bb = fonts["badge"].getbbox(badge_text)
        bw = (bb[2] - bb[0]) + int(38 * scale)
        bh = (bb[3] - bb[1]) + int(20 * scale)
        by = int(height * (0.115 if is_portrait else 0.068))
        draw.rounded_rectangle(
            [text_cx - bw * 0.5, by, text_cx + bw * 0.5, by + bh],
            radius=int(bh * 0.5),
            fill=(*preset.accent_primary, 235),
        )
        badge_fg = (14, 14, 18, 255) if not preset.light_mode else (255, 255, 255, 255)
        draw.text((text_cx - (bb[2] - bb[0]) * 0.5, by + int(7 * scale)), badge_text, font=fonts["badge"], fill=badge_fg)

    if shot.headline.strip():
        hy = int(height * (0.168 if is_portrait else 0.135) + slide_offset_y)
        _draw_centered_text_with_outline(
            draw,
            shot.headline.strip().upper(),
            text_cx,
            hy,
            fonts["headline"],
            fill=(*preset.text_highlight, 255),
            outline=outline_c,
            stroke=max(4, int(6 * scale)),
            max_width=safe_text_max_w,
        )

    # Bottom Captions — Strictly inside Safe Zone with Word-Level Spoken Highlight!
    cap_lines = [ln.strip() for ln in (shot.caption or "").splitlines() if ln.strip()][:2]
    if cap_lines:
        cap_start_y = int(height * (0.695 if is_portrait else 0.805))
        line_gap = int(14 * scale)
        cur_y = cap_start_y
        total_cap_words = sum(len(ln.split()) for ln in cap_lines)
        running_word_idx = 0
        # Manim S8_MATH_STAGE places captions on a 75% black BackgroundRectangle per STYLE.md
        bg_pill = (10, 10, 14, 192) if preset.style_id == "S8_MATH_STAGE" else None
        for idx, line in enumerate(cap_lines):
            base_c = (*preset.text_primary, 255) if idx == 0 else (*preset.text_highlight, 255)
            hi_c = (*preset.text_highlight, 255) if idx == 0 else (*preset.accent_secondary, 255)
            if preset.style_id == "S1_IFVERSE_NOIR" and idx == 1:
                hi_c = (255, 255, 255, 255)
            elif preset.style_id == "S6_CROSSHATCH_INK" and idx == 1:
                hi_c = (*preset.text_primary, 255)
            th = _draw_word_synced_caption_line(
                draw,
                line,
                text_cx,
                cur_y,
                fonts["caption"],
                base_fill=base_c,
                highlight_fill=hi_c,
                outline=outline_c,
                stroke=max(4, int(6 * scale)),
                max_width=safe_text_max_w,
                active_word="" if in_pre_twist_silence else active_word,
                line_word_start_idx=running_word_idx,
                total_caption_words=total_cap_words,
                word_progress=0.0 if in_pre_twist_silence else word_progress,
                bg_pill_fill=bg_pill,
            )
            running_word_idx += len(line.split())
            cur_y += th + line_gap + int(10 * scale)

    return frame


def _load_fonts(width: int, height: int) -> dict[str, ImageFont.FreeTypeFont]:
    is_portrait = height > width
    scale = (width / 1080.0) if is_portrait else (height / 720.0)
    display_p = str(resolve_font_path("display"))
    bold_p = str(resolve_font_path("bold"))
    mono_p = str(resolve_font_path("mono"))
    return {
        "headline": ImageFont.truetype(display_p, max(28, int((76 if is_portrait else 56) * scale))),
        "caption": ImageFont.truetype(bold_p, max(24, int((58 if is_portrait else 40) * scale))),
        "badge": ImageFont.truetype(bold_p, max(18, int((28 if is_portrait else 22) * scale))),
        "prop": ImageFont.truetype(display_p, max(22, int((36 if is_portrait else 28) * scale))),
        "mono": ImageFont.truetype(mono_p, max(22, int((44 if is_portrait else 34) * scale))),
    }


def build_thumbnail_image(project: StickmanProject, ratio: str = "16:9") -> Image.Image:
    """Build iconic @IfverseTales high-contrast White+Yellow 2-3 word Thumbnail / Cover Image."""
    w, h = RATIO_DIMENSIONS[ratio]
    preset = CODE_ENGINE_STYLES[project.style_id]
    frame = _make_base_background(w, h, preset)
    draw = ImageDraw.Draw(frame, "RGBA")
    fonts = _load_fonts(w, h)
    is_portrait = h > w
    scale = (w / 1080.0) if is_portrait else (h / 720.0)
    hook_shot = project.shots[0] if project.shots else StickmanShot(1, "hook", project.thumbnail_headline, "", "")

    # Dramatic hero + prop composition
    if is_portrait:
        _draw_stickman(draw, w * 0.42, h * 0.78, scale * 1.25, hook_shot.pose, "intense", 0.55, preset, project.character)
        if hook_shot.prop != "none":
            _draw_prop(draw, hook_shot.prop, hook_shot.prop_label, w * 0.68, h * 0.56, scale * 1.1, 0.55, 2.0, preset, fonts["prop"], fonts["mono"])
    else:
        _draw_stickman(draw, w * 0.72, h * 0.86, scale * 1.15, hook_shot.pose, "intense", 0.55, preset, project.character)
        if hook_shot.prop != "none":
            _draw_prop(draw, hook_shot.prop, hook_shot.prop_label, w * 0.46, h * 0.58, scale * 1.0, 0.55, 2.0, preset, fonts["prop"], fonts["mono"])

    # Huge White + Yellow 2-3 word headline (auto-fitted cleanly within canvas width)
    display_p = str(resolve_font_path("display"))
    big_font = ImageFont.truetype(display_p, int((132 if is_portrait else 112) * scale))
    sub_font = ImageFont.truetype(display_p, int((58 if is_portrait else 48) * scale))
    outline_c = (8, 10, 16, 255) if not preset.light_mode else (255, 255, 255, 240)

    # Series pill top-left
    tag = (project.series_tag or "PART 1").upper()
    tb = fonts["badge"].getbbox(tag)
    draw.rounded_rectangle([int(52 * scale), int(48 * scale), int(52 * scale) + (tb[2] - tb[0]) + 36, int(48 * scale) + (tb[3] - tb[1]) + 22], radius=14, fill=(220, 38, 38, 255))
    draw.text((int(70 * scale), int(56 * scale)), tag, font=fonts["badge"], fill=(255, 255, 255, 255))

    head = (project.thumbnail_headline or hook_shot.headline or "WHAT IF?").upper()
    sub = (project.thumbnail_subline or "").upper()

    if is_portrait:
        _draw_centered_text_with_outline(draw, head, w * 0.50, h * 0.14, big_font, (*preset.text_highlight, 255), outline_c, stroke=10, max_width=w * 0.88)
        if sub:
            _draw_centered_text_with_outline(draw, sub, w * 0.50, h * 0.24, sub_font, (*preset.text_primary, 255), outline_c, stroke=6, max_width=w * 0.86)
    else:
        fitted_big = _fit_font(big_font, head, w * 0.56)
        draw.text((int(56 * scale), int(150 * scale)), head, font=fitted_big, fill=(*preset.text_highlight, 255), stroke_width=10, stroke_fill=outline_c)
        if sub:
            fitted_sub = _fit_font(sub_font, sub, w * 0.54)
            draw.text((int(60 * scale), int(295 * scale)), sub, font=fitted_sub, fill=(*preset.text_primary, 255), stroke_width=6, stroke_fill=outline_c)

    return frame


def render_thumbnail_image(project: StickmanProject, out_path: Path, ratio: str = "16:9") -> Path:
    """Render iconic @IfverseTales high-contrast White+Yellow 2-3 word Thumbnail / Cover PNG."""
    frame = build_thumbnail_image(project, ratio=ratio)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    frame.save(out_path, format="PNG")
    return out_path


def render_qa_contact_sheet(sample_frames: list[tuple[str, Image.Image]], out_path: Path) -> Path:
    """Assemble mid-shot preview frames into one visual QA contact sheet PNG."""
    if not sample_frames:
        return out_path
    cols = min(3, len(sample_frames))
    rows = math.ceil(len(sample_frames) / cols)
    first_w, first_h = sample_frames[0][1].size
    cell_w = 360
    cell_h = int(cell_w * (first_h / first_w))
    pad = 16
    sheet = Image.new("RGB", (cols * cell_w + (cols + 1) * pad, rows * cell_h + (rows + 1) * pad), (18, 20, 26))
    draw = ImageDraw.Draw(sheet)
    lbl_font = ImageFont.truetype(str(resolve_font_path("bold")), 20)

    for idx, (label, img) in enumerate(sample_frames):
        r = idx // cols
        c = idx % cols
        thumb = img.resize((cell_w, cell_h), Image.Resampling.LANCZOS)
        x = pad + c * (cell_w + pad)
        y = pad + r * (cell_h + pad)
        sheet.paste(thumb, (x, y))
        draw.rectangle([x, y, x + cell_w, y + 32], fill=(10, 12, 18))
        draw.text((x + 10, y + 5), label, font=lbl_font, fill=(255, 214, 0))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    return out_path


def render_stickman_video(
    project: StickmanProject,
    output_dir: Path,
    *,
    preview_only: bool = False,
    preview_seconds: float = 20.0,
    embed_cover_intro: bool = True,
    use_synthetic_voice: bool = False,
    render_engine: str = "canvas",
    fps_override: int | None = None,
    workers: int = 4,
) -> dict[str, Any]:
    """End-to-end Stickman renderer: defaults to smooth 60 FPS Chrome Skia Canvas with automatic Pillow fallback."""
    if render_engine == "canvas":
        try:
            from .canvas_renderer import find_headless_browser, render_canvas_stickman_video

            if find_headless_browser() is not None:
                return render_canvas_stickman_video(
                    project=project,
                    output_dir=output_dir,
                    preview_only=preview_only,
                    preview_seconds=preview_seconds,
                    embed_cover_intro=embed_cover_intro,
                    use_synthetic_voice=use_synthetic_voice,
                    fps_override=fps_override,
                    workers=workers,
                )
        except ImportError:
            pass

    output_dir.mkdir(parents=True, exist_ok=True)
    work_dir = output_dir / "_work"
    work_dir.mkdir(parents=True, exist_ok=True)

    width, height = RATIO_DIMENSIONS[project.ratio]
    fps = int(fps_override if fps_override is not None else (project.fps or 30))
    intro_frames = max(0, int(round(COVER_INTRO_SECONDS * fps))) if embed_cover_intro else 0
    intro_lead_sec = round(intro_frames / fps, 3)

    audio_manifest = build_project_audio(
        project=project,
        work_dir=work_dir,
        max_seconds=preview_seconds if preview_only else None,
        intro_lead_sec=intro_lead_sec,
        use_synthetic_voice=use_synthetic_voice,
    )
    total_dur = float(audio_manifest["total_duration"])
    timings = audio_manifest["shot_timings"]
    shot_by_id = {s.shot_id: s for s in project.shots}
    total_frames = max(1, int(math.ceil(total_dur * fps)))

    preset = CODE_ENGINE_STYLES[project.style_id]
    base_bg = _make_base_background(width, height, preset)
    fonts = _load_fonts(width, height)
    cover_frame = build_thumbnail_image(project, ratio=project.ratio) if intro_frames > 0 else None
    cover_bytes = cover_frame.tobytes() if cover_frame is not None else b""

    out_mp4 = output_dir / ("preview_20s.mp4" if preview_only else "final_video.mp4")

    cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "rawvideo",
        "-vcodec",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{width}x{height}",
        "-r",
        str(fps),
        "-i",
        "-",
        "-i",
        audio_manifest["audio_path"],
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "20",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-movflags",
        "+faststart",
        "-shortest",
        str(out_mp4),
    ]

    ffmpeg_log_path = work_dir / ("ffmpeg_preview.log" if preview_only else "ffmpeg_render.log")
    with ffmpeg_log_path.open("wb") as log_fh:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=log_fh)
        assert proc.stdin is not None

        # Capture 1 mid-point QA frame per rendered shot
        mid_targets = {
            item["shot_id"]: int(round((item["start"] + item["duration"] * 0.48) * fps))
            for item in timings
        }
        captured_qa: list[tuple[str, Image.Image]] = []

        try:
            for frame_idx in range(total_frames):
                if frame_idx < intro_frames and cover_frame is not None:
                    proc.stdin.write(cover_bytes)
                    continue
                t_global = frame_idx / fps
                active_timing = timings[-1]
                for item in timings:
                    if item["start"] <= t_global < item["end"]:
                        active_timing = item
                        break
                shot = shot_by_id[active_timing["shot_id"]]
                t_local = max(0.0, t_global - active_timing["start"])
                frame = render_shot_frame(
                    project=project,
                    shot=shot,
                    t_local=t_local,
                    shot_duration=active_timing["duration"],
                    t_global=t_global,
                    total_duration=total_dur,
                    base_bg=base_bg,
                    fonts=fonts,
                    width=width,
                    height=height,
                    word_timings=active_timing.get("word_timings"),
                    silence_lead=float(active_timing.get("silence_lead", 0.0)),
                    frame_idx=frame_idx,
                    fps=fps,
                )
                if frame_idx == mid_targets.get(shot.shot_id):
                    captured_qa.append((f"Shot {shot.shot_id} ({shot.role}) @ {t_global:.1f}s", frame.copy()))
                proc.stdin.write(frame.tobytes())
        finally:
            proc.stdin.close()

        rc = proc.wait()
    if rc != 0:
        err_tail = ffmpeg_log_path.read_text(encoding="utf-8", errors="replace")[-800:]
        raise RuntimeError(f"FFmpeg encode failed (code {rc}): {err_tail}")

    qa_sheet_path = output_dir / ("qa_preview_sheet.png" if preview_only else "qa_contact_sheet.png")
    render_qa_contact_sheet(captured_qa, qa_sheet_path)

    result: dict[str, Any] = {
        "video_path": str(out_mp4),
        "qa_sheet_path": str(qa_sheet_path),
        "audio_path": audio_manifest["audio_path"],
        "duration_sec": total_dur,
        "resolution": f"{width}x{height}",
        "fps": fps,
        "shots_rendered": len(timings),
        "cover_intro_frames": intro_frames,
        "video_cover_timestamp_ms": TIKTOK_COVER_TIMESTAMP_MS if intro_frames > 0 else 1000,
        "preview_only": preview_only,
        "audio_craft": audio_manifest.get("audio_craft", {}),
    }

    if not preview_only:
        thumb_16x9 = render_thumbnail_image(project, output_dir / "thumbnail_16x9.png", ratio="16:9")
        cover_9x16 = render_thumbnail_image(project, output_dir / "cover_9x16.png", ratio="9:16")
        result["thumbnail_16x9_path"] = str(thumb_16x9)
        result["cover_9x16_path"] = str(cover_9x16)

    return result
