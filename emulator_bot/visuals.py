from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from emulator_bot.config import VIDEO_HEIGHT, VIDEO_WIDTH
from emulator_bot.schemas import StoryboardBeat, VideoScript

# Render at 2x resolution then downsample LANCZOS for crisp typography & rounded edges
SCALE = 2
W = VIDEO_WIDTH * SCALE
H = VIDEO_HEIGHT * SCALE

FONT_DIR = Path(r"C:\Windows\Fonts")


def _load_font(candidates: tuple[str, ...], size: int) -> ImageFont.FreeTypeFont:
    for fname in candidates:
        fpath = FONT_DIR / fname
        if fpath.exists():
            return ImageFont.truetype(str(fpath), size * SCALE)
    return ImageFont.load_default()


def _wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        trial = f"{cur} {w}".strip()
        bbox = draw.textbbox((0, 0), trial, font=font)
        if bbox[2] - bbox[0] <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _draw_background(img: Image.Image, beat_index: int) -> None:
    """Rich dark-tech gradient background with subtle grid and accent glow."""
    draw = ImageDraw.Draw(img, "RGBA")
    top_rgb = (10, 14, 24)
    bot_rgb = (16, 23, 39)
    for y in range(0, H, 8):
        t = y / H
        r = int(top_rgb[0] * (1 - t) + bot_rgb[0] * t)
        g = int(top_rgb[1] * (1 - t) + bot_rgb[1] * t)
        b = int(top_rgb[2] * (1 - t) + bot_rgb[2] * t)
        draw.rectangle([0, y, W, y + 8], fill=(r, g, b, 255))

    # Subtle ambient glow orbs shifted by beat for visual variety
    glow_colors = [
        (220, 38, 38, 42),
        (37, 99, 235, 42),
        (16, 185, 129, 38),
        (245, 158, 11, 38),
        (239, 68, 68, 44),
    ]
    gc = glow_colors[(beat_index - 1) % len(glow_colors)]
    cx = int(W * (0.28 if beat_index % 2 else 0.62))
    cy = int(H * 0.36)
    for rad, alpha_mul in ((620, 0.35), (420, 0.55), (240, 0.85)):
        c = (gc[0], gc[1], gc[2], int(gc[3] * alpha_mul))
        draw.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=c)

    # Fine tech grid lines (low opacity)
    step = 90 * SCALE
    for x in range(0, W, step):
        draw.line([(x, 0), (x, H)], fill=(255, 255, 255, 10), width=1)
    for y in range(0, H, step):
        draw.line([(0, y), (W, y)], fill=(255, 255, 255, 10), width=1)


