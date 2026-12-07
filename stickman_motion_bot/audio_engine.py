from __future__ import annotations

"""Standalone 3-Layer Historical Audio Engine with Edge-TTS WordBoundary Lip-Sync & Silence->Payoff."""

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

from .schemas import FORBIDDEN_VIETNAMESE_VOICES, MOTION_AUDIO_CACHE, MotionProject

SAMPLE_RATE = 44100
DEFAULT_SILENCE_BEFORE_TWIST_SEC = 0.42
DEFAULT_TWIST_SFX_GAIN = 1.45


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
    cleaned = (
        text.replace("—", ", ")
        .replace("–", ", ")
        .replace("…", "...")
        .replace("“", '"')
        .replace("”", '"')
    )
    if language == "vi":
        for src, dst in (("Comment", "Bình luận"), ("comment", "bình luận"), ("Follow", "Theo dõi")):
            cleaned = cleaned.replace(src, dst)
    return " ".join(cleaned.split()).strip()


def _estimate_word_timings(text: str, duration_sec: float, start_offset: float = 0.0) -> list[dict]:
    tokens = [tok for tok in re.findall(r"\S+", (text or "").strip()) if tok]
    if not tokens or duration_sec <= 0.0:
        return []
    weights = []
    for tok in tokens:
        clean_len = max(1, len(re.sub(r"[^\w]", "", tok, flags=re.UNICODE)))
        w = max(1.0, float(clean_len) ** 0.72)
        if tok.endswith((",", ";", ":")):
            w += 1.35
        elif tok.endswith((".", "!", "?")):
            w += 2.15
        weights.append(w)
    tot = sum(weights) or 1.0
    usable = max(0.25, duration_sec * 0.96)
    cur = start_offset + max(0.0, duration_sec * 0.02)
    out = []
    for tok, w in zip(tokens, weights):
        seg = usable * (w / tot)
        out.append({"text": tok, "start": round(cur, 3), "end": round(cur + seg, 3), "source": "estimated"})
        cur += seg
    return out


async def _edge_tts_stream_words(
    text: str,
    voice: str,
    rate: str,
    out_path: Path,
    language: str = "vi",
    boundary: str = "WordBoundary",
) -> list[dict]:
    comm = edge_tts.Communicate(
        text=_sanitize_tts_text(text, language=language),
        voice=voice,
        rate=rate,
        boundary=boundary,
        connect_timeout=10,
        receive_timeout=25,
    )
    chunks: list[bytes] = []
    words: list[dict] = []
    sentences: list[tuple[str, float, float]] = []
    async for ch in comm.stream():
        ct = ch.get("type")
        if ct == "audio" and ch.get("data"):
            chunks.append(ch["data"])
        elif ct == "WordBoundary":
            off = float(ch.get("offset", 0)) / 10_000_000.0
            dur = float(ch.get("duration", 0)) / 10_000_000.0
            tok = str(ch.get("text", "")).strip()
            if tok:
                words.append({"text": tok, "start": round(off, 3), "end": round(max(off + 0.05, off + dur), 3), "source": "edge_word_boundary"})
        elif ct == "SentenceBoundary":
            off = float(ch.get("offset", 0)) / 10_000_000.0
            dur = float(ch.get("duration", 0)) / 10_000_000.0
            sent = str(ch.get("text", "")).strip()
            if sent:
                sentences.append((sent, off, max(0.15, dur)))

    raw = b"".join(chunks)
    if len(raw) <= 1024:
        raise RuntimeError("Edge-TTS returned empty audio.")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(raw)
    if words:
        return words
    if sentences:
        expanded: list[dict] = []
        for s, off, dur in sentences:
            expanded.extend(_estimate_word_timings(s, dur, start_offset=off))
        return expanded
    return []


def synthesize_line_with_words(
    text: str,
    voice: str,
    rate: str,
    language: str = "vi",
    retries: int = 8,
) -> tuple[Path, list[dict]]:
    if language == "vi":
        v_low = voice.strip().lower()
        if v_low in FORBIDDEN_VIETNAMESE_VOICES or "hoaimy" in v_low or "gtts" in v_low:
            raise ValueError(f"Giọng '{voice}' bị cấm cho tiếng Việt; bắt buộc dùng vi-VN-NamMinhNeural.")

    clean = _sanitize_tts_text(text, language=language)
    MOTION_AUDIO_CACHE.mkdir(parents=True, exist_ok=True)
    fp = hashlib.sha256(f"motion_edge_v1|{voice}|{rate}|{clean}".encode("utf-8")).hexdigest()[:20]
    mp3_path = MOTION_AUDIO_CACHE / f"{fp}.mp3"
    words_path = MOTION_AUDIO_CACHE / f"{fp}.words.json"

    if mp3_path.exists() and mp3_path.stat().st_size > 2048 and words_path.exists():
        try:
            loaded = json.loads(words_path.read_text(encoding="utf-8"))
            if isinstance(loaded, list) and loaded:
                return mp3_path, loaded
        except Exception:
            pass

    last_err: Exception | None = None
    for attempt in range(1, retries + 1):
        b_mode = "WordBoundary" if attempt <= max(4, retries // 2) else "SentenceBoundary"
        try:
            words = asyncio.run(_edge_tts_stream_words(clean, voice, rate, mp3_path, language=language, boundary=b_mode))
            if mp3_path.exists() and mp3_path.stat().st_size > 2048:
                if not words:
                    words = _estimate_word_timings(clean, _probe_duration(mp3_path))
                words_path.write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
                return mp3_path, words
        except Exception as exc:
            last_err = exc
            time.sleep(min(3.0, 0.65 * attempt))
    raise RuntimeError(f"Edge-TTS failed after {retries} attempts: {last_err}")


def _write_mono_wav(path: Path, samples: np.ndarray) -> Path:
    pcm = (np.clip(samples, -0.98, 0.98) * 32767.0).astype(np.int16)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm.tobytes())
    return path


def _generate_historical_ambience(duration_sec: float) -> np.ndarray:
    """Epic subtle orchestral low drone + soft rhythmic war-drum heartbeat (0% Content ID risk)."""
    n = int(math.ceil(duration_sec * SAMPLE_RATE))
    t = np.linspace(0.0, duration_sec, n, endpoint=False, dtype=np.float32)
    lfo = 0.62 + 0.38 * np.sin(2.0 * np.pi * 0.14 * t)
    # Deep D-minor cinematic drone (D2=73.4Hz, A2=110Hz, F3=174.6Hz subtle)
    drone = (
        0.048 * np.sin(2.0 * np.pi * 73.42 * t)
        + 0.032 * np.sin(2.0 * np.pi * 110.0 * t) * lfo
        + 0.012 * np.sin(2.0 * np.pi * 174.61 * t + 0.4) * lfo
    )
    # Gentle distant taiko pulse (~86 BPM)
    pulse = np.maximum(0.0, np.sin(2.0 * np.pi * 1.43 * t)) ** 10
    drum = 0.035 * np.sin(2.0 * np.pi * 52.0 * t) * pulse
    sig = drone + drum
    fade = min(int(0.6 * SAMPLE_RATE), n // 4)
    if fade > 0:
        env = np.ones(n, dtype=np.float32)
        env[:fade] = np.linspace(0.0, 1.0, fade, dtype=np.float32)
        env[-fade:] = np.linspace(1.0, 0.0, fade, dtype=np.float32)
        sig *= env
    return sig.astype(np.float32)


def _generate_modern_thriller_ambience(duration_sec: float) -> np.ndarray:
    """Clean minimalist lab hum + subtle tense psychological pulse (0% Content ID risk)."""
    n = int(math.ceil(duration_sec * SAMPLE_RATE))
    t = np.linspace(0.0, duration_sec, n, endpoint=False, dtype=np.float32)
    lfo = 0.65 + 0.35 * np.sin(2.0 * np.pi * 0.18 * t)
    # Sterile modern sub-synth pad (C2=65.4Hz, G2=98Hz, subtle glassy 196Hz harmonic)
    pad = (
        0.044 * np.sin(2.0 * np.pi * 65.41 * t)
        + 0.024 * np.sin(2.0 * np.pi * 98.00 * t) * lfo
        + 0.008 * np.sin(2.0 * np.pi * 196.00 * t + 0.6) * lfo
    )
    # Subtle soft 60 BPM clock-like low pulse
    tick_env = np.maximum(0.0, np.sin(np.pi * 1.0 * t)) ** 24
    tick = 0.018 * np.sin(2.0 * np.pi * 840.0 * t) * tick_env
    sig = pad + tick
    fade = min(int(0.5 * SAMPLE_RATE), n // 4)
    if fade > 0:
        env = np.ones(n, dtype=np.float32)
        env[:fade] = np.linspace(0.0, 1.0, fade, dtype=np.float32)
        env[-fade:] = np.linspace(1.0, 0.0, fade, dtype=np.float32)
        sig *= env
    return sig.astype(np.float32)


def _generate_bunker_survival_ambience(duration_sec: float) -> np.ndarray:
    """Deep industrial steel-bunker hum + tense 78 BPM pulse + subtle sonar ping (0% Content ID risk)."""
    n = int(math.ceil(duration_sec * SAMPLE_RATE))
    t = np.linspace(0.0, duration_sec, n, endpoint=False, dtype=np.float32)
    lfo = 0.60 + 0.40 * np.sin(2.0 * np.pi * 0.11 * t)
    # Dark F-minor industrial drone (F1=43.65Hz, C2=65.41Hz, Ab2=103.83Hz subtle)
    drone = (
        0.048 * np.sin(2.0 * np.pi * 43.65 * t)
        + 0.036 * np.sin(2.0 * np.pi * 65.41 * t) * lfo
        + 0.011 * np.sin(2.0 * np.pi * 103.83 * t + 0.5) * lfo
    )
    # Subtle tense rhythmic heartbeat-bass (~78 BPM = 1.30 Hz)
    pulse = np.maximum(0.0, np.sin(np.pi * 1.30 * t)) ** 14
    bass = 0.028 * np.sin(2.0 * np.pi * 55.0 * t) * pulse
    # Very faint high ventilation metallic air shimmer
    shimmer = 0.004 * np.sin(2.0 * np.pi * 311.13 * t) * (0.5 + 0.5 * np.sin(2.0 * np.pi * 0.23 * t))
    sig = drone + bass + shimmer
    fade = min(int(0.6 * SAMPLE_RATE), n // 4)
    if fade > 0:
        env = np.ones(n, dtype=np.float32)
        env[:fade] = np.linspace(0.0, 1.0, fade, dtype=np.float32)
        env[-fade:] = np.linspace(1.0, 0.0, fade, dtype=np.float32)
        sig *= env
    return sig.astype(np.float32)


def _synth_historical_sfx(sfx_name: str) -> np.ndarray:
    rng = np.random.default_rng(abs(hash(sfx_name)) % (2**32))

    if sfx_name == "war_drum_boom":
        dur = 0.72
        t = np.linspace(0.0, dur, int(dur * SAMPLE_RATE), endpoint=False, dtype=np.float32)
        freq = 115.0 * np.exp(-5.0 * t) + 42.0
        phase = 2.0 * np.pi * np.cumsum(freq) / SAMPLE_RATE
        hit = 0.56 * np.sin(phase) * np.exp(-4.2 * t) + 0.14 * rng.normal(0, 1, len(t)) * np.exp(-22.0 * t)
        return hit.astype(np.float32)

    if sfx_name == "wood_crash":
        # Massive hull cracking against iron stakes + sub payoff boom!
        dur = 0.85
        t = np.linspace(0.0, dur, int(dur * SAMPLE_RATE), endpoint=False, dtype=np.float32)
        sub_f = 128.0 * np.exp(-6.5 * t) + 34.0
        sub = 0.60 * np.sin(2.0 * np.pi * np.cumsum(sub_f) / SAMPLE_RATE) * np.exp(-4.5 * t)
        cracks = 0.34 * rng.normal(0, 1, len(t)).astype(np.float32) * (np.exp(-12.0 * t) + 0.6 * np.exp(-28.0 * np.abs(t - 0.14)))
        chord = (0.18 * np.sin(2.0 * np.pi * 220.0 * t) + 0.14 * np.sin(2.0 * np.pi * 293.66 * t)) * np.exp(-5.5 * t)
        return (sub + cracks + chord).astype(np.float32)

    if sfx_name == "sword_clang":
        dur = 0.55
        t = np.linspace(0.0, dur, int(dur * SAMPLE_RATE), endpoint=False, dtype=np.float32)
        ring = (
            0.22 * np.sin(2.0 * np.pi * 1480.0 * t)
            + 0.16 * np.sin(2.0 * np.pi * 2210.0 * t)
            + 0.12 * np.sin(2.0 * np.pi * 3190.0 * t)
        ) * np.exp(-6.5 * t)
        scrape = 0.18 * rng.normal(0, 1, len(t)).astype(np.float32) * np.exp(-26.0 * t)
        return (ring + scrape).astype(np.float32)

    if sfx_name == "water_splash":
        dur = 0.60
        t = np.linspace(0.0, dur, int(dur * SAMPLE_RATE), endpoint=False, dtype=np.float32)
        noise = rng.normal(0, 1, len(t)).astype(np.float32)
        k = np.ones(12, dtype=np.float32) / 12.0
        smooth = np.convolve(noise, k, mode="same")
        env = np.sin(np.pi * (t / dur)) ** 0.9 * np.exp(-3.0 * t)
        return (0.36 * smooth * env).astype(np.float32)

    if sfx_name == "paper_flip":
        dur = 0.25
        t = np.linspace(0.0, dur, int(dur * SAMPLE_RATE), endpoint=False, dtype=np.float32)
        noise = rng.normal(0, 1, len(t)).astype(np.float32)
        k = np.ones(6, dtype=np.float32) / 6.0
        crisp = noise - np.convolve(noise, k, mode="same")
        return (0.28 * crisp * np.sin(np.pi * (t / dur)) * np.exp(-6.0 * t)).astype(np.float32)

    if sfx_name == "victory_horn":
        dur = 0.95
        t = np.linspace(0.0, dur, int(dur * SAMPLE_RATE), endpoint=False, dtype=np.float32)
        env = np.sin(np.pi * np.clip(t / dur, 0.0, 1.0)) ** 0.7
        brass = (
            0.22 * np.sin(2.0 * np.pi * 293.66 * t)
            + 0.16 * np.sin(2.0 * np.pi * 440.0 * t)
            + 0.10 * np.sin(2.0 * np.pi * 587.33 * t)
        ) * env
        return brass.astype(np.float32)

    if sfx_name == "hydraulic_door":
        dur = 0.72
        t = np.linspace(0.0, dur, int(dur * SAMPLE_RATE), endpoint=False, dtype=np.float32)
        hiss = 0.16 * rng.normal(0, 1, len(t)).astype(np.float32) * np.exp(-3.8 * t)
        thud_t = np.maximum(0.0, t - 0.34)
        thud_mask = (t >= 0.34).astype(np.float32)
        thud_f = 120.0 * np.exp(-10.0 * thud_t) + 38.0
        thud = 0.48 * np.sin(2.0 * np.pi * np.cumsum(thud_f * thud_mask) / SAMPLE_RATE) * np.exp(-8.5 * thud_t) * thud_mask
        latch = 0.18 * np.sin(2.0 * np.pi * 960.0 * thud_t) * np.exp(-24.0 * thud_t) * thud_mask
        return (hiss + thud + latch).astype(np.float32)

    if sfx_name == "clock_tick_echo":
        dur = 0.55
        t = np.linspace(0.0, dur, int(dur * SAMPLE_RATE), endpoint=False, dtype=np.float32)
        sig = np.zeros_like(t)
        for off, amp in ((0.0, 0.34), (0.18, 0.16), (0.36, 0.08)):
            dt = np.maximum(0.0, t - off)
            m = (t >= off).astype(np.float32)
            sig += amp * (np.sin(2.0 * np.pi * 1650.0 * dt) + 0.5 * np.sin(2.0 * np.pi * 3100.0 * dt)) * np.exp(-42.0 * dt) * m
        return sig.astype(np.float32)

    if sfx_name == "heartbeat_pulse":
        dur = 0.80
        t = np.linspace(0.0, dur, int(dur * SAMPLE_RATE), endpoint=False, dtype=np.float32)
        sig = np.zeros_like(t)
        for off, amp, f0 in ((0.02, 0.46, 72.0), (0.24, 0.34, 62.0)):
            dt = np.maximum(0.0, t - off)
            m = (t >= off).astype(np.float32)
            sig += amp * np.sin(2.0 * np.pi * f0 * dt) * np.exp(-11.0 * dt) * m
        return sig.astype(np.float32)

    if sfx_name == "neural_shock":
        # High-impact psychological twist hit: sub drop + crisp electric synapse burst!
        dur = 0.85
        t = np.linspace(0.0, dur, int(dur * SAMPLE_RATE), endpoint=False, dtype=np.float32)
        sub_f = 140.0 * np.exp(-7.2 * t) + 34.0
        sub = 0.62 * np.sin(2.0 * np.pi * np.cumsum(sub_f) / SAMPLE_RATE) * np.exp(-4.2 * t)
        zap = (
            0.22 * np.sin(2.0 * np.pi * (880.0 + 420.0 * np.sin(2.0 * np.pi * 38.0 * t)) * t) * np.exp(-10.0 * t)
            + 0.18 * rng.normal(0, 1, len(t)).astype(np.float32) * np.exp(-18.0 * t)
        )
        return (sub + zap).astype(np.float32)

    if sfx_name == "metal_tray_crash":
        # Loud stainless-steel cafeteria tray clattering violently on concrete floor (88 dB spike!)
        dur = 0.90
        t = np.linspace(0.0, dur, int(dur * SAMPLE_RATE), endpoint=False, dtype=np.float32)
        sig = np.zeros_like(t)
        for off, amp, fbase in ((0.00, 0.55, 760.0), (0.11, 0.34, 920.0), (0.24, 0.22, 1140.0), (0.37, 0.13, 840.0)):
            dt = np.maximum(0.0, t - off)
            m = (t >= off).astype(np.float32)
            clang = (
                0.50 * np.sin(2.0 * np.pi * fbase * dt)
                + 0.35 * np.sin(2.0 * np.pi * (fbase * 1.47) * dt)
                + 0.25 * np.sin(2.0 * np.pi * (fbase * 2.13) * dt)
                + 0.30 * rng.normal(0, 1, len(t)).astype(np.float32) * np.exp(-18.0 * dt)
            ) * np.exp(-9.5 * dt) * m
            sig += amp * clang
        sub = 0.42 * np.sin(2.0 * np.pi * 62.0 * t) * np.exp(-12.0 * t)
        return np.clip(sig + sub, -0.95, 0.95).astype(np.float32)

    if sfx_name == "alarm_siren_burst":
        # High-stakes bunker red-alert siren chirp + massive sub payoff drop!
        dur = 0.95
        t = np.linspace(0.0, dur, int(dur * SAMPLE_RATE), endpoint=False, dtype=np.float32)
        sub_f = 138.0 * np.exp(-6.8 * t) + 34.0
        sub = 0.62 * np.sin(2.0 * np.pi * np.cumsum(sub_f) / SAMPLE_RATE) * np.exp(-3.8 * t)
        siren_f = 740.0 + 260.0 * np.sin(2.0 * np.pi * 5.5 * t)
        siren = 0.24 * np.sin(2.0 * np.pi * np.cumsum(siren_f) / SAMPLE_RATE) * np.exp(-3.2 * t)
        beep_env = ((t % 0.22) < 0.11).astype(np.float32)
        beep = 0.14 * np.sin(2.0 * np.pi * 1480.0 * t) * beep_env * np.exp(-2.8 * t)
        return np.clip(sub + siren + beep, -0.95, 0.95).astype(np.float32)

    if sfx_name == "rule_chime_reveal":
        # Cold PA-system 3-tone bunker rule announcement chime
        dur = 0.85
        t = np.linspace(0.0, dur, int(dur * SAMPLE_RATE), endpoint=False, dtype=np.float32)
        sig = np.zeros_like(t)
        for off, freq, amp in ((0.00, 523.25, 0.26), (0.18, 659.25, 0.24), (0.36, 440.00, 0.30)):
            dt = np.maximum(0.0, t - off)
            m = (t >= off).astype(np.float32)
            sig += amp * (np.sin(2.0 * np.pi * freq * dt) + 0.35 * np.sin(2.0 * np.pi * freq * 2.0 * dt)) * np.exp(-6.2 * dt) * m
        return sig.astype(np.float32)

    if sfx_name == "door_sunlight":
        dur = 0.95
        t = np.linspace(0.0, dur, int(dur * SAMPLE_RATE), endpoint=False, dtype=np.float32)
        env = np.sin(np.pi * np.clip(t / dur, 0.0, 1.0)) ** 0.75
        chord = (
            0.18 * np.sin(2.0 * np.pi * 261.63 * t)
            + 0.15 * np.sin(2.0 * np.pi * 329.63 * t)
            + 0.13 * np.sin(2.0 * np.pi * 392.00 * t)
            + 0.09 * np.sin(2.0 * np.pi * 523.25 * t)
        ) * env
        return chord.astype(np.float32)

    # Default cinematic whoosh
    dur = 0.34
    t = np.linspace(0.0, dur, int(dur * SAMPLE_RATE), endpoint=False, dtype=np.float32)
    noise = rng.normal(0, 1, len(t)).astype(np.float32)
    k = np.ones(18, dtype=np.float32) / 18.0
    return (0.32 * np.convolve(noise, k, mode="same") * (np.sin(np.pi * t / dur) ** 1.4)).astype(np.float32)


def _apply_silence_dip(bed: np.ndarray, start_sec: float, end_sec: float, floor_gain: float = 0.04) -> None:
    n = len(bed)
    s0 = max(0, int(round(start_sec * SAMPLE_RATE)))
    s1 = min(n, int(round(end_sec * SAMPLE_RATE)))
    if s1 <= s0 + 16:
        return
    rd = min(int(0.035 * SAMPLE_RATE), (s1 - s0) // 3)
    ru = min(int(0.025 * SAMPLE_RATE), (s1 - s0) // 3)
    env = np.full(s1 - s0, floor_gain, dtype=np.float32)
    if rd > 0:
        env[:rd] = np.linspace(1.0, floor_gain, rd, dtype=np.float32)
    if ru > 0:
        env[-ru:] = np.linspace(floor_gain, 1.0, ru, dtype=np.float32)
    bed[s0:s1] *= env


def build_motion_audio(
    project: MotionProject,
    work_dir: Path,
    *,
    intro_lead_sec: float = 0.20,
    use_synthetic_voice: bool = False,
) -> dict:
    """Build 3-layer historical audio with exact WordBoundary timings & Silence->Payoff."""
    work_dir.mkdir(parents=True, exist_ok=True)
    timings: list[dict] = []
    silence_windows: list[dict] = []
    payoff_hits: list[dict] = []

    cursor = max(0.0, float(intro_lead_sec))
    pad_between = 0.24
    total_words = 0
    total_voice_sec = 0.0

    has_twist = any(sc.role == "twist" for sc in project.scenes)
    payoff_role = "twist" if has_twist else "climax"

    for idx, scene in enumerate(project.scenes):
        silence_lead = max(0.0, float(scene.silence_lead_sec or 0.0))
        if silence_lead <= 0.0 and project.silence_before_twist and scene.role == payoff_role and idx > 0:
            silence_lead = DEFAULT_SILENCE_BEFORE_TWIST_SEC

        if use_synthetic_voice:
            dur = max(1.4, float(scene.duration_hint))
            clip_wav = work_dir / f"scene_{scene.scene_id:02d}_voice.wav"
            t = np.linspace(0.0, dur, int(dur * SAMPLE_RATE), endpoint=False, dtype=np.float32)
            _write_mono_wav(clip_wav, 0.08 * np.sin(2.0 * np.pi * 210.0 * t))
            clip_path = clip_wav
            local_words = _estimate_word_timings(scene.narration, dur)
        else:
            clip_path, local_words = synthesize_line_with_words(
                text=scene.narration,
                voice=project.voice,
                rate=project.rate,
                language=project.language,
            )
            dur = _probe_duration(clip_path)

        slot_dur = silence_lead + dur + pad_between
        voice_start = cursor + silence_lead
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
        ]
        total_words += len(shifted_words)
        total_voice_sec += dur

        is_payoff = scene.role == payoff_role or silence_lead >= 0.25
        if silence_lead >= 0.15:
            silence_windows.append({"scene_id": scene.scene_id, "role": scene.role, "start": round(cursor, 3), "end": round(voice_start, 3), "duration_sec": round(silence_lead, 3)})

        timings.append(
            {
                "scene_id": scene.scene_id,
                "role": scene.role,
                "start": round(cursor, 3),
                "end": round(cursor + slot_dur, 3),
                "duration": round(slot_dur, 3),
                "silence_lead": round(silence_lead, 3),
                "voice_start": round(voice_start, 3),
                "voice_duration": round(dur, 3),
                "sfx": scene.sfx,
                "is_payoff": is_payoff,
                "clip_path": str(clip_path),
                "word_timings": shifted_words,
            }
        )
        cursor += slot_dur

    total_duration = max(1.5, round(cursor + 0.35, 3))

    # Mix continuous voice master via FFmpeg
    voice_master = work_dir / "voice_master.wav"
    cmd_v = ["ffmpeg", "-y"]
    filters: list[str] = []
    labels: list[str] = []
    for i, item in enumerate(timings):
        cmd_v.extend(["-i", item["clip_path"]])
        delay_ms = int(round(item["voice_start"] * 1000))
        lbl = f"v{i}"
        filters.append(
            f"[{i}:a]atrim=0:{item['voice_duration']:.3f},asetpts=PTS-STARTPTS,aresample={SAMPLE_RATE},"
            f"aformat=channel_layouts=mono,adelay={delay_ms}|{delay_ms}[{lbl}]"
        )
        labels.append(f"[{lbl}]")
    filters.append("".join(labels) + f"amix=inputs={len(timings)}:duration=longest:normalize=0,apad=whole_dur={total_duration:.3f}[vout]")
    cmd_v.extend(["-filter_complex", ";".join(filters), "-map", "[vout]", "-t", f"{total_duration:.3f}", "-ar", str(SAMPLE_RATE), "-ac", "1", str(voice_master)])
    subprocess.run(cmd_v, capture_output=True, text=True, check=True)

    # Layer 1 ambience + silence dips + Layer 2/3 themed SFX
    c_theme = getattr(project, "canvas_theme", "bach_dang_938")
    if c_theme == "white_room_72h":
        bed = _generate_modern_thriller_ambience(total_duration)
    elif c_theme == "bunker_series":
        bed = _generate_bunker_survival_ambience(total_duration)
    else:
        bed = _generate_historical_ambience(total_duration)
    for win in silence_windows:
        _apply_silence_dip(bed, win["start"], max(win["start"] + 0.12, win["end"] - 0.04), floor_gain=0.04)

    for item in timings:
        sfx_name = item["sfx"]
        if item.get("is_payoff"):
            hit_sfx = (
                sfx_name
                if sfx_name in ("wood_crash", "war_drum_boom", "neural_shock", "alarm_siren_burst", "metal_tray_crash")
                else "wood_crash"
            )
            wave_s = _synth_historical_sfx(hit_sfx) * DEFAULT_TWIST_SFX_GAIN
            at_sec = max(item["start"], item["voice_start"] - 0.05)
            s0 = int(round(at_sec * SAMPLE_RATE))
            s1 = min(len(bed), s0 + len(wave_s))
            if s1 > s0:
                bed[s0:s1] += wave_s[: s1 - s0]
            payoff_hits.append({"scene_id": item["scene_id"], "sfx": hit_sfx, "at_sec": round(at_sec, 3), "gain": DEFAULT_TWIST_SFX_GAIN})
            continue
        if not sfx_name or sfx_name == "none":
            continue
        wave_s = _synth_historical_sfx(sfx_name)
        s0 = int(round(item["start"] * SAMPLE_RATE))
        s1 = min(len(bed), s0 + len(wave_s))
        if s1 > s0:
            bed[s0:s1] += wave_s[: s1 - s0]

    soundbed_wav = work_dir / "soundbed.wav"
    _write_mono_wav(soundbed_wav, bed)

    master_m4a = work_dir / "master_audio.m4a"
    cmd_mix = [
        "ffmpeg",
        "-y",
        "-i",
        str(voice_master),
        "-i",
        str(soundbed_wav),
        "-filter_complex",
        "[0:a]volume=1.0[vo];[1:a]volume=0.58[bed];[vo][bed]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[out]",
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

    manifest = {
        "audio_path": str(master_m4a),
        "total_duration": total_duration,
        "voice": project.voice,
        "rate": project.rate,
        "audio_craft": {
            "silence_before_twist": project.silence_before_twist,
            "silence_windows": silence_windows,
            "payoff_hits": payoff_hits,
            "total_words_timed": total_words,
            "avg_words_per_sec": round(total_words / max(0.5, total_voice_sec), 2),
        },
        "scene_timings": timings,
    }
    (work_dir / "audio_timings.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest
