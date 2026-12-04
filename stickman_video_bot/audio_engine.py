from __future__ import annotations

import asyncio
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import time
import wave

import edge_tts
import numpy as np

from .config import (
    AUDIO_CACHE_DIR,
    CODE_ENGINE_STYLES,
    DEFAULT_SILENCE_BEFORE_TWIST_SEC,
    DEFAULT_TWIST_SFX_GAIN,
    FORBIDDEN_VIETNAMESE_VOICES,
)
from .schemas import StickmanProject

SAMPLE_RATE = 44100


def _estimate_word_timings(text: str, duration_sec: float, start_offset: float = 0.0) -> list[dict]:
    """Deterministic syllable/punctuation-weighted word timings for word-level visual sync."""
    tokens = [tok for tok in re.findall(r"\S+", (text or "").strip()) if tok]
    if not tokens or duration_sec <= 0.0:
        return []

    weights: list[float] = []
    for tok in tokens:
        clean_len = max(1, len(re.sub(r"[^\w]", "", tok, flags=re.UNICODE)))
        w = max(1.0, float(clean_len) ** 0.72)
        if tok.endswith((",", ";", ":")):
            w += 1.35
        elif tok.endswith((".", "!", "?")):
            w += 2.15
        weights.append(w)

    total_w = sum(weights) or 1.0
    usable_dur = max(0.25, duration_sec * 0.96)
    cur = start_offset + max(0.0, duration_sec * 0.02)
    out: list[dict] = []
    for tok, w in zip(tokens, weights):
        seg = usable_dur * (w / total_w)
        out.append(
            {
                "text": tok,
                "start": round(cur, 3),
                "end": round(cur + seg, 3),
                "source": "estimated",
            }
        )
        cur += seg
    return out


