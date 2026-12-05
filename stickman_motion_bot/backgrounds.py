from __future__ import annotations

"""3-Layer Parallax World-Space Historical Sets, Weather VFX, and Interactive World Props."""

import math
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .ik_rig import clamp, ease_in_out_cubic, spring_step
from .schemas import MotionScene, WorldProp


def make_sky_gradient(w: int, h: int, top: tuple[int, int, int], mid: tuple[int, int, int], bot: tuple[int, int, int]) -> Image.Image:
    """Fast 3-stop atmospheric sky gradient cached per background type."""
    y = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    c_top = np.array(top, dtype=np.float32)
    c_mid = np.array(mid, dtype=np.float32)
    c_bot = np.array(bot, dtype=np.float32)
    upper = y < 0.55
    u1 = np.clip(y / 0.55, 0.0, 1.0)
    u2 = np.clip((y - 0.55) / 0.45, 0.0, 1.0)
    grad = np.where(upper, c_top * (1.0 - u1) + c_mid * u1, c_mid * (1.0 - u2) + c_bot * u2)
    arr = np.broadcast_to(grad[:, None, :], (h, w, 3)).astype(np.uint8)
    return Image.fromarray(arr, mode="RGB")


BACKGROUND_SKIES: dict[str, tuple[tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]]] = {
    "ancient_river_ambush": ((18, 34, 58), (54, 88, 118), (118, 146, 158)),
    "map_war_room": ((242, 230, 206), (234, 218, 188), (218, 198, 162)),
    "night_village_rain": ((10, 16, 32), (20, 32, 54), (32, 46, 68)),
    "battlefield_dusk": ((32, 14, 22), (128, 42, 28), (214, 108, 42)),
    "ancient_palace": ((26, 36, 72), (192, 118, 66), (246, 206, 128)),
}


