from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

from affiliate_flow_studio.config import (
    SAFE_LEFT_MARGIN_PCT,
    SAFE_RIGHT_MARGIN_PCT,
    SAFE_SUBTITLE_MAX_Y_PCT,
    SAFE_TOP_PILL_Y_PCT,
    VIDEO_FPS,
    VIDEO_HEIGHT,
    VIDEO_WIDTH,
    find_ffmpeg,
    find_ffprobe,
    get_font_path,
)
from affiliate_flow_studio.schemas import AffiliateJobManifest, ScenePlan
from affiliate_flow_studio.tts_engine import probe_duration_sec, synthesize_voiceover


def _wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    words = text.split()
    if not words:
        return []
    lines: list[str] = []
    current = words[0]
    for w in words[1:]:
        candidate = f"{current} {w}"
        bbox = draw.textbbox((0, 0), candidate, font=font)
        if (bbox[2] - bbox[0]) <= max_width:
            current = candidate
        else:
            lines.append(current)
            current = w
    lines.append(current)
    return lines


def render_scene_overlay_png(
    scene: ScenePlan,
    out_png: Path,
    *,
    blueprint: str = "A1",
    total_scenes: int = 4,
) -> Path:
    """
    Vẽ lớp đồ họa trong suốt RGBA 1080x1920 chuẩn Safe Zone Giỏ hàng TikTok Shop:
      - Top Hook Pill: y = 11.5%..18%
      - Subtitle Box: khóa cứng đáy <= 71% (1363 px), chừa phải >= 18% (x <= 885 px)
      - Optional Cart Hint (cảnh cuối): nằm gọn phía trên mốc 71%, KHÔNG đè thẻ Giỏ hàng (72%..100%)
    """
    img = Image.new("RGBA", (VIDEO_WIDTH, VIDEO_HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    font_black = ImageFont.truetype(str(get_font_path("black")), 42)
    font_sub = ImageFont.truetype(str(get_font_path("bold")), 42)
    font_chip = ImageFont.truetype(str(get_font_path("bold")), 28)

    left_x = int(VIDEO_WIDTH * SAFE_LEFT_MARGIN_PCT)        # ~59 px
    right_limit_x = int(VIDEO_WIDTH * (1.0 - SAFE_RIGHT_MARGIN_PCT))  # ~885 px
    safe_content_w = right_limit_x - left_x                 # ~826 px

    # 1. Top Hook Pill (y = 11.5% .. ~18%)
    pill_bg = (220, 38, 38, 238) if blueprint in ("A1", "A2") else (250, 204, 21, 245)
    pill_fg = (255, 255, 255, 255) if blueprint in ("A1", "A2") else (11, 15, 25, 255)
    pill_border = (255, 255, 255, 75) if blueprint in ("A1", "A2") else (11, 15, 25, 80)

    top_lines = _wrap_text(draw, scene.top_pill_text.strip(), font_black, VIDEO_WIDTH - 180)[:2]
    if top_lines:
        line_h = 52
        pad_x, pad_y = 34, 18
        text_w = max(draw.textbbox((0, 0), ln, font=font_black)[2] for ln in top_lines)
        box_w = min(VIDEO_WIDTH - 120, text_w + pad_x * 2)
        box_h = len(top_lines) * line_h + pad_y * 2 - 6
        x0 = (VIDEO_WIDTH - box_w) // 2
        y0 = int(VIDEO_HEIGHT * SAFE_TOP_PILL_Y_PCT)
        draw.rounded_rectangle([x0, y0, x0 + box_w, y0 + box_h], radius=24, fill=pill_bg, outline=pill_border, width=3)
        ty = y0 + pad_y - 2
        for ln in top_lines:
            lw = draw.textbbox((0, 0), ln, font=font_black)[2]
            draw.text(((VIDEO_WIDTH - lw) // 2, ty), ln, font=font_black, fill=pill_fg)
            ty += line_h

    # 2. Subtitle Box + Optional Cart Hint — KHÓA CỨNG ĐÁY <= 71% (1363 px)
    max_bottom_y = int(VIDEO_HEIGHT * SAFE_SUBTITLE_MAX_Y_PCT)  # 1363 px
    current_bottom = max_bottom_y

    if scene.show_cart_hint and scene.cart_hint_text.strip():
        hint_text = scene.cart_hint_text.strip()
        hb = draw.textbbox((0, 0), hint_text, font=font_chip)
        hw = (hb[2] - hb[0]) + 40
        hh = 50
        hx0 = left_x
        hy0 = current_bottom - hh
        draw.rounded_rectangle(
            [hx0, hy0, min(right_limit_x, hx0 + hw), current_bottom],
            radius=18,
            fill=(245, 158, 11, 242),
            outline=(255, 255, 255, 120),
            width=2,
        )
        draw.text((hx0 + 20, hy0 + 8), hint_text, font=font_chip, fill=(11, 15, 25, 255))
        current_bottom = hy0 - 12

    sub_lines = _wrap_text(draw, scene.subtitle_text.strip(), font_sub, safe_content_w - 48)[:2]
    if sub_lines:
        sub_line_h = 54
        pad_x, pad_y = 26, 18
        sub_h = len(sub_lines) * sub_line_h + pad_y * 2 - 6
        sy0 = current_bottom - sub_h
        draw.rounded_rectangle(
            [left_x, sy0, right_limit_x, current_bottom],
            radius=20,
            fill=(10, 13, 20, 218),
            outline=(250, 204, 21, 135),
            width=2,
        )
        ty = sy0 + pad_y - 2
        for idx, ln in enumerate(sub_lines):
            color = (250, 204, 21, 255) if idx == len(sub_lines) - 1 else (255, 255, 255, 255)
            draw.text((left_x + pad_x, ty), ln, font=font_sub, fill=color)
            ty += sub_line_h

        # Nhãn nhỏ tiến độ cảnh ngay trên hộp phụ đề (trái)
        step_label = f"Cảnh {scene.scene_index}/{total_scenes}"
        sb = draw.textbbox((0, 0), step_label, font=font_chip)
        sw = (sb[2] - sb[0]) + 30
        sh = 40
        draw.rounded_rectangle(
            [left_x, sy0 - sh - 10, left_x + sw, sy0 - 10],
            radius=14,
            fill=(15, 23, 42, 225),
            outline=(74, 222, 128, 210),
            width=2,
        )
        draw.text((left_x + 15, sy0 - sh - 5), step_label, font=font_chip, fill=(74, 222, 128, 255))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png, format="PNG")
    return out_png


def _prepare_storyboard_base_image(
    job_dir: Path,
    manifest: AffiliateJobManifest,
    scene: ScenePlan,
    out_img: Path,
) -> Path:
    """Tạo ảnh nền 1080x1920 cho chế độ Preview Storyboard từ Keyframe / Ảnh Model / Ảnh Sản phẩm."""
    candidates: list[Path] = []
    if scene.keyframe_filename:
        candidates.append(job_dir / scene.keyframe_filename)
    if scene.scene_index in (1, 4) and manifest.model_image:
        candidates.append(job_dir / manifest.model_image)
    candidates.append(job_dir / manifest.product_image)
    if manifest.model_image:
        candidates.append(job_dir / manifest.model_image)

    src_path = next((p for p in candidates if p.exists() and p.is_file()), None)
    canvas = Image.new("RGB", (VIDEO_WIDTH, VIDEO_HEIGHT), (12, 16, 26))

    if src_path is not None:
        with Image.open(src_path) as raw:
            im = raw.convert("RGB")
            # Nền mờ phủ kín
            bg = im.resize((VIDEO_WIDTH, VIDEO_HEIGHT), Image.Resampling.LANCZOS)
            # Làm tối nhẹ nền để ảnh chính nổi bật
            bg = Image.blend(bg, Image.new("RGB", (VIDEO_WIDTH, VIDEO_HEIGHT), (8, 12, 20)), 0.72)
            canvas.paste(bg, (0, 0))

            # Ảnh chính căn gọn trong vùng sân khấu y=20%..60%
            stage_w = int(VIDEO_WIDTH * 0.86)
            stage_h = int(VIDEO_HEIGHT * 0.44)
            im.thumbnail((stage_w, stage_h), Image.Resampling.LANCZOS)
            px = (VIDEO_WIDTH - im.width) // 2
            py = int(VIDEO_HEIGHT * 0.21) + (stage_h - im.height) // 2
            canvas.paste(im, (px, py))

            # Nếu có cả 2 ảnh (SP + Model) ở Cảnh 2 hoặc 4 -> gắn PiP sản phẩm gọn góc phải-trên sân khấu
            if scene.scene_index in (2, 4) and manifest.model_image and src_path.resolve() == (job_dir / manifest.model_image).resolve():
                prod_p = job_dir / manifest.product_image
                if prod_p.exists():
                    with Image.open(prod_p) as pim:
                        pim_rgb = pim.convert("RGB")
                        pim_rgb.thumbnail((290, 290), Image.Resampling.LANCZOS)
                        canvas.paste(pim_rgb, (VIDEO_WIDTH - pim_rgb.width - 180, int(VIDEO_HEIGHT * 0.44)))

    out_img.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_img, format="JPEG", quality=92)
    return out_img


def _render_single_scene(
    ffmpeg: str,
    *,
    video_source: Path | None,
    still_fallback: Path | None,
    overlay_png: Path,
    voice_audio: Path,
    target_duration: float,
    out_mp4: Path,
    broll_splice: Path | None = None,
) -> Path:
    """Render 1 cảnh 1080x1920 30fps có lớp phủ Safe Zone + giọng Việt khớp chính xác độ dài."""
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    dur_str = f"{target_duration:.3f}"

    if video_source is not None and video_source.exists():
        # Nếu có clip quay sản phẩm thật để xen vào nửa sau cảnh 3
        if broll_splice is not None and broll_splice.exists() and target_duration >= 5.0:
            part1_dur = max(2.2, target_duration - 3.0)
            part2_dur = target_duration - part1_dur
            filter_complex = (
                f"[0:v]scale={VIDEO_WIDTH}:{VIDEO_HEIGHT}:force_original_aspect_ratio=increase,"
                f"crop={VIDEO_WIDTH}:{VIDEO_HEIGHT},fps={VIDEO_FPS},trim=0:{part1_dur:.3f},setpts=PTS-STARTPTS[v0];"
                f"[3:v]scale={VIDEO_WIDTH}:{VIDEO_HEIGHT}:force_original_aspect_ratio=increase,"
                f"crop={VIDEO_WIDTH}:{VIDEO_HEIGHT},fps={VIDEO_FPS},trim=0:{part2_dur:.3f},setpts=PTS-STARTPTS[v1];"
                f"[v0][v1]concat=n=2:v=1:a=0[vcat];"
                f"[vcat][1:v]overlay=0:0:shortest=1,format=yuv420p[vout];"
                f"[2:a]apad=whole_dur={dur_str},atrim=0:{dur_str},asetpts=PTS-STARTPTS[aout]"
            )
            cmd = [
                ffmpeg, "-y",
                "-stream_loop", "-1", "-i", str(video_source),
                "-loop", "1", "-i", str(overlay_png),
                "-i", str(voice_audio),
                "-stream_loop", "-1", "-i", str(broll_splice),
                "-filter_complex", filter_complex,
                "-map", "[vout]", "-map", "[aout]",
                "-t", dur_str,
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
                str(out_mp4),
            ]
        else:
            filter_complex = (
                f"[0:v]scale={VIDEO_WIDTH}:{VIDEO_HEIGHT}:force_original_aspect_ratio=increase,"
                f"crop={VIDEO_WIDTH}:{VIDEO_HEIGHT},fps={VIDEO_FPS},trim=0:{dur_str},setpts=PTS-STARTPTS[vbase];"
                f"[vbase][1:v]overlay=0:0:shortest=1,format=yuv420p[vout];"
                f"[2:a]apad=whole_dur={dur_str},atrim=0:{dur_str},asetpts=PTS-STARTPTS[aout]"
            )
            cmd = [
                ffmpeg, "-y",
                "-stream_loop", "-1", "-i", str(video_source),
                "-loop", "1", "-i", str(overlay_png),
                "-i", str(voice_audio),
                "-filter_complex", filter_complex,
                "-map", "[vout]", "-map", "[aout]",
                "-t", dur_str,
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
                str(out_mp4),
            ]
    else:
        assert still_fallback is not None and still_fallback.exists()
        frames = max(30, int(round(target_duration * VIDEO_FPS)))
        filter_complex = (
            f"[0:v]scale={VIDEO_WIDTH}:{VIDEO_HEIGHT},zoompan=z='min(zoom+0.0008,1.08)':"
            f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={VIDEO_WIDTH}x{VIDEO_HEIGHT}:fps={VIDEO_FPS}[vbase];"
            f"[vbase][1:v]overlay=0:0:shortest=1,format=yuv420p[vout];"
            f"[2:a]apad=whole_dur={dur_str},atrim=0:{dur_str},asetpts=PTS-STARTPTS[aout]"
        )
        cmd = [
            ffmpeg, "-y",
            "-i", str(still_fallback),
            "-loop", "1", "-i", str(overlay_png),
            "-i", str(voice_audio),
            "-filter_complex", filter_complex,
            "-map", "[vout]", "-map", "[aout]",
            "-t", dur_str,
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
            "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
            str(out_mp4),
        ]

    subprocess.run(cmd, capture_output=True, text=True, check=True)
    return out_mp4


def generate_qa_safezone_sheet(video_path: Path, out_sheet: Path) -> Path:
    """Trích xuất 3 mốc (00:02, 50%, cuối -1.5s) và vẽ đường kẻ Safe Zone 71% (Giỏ hàng) + 82% (Icon phải)."""
    ffmpeg = find_ffmpeg()
    dur = probe_duration_sec(video_path)
    timestamps = [
        min(2.0, max(0.2, dur * 0.08)),
        max(0.5, dur * 0.50),
        max(0.5, dur - 1.5),
    ]
    labels = ["00:02 (Hook)", "50% (Body)", "Last 1.5s (CTA)"]
    work_frames = out_sheet.parent / "_qa_frames"
    work_frames.mkdir(parents=True, exist_ok=True)

    tiles: list[Image.Image] = []
    tile_w, tile_h = 360, 640
    font = ImageFont.truetype(str(get_font_path("bold")), 20)

    for idx, (ts, lbl) in enumerate(zip(timestamps, labels), start=1):
        frame_p = work_frames / f"qa_{idx}.png"
        subprocess.run(
            [ffmpeg, "-y", "-ss", f"{ts:.2f}", "-i", str(video_path), "-frames:v", "1", str(frame_p)],
            capture_output=True,
            text=True,
            check=True,
        )
        with Image.open(frame_p) as fim:
            tile = fim.convert("RGB").resize((tile_w, tile_h), Image.Resampling.LANCZOS)
            d = ImageDraw.Draw(tile)
            y_top = int(tile_h * 0.10)
            y_cart = int(tile_h * SAFE_SUBTITLE_MAX_Y_PCT)
            x_right = int(tile_w * (1.0 - SAFE_RIGHT_MARGIN_PCT))
            # Đường kẻ Safe Zone
            d.line([(0, y_top), (tile_w, y_top)], fill=(56, 189, 248), width=2)
            d.line([(0, y_cart), (tile_w, y_cart)], fill=(239, 68, 68), width=3)
            d.line([(x_right, 0), (x_right, tile_h)], fill=(250, 204, 21), width=2)
            d.rectangle([6, 6, tile_w - 6, 36], fill=(10, 13, 20))
            d.text((12, 10), f"{lbl} · Safe<=71%", fill=(255, 255, 255), font=font)
            d.rectangle([6, y_cart + 6, tile_w - 6, y_cart + 34], fill=(153, 27, 27))
            d.text((12, y_cart + 8), "VUNG GIO HANG TIKTOK SHOP (72-100%)", fill=(255, 255, 255), font=font)
            tiles.append(tile)

    sheet = Image.new("RGB", (tile_w * 3 + 24, tile_h + 16), (15, 23, 42))
    for i, t in enumerate(tiles):
        sheet.paste(t, (6 + i * (tile_w + 6), 8))
    sheet.save(out_sheet, format="PNG")
    return out_sheet


def probe_video_summary(video_path: Path) -> dict[str, Any]:
    ffprobe = find_ffprobe()
    proc = subprocess.run(
        [ffprobe, "-v", "quiet", "-print_format", "json", "-show_streams", "-show_format", str(video_path)],
        capture_output=True,
        text=True,
        check=True,
    )
    info = json.loads(proc.stdout)
    v_stream = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    a_stream = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), {})
    return {
        "width": int(v_stream.get("width", 0)),
        "height": int(v_stream.get("height", 0)),
        "video_codec": v_stream.get("codec_name"),
        "audio_codec": a_stream.get("codec_name"),
        "duration_sec": round(float(info.get("format", {}).get("duration", 0.0)), 2),
        "size_mb": round(video_path.stat().st_size / (1024 * 1024), 2),
    }


