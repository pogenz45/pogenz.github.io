from __future__ import annotations

import json
import shutil
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

from .audio_engine import MixedAudioPackage, build_episode_audio
from .auditor import audit_episode
from .config import (
    COVER_FLASH_FRAMES,
    OUTPUT_ROOT,
    REMOTION_JOBS_DIR,
    REMOTION_STUDIO_DIR,
    VIDEO_FPS,
    find_ffmpeg,
    find_ffprobe,
    find_remotion_chrome,
    find_remotion_cli,
)
from .schemas import AuditReport, DarkFinanceEpisode


def _run_remotion_with_retry(cmd: list[str], cwd: Path, retries: int = 2) -> None:
    """Run Remotion CLI with transient Windows socket/devtools retry backoff."""
    for attempt in range(retries + 1):
        try:
            subprocess.run(cmd, cwd=str(cwd), check=True)
            return
        except subprocess.CalledProcessError:
            if attempt >= retries:
                raise
            time.sleep(3.0 * (attempt + 1))


def load_episode_json(path: Path) -> DarkFinanceEpisode:
    data = json.loads(path.read_text(encoding="utf-8"))
    return DarkFinanceEpisode.model_validate(data)


def probe_video(mp4_path: Path) -> dict[str, Any]:
    cmd = [
        find_ffprobe(),
        "-v",
        "error",
        "-print_format",
        "json",
        "-show_format",
        "-show_streams",
        str(mp4_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    raw = json.loads(res.stdout)
    streams = raw.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), {})
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), {})
    fmt = raw.get("format", {})
    return {
        "width": int(v_stream.get("width", 0)),
        "height": int(v_stream.get("height", 0)),
        "video_codec": v_stream.get("codec_name"),
        "audio_codec": a_stream.get("codec_name"),
        "duration_sec": round(float(fmt.get("duration", 0.0)), 2),
        "size_mb": round(int(fmt.get("size", 0)) / (1024 * 1024), 2),
    }


def _build_remotion_props(
    episode: DarkFinanceEpisode,
    audio_pkg: MixedAudioPackage,
    audio_rel_path: str,
    preview_sec: float | None = None,
) -> dict[str, Any]:
    width, height = (1080, 1920) if episode.aspect_ratio == "9:16" else (1920, 1080)
    total_frames = audio_pkg.total_frames
    if preview_sec and preview_sec > 0:
        total_frames = min(total_frames, max(VIDEO_FPS * 4, int(round(preview_sec * VIDEO_FPS))))

    scenes_payload = []
    for scene, timing in zip(episode.scenes, audio_pkg.scene_timings):
        scenes_payload.append(
            {
                "id": scene.id,
                "headlineLine1": scene.headline_line1,
                "headlineLine2": scene.headline_line2,
                "accentColor": scene.accent_color,
                "visualType": scene.visual_type,
                "mascotPose": scene.mascot_pose,
                "mascotSide": scene.mascot_side,
                "calloutValue": scene.callout_value,
                "calloutSub": scene.callout_sub,
                "startFrame": timing.start_frame,
                "durationFrames": timing.duration_frames,
                "layoutMode": scene.layout_mode,
                "cameraMotion": scene.camera_motion,
                "transitionIn": scene.transition_in,
                "customSceneKey": scene.custom_scene_key or "",
                "subBeats": [
                    {
                        "triggerFrame": sb.trigger_frame,
                        "action": sb.action,
                        "label": sb.label,
                    }
                    for sb in timing.resolved_sub_beats
                ],
                "voiceEnvelope": timing.voice_envelope,
            }
        )

    return {
        "episodeId": episode.episode_id,
        "title": episode.title,
        "aspectRatio": episode.aspect_ratio,
        "width": width,
        "height": height,
        "fps": VIDEO_FPS,
        "totalFrames": total_frames,
        "coverFlashFrames": COVER_FLASH_FRAMES,
        "accentColor": episode.accent_color,
        "sourceLabel": episode.source_label,
        "brandLabel": episode.brand_label,
        "episodeBadge": episode.episode_badge or "",
        "audioFile": audio_rel_path,
        "cover": {
            "line1": episode.cover.line1,
            "line2": episode.cover.line2,
            "visualType": episode.cover.visual_type,
            "highlightBadge": episode.cover.highlight_badge,
            "accentColor": episode.cover.accent_color,
        },
        "scenes": scenes_payload,
    }