def _probe_duration(media_path: Path) -> float:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(media_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return max(0.5, float(res.stdout.strip()))


def _sanitize_tts_text(text: str, language: str = "vi") -> str:
    """Normalize punctuation and problematic loanwords that can cause Edge-TTS SSML rejections."""
    cleaned = (
        text.replace("—", ", ")
        .replace("–", ", ")
        .replace("…", "...")
        .replace("“", '"')
        .replace("”", '"')
        .replace("‘", "'")
        .replace("’", "'")
    )
    if language == "vi":
        replacements = (
            ("Comment", "Bình luận"),
            ("comment", "bình luận"),
            ("Follow", "Theo dõi"),
            ("follow", "theo dõi"),
            ("PART ", "Phần "),
            ("Part ", "Phần "),
            ("Plot twist", "Cú ngoặt bất ngờ"),
            ("plot twist", "cú ngoặt bất ngờ"),
        )
        for src, dst in replacements:
            cleaned = cleaned.replace(src, dst)
    return " ".join(cleaned.split()).strip()


async def _edge_tts_save_with_words(
    text: str,
    voice: str,
    rate: str,
    out_path: Path,
    language: str = "vi",
    boundary: str = "WordBoundary",
) -> list[dict]:
    """Stream Edge-TTS audio and capture exact WordBoundary (or SentenceBoundary) timestamps."""
    cleaned = _sanitize_tts_text(text, language=language)
    comm = edge_tts.Communicate(
        text=cleaned,
        voice=voice,
        rate=rate,
        boundary=boundary,
        connect_timeout=10,
        receive_timeout=25,
    )
    audio_chunks: list[bytes] = []
    word_events: list[dict] = []
    sentence_events: list[dict] = []

    async for chunk in comm.stream():
        ctype = chunk.get("type")
        if ctype == "audio":
            data = chunk.get("data")
            if data:
                audio_chunks.append(data)
        elif ctype == "WordBoundary":
            off = float(chunk.get("offset", 0)) / 10_000_000.0
            dur = float(chunk.get("duration", 0)) / 10_000_000.0
            tok = str(chunk.get("text", "")).strip()
            if tok:
                word_events.append(
                    {
                        "text": tok,
                        "start": round(off, 3),
                        "end": round(max(off + 0.05, off + dur), 3),
                        "source": "edge_word_boundary",
                    }
                )
        elif ctype == "SentenceBoundary":
            off = float(chunk.get("offset", 0)) / 10_000_000.0
            dur = float(chunk.get("duration", 0)) / 10_000_000.0
            sent = str(chunk.get("text", "")).strip()
            if sent:
                sentence_events.append((sent, off, max(0.15, dur)))

    raw_bytes = b"".join(audio_chunks)
    if len(raw_bytes) <= 1024:
        raise RuntimeError("Edge-TTS returned empty audio stream.")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(raw_bytes)

    if word_events:
        return word_events
    if sentence_events:
        expanded: list[dict] = []
        for sent, off, dur in sentence_events:
            expanded.extend(_estimate_word_timings(sent, dur, start_offset=off))
        return expanded
    return []


def synthesize_line_tts_with_timings(
    text: str,
    voice: str,
    rate: str,
    language: str = "vi",
    retries: int = 10,
) -> tuple[Path, list[dict]]:
    """Synthesize one line with Edge-TTS + exact WordBoundary timestamps (cached alongside MP3)."""
    if language == "vi":
        v_low = voice.strip().lower()
        if v_low in FORBIDDEN_VIETNAMESE_VOICES or "hoaimy" in v_low or "gtts" in v_low:
            raise ValueError(f"Giọng '{voice}' bị cấm cho tiếng Việt; chỉ dùng vi-VN-NamMinhNeural.")

    clean_text = _sanitize_tts_text(text, language=language)
    AUDIO_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    fp = hashlib.sha256(f"stickman_edge_v3|{voice}|{rate}|{clean_text}".encode("utf-8")).hexdigest()[:20]
    cached_mp3 = AUDIO_CACHE_DIR / f"{fp}.mp3"
    cached_words = AUDIO_CACHE_DIR / f"{fp}.words.json"

    if cached_mp3.exists() and cached_mp3.stat().st_size > 2048:
        if cached_words.exists():
            try:
                loaded = json.loads(cached_words.read_text(encoding="utf-8"))
                if isinstance(loaded, list) and loaded:
                    return cached_mp3, loaded
            except Exception:
                pass
        # Backfill estimated timings for previously cached MP3s without re-hitting network
        dur = _probe_duration(cached_mp3)
        est = _estimate_word_timings(clean_text, dur)
        try:
            cached_words.write_text(json.dumps(est, ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass
        return cached_mp3, est

    last_err: Exception | None = None
    for attempt in range(1, retries + 1):
        # Prefer exact WordBoundary; fallback to SentenceBoundary on later retries if server throttles WordBoundary
        boundary_mode = "WordBoundary" if attempt <= max(4, retries // 2) else "SentenceBoundary"
        try:
            words = asyncio.run(
                _edge_tts_save_with_words(
                    clean_text,
                    voice,
                    rate,
                    cached_mp3,
                    language=language,
                    boundary=boundary_mode,
                )
            )
            if cached_mp3.exists() and cached_mp3.stat().st_size > 2048:
                if not words:
                    words = _estimate_word_timings(clean_text, _probe_duration(cached_mp3))
                cached_words.write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
                return cached_mp3, words
        except Exception as exc:
            last_err = exc
            time.sleep(min(3.5, 0.7 * attempt))
    raise RuntimeError(f"Edge-TTS failed after {retries} attempts for voice '{voice}': {last_err}")


def synthesize_line_tts(text: str, voice: str, rate: str, language: str = "vi", retries: int = 10) -> Path:
    """Backward-compatible wrapper returning the synthesized MP3 path."""
    clip_path, _ = synthesize_line_tts_with_timings(
        text=text,
        voice=voice,
        rate=rate,
        language=language,
        retries=retries,
    )
    return clip_path


def _write_mono_wav(path: Path, samples: np.ndarray, sample_rate: int = SAMPLE_RATE) -> Path:
    clipped = np.clip(samples, -0.98, 0.98)
    pcm = (clipped * 32767.0).astype(np.int16)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())
    return path


def _generate_ambience(duration_sec: float, profile: str) -> np.ndarray:
    """Layer 1: Copyright-free procedural ambience bed tailored to the visual world."""
    n = int(math.ceil(duration_sec * SAMPLE_RATE))
    t = np.linspace(0.0, duration_sec, n, endpoint=False, dtype=np.float32)
    rng = np.random.default_rng(42)

    if profile == "noir_drone":
        # Deep moody dark-cinema sub-harmonic drone + slow shimmer
        lfo = 0.55 + 0.45 * np.sin(2.0 * np.pi * 0.16 * t)
        sig = (
            0.055 * np.sin(2.0 * np.pi * 55.0 * t)
            + 0.035 * np.sin(2.0 * np.pi * 82.4 * t) * lfo
            + 0.018 * np.sin(2.0 * np.pi * 110.0 * t + 0.5)
        )
    elif profile == "thriller_pulse":
        # Tense dark heartbeat-like low pulse
        beat = np.maximum(0.0, np.sin(2.0 * np.pi * 1.15 * t)) ** 4
        sig = 0.065 * np.sin(2.0 * np.pi * 48.0 * t) * (0.4 + 0.6 * beat) + 0.02 * np.sin(2.0 * np.pi * 96.0 * t)
    elif profile == "crt_hum":
        # Subtle retro CRT hum + gentle harmonic warmth
        sig = 0.028 * np.sin(2.0 * np.pi * 60.0 * t) + 0.015 * np.sin(2.0 * np.pi * 180.0 * t)
    else:
        # Warm soft room tone for whiteboard/cave storytelling
        noise = rng.normal(0.0, 0.008, n).astype(np.float32)
        sig = 0.018 * np.sin(2.0 * np.pi * 110.0 * t) * (0.6 + 0.4 * np.sin(2.0 * np.pi * 0.25 * t)) + noise

    # Smooth fade in/out
    fade_len = min(int(0.6 * SAMPLE_RATE), n // 4)
    if fade_len > 0:
        env = np.ones(n, dtype=np.float32)
        env[:fade_len] = np.linspace(0.0, 1.0, fade_len, dtype=np.float32)
        env[-fade_len:] = np.linspace(1.0, 0.0, fade_len, dtype=np.float32)
        sig = sig * env
    return sig.astype(np.float32)


def _synth_sfx_clip(sfx_name: str) -> np.ndarray:
    """Layer 2 & 3: Procedural Foley & emotional punctuation SFX (zero Content ID risk)."""
    rng = np.random.default_rng(abs(hash(sfx_name)) % (2**32))

    if sfx_name == "impact_boom":
        dur = 0.65
        t = np.linspace(0.0, dur, int(dur * SAMPLE_RATE), endpoint=False, dtype=np.float32)
        freq = 125.0 * np.exp(-5.5 * t) + 36.0
        phase = 2.0 * np.pi * np.cumsum(freq) / SAMPLE_RATE
        env = np.exp(-4.5 * t)
        thump = 0.55 * np.sin(phase) * env + 0.14 * rng.normal(0.0, 1.0, len(t)) * np.exp(-18.0 * t)
        return thump.astype(np.float32)

    if sfx_name == "bullet_zip":
        dur = 0.42
        t = np.linspace(0.0, dur, int(dur * SAMPLE_RATE), endpoint=False, dtype=np.float32)
        freq = 1600.0 * np.exp(-6.0 * t) + 180.0
        phase = 2.0 * np.pi * np.cumsum(freq) / SAMPLE_RATE
        env = np.sin(np.pi * (t / dur)) ** 1.4
        return (0.28 * np.sin(phase) * env + 0.12 * rng.normal(0.0, 1.0, len(t)) * env).astype(np.float32)

    if sfx_name == "aura_hum":
        dur = 0.9
        t = np.linspace(0.0, dur, int(dur * SAMPLE_RATE), endpoint=False, dtype=np.float32)
        freq = 140.0 + 180.0 * (t / dur)
        phase = 2.0 * np.pi * np.cumsum(freq) / SAMPLE_RATE
        env = np.sin(np.pi * (t / dur))
        return (0.24 * np.sin(phase) + 0.12 * np.sin(2.0 * phase)) * env

    if sfx_name == "countdown_tick":
        dur = 0.55
        n = int(dur * SAMPLE_RATE)
        out = np.zeros(n, dtype=np.float32)
        for offset in (0.02, 0.28):
            idx = int(offset * SAMPLE_RATE)
            sub_n = int(0.06 * SAMPLE_RATE)
            t = np.linspace(0.0, 0.06, sub_n, endpoint=False, dtype=np.float32)
            click = 0.35 * np.sin(2.0 * np.pi * 1150.0 * t) * np.exp(-65.0 * t)
            out[idx : idx + sub_n] += click
        return out

    if sfx_name == "ding":
        dur = 0.55
        t = np.linspace(0.0, dur, int(dur * SAMPLE_RATE), endpoint=False, dtype=np.float32)
        return (0.28 * np.sin(2.0 * np.pi * 1046.5 * t) * np.exp(-5.5 * t)).astype(np.float32)

    if sfx_name == "pop":
        dur = 0.14
        t = np.linspace(0.0, dur, int(dur * SAMPLE_RATE), endpoint=False, dtype=np.float32)
        freq = 240.0 + 480.0 * (t / dur)
        phase = 2.0 * np.pi * np.cumsum(freq) / SAMPLE_RATE
        return (0.34 * np.sin(phase) * np.exp(-20.0 * t)).astype(np.float32)

    if sfx_name == "riser":
        dur = 0.85
        t = np.linspace(0.0, dur, int(dur * SAMPLE_RATE), endpoint=False, dtype=np.float32)
        freq = 180.0 + 780.0 * (t / dur) ** 2
        phase = 2.0 * np.pi * np.cumsum(freq) / SAMPLE_RATE
        env = (t / dur) ** 1.6 * np.exp(-1.5 * np.maximum(0.0, t - 0.72) * 10.0)
        return (0.22 * np.sin(phase) * env).astype(np.float32)

    if sfx_name == "payoff_stab":
        # Craft payoff recipe (cth9191/animate craft.md): short crisp chord stab (~0.42s) + sub hit
        dur = 0.58
        t = np.linspace(0.0, dur, int(dur * SAMPLE_RATE), endpoint=False, dtype=np.float32)
        sub_freq = 110.0 * np.exp(-7.0 * t) + 34.0
        sub_phase = 2.0 * np.pi * np.cumsum(sub_freq) / SAMPLE_RATE
        sub = 0.58 * np.sin(sub_phase) * np.exp(-5.0 * t)
        chord_env = np.exp(-6.2 * t)
        # Dramatic minor fifth + octave stab (A3 + E4 + A4)
        chord = (
            0.22 * np.sin(2.0 * np.pi * 220.0 * t)
            + 0.18 * np.sin(2.0 * np.pi * 329.63 * t)
            + 0.14 * np.sin(2.0 * np.pi * 440.0 * t)
        ) * chord_env
        transient = 0.16 * rng.normal(0.0, 1.0, len(t)).astype(np.float32) * np.exp(-32.0 * t)
        return (sub + chord + transient).astype(np.float32)

    if sfx_name == "paper_flip":
        # Tactile hand-drawn paper / ink flip foley for Crosshatch & Cut-Paper styles
        dur = 0.24
        t = np.linspace(0.0, dur, int(dur * SAMPLE_RATE), endpoint=False, dtype=np.float32)
        env = np.sin(np.pi * (t / dur)) ** 1.3 * np.exp(-6.0 * t)
        noise = rng.normal(0.0, 1.0, len(t)).astype(np.float32)
        # Mild band-emphasis by differencing smoothed noise
        k = np.ones(6, dtype=np.float32) / 6.0
        crisp = noise - np.convolve(noise, k, mode="same")
        return (0.28 * crisp * env).astype(np.float32)

    # Default clean whoosh
    dur = 0.32
    t = np.linspace(0.0, dur, int(dur * SAMPLE_RATE), endpoint=False, dtype=np.float32)
    env = np.sin(np.pi * (t / dur)) ** 1.5
    noise = rng.normal(0.0, 1.0, len(t)).astype(np.float32)
    # Soft low-pass moving average for smooth whoosh
    kernel = np.ones(18, dtype=np.float32) / 18.0
    smooth = np.convolve(noise, kernel, mode="same")
    return (0.32 * smooth * env).astype(np.float32)


def _apply_silence_dip(
    bed: np.ndarray,
    start_sec: float,
    end_sec: float,
    floor_gain: float = 0.04,
) -> None:
    """Cut sustained ambience pad cleanly during a pre-payoff silence beat (Silence -> Loudest Payoff)."""
    n = len(bed)
    s0 = max(0, int(round(start_sec * SAMPLE_RATE)))
    s1 = min(n, int(round(end_sec * SAMPLE_RATE)))
    if s1 <= s0 + 16:
        return
    ramp_down = min(int(0.035 * SAMPLE_RATE), (s1 - s0) // 3)
    ramp_up = min(int(0.025 * SAMPLE_RATE), (s1 - s0) // 3)
    env = np.full(s1 - s0, floor_gain, dtype=np.float32)
    if ramp_down > 0:
        env[:ramp_down] = np.linspace(1.0, floor_gain, ramp_down, dtype=np.float32)
    if ramp_up > 0:
        env[-ramp_up:] = np.linspace(floor_gain, 1.0, ramp_up, dtype=np.float32)
    bed[s0:s1] *= env


def build_project_audio(
    project: StickmanProject,
    work_dir: Path,
    *,
    max_seconds: float | None = None,
    intro_lead_sec: float = 0.0,
    use_synthetic_voice: bool = False,
) -> dict:
    """Build 3-layer mastered audio (Voice + Word Timings + Ambience with Silence->Payoff + Synced SFX)."""
    work_dir.mkdir(parents=True, exist_ok=True)
    shot_clips: list[Path] = []
    timings: list[dict] = []
    silence_windows: list[dict] = []
    payoff_hits: list[dict] = []

    cursor = max(0.0, float(intro_lead_sec))
    pad_between = 0.22
    total_words = 0
    total_voice_sec = 0.0

    has_twist_shot = any(s.role == "twist" for s in project.shots)
    payoff_role = "twist" if has_twist_shot else "climax"

    for shot_idx, shot in enumerate(project.shots):
        # Determine pre-shot silence window (Silence -> Loudest Payoff before Twist, or Climax if no Twist!)
        silence_lead = max(0.0, float(getattr(shot, "silence_lead_sec", 0.0) or 0.0))
        if (
            silence_lead <= 0.0
            and getattr(project, "silence_before_twist", True)
            and shot.role == payoff_role
            and shot_idx > 0
        ):
            silence_lead = DEFAULT_SILENCE_BEFORE_TWIST_SEC

        if use_synthetic_voice:
            # Offline test mode: deterministic clean tone placeholder with duration_hint
            dur = max(1.5, float(shot.duration_hint))
            clip_wav = work_dir / f"shot_{shot.shot_id:02d}_voice.wav"
            t = np.linspace(0.0, dur, int(dur * SAMPLE_RATE), endpoint=False, dtype=np.float32)
            _write_mono_wav(clip_wav, 0.08 * np.sin(2.0 * np.pi * 220.0 * t))
            clip_path = clip_wav
            local_words = _estimate_word_timings(shot.narration, dur)
        else:
            clip_path, local_words = synthesize_line_tts_with_timings(
                text=shot.narration,
                voice=project.voice,
                rate=project.rate,
                language=project.language,
            )
            dur = _probe_duration(clip_path)

        slot_dur = silence_lead + dur + pad_between
        if max_seconds is not None and cursor >= max_seconds:
            break
        if max_seconds is not None and (cursor + slot_dur) > max_seconds:
            remaining = max(1.2, max_seconds - cursor)
            if silence_lead > remaining * 0.25:
                silence_lead = 0.0
            slot_dur = remaining

        voice_start = cursor + silence_lead
        voice_dur = min(dur, max(0.5, slot_dur - silence_lead))
        # Shift word timings relative to shot start (t_local) AND global timeline
        shifted_words = [
            {
                "text": w["text"],
                "start_local": round(silence_lead + float(w["start"]), 3),
                "end_local": round(silence_lead + float(w["end"]), 3),
                "start_global": round(voice_start + float(w["start"]), 3),
                "end_global": round(voice_start + float(w["end"]), 3),
                "source": w.get("source", "estimated"),
            }
            for w in local_words
            if float(w["start"]) < voice_dur
        ]
        total_words += len(shifted_words)
        total_voice_sec += voice_dur

        is_payoff_shot = shot.role == payoff_role or silence_lead >= 0.25
        if silence_lead >= 0.15:
            silence_windows.append(
                {
                    "shot_id": shot.shot_id,
                    "role": shot.role,
                    "start": round(cursor, 3),
                    "end": round(voice_start, 3),
                    "duration_sec": round(silence_lead, 3),
                }
            )

        timings.append(
            {
                "shot_id": shot.shot_id,
                "role": shot.role,
                "start": round(cursor, 3),
                "end": round(cursor + slot_dur, 3),
                "duration": round(slot_dur, 3),
                "silence_lead": round(silence_lead, 3),
                "voice_start": round(voice_start, 3),
                "voice_duration": round(voice_dur, 3),
                "sfx": shot.sfx,
                "is_payoff": is_payoff_shot,
                "clip_path": str(clip_path),
                "word_timings": shifted_words,
            }
        )
        shot_clips.append(clip_path)
        cursor += slot_dur

    total_duration = max(1.5, round(cursor + 0.35, 3))

    # Build continuous voice track via ffmpeg adelay + amix (placed at voice_start after any silence lead!)
    voice_master_wav = work_dir / "voice_master.wav"
    cmd_v = ["ffmpeg", "-y"]
    filter_parts: list[str] = []
    mix_labels: list[str] = []
    for idx, item in enumerate(timings):
        cmd_v.extend(["-i", item["clip_path"]])
        delay_ms = int(round(item["voice_start"] * 1000))
        trim_d = item["voice_duration"]
        lbl = f"v{idx}"
        filter_parts.append(
            f"[{idx}:a]atrim=0:{trim_d:.3f},asetpts=PTS-STARTPTS,aresample={SAMPLE_RATE},aformat=channel_layouts=mono,"
            f"adelay={delay_ms}|{delay_ms}[{lbl}]"
        )
        mix_labels.append(f"[{lbl}]")

    filter_parts.append(
        "".join(mix_labels)
        + f"amix=inputs={len(timings)}:duration=longest:normalize=0,apad=whole_dur={total_duration:.3f}[vout]"
    )
    cmd_v.extend(
        [
            "-filter_complex",
            ";".join(filter_parts),
            "-map",
            "[vout]",
            "-t",
            f"{total_duration:.3f}",
            "-ar",
            str(SAMPLE_RATE),
            "-ac",
            "1",
            str(voice_master_wav),
        ]
    )
    subprocess.run(cmd_v, capture_output=True, text=True, check=True)

    # Layer 1 (Ambience) with hard silence dips before Twist/Payoff + Layer 2/3 (Synced SFX)
    preset = CODE_ENGINE_STYLES[project.style_id]
    bed = _generate_ambience(total_duration, preset.ambience_profile)

    for win in silence_windows:
        # Dip sustained ambience pad right before Twist/Payoff (leaving 40ms gap for the payoff stab!)
        dip_end = max(win["start"] + 0.12, win["end"] - 0.04)
        _apply_silence_dip(bed, win["start"], dip_end, floor_gain=0.04)

    for item in timings:
        sfx_name = item["sfx"]
        is_payoff = bool(item.get("is_payoff"))
        if is_payoff:
            # Craft rule: single loudest payoff hit lands right out of silence before voice names the twist!
            hit_sfx = sfx_name if sfx_name in ("impact_boom", "payoff_stab") else "payoff_stab"
            sfx_wave = _synth_sfx_clip(hit_sfx) * float(DEFAULT_TWIST_SFX_GAIN)
            hit_at = max(item["start"], item["voice_start"] - 0.05)
            start_idx = int(round(hit_at * SAMPLE_RATE))
            end_idx = min(len(bed), start_idx + len(sfx_wave))
            if end_idx > start_idx:
                bed[start_idx:end_idx] += sfx_wave[: end_idx - start_idx]
            payoff_hits.append(
                {
                    "shot_id": item["shot_id"],
                    "sfx": hit_sfx,
                    "at_sec": round(hit_at, 3),
                    "gain": float(DEFAULT_TWIST_SFX_GAIN),
                }
            )
            continue

        if not sfx_name or sfx_name == "none":
            continue
        sfx_wave = _synth_sfx_clip(sfx_name)
        start_idx = int(round(item["start"] * SAMPLE_RATE))
        end_idx = min(len(bed), start_idx + len(sfx_wave))
        if end_idx > start_idx:
            bed[start_idx:end_idx] += sfx_wave[: end_idx - start_idx]

    soundbed_wav = work_dir / "soundbed.wav"
    _write_mono_wav(soundbed_wav, bed)

    # Final 3-layer mix & broadcast loudness normalization (-14 LUFS)
    master_m4a = work_dir / ("preview_20s_audio.m4a" if max_seconds is not None else "master_audio.m4a")
    cmd_mix = [
        "ffmpeg",
        "-y",
        "-i",
        str(voice_master_wav),
        "-i",
        str(soundbed_wav),
        "-filter_complex",
        "[0:a]volume=1.0[vo];[1:a]volume=0.55[bed];[vo][bed]amix=inputs=2:duration=first:normalize=0,"
        "loudnorm=I=-14:TP=-1.5:LRA=11[out]",
        "-map",
        "[out]",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-t",
        f"{total_duration:.3f}",
        str(master_m4a),
    ]
    subprocess.run(cmd_mix, capture_output=True, text=True, check=True)

    avg_wps = round(total_words / max(0.5, total_voice_sec), 2) if total_words else 0.0
    manifest = {
        "audio_path": str(master_m4a),
        "total_duration": total_duration,
        "is_preview": max_seconds is not None,
        "voice": project.voice,
        "rate": project.rate,
        "ambience_profile": preset.ambience_profile,
        "audio_craft": {
            "silence_before_twist": bool(getattr(project, "silence_before_twist", True)),
            "silence_windows": silence_windows,
            "payoff_hits": payoff_hits,
            "total_words_timed": total_words,
            "avg_words_per_sec": avg_wps,
        },
        "shot_timings": timings,
    }
    (work_dir / "audio_timings.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest
