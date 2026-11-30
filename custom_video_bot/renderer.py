from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from custom_video_bot.builder import build_video_script_from_brief
from custom_video_bot.config import CUSTOM_OUTPUT_ROOT, PROJECT_ROOT, REMOTION_DIR
from custom_video_bot.schemas import CustomVideoBrief
from emulator_bot.config import (
    VIDEO_FPS,
    find_ffmpeg,
    find_publisher_python,
    is_remotion_ready,
)
from emulator_bot.remotion_bridge import (
    BUFFER_FRAMES,
    OUTRO_HOLD_FRAMES,
    _build_scene_cues_frames,
    _build_scene_reveals,
    capture_release_screenshot,
    fetch_owner_avatar,
)
from emulator_bot.schemas import RenderResult, VideoScript
from emulator_bot.tts import synthesize_all_beats
from emulator_bot.video_gen import (
    _slugify,
    probe_video_ffprobe,
    render_tiktok_video,
    write_script_markdown,
)


def write_custom_publish_manifest(
    brief: CustomVideoBrief,
    script: VideoScript,
    video_path: Path,
    out_manifest_path: Path,
) -> Path:
    """Xuất `publish_manifest.json` chuẩn 100% cho `uploader_bot` và `publisher/`."""
    tz = ZoneInfo("Asia/Ho_Chi_Minh")
    now_local = datetime.now(tz)
    sched_1 = (now_local + timedelta(hours=3)).replace(minute=0, second=0, microsecond=0)
    sched_2 = sched_1 + timedelta(minutes=90)

    # YouTube Data API v3 cấm ký tự '<' và '>' trong snippet.title / snippet.description (HTTP 400 invalidDescription)
    safe_yt_title = script.youtube_title.replace("->", "→").replace(">", "›").replace("<", "‹")[:100]
    safe_yt_desc = script.youtube_description.replace("->", "→").replace(">", "›").replace("<", "‹")

    manifest = {
        "video_path": str(video_path.resolve()),
        "title": safe_yt_title,
        "description": safe_yt_desc,
        "caption": script.tiktok_caption,
        "hashtags": script.hashtags,
        "tags": list(dict.fromkeys(script.hashtags + ["shorts"])),
        "scheduled_at": sched_1.strftime("%Y-%m-%dT%H:%M:%S"),
        "timezone": "Asia/Ho_Chi_Minh",
        "is_ai_generated": brief.is_ai_generated,
        "normalize_video": False,
        "target_channels": list(brief.target_channels) or ["yt_main", "tiktok_1"],
        "channel_overrides": {
            "tiktok_1": {
                "caption": script.tiktok_caption,
                "hashtags": script.hashtags,
                "scheduled_at": sched_1.strftime("%Y-%m-%dT%H:%M:%S"),
            },
            "tiktok_2": {
                "caption": f"{brief.hook_top_pill}: {brief.hook_bottom_pill}",
                "hashtags": script.hashtags,
                "scheduled_at": sched_2.strftime("%Y-%m-%dT%H:%M:%S"),
            },
        },
    }
    out_manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return out_manifest_path


def _stage_local_or_remote_image(
    local_path_str: str | None,
    dest_file: Path,
    fallback_fn=None,
) -> bool:
    if local_path_str:
        src = Path(local_path_str)
        if not src.is_absolute():
            src = PROJECT_ROOT / src
        if src.exists() and src.is_file():
            dest_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest_file)
            return True
    if fallback_fn is not None:
        return bool(fallback_fn(dest_file))
    return False


def render_custom_remotion(
    brief: CustomVideoBrief,
    script: VideoScript,
    *,
    output_root: Path = CUSTOM_OUTPUT_ROOT,
) -> RenderResult:
    """Render video tùy chỉnh bằng Remotion v4 Motion Graphics (30fps + Be Vietnam Pro + 5 SFX + loudnorm -14 LUFS)."""
    if not is_remotion_ready():
        raise RuntimeError(f"Remotion chưa sẵn sàng tại {REMOTION_DIR}.")

    ffmpeg_bin = find_ffmpeg()
    slug = _slugify(brief.slug)
    out_dir = output_root / slug
    work_dir = out_dir / "_work"
    work_dir.mkdir(parents=True, exist_ok=True)

    # 1. Tạo giọng đọc tiếng Việt (auto: CIT Voice Studio 48kHz -> Edge TTS -> gTTS)
    beat_audios = synthesize_all_beats(
        script.beats,
        work_dir,
        provider=brief.tts_provider,
        voice=brief.voice,
        rate=brief.rate,
    )

    # 2. Đưa audio & ảnh local (hoặc ảnh từ URL nguồn nếu có) vào remotion_renderer/public/jobs/<slug>/
    job_rel_dir = f"jobs/custom_{slug}"
    job_pub_dir = REMOTION_DIR / "public" / "jobs" / f"custom_{slug}"
    if job_pub_dir.exists():
        shutil.rmtree(job_pub_dir, ignore_errors=True)
    job_pub_dir.mkdir(parents=True, exist_ok=True)

    owner_avatar_rel: str | None = None
    avatar_fallback = (
        (lambda d: fetch_owner_avatar(brief.source_url, d))
        if brief.source_url.startswith("http")
        else None
    )
    if _stage_local_or_remote_image(brief.avatar_image, job_pub_dir / "owner.png", avatar_fallback):
        owner_avatar_rel = f"{job_rel_dir}/owner.png"

    proof_shot_rel: str | None = None
    proof_fallback = (
        (lambda d: capture_release_screenshot(brief.source_url, d))
        if brief.source_url.startswith("http")
        else None
    )
    if _stage_local_or_remote_image(brief.proof_image, job_pub_dir / "release.png", proof_fallback):
        proof_shot_rel = f"{job_rel_dir}/release.png"

    # 3. Đóng gói props.json cho Remotion
    scenes_props: list[dict[str, Any]] = []
    total_frames = 0
    for idx, (beat, ba) in enumerate(zip(script.beats, beat_audios)):
        dest_audio = job_pub_dir / f"beat_{beat.beat_index:02d}{ba.audio_path.suffix}"
        shutil.copy2(ba.audio_path, dest_audio)
        speech_frames = max(30, math.ceil(ba.duration_sec * VIDEO_FPS))
        is_last = idx == len(script.beats) - 1
        dur_frames = speech_frames + BUFFER_FRAMES + (OUTRO_HOLD_FRAMES if is_last else 0)
        total_frames += dur_frames

        scene_item: dict[str, Any] = {
            "beatIndex": beat.beat_index,
            "label": beat.label,
            "cardStyle": beat.card_style,
            "bannerTop": beat.banner_top,
            "bannerBottom": beat.banner_bottom,
            "showBanner": beat.show_banner,
            "cardTitle": beat.card_title,
            "cardSubtitle": beat.card_subtitle,
            "calloutBadge": beat.callout_badge,
            "bullets": beat.bullets,
            "highlightIndex": beat.highlight_index,
            "redFlash": beat.red_flash,
            "narration": beat.narration,
            "audioFile": f"{job_rel_dir}/{dest_audio.name}",
            "speechFrames": speech_frames,
            "durationInFrames": dur_frames,
            "cues": _build_scene_cues_frames(beat, ba, speech_frames),
            "reveals": _build_scene_reveals(beat),
        }
        if beat.editorial:
            scene_item["editorial"] = beat.editorial
        scenes_props.append(scene_item)

    source_display = (
        brief.source_url.replace("https://", "").split("/tag/")[0]
        if brief.source_url
        else brief.source_label
    )
    props_payload: dict[str, Any] = {
        "uid": script.uid,
        "channelName": brief.channel_name,
        "sourceName": script.source_name,
        "version": script.version,
        "sourceUrl": script.source_url,
        "sourceDisplay": source_display,
        "fps": VIDEO_FPS,
        "totalDurationInFrames": total_frames,
        "visualTheme": script.visual_theme,
        "scenes": scenes_props,
    }
    if script.accent_color:
        props_payload["accentColor"] = script.accent_color
    if script.topic_pill:
        props_payload["topicPill"] = script.topic_pill
    if script.topic_icon:
        props_payload["topicIcon"] = script.topic_icon
    if script.cover_poster:
        props_payload["coverPoster"] = script.cover_poster
    if owner_avatar_rel:
        props_payload["ownerAvatarFile"] = owner_avatar_rel
    if proof_shot_rel:
        props_payload["releaseScreenshotFile"] = proof_shot_rel

    props_json = work_dir / "remotion_props.json"
    props_json.write_text(json.dumps(props_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    # 4. Render Remotion raw MP4 (+ optional 4-layer Cover Poster PNG [R-12])
    raw_mp4 = work_dir / f"{slug}_remotion_raw.mp4"
    npx_bin = shutil.which("npx.cmd") or shutil.which("npx") or "npx"
    render_cmd = [
        npx_bin,
        "remotion",
        "render",
        "src/index.ts",
        "EmulatorNewsVideo",
        str(raw_mp4.resolve()),
        f"--props={props_json.resolve()}",
        "--codec=h264",
        "--pixel-format=yuv420p",
        "--crf=19",
        "--audio-codec=aac",
        "--audio-bitrate=128k",
        "--log=error",
    ]
    cover_png_path: Path | None = None
    try:
        proc = subprocess.run(render_cmd, cwd=str(REMOTION_DIR), capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(
                f"Remotion render thất bại (exit={proc.returncode}):\n{proc.stderr[-1800:]}\n{proc.stdout[-800:]}"
            )
        if script.cover_poster:
            cover_props = dict(script.cover_poster)
            if proof_shot_rel and "releaseScreenshotFile" not in cover_props:
                cover_props["releaseScreenshotFile"] = proof_shot_rel
            cover_props_json = work_dir / "cover_poster_props.json"
            cover_props_json.write_text(json.dumps(cover_props, ensure_ascii=False, indent=2), encoding="utf-8")
            cover_png_path = out_dir / "cover_poster.png"
            still_cmd = [
                npx_bin,
                "remotion",
                "still",
                "src/index.ts",
                "EditorialCoverPoster",
                str(cover_png_path.resolve()),
                f"--props={cover_props_json.resolve()}",
                "--log=error",
            ]
            proc_still = subprocess.run(still_cmd, cwd=str(REMOTION_DIR), capture_output=True, text=True)
            if proc_still.returncode != 0:
                cover_png_path = None
    finally:
        shutil.rmtree(job_pub_dir, ignore_errors=True)

    # 5. FFmpeg loudnorm -14 LUFS + +faststart
    final_mp4 = out_dir / f"{slug}.mp4"
    norm_cmd = [
        str(ffmpeg_bin),
        "-y",
        "-i",
        str(raw_mp4.resolve()),
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        "-ar",
        "48000",
        "-af",
        "loudnorm=I=-14:TP=-1.5:LRA=11",
        "-movflags",
        "+faststart",
        str(final_mp4.resolve()),
    ]
    proc_norm = subprocess.run(norm_cmd, capture_output=True, text=True)
    if proc_norm.returncode != 0:
        raise RuntimeError(f"FFmpeg loudnorm thất bại:\n{proc_norm.stderr[-1200:]}")

    # 6. Trích xuất ảnh QA Safe Zone
    meta = probe_video_ffprobe(final_mp4)
    total_dur = float(meta["duration_seconds"])
    scene_starts_sec: list[float] = []
    acc_f = 0
    for sp in scenes_props:
        scene_starts_sec.append(acc_f / VIDEO_FPS)
        acc_f += sp["durationInFrames"]

    if script.visual_theme == "editorial":
        qa_targets = [
            (
                f"qa_frame_beat_{idx + 1:02d}_{sp['cardStyle']}.png",
                min(
                    total_dur - 0.5,
                    scene_starts_sec[idx] + (sp["speechFrames"] / VIDEO_FPS) * 0.65,
                ),
            )
            for idx, sp in enumerate(scenes_props)
        ]
    else:
        qa_targets = [
            ("qa_frame_00_thumb.png", 0.04),
            (
                "qa_frame_01_hook.png",
                min(total_dur - 1.0, (scenes_props[0]["speechFrames"] / VIDEO_FPS) * 0.55),
            ),
            (
                "qa_frame_02_interrupt.png",
                min(
                    total_dur - 1.0,
                    (scene_starts_sec[2] + (scenes_props[2]["speechFrames"] / VIDEO_FPS) * 0.65)
                    if len(scene_starts_sec) > 2
                    else total_dur * 0.48,
                ),
            ),
            ("qa_frame_03_cta.png", max(1.0, total_dur - 2.0)),
        ]
    qa_frames: list[str] = []
    if cover_png_path and cover_png_path.exists():
        qa_frames.append(str(cover_png_path))
    for fname, ts in qa_targets:
        qpath = work_dir / fname
        subprocess.run(
            [str(ffmpeg_bin), "-y", "-ss", f"{ts:.2f}", "-i", str(final_mp4), "-frames:v", "1", str(qpath)],
            check=True,
            capture_output=True,
            text=True,
        )
        qa_frames.append(str(qpath))

    # 7. Xuất brief.json, script.md, rubric.json, publish_manifest.json
    (out_dir / "brief.json").write_text(brief.model_dump_json(indent=2), encoding="utf-8")
    script_md = write_script_markdown(script, beat_audios, out_dir / "script.md")
    rubric_json = out_dir / "rubric.json"
    rubric_json.write_text(script.rubric.model_dump_json(indent=2), encoding="utf-8")
    manifest_json = write_custom_publish_manifest(brief, script, final_mp4, out_dir / "publish_manifest.json")

    return RenderResult(
        uid=script.uid,
        output_dir=str(out_dir),
        video_path=str(final_mp4),
        manifest_path=str(manifest_json),
        script_path=str(script_md),
        rubric_path=str(rubric_json),
        duration_seconds=meta["duration_seconds"],
        width=meta["width"],
        height=meta["height"],
        fps=meta["fps"],
        video_codec=meta["video_codec"],
        audio_codec=meta["audio_codec"],
        size_bytes=meta["size_bytes"],
        tts_engine=f"{beat_audios[0].engine} + Remotion v4" if beat_audios else "Remotion v4",
        sample_frames=qa_frames,
    )


def render_from_brief(
    brief: CustomVideoBrief,
    *,
    output_root: Path = CUSTOM_OUTPUT_ROOT,
    allow_low_rubric: bool = False,
) -> tuple[VideoScript, RenderResult]:
    """Dựng kịch bản, chấm Rubric >= 80/100 và render MP4 (tự chọn Remotion v4 hoặc Pillow+FFmpeg)."""
    script = build_video_script_from_brief(brief)
    if not script.rubric.passed and not allow_low_rubric:
        raise ValueError(
            f"Kịch bản chưa đạt chuẩn Rubric >= 80/100 hoặc có lỗi tử huyệt: "
            f"score={script.rubric.total_score}/100, fatal_errors={script.rubric.fatal_errors}, "
            f"anti_flop={script.rubric.anti_flop_checks}"
        )

    use_remotion = brief.renderer == "remotion" or (brief.renderer == "auto" and is_remotion_ready())
    if use_remotion:
        res = render_custom_remotion(brief, script, output_root=output_root)
    else:
        # Fallback sang Pillow + FFmpeg và ghi đè manifest theo đúng cấu hình brief
        script_for_pillow = script.model_copy(update={"uid": _slugify(brief.slug)})
        if allow_low_rubric and not script_for_pillow.rubric.passed:
            script_for_pillow.rubric = script_for_pillow.rubric.model_copy(update={"passed": True})
        res = render_tiktok_video(
            script_for_pillow,
            output_root=output_root,
            voice=brief.voice,
            rate=brief.rate,
        )
        out_dir = Path(res.output_dir)
        (out_dir / "brief.json").write_text(brief.model_dump_json(indent=2), encoding="utf-8")
        write_custom_publish_manifest(brief, script, Path(res.video_path), out_dir / "publish_manifest.json")

    return script, res


def trigger_uploader_bot(
    *,
    slug: str,
    watch_dir: Path = CUSTOM_OUTPUT_ROOT,
    live: bool = False,
    schedule_mode: str = "smart",
    privacy_override: str | None = None,
) -> str:
    """Gọi trực tiếp `uploader_bot` để kiểm duyệt & xếp lịch/đăng video vừa tạo."""
    py_exe = find_publisher_python()
    cmd = [
        str(py_exe),
        "-m",
        "uploader_bot.bot",
        "run-once",
        "--watch-dir",
        str(watch_dir.resolve()),
        "--slug",
        slug,
        "--schedule-mode",
        schedule_mode,
    ]
    if live:
        cmd.append("--live")
    if privacy_override:
        cmd.extend(["--privacy-override", privacy_override])

    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    proc = subprocess.run(
        cmd,
        cwd=str(PROJECT_ROOT),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=True,
    )
    return proc.stdout