def _draw_two_tier_banner(draw: ImageDraw.ImageDraw, top_text: str, bottom_text: str) -> None:
    """Rule [R-03] / [R-05]: White top uppercase pill + Deep-Red bottom pill at y=14.5%-24.5%."""
    if not top_text and not bottom_text:
        return
    font_top = _load_font(("segoeuib.ttf", "arialbd.ttf"), 40)
    font_bot = _load_font(("segoeuib.ttf", "arialbd.ttf"), 32)

    center_x = (W - 120 * SCALE) // 2 + 40 * SCALE
    y_cursor = int(H * 0.145)

    if top_text:
        t_up = top_text.upper()
        tb = draw.textbbox((0, 0), t_up, font=font_top)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        pad_x, pad_y = 34 * SCALE, 16 * SCALE
        pw = min(W - 140 * SCALE, tw + pad_x * 2)
        ph = th + pad_y * 2
        x0 = max(56 * SCALE, center_x - pw // 2)
        draw.rounded_rectangle([x0, y_cursor, x0 + pw, y_cursor + ph], radius=18 * SCALE, fill=(255, 255, 255, 255))
        draw.text((x0 + (pw - tw) // 2, y_cursor + pad_y - 4 * SCALE), t_up, font=font_top, fill=(13, 17, 23, 255))
        y_cursor += ph + 8 * SCALE

    if bottom_text:
        lines = _wrap_text(draw, bottom_text, font_bot, 780 * SCALE)[:2]
        line_h = 40 * SCALE
        max_lw = max((draw.textbbox((0, 0), ln, font=font_bot)[2] - draw.textbbox((0, 0), ln, font=font_bot)[0]) for ln in lines)
        pad_x, pad_y = 30 * SCALE, 14 * SCALE
        pw = min(W - 140 * SCALE, max_lw + pad_x * 2)
        ph = len(lines) * line_h + pad_y * 2
        x0 = max(56 * SCALE, center_x - pw // 2)
        draw.rounded_rectangle([x0, y_cursor, x0 + pw, y_cursor + ph], radius=16 * SCALE, fill=(217, 30, 42, 255))
        ly = y_cursor + pad_y - 2 * SCALE
        for ln in lines:
            lb = draw.textbbox((0, 0), ln, font=font_bot)
            lw = lb[2] - lb[0]
            draw.text((x0 + (pw - lw) // 2, ly), ln, font=font_bot, fill=(255, 255, 255, 255))
            ly += line_h


def _draw_main_card(draw: ImageDraw.ImageDraw, beat: StoryboardBeat) -> None:
    """Main visual stage strictly within x=[56..880], y=[26.5%..52.8%] (leaves right 18.5% & sub zone clear)."""
    x0 = 52 * SCALE
    x1 = 884 * SCALE
    y0 = int(H * 0.268)
    y1 = int(H * 0.526)
    card_w = x1 - x0

    # Card container
    draw.rounded_rectangle(
        [x0, y0, x1, y1],
        radius=24 * SCALE,
        fill=(18, 25, 40, 242),
        outline=(59, 77, 110, 220),
        width=3 * SCALE,
    )

    f_title = _load_font(("segoeuib.ttf", "arialbd.ttf"), 27)
    f_sub = _load_font(("segoeui.ttf", "arial.ttf"), 20)
    f_badge = _load_font(("segoeuib.ttf", "arialbd.ttf"), 20)
    f_body = _load_font(("segoeuib.ttf", "arialbd.ttf"), 22)
    f_small = _load_font(("segoeui.ttf", "arial.ttf"), 18)

    pad = 24 * SCALE
    header_h = 116 * SCALE
    # Top header strip inside card (Row 1: dots + callout badge; Row 2: title; Row 3: subtitle)
    draw.rounded_rectangle(
        [x0, y0, x1, y0 + header_h],
        radius=24 * SCALE,
        fill=(26, 36, 56, 255),
    )
    draw.rectangle([x0, y0 + header_h - 26 * SCALE, x1, y0 + header_h], fill=(26, 36, 56, 255))

    # Traffic lights / GitHub Release dots on Row 1
    dot_colors = [(239, 68, 68, 255), (245, 158, 11, 255), (34, 197, 94, 255)]
    for di, dc in enumerate(dot_colors):
        dx = x0 + pad + di * 22 * SCALE
        dy = y0 + 22 * SCALE
        draw.ellipse([dx, dy, dx + 13 * SCALE, dy + 13 * SCALE], fill=dc)

    # Callout pill on top-right of Row 1 (strictly separate from Row 2 title -> zero overlap!)
    if beat.callout_badge:
        bb = draw.textbbox((0, 0), beat.callout_badge, font=f_badge)
        bw = (bb[2] - bb[0]) + 28 * SCALE
        bh = 32 * SCALE
        bx0 = x1 - pad - bw
        by0 = y0 + 12 * SCALE
        pill_bg = (220, 38, 38, 255) if beat.card_style in ("hook_release", "steps_guide") else (16, 185, 129, 255)
        if beat.card_style == "comment_cta":
            pill_bg = (245, 158, 11, 255)
        draw.rounded_rectangle([bx0, by0, bx0 + bw, by0 + bh], radius=12 * SCALE, fill=pill_bg)
        txt_col = (13, 17, 23, 255) if beat.card_style == "comment_cta" else (255, 255, 255, 255)
        draw.text((bx0 + 14 * SCALE, by0 + 3 * SCALE), beat.callout_badge, font=f_badge, fill=txt_col)

    # Card title on Row 2 + subtitle on Row 3 (auto-fit width)
    max_hdr_w = card_w - 2 * pad
    title_text = beat.card_title
    while len(title_text) > 10 and (draw.textbbox((0, 0), title_text, font=f_title)[2] > max_hdr_w):
        title_text = title_text[:-4].rstrip() + "..."
    draw.text((x0 + pad, y0 + 48 * SCALE), title_text, font=f_title, fill=(248, 250, 252, 255))

    if beat.card_subtitle:
        sub_text = beat.card_subtitle
        while len(sub_text) > 10 and (draw.textbbox((0, 0), sub_text, font=f_sub)[2] > max_hdr_w):
            sub_text = sub_text[:-4].rstrip() + "..."
        draw.text((x0 + pad, y0 + 82 * SCALE), sub_text, font=f_sub, fill=(148, 163, 184, 255))

    content_y = y0 + header_h + 14 * SCALE
    content_w = card_w - 2 * pad

    if beat.card_style == "game_grid":
        # 2-column grid showcase (Pattern Interrupt!)
        cols = 2
        gap = 12 * SCALE
        col_w = (content_w - gap) // cols
        row_h = 104 * SCALE
        for idx, entry in enumerate(beat.bullets[:6]):
            r_idx = idx // cols
            c_idx = idx % cols
            gx0 = x0 + pad + c_idx * (col_w + gap)
            gy0 = content_y + r_idx * (row_h + 10 * SCALE)
            if gy0 + row_h > y1 - 12 * SCALE:
                break
            parts = entry.split("|", 1)
            g_name = parts[0].strip()
            g_tag = parts[1].strip() if len(parts) > 1 else "Verified"
            is_hi = (idx == beat.highlight_index)
            draw.rounded_rectangle(
                [gx0, gy0, gx0 + col_w, gy0 + row_h],
                radius=14 * SCALE,
                fill=(30, 41, 59, 255),
                outline=(239, 68, 68, 255) if is_hi else (71, 85, 105, 180),
                width=(4 * SCALE if is_hi else 2 * SCALE),
            )
            g_lines = _wrap_text(draw, g_name, f_body, col_w - 24 * SCALE)[:2]
            ty = gy0 + 10 * SCALE
            for gl in g_lines:
                draw.text((gx0 + 12 * SCALE, ty), gl, font=f_body, fill=(255, 255, 255, 255))
                ty += 25 * SCALE
            draw.rounded_rectangle([gx0 + 10 * SCALE, gy0 + row_h - 34 * SCALE, gx0 + col_w - 10 * SCALE, gy0 + row_h - 8 * SCALE], radius=8 * SCALE, fill=(16, 185, 129, 75))
            draw.text((gx0 + 16 * SCALE, gy0 + row_h - 31 * SCALE), g_tag[:34], font=f_small, fill=(167, 243, 208, 255))
    elif beat.card_style == "comment_cta":
        # Visual Comment Bubble Mockup [R-06]
        by = content_y + 6 * SCALE
        draw.rounded_rectangle([x0 + pad, by, x1 - pad, by + 122 * SCALE], radius=20 * SCALE, fill=(248, 250, 252, 255))
        draw.ellipse([x0 + pad + 18 * SCALE, by + 22 * SCALE, x0 + pad + 78 * SCALE, by + 82 * SCALE], fill=(220, 38, 38, 255))
        draw.text((x0 + pad + 36 * SCALE, by + 35 * SCALE), "?", font=f_title, fill=(255, 255, 255, 255))
        draw.text((x0 + pad + 96 * SCALE, by + 18 * SCALE), "@ban_choi_game · đang nhập...", font=f_sub, fill=(100, 116, 139, 255))
        q_text = beat.bullets[0] if beat.bullets else "Máy bạn dùng chip gì?"
        draw.text((x0 + pad + 96 * SCALE, by + 54 * SCALE), q_text[:40], font=f_title, fill=(15, 23, 42, 255))

        # Big bright orange CTA card below bubble
        cy0 = by + 140 * SCALE
        draw.rounded_rectangle([x0 + pad, cy0, x1 - pad, y1 - 18 * SCALE], radius=20 * SCALE, fill=(234, 88, 12, 255))
        for li, ln in enumerate(beat.bullets[1:3]):
            draw.text((x0 + pad + 26 * SCALE, cy0 + 24 * SCALE + li * 48 * SCALE), ln[:48], font=f_title, fill=(255, 255, 255, 255))
    else:
        # Bullets / Comparison / Steps with RED RECTANGLE callout on highlight_index
        row_h = 78 * SCALE
        for idx, raw_line in enumerate(beat.bullets[:4]):
            line = raw_line.lstrip("• ").strip()
            ry0 = content_y + idx * (row_h + 10 * SCALE)
            if ry0 + row_h > y1 - 12 * SCALE:
                break
            is_hi = (idx == beat.highlight_index)
            bg_col = (44, 24, 34, 255) if is_hi else (28, 38, 56, 255)
            border_col = (255, 45, 45, 255) if is_hi else (59, 77, 110, 160)
            border_w = 5 * SCALE if is_hi else 2 * SCALE
            draw.rounded_rectangle(
                [x0 + pad, ry0, x1 - pad, ry0 + row_h],
                radius=14 * SCALE,
                fill=bg_col,
                outline=border_col,
                width=border_w,
            )
            if is_hi:
                # Red callout ring marker
                draw.ellipse([x0 + pad + 14 * SCALE, ry0 + 26 * SCALE, x0 + pad + 38 * SCALE, ry0 + 50 * SCALE], outline=(255, 65, 65, 255), width=4 * SCALE)
                text_x = x0 + pad + 52 * SCALE
            else:
                draw.ellipse([x0 + pad + 18 * SCALE, ry0 + 34 * SCALE, x0 + pad + 28 * SCALE, ry0 + 44 * SCALE], fill=(148, 163, 184, 255))
                text_x = x0 + pad + 44 * SCALE

            wrapped = _wrap_text(draw, line, f_body, content_w - (text_x - (x0 + pad)) - 18 * SCALE)[:2]
            ty = ry0 + (10 * SCALE if len(wrapped) == 2 else 24 * SCALE)
            for wl in wrapped:
                draw.text((text_x, ty), wl, font=f_body, fill=(255, 255, 255, 255))
                ty += 26 * SCALE


def _draw_subtitle_band_and_progress(
    draw: ImageDraw.ImageDraw,
    beat: StoryboardBeat,
    total_beats: int,
    script: VideoScript,
) -> None:
    """Clean backdrop for yellow .ass subtitles (y=54.3%-62.8%) + Progress tracker below (y=64.2%-71%)."""
    # Subtle translucent dark strip behind subtitle safe zone (keeps burnt-in yellow subs razor sharp)
    draw.rounded_rectangle(
        [44 * SCALE, int(H * 0.543), 886 * SCALE, int(H * 0.628)],
        radius=18 * SCALE,
        fill=(6, 10, 18, 185),
    )

    # Progress tracker + verified source pill at y=64.2%..71% (strictly above bottom 25% UI zone!)
    py0 = int(H * 0.642)
    f_step = _load_font(("segoeuib.ttf", "arialbd.ttf"), 20)
    f_src = _load_font(("segoeui.ttf", "arial.ttf"), 17)

    step_w = 52 * SCALE
    gap = 18 * SCALE
    x_cur = 56 * SCALE
    for i in range(1, total_beats + 1):
        active = (i == beat.beat_index)
        done = (i < beat.beat_index)
        fill = (220, 38, 38, 255) if active else ((16, 185, 129, 220) if done else (30, 41, 59, 220))
        draw.rounded_rectangle([x_cur, py0, x_cur + step_w, py0 + 38 * SCALE], radius=12 * SCALE, fill=fill)
        draw.text((x_cur + 19 * SCALE, py0 + 6 * SCALE), str(i), font=f_step, fill=(255, 255, 255, 255))
        x_cur += step_w + gap

    clean_src = script.source_url.replace("https://", "").split("/tag/")[0]
    src_text = f"Nguồn xác minh: {clean_src}"
    while len(src_text) > 15 and (draw.textbbox((0, 0), src_text, font=f_src)[2] > 810 * SCALE):
        src_text = src_text[:-4].rstrip() + "..."
    draw.text((56 * SCALE, py0 + 52 * SCALE), src_text, font=f_src, fill=(186, 198, 214, 240))


def render_beat_frame(script: VideoScript, beat: StoryboardBeat, out_png: Path) -> Path:
    """Render one 1080x1920 PNG scene card adhering to TikTok Safe Zone rules."""
    canvas = Image.new("RGBA", (W, H), (10, 14, 24, 255))
    _draw_background(canvas, beat.beat_index)
    draw = ImageDraw.Draw(canvas, "RGBA")

    if beat.show_banner:
        _draw_two_tier_banner(draw, beat.banner_top, beat.banner_bottom)
    _draw_main_card(draw, beat)
    _draw_subtitle_band_and_progress(draw, beat, len(script.beats), script)

    final_img = canvas.convert("RGB").resize((VIDEO_WIDTH, VIDEO_HEIGHT), Image.Resampling.LANCZOS)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    final_img.save(out_png, format="PNG", optimize=True)
    return out_png


def render_all_beats(script: VideoScript, work_dir: Path) -> list[Path]:
    frames_dir = work_dir / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    return [
        render_beat_frame(script, beat, frames_dir / f"beat_{beat.beat_index:02d}.png")
        for beat in script.beats
    ]