def draw_parallax_world(
    draw: ImageDraw.ImageDraw,
    scene: MotionScene,
    w: int,
    h: int,
    cam_x: float,
    cam_zoom: float,
    ground_screen_y: float,
    t_local: float,
    duration: float,
    world_to_screen: Callable[[float, float], tuple[float, float]],
) -> None:
    """Render 3-layer parallax historical scenery (far 0.25x -> mid 0.55x -> foreground 1.0x)."""
    bg = scene.background
    scale = (w / 1080.0) if h > w else (h / 720.0)
    pan_far = -(cam_x - 500.0) * 0.22 * scale
    pan_mid = -(cam_x - 500.0) * 0.52 * scale

    if bg == "map_war_room":
        # Parchment tactical scroll grid + compass rose + warm candle glow!
        step = max(48, w // 18)
        for gx in range(int(pan_far % step), w, step):
            draw.line([(gx, 0), (gx, h)], fill=(140, 112, 74, 34), width=1)
        for gy in range(0, h, step):
            draw.line([(0, gy), (w, gy)], fill=(140, 112, 74, 34), width=1)
        # Decorative scroll border
        pad = int(26 * scale)
        draw.rectangle([pad, pad, w - pad, h - pad], outline=(112, 76, 42, 110), width=3)
        # Stylized river & tactical map silhouette on upper-mid wall
        river_y = ground_screen_y - 235 * scale
        river_pts = [
            (w * 0.08 + pan_mid * 0.2, river_y + 30 * scale),
            (w * 0.34 + pan_mid * 0.2, river_y - 24 * scale),
            (w * 0.62 + pan_mid * 0.2, river_y + 18 * scale),
            (w * 0.90 + pan_mid * 0.2, river_y - 36 * scale),
        ]
        draw.line(river_pts, fill=(68, 122, 148, 120), width=max(14, int(24 * scale)), joint="curve")
        # Animated red tactical battle arrow drawing itself across the map (write-on!)
        u_arr = ease_in_out_cubic(clamp(t_local / max(1.0, duration * 0.65)))
        ax0, ay0 = w * 0.22 + pan_mid * 0.2, river_y + 10 * scale
        ax1 = ax0 + (w * 0.56) * u_arr
        ay1 = ay0 - 22 * scale * u_arr
        draw.line([(ax0, ay0), (ax1, ay1)], fill=(208, 42, 34, 210), width=max(4, int(7 * scale)))
        if u_arr > 0.15:
            draw.polygon([(ax1 + 14 * scale, ay1 - 4 * scale), (ax1 - 12 * scale, ay1 - 14 * scale), (ax1 - 10 * scale, ay1 + 12 * scale)], fill=(208, 42, 34, 225))
        # Warm wooden war-room floor below ground_screen_y
        draw.rectangle([0, ground_screen_y, w, h], fill=(168, 134, 92, 235))
        draw.line([(0, ground_screen_y), (w, ground_screen_y)], fill=(96, 66, 36, 220), width=4)
        return

    # Far celestial element (Sun / Moon / Clouds)
    if bg == "ancient_palace":
        # Golden dawn sun rising behind citadel!
        sun_x = w * 0.52 + pan_far * 0.4
        sun_y = ground_screen_y - (210 + min(55.0, t_local * 10.0)) * scale
        for r_mul, a in ((2.1, 28), (1.5, 58), (1.0, 210)):
            sr = 88 * scale * r_mul
            draw.ellipse([sun_x - sr, sun_y - sr, sun_x + sr, sun_y + sr], fill=(255, 224, 128, a))
    elif bg == "battlefield_dusk":
        sun_x = w * 0.68 + pan_far * 0.3
        sun_y = ground_screen_y - 195 * scale
        for r_mul, a in ((1.8, 45), (1.0, 195)):
            sr = 76 * scale * r_mul
            draw.ellipse([sun_x - sr, sun_y - sr, sun_x + sr, sun_y + sr], fill=(255, 146, 58, a))
    elif bg == "night_village_rain":
        mx = w * 0.78 + pan_far * 0.3
        my = h * 0.24
        mr = 44 * scale
        draw.ellipse([mx - mr * 1.6, my - mr * 1.6, mx + mr * 1.6, my + mr * 1.6], fill=(210, 230, 255, 34))
        draw.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(238, 244, 255, 215))

    # Drifting clouds (far layer)
    cloud_col = (255, 248, 238, 48) if bg != "night_village_rain" else (120, 145, 185, 36)
    for i in range(4):
        cx_c = ((i * 340 + t_local * (14 + i * 3) + pan_far) % (w + 300)) - 150
        cy_c = h * (0.22 + (i % 3) * 0.07)
        cw = (120 + (i % 2) * 55) * scale
        ch = 32 * scale
        draw.rounded_rectangle([cx_c - cw * 0.5, cy_c - ch * 0.5, cx_c + cw * 0.5, cy_c + ch * 0.5], radius=int(ch * 0.5), fill=cloud_col)

    # Far limestone mountains / karst peaks (signature Ha Long / Bach Dang Vietnamese silhouette!)
    mtn_col_far = {
        "ancient_river_ambush": (38, 62, 86, 175),
        "night_village_rain": (18, 28, 48, 200),
        "battlefield_dusk": (68, 24, 26, 190),
        "ancient_palace": (84, 58, 72, 165),
    }.get(bg, (44, 60, 82, 180))
    peaks = [(-120, 145), (140, 210), (390, 130), (640, 235), (890, 160), (1140, 200), (1380, 140)]
    poly_far = [(0, ground_screen_y)]
    for px_p, ph_p in peaks:
        poly_far.append((px_p * scale + pan_far, ground_screen_y - ph_p * scale))
    poly_far.append((w, ground_screen_y))
    draw.polygon(poly_far, fill=mtn_col_far)

    # Mid-ground architectural / hill silhouette
    if bg == "ancient_palace":
        # Vietnamese curved-roof citadel gate & battlements!
        gate_x = w * 0.50 + pan_mid * 0.45
        gw, gh = 340 * scale, 185 * scale
        draw.rectangle([gate_x - gw * 0.5, ground_screen_y - gh, gate_x + gw * 0.5, ground_screen_y], fill=(56, 34, 38, 225))
        # Arched gate doorway
        draw.chord([gate_x - 56 * scale, ground_screen_y - 108 * scale, gate_x + 56 * scale, ground_screen_y + 12 * scale], start=180, end=360, fill=(24, 16, 22, 235))
        # Curved pagoda roof eaves
        roof = [
            (gate_x - gw * 0.68, ground_screen_y - gh + 8 * scale),
            (gate_x - gw * 0.36, ground_screen_y - gh - 68 * scale),
            (gate_x + gw * 0.36, ground_screen_y - gh - 68 * scale),
            (gate_x + gw * 0.68, ground_screen_y - gh + 8 * scale),
        ]
        draw.polygon(roof, fill=(138, 36, 32, 240), outline=(245, 198, 56, 200))
    else:
        mid_col = {
            "ancient_river_ambush": (28, 48, 66, 210),
            "night_village_rain": (14, 22, 36, 225),
            "battlefield_dusk": (42, 16, 18, 220),
        }.get(bg, (32, 42, 58, 210))
        hills = [(-160, 82), (90, 118), (360, 68), (620, 112), (920, 74), (1240, 108)]
        poly_mid = [(0, ground_screen_y)]
        for px_m, ph_m in hills:
            poly_mid.append((px_m * scale + pan_mid, ground_screen_y - ph_m * scale))
        poly_mid.append((w, ground_screen_y))
        draw.polygon(poly_mid, fill=mid_col)

    # Foreground Ground or Animated River Water with Tide Level!
    if bg in ("ancient_river_ambush", "night_village_rain", "battlefield_dusk"):
        # Compute dynamic tide height (0.0 low tide -> 1.0 high tide)
        u_tide = ease_in_out_cubic(clamp(t_local / max(0.5, duration * 0.85)))
        t0 = scene.tide_level
        t1 = scene.tide_end_level if scene.tide_end_level is not None else t0
        cur_tide = t0 + (t1 - t0) * u_tide

        water_top = ground_screen_y - (cur_tide - 0.35) * 68.0 * scale
        water_col = {
            "ancient_river_ambush": (24, 62, 92, 230),
            "night_village_rain": (16, 36, 62, 235),
            "battlefield_dusk": (58, 28, 32, 235),
        }.get(bg, (24, 58, 88, 230))

        # Riverbank mud/shoreline behind water
        draw.rectangle([0, ground_screen_y - 8 * scale, w, h], fill=(38, 32, 28, 255))
        draw.rectangle([0, water_top, w, h], fill=water_col)

        # Animated shimmering wave crests
        wave_col = (186, 224, 248, 85) if bg != "battlefield_dusk" else (255, 168, 78, 95)
        for row in range(6):
            wy = water_top + (16 + row * 38) * scale
            if wy >= h:
                break
            for seg in range(5):
                wx = ((seg * 260 + t_local * (38 + row * 9) * (1 if row % 2 == 0 else -1) + pan_mid) % (w + 220)) - 110
                draw.arc([wx, wy - 7 * scale, wx + 110 * scale, wy + 7 * scale], start=190, end=350, fill=wave_col, width=max(2, int(3 * scale)))
    else:
        # Stone citadel courtyard ground
        draw.rectangle([0, ground_screen_y, w, h], fill=(56, 46, 42, 255))
        draw.line([(0, ground_screen_y), (w, ground_screen_y)], fill=(245, 206, 128, 165), width=4)


def draw_world_props(
    draw: ImageDraw.ImageDraw,
    scene: MotionScene,
    t_local: float,
    duration: float,
    ground_world_y: float,
    cam_zoom: float,
    base_scale: float,
    world_to_screen: Callable[[float, float], tuple[float, float]],
    font_small: ImageFont.FreeTypeFont,
    *,
    layer: str = "back",
) -> None:
    """Render interactive historical world props (warships, iron-tipped stakes, map table, flames)."""
    u = ease_in_out_cubic(clamp(t_local / max(0.3, duration)))
    sc = base_scale * cam_zoom
    t0 = scene.tide_level
    t1 = scene.tide_end_level if scene.tide_end_level is not None else t0
    cur_tide = t0 + (t1 - t0) * u

    for prop in scene.props:
        is_front = prop.prop_type in ("wooden_stakes", "fire_blaze")
        if (layer == "front") != is_front:
            continue

        wx = prop.x if prop.end_x is None else (prop.x + (prop.end_x - prop.x) * u)
        wy = ground_world_y + prop.y_offset
        sx, sy = world_to_screen(wx, wy)
        ps = sc * prop.scale

        if prop.prop_type == "warship":
            # Large rocking historical wooden warship!
            rock = math.sin(t_local * 2.8 + wx * 0.01) * 7.0 * ps
            tilt = math.sin(t_local * 2.8) * 6.0 * ps
            if prop.state == "piercing":
                # Ship violently tilts & cracks when impaled on Bach Dang stakes!
                tilt = 22.0 * ps + math.sin(t_local * 26.0) * 4.0 * ps
                rock = 10.0 * ps
            hw, hh = 250.0 * ps, 64.0 * ps
            # Tall mast & billowing dark war sail
            mast_x = sx
            mast_top = sy - 235.0 * ps + rock
            draw.line([(mast_x, sy - 32 * ps + rock), (mast_x, mast_top)], fill=(86, 54, 30, 255), width=max(5, int(9 * ps)))
            billow = math.sin(t_local * 4.5) * 12.0 * ps
            sail = [
                (mast_x - 86 * ps, mast_top + 18 * ps),
                (mast_x + 86 * ps, mast_top + 18 * ps),
                (mast_x + 102 * ps + billow, mast_top + 118 * ps),
                (mast_x - 74 * ps + billow * 0.6, mast_top + 118 * ps),
            ]
            draw.polygon(sail, fill=(58, 66, 94, 240), outline=(212, 186, 132, 230))
            for rib in range(1, 4):
                ry = mast_top + (18 + rib * 26) * ps
                draw.line([(mast_x - 76 * ps, ry), (mast_x + 92 * ps, ry)], fill=(34, 40, 58, 220), width=max(2, int(3 * ps)))
            # Wooden hull
            hull = [
                (sx - hw, sy - hh + rock - tilt * 0.4),
                (sx + hw, sy - hh + rock + tilt * 0.4),
                (sx + hw * 0.74, sy + 18 * ps + rock + tilt * 0.3),
                (sx - hw * 0.74, sy + 18 * ps + rock - tilt * 0.3),
            ]
            draw.polygon(hull, fill=(98, 62, 34, 255), outline=(42, 26, 14, 255))
            draw.line([(sx - hw * 0.9, sy - hh * 0.45 + rock), (sx + hw * 0.9, sy - hh * 0.45 + rock)], fill=(214, 174, 96, 200), width=max(3, int(4 * ps)))
            # White splash foam at bow
            for k in range(3):
                sr = (10 + k * 5) * ps
                fx = sx + hw * 0.72 + k * 14 * ps
                fy = sy + 10 * ps + math.sin(t_local * 9 + k) * 5 * ps
                draw.ellipse([fx - sr, fy - sr * 0.6, fx + sr, fy + sr * 0.6], fill=(228, 244, 255, 165))

        elif prop.prop_type == "light_boat":
            # Sleek fast Vietnamese decoy scout boat gliding smoothly across waves!
            rock = math.sin(t_local * 4.4) * 5.0 * ps
            bw = 135.0 * ps
            hull = [
                (sx - bw, sy - 26 * ps + rock),
                (sx + bw, sy - 30 * ps + rock),
                (sx + bw * 0.72, sy + 12 * ps + rock),
                (sx - bw * 0.72, sy + 12 * ps + rock),
            ]
            draw.polygon(hull, fill=(142, 86, 44, 255), outline=(48, 28, 14, 255))
            # Red decoy pennant at stern
            draw.line([(sx - bw * 0.65, sy - 24 * ps + rock), (sx - bw * 0.65, sy - 98 * ps + rock)], fill=(96, 58, 32, 255), width=4)
            w_f = math.sin(t_local * 11.0) * 8.0 * ps
            draw.polygon([(sx - bw * 0.65, sy - 96 * ps + rock), (sx - bw * 0.65 - 48 * ps, sy - 82 * ps + rock + w_f), (sx - bw * 0.65, sy - 66 * ps + rock)], fill=(214, 38, 38, 245))

        elif prop.prop_type == "wooden_stakes":
            # Iconic Bach Dang iron-tipped wooden stakes emerging as tide drops!
            expose = clamp(1.25 - cur_tide * 1.15, 0.08, 1.0)
            if prop.state == "rising":
                expose = max(expose, spring_step(max(0.0, t_local - 0.15), stiffness=160.0, damping=14.0))
            elif prop.state == "piercing":
                expose = 1.0
            for idx in range(-3, 4):
                st_x = sx + idx * 54.0 * ps
                st_h = (118.0 + (idx % 2) * 24.0) * ps * expose
                st_w = 13.0 * ps
                if st_h < 8.0:
                    continue
                base_y = sy + 24.0 * ps
                top_y = base_y - st_h
                # Wooden shaft
                draw.rectangle([st_x - st_w * 0.5, top_y + 24 * ps * expose, st_x + st_w * 0.5, base_y], fill=(108, 72, 40, 255), outline=(38, 24, 14, 255), width=2)
                # Gleaming sharpened iron spike tip!
                tip_poly = [
                    (st_x, top_y),
                    (st_x - st_w * 0.62, top_y + 26 * ps * expose),
                    (st_x + st_w * 0.62, top_y + 26 * ps * expose),
                ]
                draw.polygon(tip_poly, fill=(214, 224, 236, 255), outline=(32, 38, 48, 255))

        elif prop.prop_type == "map_table":
            tw, th = 220.0 * ps, 64.0 * ps
            # Wooden tactical table + rolled parchment war map on top
            draw.rectangle([sx - tw * 0.42, sy - th, sx - tw * 0.32, sy], fill=(92, 58, 30, 255))
            draw.rectangle([sx + tw * 0.32, sy - th, sx + tw * 0.42, sy], fill=(92, 58, 30, 255))
            draw.rounded_rectangle([sx - tw * 0.52, sy - th - 16 * ps, sx + tw * 0.52, sy - th + 6 * ps], radius=6, fill=(122, 78, 40, 255), outline=(46, 28, 14, 255), width=3)
            # Parchment scroll & red pin markers
            draw.rectangle([sx - tw * 0.40, sy - th - 22 * ps, sx + tw * 0.40, sy - th - 10 * ps], fill=(248, 236, 206, 255), outline=(146, 112, 68, 255), width=2)
            for mx_off in (-42, 0, 44):
                px_m = sx + mx_off * ps
                py_m = sy - th - 26 * ps + math.sin(t_local * 5 + mx_off) * 2 * ps
                draw.ellipse([px_m - 6 * ps, py_m - 6 * ps, px_m + 6 * ps, py_m + 6 * ps], fill=(216, 42, 34, 255))

        elif prop.prop_type == "fire_blaze":
            # Dramatic animated fire & rising smoke plumes on burning warship!
            for k in range(4):
                fx = sx + (k - 1.5) * 42.0 * ps
                flk = math.sin(t_local * 18.0 + k * 1.9) * 14.0 * ps
                fh = (78.0 + (k % 2) * 28.0) * ps + flk * 0.5
                draw.ellipse([fx - 34 * ps, sy - fh * 0.9, fx + 34 * ps, sy + 12 * ps], fill=(255, 110, 22, 95))
                draw.polygon([(fx - 22 * ps, sy), (fx + flk * 0.6, sy - fh), (fx + 22 * ps, sy)], fill=(255, 152, 28, 235))
                draw.polygon([(fx - 11 * ps, sy), (fx + flk * 0.3, sy - fh * 0.62), (fx + 11 * ps, sy)], fill=(255, 232, 92, 245))


def draw_weather_vfx(
    draw: ImageDraw.ImageDraw,
    weather: str,
    w: int,
    h: int,
    t_global: float,
    scale: float,
) -> None:
    """Animated foreground weather overlay (rain, floating fire embers, mist)."""
    if not weather or weather == "none":
        return
    if weather == "rain":
        for i in range(48):
            rx = ((i * 97 + t_global * 260) % (w + 160)) - 80
            ry = ((i * 131 + t_global * 820) % (h + 120)) - 60
            draw.line([(rx, ry), (rx - 14 * scale, ry + 34 * scale)], fill=(196, 222, 255, 95), width=max(1, int(2 * scale)))
    elif weather == "embers":
        for i in range(34):
            ex = ((i * 113 + math.sin(t_global * 2.2 + i) * 45 + t_global * 38) % (w + 40)) - 20
            ey = h - (((i * 89 + t_global * (110 + (i % 4) * 32)) % (h + 60)))
            r = (2.5 + (i % 3) * 1.6) * scale
            col = (255, 186, 48, 200) if i % 2 == 0 else (255, 96, 36, 185)
            draw.ellipse([ex - r, ey - r, ex + r, ey + r], fill=col)
    elif weather == "wind_leaves":
        for i in range(18):
            lx = ((i * 157 + t_global * 185) % (w + 80)) - 40
            ly = ((i * 109 + math.sin(t_global * 3.5 + i) * 35 + t_global * 42) % (h + 60)) - 30
            draw.ellipse([lx - 6 * scale, ly - 3 * scale, lx + 6 * scale, ly + 3 * scale], fill=(245, 206, 118, 125))
