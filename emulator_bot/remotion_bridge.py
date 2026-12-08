from __future__ import annotations

import json
import math
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import requests

from emulator_bot.bgm import synthesize_tech_bgm
from emulator_bot.config import (
    CHANNEL_NAME,
    DEFAULT_TTS_PROVIDER,
    DEFAULT_TTS_RATE,
    DEFAULT_TTS_VOICE,
    OUTPUT_ROOT,
    PROJECT_ROOT,
    REMOTION_DIR,
    VIDEO_FPS,
    find_ffmpeg,
    find_npx,
    find_remotion_chrome,
    is_remotion_ready,
)
from emulator_bot.schemas import RenderResult, StoryboardBeat, VideoScript
from emulator_bot.subtitles import split_narration_chunks
from emulator_bot.tts import BeatAudio, synthesize_all_beats
from emulator_bot.video_gen import (
    _slugify,
    probe_video_ffprobe,
    write_publish_manifest,
    write_script_markdown,
)

BUFFER_FRAMES = 6
OUTRO_HOLD_FRAMES = 8
EDITORIAL_MEDIA_DIR = PROJECT_ROOT / "training_data" / "emulator_news_bot" / "media"
BLOCKED_SCREENSHOT_HOSTS = ("starforgejo.dev", "git.ryujinx.app", "dolphin-emu.org")


def _find_local_editorial_media(slug: str, uid: str) -> Path | None:
    """Locate optional local real gameplay/app screenshot matching an editorial topic."""
    if not EDITORIAL_MEDIA_DIR.is_dir():
        return None
    topic_key = uid.split(":", 1)[-1].lower()
    slug_low = slug.lower()
    exts = (".png", ".jpg", ".jpeg", ".webp")
    for stem in (slug_low, topic_key):
        for ext in exts:
            cand = EDITORIAL_MEDIA_DIR / f"{stem}{ext}"
            if cand.is_file():
                return cand
    for f in sorted(EDITORIAL_MEDIA_DIR.iterdir()):
        if f.is_file() and f.suffix.lower() in exts:
            token = f.stem.lower()
            if len(token) >= 4 and (token in slug_low or token in topic_key):
                return f
    return None


def _speech_weight(chunk: str) -> int:
    digits = len(re.findall(r"\d", chunk))
    return len(chunk) + 5 * digits


def _build_scene_cues_frames(beat: StoryboardBeat, audio: BeatAudio, speech_frames: int) -> list[dict[str, Any]]:
    """Build exact frame-level subtitle cues inside a single scene (0..speech_frames)."""
    chunks = split_narration_chunks(beat.narration, max_words=6)
    if not chunks:
        return []

    # 1. Use Edge TTS WordBoundary timings when dense and accurate
    word_timings = audio.word_timings
    total_chunk_words = sum(len(c.split()) for c in chunks)
    if word_timings and len(word_timings) >= max(3, int(total_chunk_words * 0.6)):
        cues: list[dict[str, Any]] = []
        n_wt = len(word_timings)
        acc_words = 0
        for ci, chunk in enumerate(chunks):
            cw = len(chunk.split())
            start_pos = min(n_wt - 1, int(round((acc_words / max(1, total_chunk_words)) * n_wt)))
            acc_words += cw
            end_pos = min(n_wt - 1, max(start_pos, int(round((acc_words / max(1, total_chunk_words)) * n_wt)) - 1))

            start_f = max(0, int(round(word_timings[start_pos].start_sec * VIDEO_FPS)))
            if ci == len(chunks) - 1:
                end_f = max(start_f + 8, speech_frames)
            else:
                next_pos = min(n_wt - 1, end_pos + 1)
                end_f = max(start_f + 8, int(round(word_timings[next_pos].start_sec * VIDEO_FPS)) - 1)
            cues.append({"startFrame": start_f, "endFrame": end_f, "text": chunk})
        return cues

    # 2. Use CIT Voice Studio sentence cues if available (sub-split long sentences by digit weight)
    if audio.sentence_cues:
        cues = []
        for sc in audio.sentence_cues:
            sub_chunks = split_narration_chunks(sc.text, max_words=6)
            sub_total = sum(_speech_weight(s) for s in sub_chunks) or 1
            seg_start = sc.start_sec
            seg_dur = max(0.3, sc.end_sec - sc.start_sec)
            for s in sub_chunks:
                w = _speech_weight(s) / sub_total
                seg_end = seg_start + seg_dur * w
                cues.append(
                    {
                        "startFrame": max(0, int(round(seg_start * VIDEO_FPS))),
                        "endFrame": max(1, int(round(seg_end * VIDEO_FPS))),
                        "text": s,
                    }
                )
                seg_start = seg_end
        if cues:
            cues[-1]["endFrame"] = max(cues[-1]["endFrame"], speech_frames)
            return cues

    # 3. Digit-weighted proportional fallback (inspired by Cuongyd196 SubtitleBox)
    total_w = sum(_speech_weight(c) for c in chunks) or 1
    cues = []
    cur_f = 0.0
    for ci, chunk in enumerate(chunks):
        span = speech_frames * (_speech_weight(chunk) / total_w)
        start_f = int(round(cur_f))
        end_f = speech_frames if ci == len(chunks) - 1 else max(start_f + 6, int(round(cur_f + span)) - 1)
        cues.append({"startFrame": start_f, "endFrame": end_f, "text": chunk})
        cur_f += span
    return cues


def _build_scene_reveals(beat: StoryboardBeat) -> list[dict[str, Any]]:
    """Generate speech-ratio staggered reveal timings + procedural SFX cues per card style."""
    if beat.card_style == "hook_release":
        # Item 0 shows immediately at Frame 0 for thumbnail; items 1..3 stagger smoothly
        return [
            {"ratio": 0.14, "sound": "pop"},
            {"ratio": 0.34, "sound": "tick"},
            {"ratio": 0.56, "sound": "pop"},
        ]
    if beat.card_style == "comparison":
        return [
            {"ratio": 0.06, "sound": "pop"},
            {"ratio": 0.28, "sound": "ding"},
            {"ratio": 0.52, "sound": "pop"},
            {"ratio": 0.74, "sound": "pop"},
        ]
    if beat.card_style == "game_grid":
        return [
            {"ratio": 0.06, "sound": "ding"},
            {"ratio": 0.18, "sound": "pop"},
            {"ratio": 0.32, "sound": "tick"},
            {"ratio": 0.46, "sound": "pop"},
            {"ratio": 0.60, "sound": "tick"},
            {"ratio": 0.74, "sound": "pop"},
        ]
    if beat.card_style == "steps_guide":
        return [
            {"ratio": 0.12, "sound": "tick"},
            {"ratio": 0.38, "sound": "pop"},
            {"ratio": 0.64, "sound": "ding"},
        ]
    if beat.card_style == "editorial_categories":
        return [
            {"ratio": 0.05, "sound": "pop"},
            {"ratio": 0.25, "sound": "pop"},
            {"ratio": 0.45, "sound": "ding"},
        ]
    if beat.card_style == "editorial_code_flow":
        return [
            {"ratio": 0.06, "sound": "tick"},
            {"ratio": 0.34, "sound": "pop"},
            {"ratio": 0.64, "sound": "ding"},
        ]
    if beat.card_style == "editorial_split_vs":
        return [
            {"ratio": 0.06, "sound": "pop"},
            {"ratio": 0.26, "sound": "ding"},
            {"ratio": 0.48, "sound": "pop"},
        ]
    if beat.card_style == "editorial_frame_chart":
        return [
            {"ratio": 0.10, "sound": "tick"},
            {"ratio": 0.50, "sound": "ding"},
        ]
    if beat.card_style == "editorial_settings_ui":
        return [
            {"ratio": 0.12, "sound": "tick"},
            {"ratio": 0.36, "sound": "pop"},
            {"ratio": 0.60, "sound": "ding"},
        ]
    if beat.card_style == "editorial_catch_stamp":
        return [
            {"ratio": 0.16, "sound": "mallet"},
            {"ratio": 0.50, "sound": "tick"},
        ]
    if beat.card_style == "editorial_outro":
        return [
            {"ratio": 0.08, "sound": "pop"},
            {"ratio": 0.35, "sound": "chime"},
        ]
    # comment_cta
    return [
        {"ratio": 0.08, "sound": "pop"},
        {"ratio": 0.38, "sound": "chime"},
    ]


def fetch_owner_avatar(source_url: str, dest_png: Path) -> bool:
    """Download GitHub owner avatar cleanly (never external hotlink during Remotion render)."""
    m = re.match(r"https?://github\.com/([^/]+)/([^/]+)", source_url)
    if not m:
        return False
    owner = m.group(1)
    try:
        r = requests.get(
            f"https://github.com/{owner}.png?size=160",
            headers={"User-Agent": "EmulatorNewsBot/1.0"},
            timeout=10,
        )
        if r.status_code == 200 and len(r.content) > 1000 and "image" in (r.headers.get("content-type") or ""):
            dest_png.parent.mkdir(parents=True, exist_ok=True)
            dest_png.write_bytes(r.content)
            return True
    except requests.RequestException:
        pass
    return False


def fetch_youtube_thumbnail(source_url: str, dest_img: Path) -> bool:
    """Download public YouTube video thumbnail cleanly for source preview card (never re-uploads footage)."""
    m = re.search(r"(?:v=|youtu\.be/)([A-Za-z0-9_-]{11})", source_url)
    if not m:
        return False
    vid = m.group(1)
    for variant in ("maxresdefault.jpg", "sddefault.jpg", "hqdefault.jpg"):
        try:
            r = requests.get(
                f"https://i.ytimg.com/vi/{vid}/{variant}",
                headers={"User-Agent": "EmulatorNewsBot/1.2"},
                timeout=10,
            )
            if r.status_code == 200 and len(r.content) > 8000 and "image" in (r.headers.get("content-type") or ""):
                dest_img.parent.mkdir(parents=True, exist_ok=True)
                dest_img.write_bytes(r.content)
                return True
        except requests.RequestException:
            continue
    return False


def capture_release_screenshot(source_url: str, dest_png: Path) -> bool:
    """Capture official release/port page screenshot via Remotion's bundled chrome-headless-shell."""
    if any(host in source_url.lower() for host in BLOCKED_SCREENSHOT_HOSTS):
        return False
    if "youtube.com" in source_url.lower() or "youtu.be" in source_url.lower():
        return fetch_youtube_thumbnail(source_url, dest_png)
    if "news.google.com" in source_url.lower() or "facebook.com" in source_url.lower():
        return False
    chrome_bin = find_remotion_chrome()
    if chrome_bin is None:
        return False

    dest_png.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="remotion_shot_") as tmp_profile:
        cmd = [
            str(chrome_bin),
            "--headless",
            "--disable-gpu",
            "--hide-scrollbars",
            f"--user-data-dir={tmp_profile}",
            "--force-device-scale-factor=1.25",
            "--window-size=1000,1500",
            "--virtual-time-budget=8000",
            f"--screenshot={dest_png.resolve()}",
            source_url,
        ]
        try:
            subprocess.run(cmd, capture_output=True, text=True, timeout=28, check=False)
        except subprocess.TimeoutExpired:
            pass
    return dest_png.exists() and dest_png.stat().st_size > 15_000


