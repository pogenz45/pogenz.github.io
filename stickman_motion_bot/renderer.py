from __future__ import annotations

"""World-Space Camera Renderer, 2x Supersampled Actor Compositing, WordBoundary Lip-Sync & Motion Strip QA."""

import math
from pathlib import Path
import subprocess
from typing import Any
import unicodedata

from PIL import Image, ImageDraw, ImageFont

from .audio_engine import build_motion_audio
from .backgrounds import BACKGROUND_SKIES, draw_parallax_world, draw_weather_vfx, draw_world_props, make_sky_gradient
from .ik_rig import clamp, compute_actor_world_pos, draw_ik_actor, ease_in_out_cubic, spring_step
from .schemas import MotionProject, MotionScene, RATIO_DIMENSIONS, resolve_font_path


def _norm_tok(tok: str) -> str:
    return "".join(ch for ch in tok.lower() if ch.isalnum())


def _vowel_to_viseme(word: str) -> str:
    # Strip Vietnamese tone marks via NFD so every accented o/u/a (e.g. 'cọc', 'bạch', 'triều') maps cleanly
    base = "".join(ch for ch in unicodedata.normalize("NFD", word.lower()) if unicodedata.category(ch) != "Mn")
    if any(ch in base for ch in ("o", "u")):
        return "round_oh"
    if "a" in base:
        return "wide_ah"
    return "small_open"


def resolve_speech_state(
    word_timings: list[dict] | None,
    t_local: float,
    focus_keywords: list[str] | None = None,
) -> tuple[str, float, float, str]:
    """Return (active_word, progress_0_1, speech_energy_0_1, mouth_viseme) at t_local."""
    if not word_timings:
        return "", 0.0, 0.0, "closed"
    n = len(word_timings)
    focus = {_norm_tok(k) for k in (focus_keywords or []) if _norm_tok(k)}
    for idx, w in enumerate(word_timings):
        st = float(w.get("start_local", w.get("start", 0.0)))
        en = float(w.get("end_local", w.get("end", st + 0.1)))
        if st <= t_local <= en:
            tok = str(w.get("text", ""))
            u = clamp((t_local - st) / max(0.04, en - st))
            energy = math.sin(math.pi * u)
            nt = _norm_tok(tok)
            if nt and (nt in focus or any(ch.isdigit() for ch in nt)):
                energy = min(1.0, energy * 1.4)
            viseme = _vowel_to_viseme(tok) if energy > 0.2 else "closed"
            return tok, (idx + 0.5) / max(1, n), energy, viseme
    first_st = float(word_timings[0].get("start_local", word_timings[0].get("start", 0.0)))
    if t_local < first_st:
        return "", 0.0, 0.0, "closed"
    return "", 1.0, 0.0, "closed"


def _load_fonts(w: int, h: int) -> dict[str, ImageFont.FreeTypeFont]:
    is_portrait = h > w
    sc = (w / 1080.0) if is_portrait else (h / 720.0)
    disp = str(resolve_font_path("display"))
    bold = str(resolve_font_path("bold"))
    mono = str(resolve_font_path("mono"))
    return {
        "headline": ImageFont.truetype(disp, max(26, int((66 if is_portrait else 48) * sc))),
        "caption": ImageFont.truetype(bold, max(24, int((52 if is_portrait else 36) * sc))),
        "badge": ImageFont.truetype(bold, max(18, int((28 if is_portrait else 22) * sc))),
        "small": ImageFont.truetype(bold, max(18, int((26 if is_portrait else 20) * sc))),
        "mono": ImageFont.truetype(mono, max(20, int((30 if is_portrait else 24) * sc))),
    }


def _fit_font(font: ImageFont.FreeTypeFont, text: str, max_w: float, min_size: int = 22) -> ImageFont.FreeTypeFont:
    bbox = font.getbbox(text)
    tw = bbox[2] - bbox[0]
    if tw <= max_w or tw <= 0:
        return font
    fp = getattr(font, "path", None)
    sz = getattr(font, "size", 44)
    if not fp:
        return font
    return ImageFont.truetype(str(fp), max(min_size, int(sz * (max_w / tw) * 0.96)))


