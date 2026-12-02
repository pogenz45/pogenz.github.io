from __future__ import annotations

import json
import math
import struct
import subprocess
import wave
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from emulator_bot.config import (
    DEFAULT_TTS_RATE,
    DEFAULT_TTS_VOICE,
    OUTPUT_ROOT,
    VIDEO_FPS,
    VIDEO_HEIGHT,
    VIDEO_WIDTH,
    find_ffmpeg,
    find_ffprobe,
)
from emulator_bot.schemas import RenderResult, VideoScript
from emulator_bot.subtitles import build_ass_subtitles
from emulator_bot.tts import BeatAudio, synthesize_all_beats
from emulator_bot.visuals import render_all_beats

BEAT_PAD_SEC = 0.24
XFADE_SEC = 0.22


def _slugify(raw: str) -> str:
    cleaned = "".join(ch.lower() if ch.isalnum() else "_" for ch in raw)
    while "__" in cleaned:
        cleaned = cleaned.replace("__", "_")
    return cleaned.strip("_")[:64] or "update_video"


def _write_ambient_and_chime_wav(
    out_wav: Path,
    total_duration: float,
    chime_starts: list[float],
    sample_rate: int = 48000,
) -> None:
    """Generate clean copyright-free subtle tech pad + soft beat chimes in pure Python."""
    total_samples = max(1, int(total_duration * sample_rate))
    # Precompute soft chime envelope offsets (in samples)
    chime_samples = [int(t * sample_rate) for t in chime_starts if 0.0 < t < total_duration - 0.3]
    chime_len = int(0.18 * sample_rate)

    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)

        chunk_size = 4096
        for start_i in range(0, total_samples, chunk_size):
            end_i = min(total_samples, start_i + chunk_size)
            frames = bytearray()
            for i in range(start_i, end_i):
                t = i / sample_rate
                # Very soft warm low ambient chord (A2=110Hz, E3=164.8Hz) at low volume
                pad = 0.018 * math.sin(2 * math.pi * 110.0 * t) + 0.010 * math.sin(2 * math.pi * 164.81 * t)
                pulse = 0.65 + 0.35 * math.sin(2 * math.pi * 1.6 * t)
                val = pad * pulse

                for cs in chime_samples:
                    dt_s = i - cs
                    if 0 <= dt_s < chime_len:
                        env = math.sin(math.pi * dt_s / chime_len) ** 1.5
                        val += 0.075 * env * math.sin(2 * math.pi * 880.0 * (dt_s / sample_rate))

                clamped = max(-0.95, min(0.95, val))
                frames.extend(struct.pack("<h", int(clamped * 32767)))
            wf.writeframes(bytes(frames))


def probe_video_ffprobe(video_path: Path) -> dict:
    """Inspect rendered MP4 streams and container format using ffprobe."""
    ffprobe_bin = find_ffprobe()
    cmd = [
        str(ffprobe_bin),
        "-v",
        "error",
        "-print_format",
        "json",
        "-show_format",
        "-show_streams",
        str(video_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
    data = json.loads(proc.stdout)
    streams = data.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), {})
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    fmt = data.get("format", {})

    fps_raw = v_stream.get("avg_frame_rate") or v_stream.get("r_frame_rate") or "30/1"
    if "/" in fps_raw:
        n, d = fps_raw.split("/", 1)
        fps = round(float(n) / float(d), 2) if float(d) else 0.0
    else:
        fps = round(float(fps_raw), 2)

    return {
        "duration_seconds": round(float(fmt.get("duration") or v_stream.get("duration") or 0.0), 2),
        "width": int(v_stream.get("width", 0)),
        "height": int(v_stream.get("height", 0)),
        "fps": fps,
        "video_codec": str(v_stream.get("codec_name", "")).lower(),
        "audio_codec": str(a_stream.get("codec_name", "")).lower() if a_stream else None,
        "size_bytes": video_path.stat().st_size,
    }


def write_script_markdown(script: VideoScript, beat_audios: list[BeatAudio], out_path: Path) -> Path:
    """Write human-readable 4-column storyboard script + Rubric audit."""
    lines = [
        f"# Kịch bản Video TikTok/Shorts — {script.source_name} ({script.version})",
        "",
        f"- **UID:** `{script.uid}`",
        f"- **Phễu:** `{script.funnel}` (`{script.template_name}`)",
        f"- **Nguồn xác minh:** {script.source_url}",
        f"- **Banner Hook 0–3s:** `{script.hook_top_pill}` / `{script.hook_bottom_pill}`",
        f"- **Caption TikTok:** {script.tiktok_caption}",
        f"- **Hashtag (4–5 thẻ sạch):** {' '.join('#' + h for h in script.hashtags)}",
        f"- **Rubric Score:** **{script.rubric.total_score}/100** (`passed={script.rubric.passed}`)",
        "",
        "## Bảng Kịch bản 4 Cột (Beat-by-Beat)",
        "",
        "| Mốc thời gian | Hình ảnh & Bố cục & Visual Anchor | Chữ trên màn hình (Banner / Phụ đề) | Lời thoại & Âm thanh / SFX |",
        "|---|---|---|---|",
    ]
    cursor = 0.0
    for idx, (beat, audio) in enumerate(zip(script.beats, beat_audios)):
        clip_dur = audio.duration_sec + BEAT_PAD_SEC
        end_t = cursor + clip_dur - (XFADE_SEC if idx < len(script.beats) - 1 else 0.0)
        ts = f"{int(cursor//60):02d}:{cursor%60:04.1f} – {int(end_t//60):02d}:{end_t%60:04.1f}"
        visual_col = f"[{beat.card_style}] {beat.card_title} · Callout: `{beat.callout_badge}`"
        if beat.red_flash:
            visual_col += " + Red Flash Accent"
        text_col = (
            f"Banner: `{beat.banner_top}` / `{beat.banner_bottom}`"
            if beat.show_banner
            else "Gỡ banner + Visual Comment Bubble CTA"
        )
        audio_col = f"{beat.narration} *(SFX: {beat.sfx_cue or 'voice'}, {audio.engine})*"
        lines.append(f"| {ts} | {visual_col} | {text_col} | {audio_col} |")
        cursor = end_t

    lines.extend(["", "## Bảng Tự Kiểm Duyệt Rubric 100 Điểm", "", "| Tiêu chí | Điểm | Ghi chú |", "|---|---:|---|"])
    for c in script.rubric.criteria:
        lines.append(f"| {c.name} | {c.score}/{c.max_score} | {c.notes} |")
    lines.append(f"| **Tổng** | **{script.rubric.total_score}/100** | Lỗi tử huyệt: {len(script.rubric.fatal_errors)} |")

    lines.extend(["", "## Kế hoạch Seeding 24h Đầu `[R-09]`"])
    for step in script.seeding_24h_plan:
        lines.append(f"- {step}")

    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out_path


def write_publish_manifest(
    script: VideoScript,
    video_path: Path,
    out_manifest_path: Path,
    *,
    thumbnail_path: Path | None = None,
    video_cover_timestamp_ms: int = 60,
) -> Path:
    """Create publish_manifest.json 100% compatible with publisher/src/models.py PublishRequest."""
    tz = ZoneInfo("Asia/Ho_Chi_Minh")
    now_local = datetime.now(tz)
    sched_1 = (now_local + timedelta(hours=3)).replace(minute=0, second=0, microsecond=0)
    sched_2 = sched_1 + timedelta(minutes=90)

    manifest = {
        "video_path": str(video_path.resolve()),
        "title": script.youtube_title,
        "description": script.youtube_description,
        "caption": script.tiktok_caption,
        "hashtags": script.hashtags,
        "tags": script.hashtags + ["shorts", "emulator"],
        "thumbnail_path": str(thumbnail_path.resolve()) if thumbnail_path and thumbnail_path.exists() else None,
        "video_cover_timestamp_ms": int(video_cover_timestamp_ms),
        "scheduled_at": sched_1.strftime("%Y-%m-%dT%H:%M:%S"),
        "timezone": "Asia/Ho_Chi_Minh",
        "is_ai_generated": True,
        "normalize_video": False,
        "target_channels": ["yt_main", "tiktok_1"],
        "channel_overrides": {
            "tiktok_1": {
                "caption": script.tiktok_caption,
                "hashtags": script.hashtags,
                "video_cover_timestamp_ms": int(video_cover_timestamp_ms),
                "scheduled_at": sched_1.strftime("%Y-%m-%dT%H:%M:%S"),
            },
            "tiktok_2": {
                "caption": f"{script.source_name}: {script.hook_bottom_pill}",
                "hashtags": script.hashtags,
                "video_cover_timestamp_ms": int(video_cover_timestamp_ms),
                "scheduled_at": sched_2.strftime("%Y-%m-%dT%H:%M:%S"),
            },
        },
    }
    out_manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return out_manifest_path


def render_tiktok_video(
    script: VideoScript,
    *,
    output_root: Path = OUTPUT_ROOT,
    voice: str = DEFAULT_TTS_VOICE,
    rate: str = DEFAULT_TTS_RATE,
) -> RenderResult:
    """Full end-to-end render: TTS -> PNG scenes -> FFmpeg xfade + red flash + ASS SafeZone -> MP4."""
    if not script.rubric.passed:
        raise ValueError(
            f"Kịch bản chưa đạt chuẩn xuất bản Rubric >= 80 hoặc dính lỗi tử huyệt: "
            f"{script.rubric.total_score}/100, errors={script.rubric.fatal_errors}"
        )

    ffmpeg_bin = find_ffmpeg()
    slug = _slugify(script.uid)
    out_dir = output_root / slug
    work_dir = out_dir / "_work"
    work_dir.mkdir(parents=True, exist_ok=True)

    # 1. Generate per-beat voiceover audio + timings
    beat_audios = synthesize_all_beats(script.beats, work_dir, voice=voice, rate=rate)

    # 2. Render PNG visual cards for each beat
    frame_paths = render_all_beats(script, work_dir)

    # 3. Generate burnt-in .ass subtitles synced to exact timeline
    ass_path = work_dir / "subtitles.ass"
    build_ass_subtitles(
        script.beats,
        beat_audios,
        ass_path,
        beat_pad_sec=BEAT_PAD_SEC,
        transition_overlap_sec=XFADE_SEC,
    )

    # 4. Build per-beat video clips (with smooth animated progress bar & optional red flash)
    clip_paths: list[Path] = []
    padded_audio_paths: list[Path] = []
    chime_starts: list[float] = []
    timeline_cursor = 0.0

    for idx, (beat, frame_png, ba) in enumerate(zip(script.beats, frame_paths, beat_audios)):
        clip_dur = ba.duration_sec + BEAT_PAD_SEC
        clip_mp4 = work_dir / f"clip_{beat.beat_index:02d}.mp4"
        padded_wav = work_dir / f"voice_{beat.beat_index:02d}.wav"

        # Pad audio at end so voiceover fits beat duration cleanly
        subprocess.run(
            [
                str(ffmpeg_bin),
                "-y",
                "-i",
                str(ba.audio_path),
                "-af",
                f"apad=pad_dur={BEAT_PAD_SEC:.3f}",
                "-t",
                f"{clip_dur:.3f}",
                "-ar",
                "48000",
                "-ac",
                "1",
                str(padded_wav),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        padded_audio_paths.append(padded_wav)

        # Animated progress sweep bar at y=1216 (just above progress numbers) + red flash on Pattern Interrupt
        vf_parts = [
            f"scale={VIDEO_WIDTH}:{VIDEO_HEIGHT}",
            f"drawbox=x=56:y=1214:w='max(12, min(812, 812*t/{clip_dur:.3f}))':h=6:color=0xEF4444@0.95:t=fill",
        ]
        if beat.red_flash:
            vf_parts.append("drawbox=x=0:y=0:w=iw:h=ih:color=0xDC2626@0.32:t=fill:enable='between(t,0,0.18)'")
        vf_str = ",".join(vf_parts)

        subprocess.run(
            [
                str(ffmpeg_bin),
                "-y",
                "-loop",
                "1",
                "-framerate",
                str(VIDEO_FPS),
                "-t",
                f"{clip_dur:.3f}",
                "-i",
                str(frame_png),
                "-vf",
                vf_str,
                "-c:v",
                "libx264",
                "-preset",
                "fast",
                "-crf",
                "19",
                "-pix_fmt",
                "yuv420p",
                "-r",
                str(VIDEO_FPS),
                str(clip_mp4),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        clip_paths.append(clip_mp4)
        if idx > 0:
            chime_starts.append(timeline_cursor)
        timeline_cursor += clip_dur - (XFADE_SEC if idx < len(script.beats) - 1 else 0.0)

    total_video_dur = timeline_cursor

    # 5. Chain xfade slideleft/fade transitions between clips + build voice timeline
    xfade_video = work_dir / "merged_no_sub.mp4"
    cmd_v = [str(ffmpeg_bin), "-y"]
    for cp in clip_paths:
        cmd_v.extend(["-i", str(cp)])

    if len(clip_paths) == 1:
        filter_v = "[0:v]null[vout]"
    else:
        filter_chains: list[str] = []
        offset = (beat_audios[0].duration_sec + BEAT_PAD_SEC) - XFADE_SEC
        prev_label = "0:v"
        for i in range(1, len(clip_paths)):
            out_label = f"v{i}" if i < len(clip_paths) - 1 else "vout"
            trans = "fade" if i == 2 else "slideleft"
            filter_chains.append(
                f"[{prev_label}][{i}:v]xfade=transition={trans}:duration={XFADE_SEC:.3f}:offset={offset:.3f}[{out_label}]"
            )
            prev_label = out_label
            if i < len(clip_paths) - 1:
                offset += (beat_audios[i].duration_sec + BEAT_PAD_SEC) - XFADE_SEC
        filter_v = ";".join(filter_chains)

    cmd_v.extend(
        [
            "-filter_complex",
            filter_v,
            "-map",
            "[vout]",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "19",
            "-pix_fmt",
            "yuv420p",
            "-r",
            str(VIDEO_FPS),
            str(xfade_video),
        ]
    )
    subprocess.run(cmd_v, check=True, capture_output=True, text=True)

    # 6. Align each beat's voiceover using adelay at exact beat start so subtitles & visuals stay 100% locked
    voice_mix_wav = work_dir / "voice_timeline.wav"
    cmd_a = [str(ffmpeg_bin), "-y"]
    for pw in padded_audio_paths:
        cmd_a.extend(["-i", str(pw)])
    a_filters: list[str] = []
    a_labels: list[str] = []
    cur_t = 0.0
    for idx, ba in enumerate(beat_audios):
        delay_ms = max(0, int(round(cur_t * 1000)))
        lbl = f"a{idx}"
        a_filters.append(f"[{idx}:a]adelay={delay_ms}|{delay_ms}[{lbl}]")
        a_labels.append(f"[{lbl}]")
        cur_t += (ba.duration_sec + BEAT_PAD_SEC) - (XFADE_SEC if idx < len(beat_audios) - 1 else 0.0)
    a_filters.append(f"{''.join(a_labels)}amix=inputs={len(beat_audios)}:duration=longest:normalize=0[aout]")
    cmd_a.extend(["-filter_complex", ";".join(a_filters), "-map", "[aout]", "-ar", "48000", "-ac", "1", str(voice_mix_wav)])
    subprocess.run(cmd_a, check=True, capture_output=True, text=True)

    # 7. Subtle ambient bed + chimes
    bed_wav = work_dir / "ambient_bed.wav"
    _write_ambient_and_chime_wav(bed_wav, total_video_dur, chime_starts)

    # 8. Final master render: burn .ass subtitles (cwd=work_dir avoids Windows colon escaping), mix audio + loudnorm -14 LUFS
    final_mp4 = out_dir / f"{slug}.mp4"
    final_cmd = [
        str(ffmpeg_bin),
        "-y",
        "-i",
        str(xfade_video.resolve()),
        "-i",
        str(voice_mix_wav.resolve()),
        "-i",
        str(bed_wav.resolve()),
        "-filter_complex",
        "[0:v]ass=subtitles.ass[vsub];[1:a]volume=1.0[va];[2:a]volume=0.55[vb];[va][vb]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[aout]",
        "-map",
        "[vsub]",
        "-map",
        "[aout]",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "20",
        "-pix_fmt",
        "yuv420p",
        "-r",
        str(VIDEO_FPS),
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        "-ar",
        "48000",
        "-movflags",
        "+faststart",
        "-shortest",
        str(final_mp4.resolve()),
    ]
    proc_final = subprocess.run(final_cmd, cwd=str(work_dir), capture_output=True, text=True)
    if proc_final.returncode != 0:
        raise RuntimeError(f"FFmpeg final master render thất bại:\n{proc_final.stderr[-1500:]}")

    # 9. Extract 3 QA preview frames from final MP4 for Safe Zone verification
    qa_frames: list[str] = []
    sample_times = [
        ("qa_frame_01_hook.png", 1.8),
        ("qa_frame_02_interrupt.png", min(max(5.0, total_video_dur * 0.45), total_video_dur - 4.0)),
        ("qa_frame_03_cta.png", max(2.0, total_video_dur - 2.5)),
    ]
    for fname, ts in sample_times:
        qpath = work_dir / fname
        subprocess.run(
            [str(ffmpeg_bin), "-y", "-ss", f"{ts:.2f}", "-i", str(final_mp4), "-frames:v", "1", str(qpath)],
            check=True,
            capture_output=True,
            text=True,
        )
        qa_frames.append(str(qpath))

    # 10. Save script.md, rubric.json, publish_manifest.json and ffprobe metadata
    script_md = write_script_markdown(script, beat_audios, out_dir / "script.md")
    rubric_json = out_dir / "rubric.json"
    rubric_json.write_text(script.rubric.model_dump_json(indent=2), encoding="utf-8")
    manifest_json = write_publish_manifest(script, final_mp4, out_dir / "publish_manifest.json")

    meta = probe_video_ffprobe(final_mp4)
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
        tts_engine=beat_audios[0].engine if beat_audios else "none",
        sample_frames=qa_frames,
    )