def render_remotion_video(
    script: VideoScript,
    *,
    output_root: Path = OUTPUT_ROOT,
    tts_provider: str = DEFAULT_TTS_PROVIDER,
    voice: str = DEFAULT_TTS_VOICE,
    rate: str = DEFAULT_TTS_RATE,
    channel_name: str = CHANNEL_NAME,
) -> RenderResult:
    """Render high-polish 30fps Motion Graphics MP4 using Remotion v4 + loudnorm -14 LUFS."""
    if not script.rubric.passed:
        raise ValueError(
            f"Kịch bản chưa đạt Rubric >= 80 hoặc có lỗi tử huyệt: "
            f"{script.rubric.total_score}/100, errors={script.rubric.fatal_errors}"
        )
    if not is_remotion_ready():
        raise RuntimeError(
            f"Remotion chưa được cài đặt tại {REMOTION_DIR}. Hãy chạy `npm install` trong remotion_renderer/."
        )

    ffmpeg_bin = find_ffmpeg()
    slug = _slugify(script.uid)
    out_dir = output_root / slug
    work_dir = out_dir / "_work"
    work_dir.mkdir(parents=True, exist_ok=True)

    # 1. Synthesize beat audio (auto CIT Voice Studio 48kHz -> Edge TTS -> gTTS)
    beat_audios = synthesize_all_beats(
        script.beats,
        work_dir,
        provider=tts_provider,
        voice=voice,
        rate=rate,
    )

    # 2. Stage local audio + real avatar + real release screenshot inside remotion_renderer/public/jobs/<slug>/
    job_rel_dir = f"jobs/{slug}"
    job_pub_dir = REMOTION_DIR / "public" / "jobs" / slug
    if job_pub_dir.exists():
        shutil.rmtree(job_pub_dir, ignore_errors=True)
    job_pub_dir.mkdir(parents=True, exist_ok=True)

    owner_avatar_rel: str | None = None
    release_shot_rel: str | None = None
    if script.visual_theme != "editorial":
        if fetch_owner_avatar(script.source_url, job_pub_dir / "owner.png"):
            owner_avatar_rel = f"{job_rel_dir}/owner.png"

        shot_name = (
            "release.jpg"
            if ("youtube.com" in script.source_url.lower() or "youtu.be" in script.source_url.lower())
            else "release.png"
        )
        if capture_release_screenshot(script.source_url, job_pub_dir / shot_name):
            release_shot_rel = f"{job_rel_dir}/{shot_name}"
    else:
        local_media = _find_local_editorial_media(slug, script.uid)
        if local_media is not None:
            dest_media = job_pub_dir / f"editorial_proof{local_media.suffix.lower()}"
            shutil.copy2(local_media, dest_media)
            release_shot_rel = f"{job_rel_dir}/{dest_media.name}"

    effective_channel = channel_name
    if channel_name == CHANNEL_NAME:
        if script.uid.startswith("gta6_fallback:"):
            effective_channel = "GTA 6 SECRETS"
        elif any(k in script.uid for k in ("ios_ports", "toucharcade", "pocketgamer", "apkvision", "android_ports")):
            effective_channel = "MOBILE PORT NEWS"

    # 3. Assemble data-driven props.json for Remotion EmulatorNewsVideo composition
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

    def _trim_words(raw: str, max_chars: int) -> str:
        words = raw.strip().split()
        out: list[str] = []
        for w in words:
            cand = " ".join(out + [w])
            if len(cand) <= max_chars or not out:
                out.append(w)
            else:
                break
        res = " ".join(out)
        return res[:max_chars].rstrip(" -·,:")

    source_display = script.source_url.replace("https://", "").split("/tag/")[0]
    cover_intro_frames = 6  # 0.20s @ 30fps Cover Poster intro for automatic TikTok thumbnail (video_cover_timestamp_ms=60)
    effective_cover_poster: dict[str, Any]
    if script.cover_poster:
        effective_cover_poster = dict(script.cover_poster)
    else:
        first_bullets = [b.lstrip("•-▸ ").strip() for b in (script.beats[0].bullets[:3] if script.beats else []) if b.strip()]
        line1 = _trim_words(script.source_name.split("—")[0].strip() or script.hook_top_pill, 20)
        line2 = _trim_words(script.hook_bottom_pill or script.version or "CẬP NHẬT MỚI", 24)
        effective_cover_poster = {
            "appBadge": _trim_words(f"{script.source_name.split('—')[0].strip()} {script.version}", 28),
            "appIcon": script.topic_icon or "🎮",
            "headlineLine1": line1,
            "headlineLine2": line2,
            "headlineLine3": "",
            "headlineAccentLine": 2,
            "ribbonText": _trim_words(effective_channel, 22),
            "accentColor": script.accent_color or "#EF4444",
            "proofTitle": f"{script.source_name} · {script.version}".strip(" ·"),
            "proofLines": [_trim_words(b, 46) for b in first_bullets] or [_trim_words(script.title, 46)],
            "proofTags": [],
        }
    if release_shot_rel and "releaseScreenshotFile" not in effective_cover_poster:
        effective_cover_poster["releaseScreenshotFile"] = release_shot_rel

    props_payload: dict[str, Any] = {
        "uid": script.uid,
        "channelName": effective_channel,
        "sourceName": script.source_name,
        "version": script.version,
        "sourceUrl": script.source_url,
        "sourceDisplay": source_display,
        "fps": VIDEO_FPS,
        "totalDurationInFrames": total_frames + cover_intro_frames,
        "visualTheme": script.visual_theme,
        "coverIntroFrames": cover_intro_frames,
        "coverPoster": effective_cover_poster,
        "scenes": scenes_props,
    }
    if script.accent_color:
        props_payload["accentColor"] = script.accent_color
    if script.topic_pill:
        props_payload["topicPill"] = script.topic_pill
    if script.topic_icon:
        props_payload["topicIcon"] = script.topic_icon
    if owner_avatar_rel:
        props_payload["ownerAvatarFile"] = owner_avatar_rel
    if release_shot_rel:
        props_payload["releaseScreenshotFile"] = release_shot_rel

    props_json = work_dir / "remotion_props.json"
    props_json.write_text(json.dumps(props_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    # 4. Invoke Remotion CLI to render 1080x1920 30fps H.264 raw master
    raw_mp4 = work_dir / f"{slug}_remotion_raw.mp4"
    npx_path = find_npx()
    npx_bin = str(npx_path)
    remotion_env = os.environ.copy()
    node_dir_str = str(npx_path.parent)
    remotion_env["PATH"] = f"{node_dir_str}{os.pathsep}{remotion_env.get('PATH', '')}"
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
        proc = subprocess.run(render_cmd, cwd=str(REMOTION_DIR), env=remotion_env, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(
                f"Remotion render thất bại (exit={proc.returncode}):\n{proc.stderr[-1800:]}\n{proc.stdout[-800:]}"
            )
        if effective_cover_poster:
            cover_props_json = work_dir / "cover_poster_props.json"
            cover_props_json.write_text(json.dumps(effective_cover_poster, ensure_ascii=False, indent=2), encoding="utf-8")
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
            proc_still = subprocess.run(still_cmd, cwd=str(REMOTION_DIR), env=remotion_env, capture_output=True, text=True)
            if proc_still.returncode != 0:
                cover_png_path = None
    finally:
        shutil.rmtree(job_pub_dir, ignore_errors=True)

    # 5. Fast FFmpeg audio master pass: mix subtle ducked tech BGM (-22 dB) + loudnorm (-14 LUFS) + +faststart (lossless video copy!)
    final_mp4 = out_dir / f"{slug}.mp4"
    use_bgm = os.getenv("EMULATOR_BOT_DISABLE_BGM", "").strip() not in ("1", "true", "yes")
    if use_bgm:
        raw_meta = probe_video_ffprobe(raw_mp4)
        bgm_wav = synthesize_tech_bgm(
            work_dir / "tech_bgm.wav",
            duration_sec=float(raw_meta["duration_seconds"]),
            seed_offset=sum(ord(c) for c in slug),
        )
        filter_complex = (
            "[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[v_main][v_sc];"
            "[1:a]volume=0.085,aformat=sample_rates=48000:channel_layouts=stereo[bgm_pre];"
            "[bgm_pre][v_sc]sidechaincompress=threshold=0.03:ratio=3.5:attack=35:release=260:makeup=1[bgm_ducked];"
            "[v_main][bgm_ducked]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,"
            "loudnorm=I=-14:TP=-1.5:LRA=11[aout]"
        )
        norm_cmd = [
            str(ffmpeg_bin),
            "-y",
            "-i",
            str(raw_mp4.resolve()),
            "-i",
            str(bgm_wav.resolve()),
            "-filter_complex",
            filter_complex,
            "-map",
            "0:v:0",
            "-map",
            "[aout]",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-ar",
            "48000",
            "-movflags",
            "+faststart",
            str(final_mp4.resolve()),
        ]
    else:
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
        raise RuntimeError(f"FFmpeg loudnorm pass thất bại:\n{proc_norm.stderr[-1200:]}")

    # 6. Extract QA verification frames directly from final MP4
    meta = probe_video_ffprobe(final_mp4)
    total_dur = float(meta["duration_seconds"])
    scene_starts_sec: list[float] = []
    acc_f = cover_intro_frames
    for sp in scenes_props:
        scene_starts_sec.append(acc_f / VIDEO_FPS)
        acc_f += sp["durationInFrames"]

    if script.visual_theme == "editorial":
        qa_targets = [("qa_frame_00_tiktok_cover.png", 0.06)] + [
            (
                f"qa_frame_beat_{idx + 1:02d}_{sp['cardStyle']}.png",
                min(total_dur - 0.5, scene_starts_sec[idx] + (sp["speechFrames"] / VIDEO_FPS) * 0.65),
            )
            for idx, sp in enumerate(scenes_props)
        ]
    else:
        qa_targets = [
            ("qa_frame_00_thumb.png", 0.06),
            (
                "qa_frame_01_comparison.png",
                min(total_dur - 1.0, (scene_starts_sec[1] + (scenes_props[1]["speechFrames"] / VIDEO_FPS) * 0.85) if len(scene_starts_sec) > 1 else 2.2),
            ),
            (
                "qa_frame_02_interrupt.png",
                min(total_dur - 1.0, (scene_starts_sec[2] + (scenes_props[2]["speechFrames"] / VIDEO_FPS) * 0.85) if len(scene_starts_sec) > 2 else total_dur * 0.48),
            ),
            (
                "qa_frame_03_steps.png",
                min(total_dur - 1.0, (scene_starts_sec[3] + (scenes_props[3]["speechFrames"] / VIDEO_FPS) * 0.85) if len(scene_starts_sec) > 3 else total_dur * 0.72),
            ),
            ("qa_frame_04_cta.png", max(1.0, total_dur - 2.0)),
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

    # 7. Write script.md, rubric.json, publish_manifest.json
    script_md = write_script_markdown(script, beat_audios, out_dir / "script.md")
    rubric_json = out_dir / "rubric.json"
    rubric_json.write_text(script.rubric.model_dump_json(indent=2), encoding="utf-8")
    manifest_json = write_publish_manifest(
        script,
        final_mp4,
        out_dir / "publish_manifest.json",
        thumbnail_path=cover_png_path,
        video_cover_timestamp_ms=60,
    )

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