def assemble_affiliate_video(
    job_dir: Path,
    manifest: AffiliateJobManifest,
    *,
    preview_mode: bool = False,
) -> tuple[Path, Path, dict[str, Any]]:
    """
    Lắp ráp trọn vẹn video Affiliate 1080x1920 30fps (-14 LUFS, Safe Zone <= 71%, 0 frame đen).
    - Nếu tất cả/một số cảnh đã có clip từ Google Flow -> dùng trực tiếp clip Google Flow.
    - Cảnh nào chưa có clip (hoặc preview_mode=True) -> tự tạo nền Ken Burns từ ảnh keyframe/SP/Model.
    """
    ffmpeg = find_ffmpeg()
    work_dir = job_dir / "_work"
    work_dir.mkdir(parents=True, exist_ok=True)

    scene_mp4s: list[Path] = []
    used_flow_clips = 0

    for sc in manifest.scenes:
        vo_path = work_dir / f"vo_scene_{sc.scene_index:02d}.mp3"
        _, vo_dur = synthesize_voiceover(
            sc.voiceover_vi,
            vo_path,
            voice=manifest.input.voice,
            rate=manifest.input.voice_rate,
        )
        # Giữ độ dài khớp hoàn toàn giọng đọc + 0.45s thở tự nhiên (không cắt hụt chữ, không để dư đen)
        target_dur = max(4.2, vo_dur + 0.45)

        overlay_png = work_dir / f"overlay_scene_{sc.scene_index:02d}.png"
        render_scene_overlay_png(
            sc,
            overlay_png,
            blueprint=manifest.input.blueprint,
            total_scenes=len(manifest.scenes),
        )

        clip_src = (job_dir / sc.clip_filename) if (not preview_mode and sc.clip_filename) else None
        if clip_src is not None and clip_src.exists():
            used_flow_clips += 1
            still_fallback = None
        else:
            clip_src = None
            still_fallback = _prepare_storyboard_base_image(
                job_dir, manifest, sc, work_dir / f"still_scene_{sc.scene_index:02d}.jpg"
            )

        broll_splice = None
        if sc.scene_index == 3 and manifest.real_broll_clip and not preview_mode:
            candidate_broll = job_dir / manifest.real_broll_clip
            if candidate_broll.exists():
                broll_splice = candidate_broll

        out_scene = work_dir / f"scene_{sc.scene_index:02d}.mp4"
        _render_single_scene(
            ffmpeg,
            video_source=clip_src,
            still_fallback=still_fallback,
            overlay_png=overlay_png,
            voice_audio=vo_path,
            target_duration=target_dur,
            out_mp4=out_scene,
            broll_splice=broll_splice,
        )
        scene_mp4s.append(out_scene)

    # Nối tất cả các cảnh + trộn nhạc nền sạch (nếu có) + chuẩn hóa -14 LUFS
    out_filename = "preview_storyboard_9x16.mp4" if preview_mode else "final_affiliate_9x16.mp4"
    final_video = job_dir / out_filename

    concat_inputs: list[str] = []
    concat_streams = []
    for i, sp in enumerate(scene_mp4s):
        concat_inputs.extend(["-i", str(sp)])
        concat_streams.append(f"[{i}:v][{i}:a]")

    bgm_path = (job_dir / manifest.bgm_audio) if manifest.bgm_audio else None
    has_bgm = bgm_path is not None and bgm_path.exists()

    if has_bgm:
        bgm_idx = len(scene_mp4s)
        concat_inputs.extend(["-stream_loop", "-1", "-i", str(bgm_path)])
        fc = (
            f"{''.join(concat_streams)}concat=n={len(scene_mp4s)}:v=1:a=1[vraw][avoice];"
            f"[{bgm_idx}:a]volume=-25dB[abgm];"
            f"[avoice][abgm]amix=inputs=2:duration=first:dropout_transition=2,"
            f"loudnorm=I=-14:TP=-1.5:LRA=11[aout]"
        )
    else:
        fc = (
            f"{''.join(concat_streams)}concat=n={len(scene_mp4s)}:v=1:a=1[vraw][avoice];"
            f"[avoice]loudnorm=I=-14:TP=-1.5:LRA=11[aout]"
        )

    cmd = [
        ffmpeg, "-y",
        *concat_inputs,
        "-filter_complex", fc,
        "-map", "[vraw]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
        "-movflags", "+faststart",
        str(final_video),
    ]
    subprocess.run(cmd, capture_output=True, text=True, check=True)

    qa_sheet = generate_qa_safezone_sheet(final_video, job_dir / "qa_safezone_sheet.png")
    meta = probe_video_summary(final_video)
    meta["used_flow_clips"] = used_flow_clips
    meta["total_scenes"] = len(manifest.scenes)
    meta["mode"] = "preview_storyboard" if preview_mode else ("full_flow_clips" if used_flow_clips == len(manifest.scenes) else "hybrid_clips")
    return final_video, qa_sheet, meta