def generate_qa_contact_sheet(
    mp4_path: Path,
    cover_png: Path,
    out_sheet: Path,
    sample_times: list[float],
    work_dir: Path,
) -> Path:
    """Extract 5 key frames from rendered MP4 + cover_poster.png into a 3x2 visual QA grid."""
    ffmpeg = find_ffmpeg()
    frames_dir = work_dir / "qa_frames"
    frames_dir.mkdir(parents=True, exist_ok=True)

    panels: list[tuple[str, Image.Image]] = []
    if cover_png.exists():
        panels.append(("COVER POSTER", Image.open(cover_png).convert("RGB")))

    for idx, ts in enumerate(sample_times[:8]):
        frame_file = frames_dir / f"frame_{idx:02d}.png"
        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-ss",
                f"{max(0.0, ts):.2f}",
                "-i",
                str(mp4_path),
                "-frames:v",
                "1",
                str(frame_file),
            ],
            check=True,
            capture_output=True,
        )
        if frame_file.exists():
            panels.append((f"t={ts:.1f}s", Image.open(frame_file).convert("RGB")))

    if not panels:
        return out_sheet

    cell_w = 360
    sample_img = panels[0][1]
    cell_h = int(round(cell_w * (sample_img.height / max(1, sample_img.width))))
    pad = 16
    cols = 3
    rows = (len(panels) + cols - 1) // cols

    sheet = Image.new("RGB", (cols * cell_w + (cols + 1) * pad, rows * (cell_h + 28) + (rows + 1) * pad), (10, 14, 24))
    draw = ImageDraw.Draw(sheet)

    for idx, (label, img) in enumerate(panels):
        r = idx // cols
        c = idx % cols
        x = pad + c * (cell_w + pad)
        y = pad + r * (cell_h + 28 + pad)
        resized = img.resize((cell_w, cell_h), Image.Resampling.LANCZOS)
        sheet.paste(resized, (x, y + 24))
        draw.text((x + 6, y + 4), label, fill=(245, 184, 0))
        # Subtle Safe Zone visual markers (right 18% and bottom 25% dashed hint)
        if label != "COVER POSTER" and sample_img.height > sample_img.width:
            safe_bottom_y = y + 24 + int(cell_h * 0.75)
            safe_right_x = x + int(cell_w * 0.82)
            draw.line([(x, safe_bottom_y), (x + cell_w, safe_bottom_y)], fill=(70, 90, 120), width=1)
            draw.line([(safe_right_x, y + 24), (safe_right_x, y + 24 + cell_h)], fill=(70, 90, 120), width=1)

    sheet.save(out_sheet)
    return out_sheet


def _write_script_markdown(episode: DarkFinanceEpisode, audit: AuditReport, out_md: Path) -> None:
    lines = [
        f"# {episode.title}",
        "",
        f"- **Episode ID:** `{episode.episode_id}` · **Trụ cột:** `{episode.pillar_label}` · **Playlist:** `{episode.playlist}`",
        f"- **Khung hình:** `{episode.aspect_ratio}` · **Giọng đọc:** `{episode.voice}` (`{episode.voice_rate}`) · **Rubric:** **`{audit.total_score}/100`** (`passed={audit.passed}`)",
        f"- **Ảnh bìa Quote-Border:** `“{episode.cover.line1} / {episode.cover.line2}”` (`{episode.cover.highlight_badge}`)",
        "",
        "## Kịch bản từng cảnh",
        "| Cảnh | Tiêu đề động (2 dòng) | Hình ảnh SVG & Mascot | Lời thoại |",
        "|---|---|---|---|",
    ]
    for s in episode.scenes:
        lines.append(
            f"| `{s.id}` | **{s.headline_line1}** / *{s.headline_line2}* (`{s.accent_color}`) | `{s.visual_type}` · `{s.mascot_pose}` (`{s.callout_value}`) | {s.narration} |"
        )
    lines.extend(
        [
            "",
            "## Caption, Hashtag & Phễu Bình luận 24h",
            f"- **Caption:** {episode.caption}",
            f"- **Hashtags:** `{' '.join(episode.hashtags)}`",
            f"- **Bình luận ghim (đăng ngay phút 1):** {episode.pinned_comment}",
            f"- **Gợi ý Tập 2 / Reply Comment:** {episode.followup_part2_hook}",
        ]
    )
    out_md.write_text("\n".join(lines), encoding="utf-8")


def render_episode(
    episode: DarkFinanceEpisode,
    output_dir: Path | None = None,
    preview_sec: float | None = None,
    external_voice_wav: Path | None = None,
    cover_only: bool = False,
    allow_low_score: bool = False,
) -> dict[str, Any]:
    """End-to-end QA -> Edge TTS + Ambient BGM (-14 LUFS) -> Remotion v4 Render -> QA Sheet."""
    audit = audit_episode(episode)
    if not audit.passed and not allow_low_score:
        raise ValueError(
            f"Episode '{episode.episode_id}' failed QA Gate ({audit.total_score}/100). "
            f"Fatal flaws: {audit.fatal_flaws}"
        )

    remotion_cli = find_remotion_cli()
    if not remotion_cli:
        raise FileNotFoundError(
            f"Remotion CLI not found. Run `npm install` inside {REMOTION_STUDIO_DIR}."
        )

    out_dir = output_dir or (OUTPUT_ROOT / episode.slug)
    out_dir.mkdir(parents=True, exist_ok=True)
    work_dir = out_dir / "_work"
    work_dir.mkdir(parents=True, exist_ok=True)

    # Save audit & markdown script immediately
    (out_dir / "rubric.json").write_text(audit.model_dump_json(indent=2), encoding="utf-8")
    _write_script_markdown(episode, audit, out_dir / "script.md")

    chrome_exe = find_remotion_chrome()
    browser_args = ["--browser-executable", str(chrome_exe)] if chrome_exe else []

    if cover_only:
        dummy_props = {
            "episodeId": episode.episode_id,
            "title": episode.title,
            "aspectRatio": episode.aspect_ratio,
            "width": 1080 if episode.aspect_ratio == "9:16" else 1920,
            "height": 1920 if episode.aspect_ratio == "9:16" else 1080,
            "fps": VIDEO_FPS,
            "totalFrames": 30,
            "coverFlashFrames": COVER_FLASH_FRAMES,
            "accentColor": episode.accent_color,
            "sourceLabel": episode.source_label,
            "brandLabel": episode.brand_label,
            "episodeBadge": episode.episode_badge or "",
            "audioFile": "",
            "cover": {
                "line1": episode.cover.line1,
                "line2": episode.cover.line2,
                "visualType": episode.cover.visual_type,
                "highlightBadge": episode.cover.highlight_badge,
                "accentColor": episode.cover.accent_color,
            },
            "scenes": [],
        }
        props_file = work_dir / "props.json"
        props_file.write_text(json.dumps(dummy_props, ensure_ascii=False, indent=2), encoding="utf-8")
        cover_png = out_dir / "cover_poster.png"
        subprocess.run(
            [
                str(remotion_cli),
                "still",
                "src/index.ts",
                "DarkFinanceCover",
                str(cover_png),
                f"--props={props_file}",
                *browser_args,
            ],
            cwd=str(REMOTION_STUDIO_DIR),
            check=True,
        )
        return {"output_dir": str(out_dir), "cover_poster": str(cover_png), "audit": audit.model_dump()}

    # 1. Build voice + dark piano BGM mixed to -14 LUFS
    audio_pkg = build_episode_audio(episode, work_dir=work_dir, external_voice_wav=external_voice_wav)

    # Stage compact 192kbps MP3 audio into Remotion public/jobs/<slug>/ (10x faster bundling than WAV)
    job_dir = REMOTION_JOBS_DIR / episode.slug
    job_dir.mkdir(parents=True, exist_ok=True)
    staged_audio = job_dir / "audio.mp3"
    subprocess.run(
        [
            find_ffmpeg(),
            "-y",
            "-i",
            str(audio_pkg.mixed_wav),
            "-c:a",
            "libmp3lame",
            "-b:a",
            "192k",
            str(staged_audio),
        ],
        check=True,
        capture_output=True,
    )
    audio_rel_path = f"jobs/{episode.slug}/audio.mp3"

    props = _build_remotion_props(episode, audio_pkg, audio_rel_path, preview_sec=preview_sec)
    props_file = work_dir / "props.json"
    props_file.write_text(json.dumps(props, ensure_ascii=False, indent=2), encoding="utf-8")

    cover_png = out_dir / "cover_poster.png"
    mp4_name = "preview.mp4" if preview_sec else f"{episode.slug}.mp4"
    mp4_path = out_dir / mp4_name

    try:
        # 2. Render Cover Poster PNG
        _run_remotion_with_retry(
            [
                str(remotion_cli),
                "still",
                "src/index.ts",
                "DarkFinanceCover",
                str(cover_png),
                f"--props={props_file}",
                *browser_args,
            ],
            cwd=REMOTION_STUDIO_DIR,
        )

        # 3. Render MP4 via Remotion v4 (--concurrency=2 prevents Windows ephemeral port exhaustion)
        _run_remotion_with_retry(
            [
                str(remotion_cli),
                "render",
                "src/index.ts",
                "DarkFinanceVideo",
                str(mp4_path),
                f"--props={props_file}",
                "--codec=h264",
                "--audio-codec=aac",
                "--pixel-format=yuv420p",
                "--crf=18",
                "--concurrency=2",
                *browser_args,
            ],
            cwd=REMOTION_STUDIO_DIR,
        )
    finally:
        # Clean up staged audio inside remotion_studio/public/jobs
        shutil.rmtree(job_dir, ignore_errors=True)

    # 4. Probe MP4 & build 9-panel (3x3) QA contact sheet spanning all scenes + climaxes
    probe = probe_video(mp4_path)
    dur = probe["duration_sec"]
    sample_times: list[float] = []
    for st in audio_pkg.scene_timings:
        mid_t = (st.start_frame + st.duration_frames * 0.58) / VIDEO_FPS
        if 0.3 < mid_t < dur - 0.3:
            sample_times.append(mid_t)
    # Add final CTA climax moment so 7-scene episodes show Cover + all 7 scenes + final poll
    if len(sample_times) < 8 and audio_pkg.scene_timings:
        last_st = audio_pkg.scene_timings[-1]
        end_t = min(dur - 0.4, (last_st.start_frame + last_st.duration_frames * 0.85) / VIDEO_FPS)
        if end_t > 0.5:
            sample_times.append(end_t)
    if len(sample_times) > 8:
        step = (len(sample_times) - 1) / 7.0
        sample_times = [sample_times[int(round(i * step))] for i in range(8)]
    elif not sample_times:
        sample_times = [0.5, dur * 0.25, dur * 0.5, dur * 0.75, max(0.5, dur - 1.0)]

    qa_sheet = generate_qa_contact_sheet(
        mp4_path=mp4_path,
        cover_png=cover_png,
        out_sheet=out_dir / "qa_contact_sheet.png",
        sample_times=sample_times,
        work_dir=work_dir,
    )

    manifest = {
        "episode_id": episode.episode_id,
        "slug": episode.slug,
        "brand": episode.brand_label,
        "pillar": episode.pillar,
        "playlist": episode.playlist,
        "title": episode.title,
        "caption": f"{episode.caption} {' '.join(episode.hashtags)}",
        "hashtags": episode.hashtags,
        "pinned_comment": episode.pinned_comment,
        "followup_part2_hook": episode.followup_part2_hook,
        "video_path": str(mp4_path),
        "cover_poster_path": str(cover_png),
        "qa_contact_sheet_path": str(qa_sheet),
        "video_cover_timestamp_ms": 60,
        "ffprobe": probe,
        "rubric_score": audit.total_score,
        "rubric_passed": audit.passed,
        "rendered_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    (out_dir / "publish_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return manifest