def _draw_karaoke_line(
    draw: ImageDraw.ImageDraw,
    line: str,
    cx: float,
    y: float,
    font: ImageFont.FreeTypeFont,
    base_fill: tuple[int, int, int, int],
    hi_fill: tuple[int, int, int, int],
    outline: tuple[int, int, int, int],
    stroke: int,
    max_w: float,
    *,
    active_word: str,
    word_offset: int,
    total_words: int,
    progress: float,
    bg_pill: tuple[int, int, int, int] | None = None,
) -> float:
    fitted = _fit_font(font, line, max_w)
    bb = fitted.getbbox(line)
    fw, fh = bb[2] - bb[0], bb[3] - bb[1]
    sx = cx - fw * 0.5
    if bg_pill:
        draw.rounded_rectangle([sx - 18, y - 8, sx + fw + 18, y + fh + 14], radius=14, fill=bg_pill)
    words = line.split()
    if not words or (not active_word and progress <= 0.0):
        draw.text((sx, y), line, font=fitted, fill=base_fill, stroke_width=stroke, stroke_fill=outline)
        return fh
    na = _norm_tok(active_word)
    prog_i = int(round(progress * max(0, total_words - 1)))
    sp_w = fitted.getlength(" ") if hasattr(fitted, "getlength") else 12.0
    cur_x = sx
    for i, wd in enumerate(words):
        gi = word_offset + i
        is_hit = (bool(na and _norm_tok(wd) == na)) or (gi == prog_i and 0.0 < progress < 0.999)
        draw.text((cur_x, y), wd, font=fitted, fill=(hi_fill if is_hit else base_fill), stroke_width=stroke, stroke_fill=outline)
        adv = fitted.getlength(wd) if hasattr(fitted, "getlength") else (fitted.getbbox(wd)[2] - fitted.getbbox(wd)[0])
        cur_x += adv + sp_w
    return fh


def render_motion_frame(
    project: MotionProject,
    scene: MotionScene,
    t_local: float,
    scene_duration: float,
    t_global: float,
    total_duration: float,
    sky_cache: dict[str, Image.Image],
    fonts: dict[str, ImageFont.FreeTypeFont],
    width: int,
    height: int,
    *,
    word_timings: list[dict] | None = None,
    silence_lead: float = 0.0,
    frame_idx: int = 0,
    show_hud: bool = True,
) -> Image.Image:
    """Render one World-Camera animated frame with 2-Bone IK actors, parallax world & lip-sync."""
    is_portrait = height > width
    base_scale = (width / 1080.0) if is_portrait else (height / 720.0)
    fps = max(1, int(project.fps or 30))
    boil_idx = (frame_idx // 2) if project.boil_on_2s else 0
    if project.boil_on_2s:
        step = 2.0 / fps
        t_anim = math.floor(t_local / step) * step
    else:
        t_anim = t_local

    in_silence = silence_lead >= 0.15 and t_local < silence_lead
    t_post = max(0.0, t_local - silence_lead)

    # Smooth World-Space Camera (pan + zoom + impact shake!)
    u_cam = ease_in_out_cubic(clamp(t_post / max(0.3, scene_duration - silence_lead)))
    cam = scene.camera
    cam_x = cam.start_x + (cam.end_x - cam.start_x) * u_cam
    cam_y = cam.start_y + (cam.end_y - cam.start_y) * u_cam
    cam_zoom = cam.start_zoom + (cam.end_zoom - cam.start_zoom) * u_cam

    shake_x, shake_y = 0.0, 0.0
    if cam.shake_intensity > 0.0 and not in_silence:
        t_sh = t_post - cam.shake_start_sec
        if 0.0 <= t_sh <= cam.shake_duration_sec:
            dec = 1.0 - (t_sh / max(0.05, cam.shake_duration_sec))
            shake_x = math.sin(t_sh * 58.0) * cam.shake_intensity * dec * base_scale
            shake_y = math.cos(t_sh * 49.0) * cam.shake_intensity * 0.72 * dec * base_scale

    # World-to-Screen projection: nominal world is 1000 wide, ground_world_y = 600
    ground_world_y = 600.0
    screen_center_x = width * 0.50 + shake_x
    screen_ground_anchor = height * (0.625 if is_portrait else 0.76) + shake_y
    world_unit_px = (width / 1000.0) if is_portrait else (height / 760.0)

    def world_to_screen(wx: float, wy: float) -> tuple[float, float]:
        sx = screen_center_x + (wx - cam_x) * world_unit_px * cam_zoom
        sy = screen_ground_anchor + (wy - ground_world_y + (500.0 - cam_y) * 0.35) * world_unit_px * cam_zoom
        return sx, sy

    _, ground_screen_y = world_to_screen(cam_x, ground_world_y)

    # Layer 0: Sky + 3-Layer Parallax World + Back Props
    sky_bg = sky_cache.get(scene.background)
    if sky_bg is None:
        c0, c1, c2 = BACKGROUND_SKIES.get(scene.background, BACKGROUND_SKIES["ancient_river_ambush"])
        sky_bg = make_sky_gradient(width, height, c0, c1, c2)
        sky_cache[scene.background] = sky_bg
    frame = sky_bg.copy()
    draw_bg = ImageDraw.Draw(frame, "RGBA")

    draw_parallax_world(draw_bg, scene, width, height, cam_x, cam_zoom, ground_screen_y, t_anim, scene_duration, world_to_screen)
    draw_world_props(draw_bg, scene, t_anim, scene_duration, ground_world_y, cam_zoom, base_scale, world_to_screen, fonts["small"], layer="back")

    # Speech state for lip-sync & gestures
    active_word, word_prog, speech_energy, viseme = resolve_speech_state(word_timings, t_local, scene.focus_keywords)
    if in_silence:
        speech_energy, viseme = 0.0, "closed"

    # Layer 1: Tight-BBox 2x Supersampled Actor Layer (silky anti-aliased strokes + 6-10x faster on CPU!)
    ss = 2 if project.supersample >= 2 else 1
    sorted_actors = sorted(scene.actors, key=lambda a: (a.ground_offset_y, a.scale))
    actor_draws: list[tuple[Any, float, float, float, int]] = []
    min_x, max_x = width, 0
    min_y, max_y = height, 0
    for actor in sorted_actors:
        wx, wy, facing = compute_actor_world_pos(actor, t_anim, scene_duration, ground_world_y)
        sx, sy = world_to_screen(wx, wy)
        act_scale = base_scale * cam_zoom * actor.scale * 1.15
        actor_draws.append((actor, sx, sy, act_scale, facing))
        pad_x = int(210 * act_scale)
        pad_top = int(340 * act_scale)
        pad_bot = int(95 * act_scale)
        min_x = min(min_x, int(sx) - pad_x)
        max_x = max(max_x, int(sx) + pad_x)
        min_y = min(min_y, int(sy) - pad_top)
        max_y = max(max_y, int(sy) + pad_bot)

    if actor_draws:
        bx0 = max(0, min_x)
        bx1 = min(width, max_x)
        by0 = max(0, min_y)
        by1 = min(height, max_y)
        bw = max(16, bx1 - bx0)
        bh = max(16, by1 - by0)
        if ss == 2 and bx1 > bx0 and by1 > by0:
            actor_hi = Image.new("RGBA", (bw * 2, bh * 2), (0, 0, 0, 0))
            draw_act = ImageDraw.Draw(actor_hi, "RGBA")
            ox, oy = bx0, by0
        else:
            ss = 1
            ox, oy = 0, 0
            draw_act = draw_bg

        for actor, sx, sy, act_scale, facing in actor_draws:
            look_pt = None
            if actor.look_target_x is not None:
                lx, ly = world_to_screen(actor.look_target_x, actor.look_target_y if actor.look_target_y is not None else ground_world_y - 120.0)
                look_pt = ((lx - ox) * ss, (ly - oy) * ss)
            a_vis = viseme if actor.speaking else "closed"
            a_en = speech_energy if actor.speaking else 0.0
            draw_ik_actor(
                draw_act,
                actor,
                (sx - ox) * ss,
                (sy - oy) * ss,
                act_scale * ss,
                facing,
                t_anim,
                boil_idx=boil_idx,
                boil_on_2s=project.boil_on_2s,
                speech_energy=a_en,
                viseme=a_vis,
                look_screen_pt=look_pt,
            )

        if ss == 2:
            actor_smooth = actor_hi.resize((bw, bh), Image.Resampling.BILINEAR)
            frame.paste(actor_smooth, (bx0, by0), actor_smooth)

    # Layer 2: Foreground Props (emerging iron stakes, blazing ship fires) + Weather VFX
    draw_fg = ImageDraw.Draw(frame, "RGBA")
    draw_world_props(draw_fg, scene, t_anim, scene_duration, ground_world_y, cam_zoom, base_scale, world_to_screen, fonts["small"], layer="front")
    draw_weather_vfx(draw_fg, scene.weather, width, height, t_global, base_scale)

    # Dramatic Pre-Twist Silence Veil & Payoff Flash Burst
    if in_silence:
        draw_fg.rectangle([0, 0, width, height], fill=(8, 8, 14, 52))
    elif silence_lead >= 0.15 and 0.0 <= t_post < 0.36:
        u_hit = t_post / 0.36
        flash_a = int(120 * (1.0 - u_hit))
        draw_fg.rectangle([0, 0, width, height], fill=(255, 224, 140, flash_a))

    # Layer 3: Safe-Zone Editorial HUD (Progress bar, Historical Year Pill, Headline, Word-Synced Captions)
    if not show_hud:
        return frame
    is_light = scene.background == "map_war_room"
    text_cx = width * (0.48 if is_portrait else 0.50)
    safe_max_w = width * (0.76 if is_portrait else 0.88)
    outline_c = (12, 12, 18, 245) if not is_light else (255, 250, 240, 235)

    # Top progress bar
    prog_y = int(height * (0.088 if is_portrait else 0.04))
    bar_l, bar_r = int(width * 0.08), int(width * (0.82 if is_portrait else 0.92))
    bar_h = max(6, int(7 * base_scale))
    draw_fg.rounded_rectangle([bar_l, prog_y, bar_r, prog_y + bar_h], radius=4, fill=(255, 255, 255, 55) if not is_light else (40, 30, 20, 45))
    draw_fg.rounded_rectangle([bar_l, prog_y, int(bar_l + (bar_r - bar_l) * clamp(t_global / max(0.1, total_duration))), prog_y + bar_h], radius=4, fill=(245, 198, 56, 245))

    # Year / Era Badge
    badge = (scene.year_tag or project.era_badge).strip().upper()
    if badge:
        bb = fonts["badge"].getbbox(badge)
        bw, bh = (bb[2] - bb[0]) + int(36 * base_scale), (bb[3] - bb[1]) + int(18 * base_scale)
        by = int(height * (0.114 if is_portrait else 0.068))
        draw_fg.rounded_rectangle([text_cx - bw * 0.5, by, text_cx + bw * 0.5, by + bh], radius=int(bh * 0.5), fill=(196, 36, 36, 240), outline=(245, 198, 56, 220), width=2)
        draw_fg.text((text_cx - (bb[2] - bb[0]) * 0.5, by + int(6 * base_scale)), badge, font=fonts["badge"], fill=(255, 252, 240, 255))

    # Punchy spring-settled scene headline
    if scene.headline.strip():
        h_sp = spring_step(t_post, stiffness=210.0, damping=18.0)
        hy = int(height * (0.165 if is_portrait else 0.13) + (1.0 - min(1.04, h_sp)) * 18.0 * base_scale)
        fitted_h = _fit_font(fonts["headline"], scene.headline.strip().upper(), safe_max_w)
        hbb = fitted_h.getbbox(scene.headline.strip().upper())
        hx = text_cx - (hbb[2] - hbb[0]) * 0.5
        h_col = (255, 218, 72, 255) if not is_light else (182, 32, 28, 255)
        draw_fg.text((hx, hy), scene.headline.strip().upper(), font=fitted_h, fill=h_col, stroke_width=max(4, int(6 * base_scale)), stroke_fill=outline_c)

    # Bottom Karaoke Word-Synced Captions inside Safe Zone (y = 69.5%..78% on 9:16!)
    cap_lines = [ln.strip() for ln in (scene.caption or "").splitlines() if ln.strip()][:2]
    if cap_lines:
        cur_y = int(height * (0.70 if is_portrait else 0.81))
        tot_w = sum(len(ln.split()) for ln in cap_lines)
        off_w = 0
        pill = (12, 14, 22, 175) if not is_light else (38, 28, 20, 185)
        for idx, line in enumerate(cap_lines):
            base_c = (255, 255, 255, 255) if idx == 0 else (255, 222, 89, 255)
            hi_c = (255, 214, 0, 255) if idx == 0 else (112, 232, 255, 255)
            fh = _draw_karaoke_line(
                draw_fg,
                line,
                text_cx,
                cur_y,
                fonts["caption"],
                base_fill=base_c,
                hi_fill=hi_c,
                outline=(10, 10, 14, 245),
                stroke=max(3, int(5 * base_scale)),
                max_w=safe_max_w,
                active_word="" if in_silence else active_word,
                word_offset=off_w,
                total_words=tot_w,
                progress=0.0 if in_silence else word_prog,
                bg_pill=pill,
            )
            off_w += len(line.split())
            cur_y += fh + int(22 * base_scale)

    return frame


def build_cover_poster(project: MotionProject, ratio: str | None = None) -> Image.Image:
    """Build dramatic historical Cover Poster using Scene 1's live animated set & IK cast."""
    use_ratio = ratio or project.ratio
    w, h = RATIO_DIMENSIONS[use_ratio]
    fonts = _load_fonts(w, h)
    sky_cache: dict[str, Image.Image] = {}
    first = project.scenes[0]
    # Render Scene 1 mid-action cleanly without HUD/captions, then stamp huge bold Title Cover!
    frame = render_motion_frame(project, first, first.duration_hint * 0.45, first.duration_hint, 2.0, 30.0, sky_cache, fonts, w, h, frame_idx=8, show_hud=False)
    draw = ImageDraw.Draw(frame, "RGBA")
    is_portrait = h > w
    sc = (w / 1080.0) if is_portrait else (h / 720.0)
    disp = str(resolve_font_path("display"))
    big_f = ImageFont.truetype(disp, int((118 if is_portrait else 96) * sc))
    sub_f = ImageFont.truetype(disp, int((54 if is_portrait else 44) * sc))

    # Era pill top-left
    tag = (project.era_badge or "LỊCH SỬ").upper()
    tb = fonts["badge"].getbbox(tag)
    draw.rounded_rectangle([int(52 * sc), int(52 * sc), int(52 * sc) + (tb[2] - tb[0]) + 38, int(52 * sc) + (tb[3] - tb[1]) + 22], radius=14, fill=(196, 36, 36, 245), outline=(245, 198, 56, 255), width=3)
    draw.text((int(70 * sc), int(60 * sc)), tag, font=fonts["badge"], fill=(255, 255, 255, 255))

    head = project.thumbnail_headline.upper()
    fh = _fit_font(big_f, head, w * 0.86)
    hbb = fh.getbbox(head)
    draw.text((w * 0.5 - (hbb[2] - hbb[0]) * 0.5, h * (0.14 if is_portrait else 0.12)), head, font=fh, fill=(255, 218, 64, 255), stroke_width=10, stroke_fill=(12, 12, 18, 255))
    if project.thumbnail_subline:
        sub = project.thumbnail_subline.upper()
        fs = _fit_font(sub_f, sub, w * 0.84)
        sbb = fs.getbbox(sub)
        draw.text((w * 0.5 - (sbb[2] - sbb[0]) * 0.5, h * (0.24 if is_portrait else 0.27)), sub, font=fs, fill=(255, 255, 255, 255), stroke_width=6, stroke_fill=(12, 12, 18, 255))
    return frame


def render_motion_strip_qa(samples: list[tuple[str, Image.Image]], out_path: Path) -> Path:
    """Assemble multi-timestamp motion frames (3 frames per scene!) into one Motion QA Sheet."""
    if not samples:
        return out_path
    cols = 3
    rows = math.ceil(len(samples) / cols)
    fw, fh = samples[0][1].size
    cw = 320
    ch = int(cw * (fh / fw))
    pad = 14
    sheet = Image.new("RGB", (cols * cw + (cols + 1) * pad, rows * ch + (rows + 1) * pad), (16, 18, 24))
    draw = ImageDraw.Draw(sheet)
    lbl_f = ImageFont.truetype(str(resolve_font_path("bold")), 18)
    for idx, (label, img) in enumerate(samples):
        r, c = idx // cols, idx % cols
        x, y = pad + c * (cw + pad), pad + r * (ch + pad)
        sheet.paste(img.resize((cw, ch), Image.Resampling.LANCZOS), (x, y))
        draw.rectangle([x, y, x + cw, y + 28], fill=(10, 12, 18))
        draw.text((x + 8, y + 4), label, font=lbl_f, fill=(255, 218, 64))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    return out_path


def render_motion_video(
    project: MotionProject,
    output_dir: Path,
    *,
    use_synthetic_voice: bool = False,
) -> dict[str, Any]:
    """End-to-end render: 0.20s Cover Intro + 3-Layer Historical Audio + 30fps IK Motion -> H.264 MP4."""
    output_dir.mkdir(parents=True, exist_ok=True)
    work_dir = output_dir / "_work"
    work_dir.mkdir(parents=True, exist_ok=True)
    project.save_json(output_dir / "project.json")

    w, h = RATIO_DIMENSIONS[project.ratio]
    fps = int(project.fps or 30)
    intro_frames = max(0, int(round(0.20 * fps)))
    intro_lead = round(intro_frames / fps, 3)

    audio_meta = build_motion_audio(project, work_dir, intro_lead_sec=intro_lead, use_synthetic_voice=use_synthetic_voice)
    total_dur = float(audio_meta["total_duration"])
    timings = audio_meta["scene_timings"]
    scene_by_id = {sc.scene_id: sc for sc in project.scenes}
    total_frames = max(1, int(math.ceil(total_dur * fps)))

    fonts = _load_fonts(w, h)
    sky_cache: dict[str, Image.Image] = {}
    cover_img = build_cover_poster(project, ratio=project.ratio)
    cover_bytes = cover_img.tobytes()

    out_mp4 = output_dir / "demo_video.mp4"
    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
        "-i", audio_meta["audio_path"],
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest",
        str(out_mp4),
    ]

    # Capture 3 motion checkpoints per scene (20%, 52%, 82%) so user can verify true motion!
    qa_targets: dict[int, str] = {}
    for item in timings:
        for pct, tag in ((0.20, "A"), (0.52, "B"), (0.82, "C")):
            f_idx = int(round((item["start"] + item["duration"] * pct) * fps))
            qa_targets[f_idx] = f"Sc{item['scene_id']}-{tag} ({item['role']}) @ {f_idx / fps:.1f}s"

    captured_qa: list[tuple[str, Image.Image]] = []
    ffmpeg_log = work_dir / "ffmpeg_render.log"
    with ffmpeg_log.open("wb") as log_fh:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=log_fh)
        assert proc.stdin is not None
        try:
            for f_idx in range(total_frames):
                if f_idx < intro_frames:
                    proc.stdin.write(cover_bytes)
                    continue
                t_global = f_idx / fps
                active = timings[-1]
                for item in timings:
                    if item["start"] <= t_global < item["end"]:
                        active = item
                        break
                sc = scene_by_id[active["scene_id"]]
                t_local = max(0.0, t_global - active["start"])
                fr = render_motion_frame(
                    project,
                    sc,
                    t_local,
                    active["duration"],
                    t_global,
                    total_dur,
                    sky_cache,
                    fonts,
                    w,
                    h,
                    word_timings=active.get("word_timings"),
                    silence_lead=float(active.get("silence_lead", 0.0)),
                    frame_idx=f_idx,
                )
                if f_idx in qa_targets:
                    captured_qa.append((qa_targets[f_idx], fr.copy()))
                proc.stdin.write(fr.tobytes())
        finally:
            proc.stdin.close()
        rc = proc.wait()

    if rc != 0:
        raise RuntimeError(f"FFmpeg encode failed ({rc}): {ffmpeg_log.read_text(encoding='utf-8', errors='replace')[-700:]}")

    cover_path = output_dir / "cover_poster.png"
    cover_img.save(cover_path, format="PNG")
    qa_sheet = render_motion_strip_qa(captured_qa, output_dir / "qa_motion_strip.png")

    return {
        "slug": project.slug,
        "video_path": str(out_mp4),
        "cover_path": str(cover_path),
        "qa_motion_strip_path": str(qa_sheet),
        "audio_path": audio_meta["audio_path"],
        "duration_sec": total_dur,
        "resolution": f"{w}x{h}",
        "fps": fps,
        "scenes_rendered": len(timings),
        "audio_craft": audio_meta["audio_craft"],
    }
