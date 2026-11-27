from __future__ import annotations

import asyncio
import base64
import hashlib
import json
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path

import edge_tts
import requests

from emulator_bot.config import (
    CIT_TTS_API_KEY,
    CIT_TTS_BASE_URL,
    CIT_TTS_SPEED,
    CIT_TTS_VOICE,
    DEFAULT_TTS_PROVIDER,
    DEFAULT_TTS_RATE,
    DEFAULT_TTS_VOICE,
    find_ffprobe,
)
from emulator_bot.schemas import StoryboardBeat


@dataclass
class WordTiming:
    text: str
    start_sec: float
    end_sec: float


@dataclass
class BeatAudio:
    beat_index: int
    audio_path: Path
    duration_sec: float
    engine: str
    word_timings: list[WordTiming] = field(default_factory=list)
    sentence_cues: list[WordTiming] = field(default_factory=list)


def probe_audio_duration(audio_path: Path) -> float:
    """Measure exact audio duration using ffprobe."""
    ffprobe_bin = find_ffprobe()
    cmd = [
        str(ffprobe_bin),
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "json",
        str(audio_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
    data = json.loads(proc.stdout)
    return float(data["format"]["duration"])


def _cit_headers() -> dict[str, str]:
    headers = {"Content-Type": "application/json"}
    if CIT_TTS_API_KEY:
        headers["X-API-Key"] = CIT_TTS_API_KEY
    return headers


def check_cit_voice_studio(base_url: str = CIT_TTS_BASE_URL) -> dict | None:
    """Return health JSON if CIT Voice Studio local API is online and ready, else None."""
    try:
        r = requests.get(f"{base_url.rstrip('/')}/health", headers=_cit_headers(), timeout=2.0)
        if r.status_code == 200:
            data = r.json()
            if str(data.get("status", "")).lower() == "ok":
                return data
    except requests.RequestException:
        pass
    return None


def _synth_cit_once(
    text: str,
    out_wav: Path,
    *,
    base_url: str = CIT_TTS_BASE_URL,
    voice_id: str = CIT_TTS_VOICE,
    speed: float = CIT_TTS_SPEED,
) -> list[WordTiming]:
    """Synthesize high-quality 48kHz Vietnamese WAV + sentence cues via CIT Voice Studio."""
    payload = {
        "text": text,
        "voice_id": voice_id,
        "speed": speed,
        "temperature": 0.7,
        "format": "wav",
        "use_pronunciation_dict": True,
    }
    # Prefer /api/tts/generate-with-subtitles for exact sentence cues
    r = requests.post(
        f"{base_url.rstrip('/')}/api/tts/generate-with-subtitles",
        headers=_cit_headers(),
        json=payload,
        timeout=90,
    )
    if r.status_code == 200 and "application/json" in (r.headers.get("content-type") or "").lower():
        data = r.json()
        audio_b64 = data.get("audio_base64")
        if audio_b64:
            out_wav.write_bytes(base64.b64decode(audio_b64))
            cues: list[WordTiming] = []
            for c in data.get("cues", []):
                cues.append(
                    WordTiming(
                        text=str(c.get("text", "")).strip(),
                        start_sec=float(c.get("start", 0.0)),
                        end_sec=float(c.get("end", 0.0)),
                    )
                )
            return cues

    # Fallback to /api/tts/generate binary WAV endpoint
    r2 = requests.post(
        f"{base_url.rstrip('/')}/api/tts/generate",
        headers=_cit_headers(),
        json=payload,
        timeout=90,
    )
    r2.raise_for_status()
    if not r2.content:
        raise RuntimeError("CIT Voice Studio returned empty audio.")
    out_wav.write_bytes(r2.content)
    return []


async def _synth_edge_tts_once(
    text: str,
    out_path: Path,
    voice: str,
    rate: str,
) -> list[WordTiming]:
    comm = edge_tts.Communicate(
        text,
        voice,
        rate=rate,
        boundary="WordBoundary",
        connect_timeout=8,
        receive_timeout=15,
    )
    audio_chunks: list[bytes] = []
    timings: list[WordTiming] = []
    async for chunk in comm.stream():
        ctype = chunk.get("type")
        if ctype == "audio":
            audio_chunks.append(chunk["data"])
        elif ctype == "WordBoundary":
            offset_s = float(chunk.get("offset", 0)) / 10_000_000.0
            dur_s = float(chunk.get("duration", 0)) / 10_000_000.0
            timings.append(
                WordTiming(
                    text=str(chunk.get("text", "")),
                    start_sec=offset_s,
                    end_sec=offset_s + max(0.05, dur_s),
                )
            )
    if not audio_chunks:
        raise RuntimeError("edge-tts returned 0 audio bytes.")
    out_path.write_bytes(b"".join(audio_chunks))
    return timings


def _synth_gtts_fallback(text: str, out_path: Path) -> None:
    from gtts import gTTS

    tts = gTTS(text=text, lang="vi", slow=False)
    tts.save(str(out_path))


def _cache_fingerprint(text: str, provider: str, voice: str, rate_or_speed: str) -> str:
    h = hashlib.sha256(f"{provider}|{voice}|{rate_or_speed}|{text}".encode("utf-8")).hexdigest()
    return h[:16]


def synthesize_beat_audio(
    beat: StoryboardBeat,
    out_base_no_ext: Path,
    *,
    provider: str = "edge",
    voice: str = DEFAULT_TTS_VOICE,
    rate: str = DEFAULT_TTS_RATE,
    cit_voice: str = CIT_TTS_VOICE,
    cit_speed: float = CIT_TTS_SPEED,
    retries: int = 2,
) -> BeatAudio:
    """Generate beat voiceover via CIT Voice Studio (48kHz WAV) or Edge TTS (MP3) with gTTS fallback & cache."""
    out_base_no_ext.parent.mkdir(parents=True, exist_ok=True)
    ext = ".wav" if provider == "cit" else ".mp3"
    out_path = out_base_no_ext.with_suffix(ext)
    meta_path = out_base_no_ext.with_suffix(".meta.json")
    active_voice = cit_voice if provider == "cit" else voice
    speed_key = str(cit_speed) if provider == "cit" else rate
    fp = _cache_fingerprint(beat.narration, provider, active_voice, speed_key)

    # Reuse cached audio & timings if text + voice + provider match cleanly
    if out_path.exists() and out_path.stat().st_size > 1000 and meta_path.exists():
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            if meta.get("fingerprint") == fp:
                return BeatAudio(
                    beat_index=beat.beat_index,
                    audio_path=out_path,
                    duration_sec=float(meta["duration_sec"]),
                    engine=str(meta["engine"]),
                    word_timings=[WordTiming(**w) for w in meta.get("word_timings", [])],
                    sentence_cues=[WordTiming(**c) for c in meta.get("sentence_cues", [])],
                )
        except (json.JSONDecodeError, KeyError, TypeError):
            pass

    word_timings: list[WordTiming] = []
    sentence_cues: list[WordTiming] = []
    engine = f"edge-tts ({voice})"
    last_err: Exception | None = None

    if provider == "cit":
        try:
            sentence_cues = _synth_cit_once(beat.narration, out_path, voice_id=cit_voice, speed=cit_speed)
            engine = f"CIT Voice Studio ({cit_voice})"
        except Exception as exc:
            last_err = exc
            # Seamless fallback to Edge TTS (.mp3) if CIT errors mid-run
            out_path = out_base_no_ext.with_suffix(".mp3")
            provider = "edge"

    if provider != "cit":
        for attempt in range(1, retries + 1):
            try:
                word_timings = asyncio.run(
                    asyncio.wait_for(_synth_edge_tts_once(beat.narration, out_path, voice, rate), timeout=20.0)
                )
                engine = f"edge-tts ({voice})"
                break
            except Exception as exc:
                last_err = exc
                if attempt < retries:
                    time.sleep(float(attempt))
        else:
            engine = f"gTTS-fallback (after {type(last_err).__name__})"
            _synth_gtts_fallback(beat.narration, out_path)
            word_timings = []

    duration = probe_audio_duration(out_path)
    meta_payload = {
        "fingerprint": fp,
        "engine": engine,
        "duration_sec": duration,
        "word_timings": [w.__dict__ for w in word_timings],
        "sentence_cues": [c.__dict__ for c in sentence_cues],
    }
    meta_path.write_text(json.dumps(meta_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    return BeatAudio(
        beat_index=beat.beat_index,
        audio_path=out_path,
        duration_sec=duration,
        engine=engine,
        word_timings=word_timings,
        sentence_cues=sentence_cues,
    )


def resolve_tts_provider(requested: str = DEFAULT_TTS_PROVIDER) -> tuple[str, dict | None]:
    req = requested.strip().lower()
    if req == "cit":
        health = check_cit_voice_studio()
        if health is None:
            raise RuntimeError(
                f"Không kết nối được CIT Voice Studio tại {CIT_TTS_BASE_URL}/health. "
                "Hãy mở ứng dụng CIT Voice Studio hoặc dùng --tts-provider auto."
            )
        return "cit", health
    if req == "auto":
        health = check_cit_voice_studio()
        if health is not None:
            return "cit", health
        return "edge", None
    return "edge", None


def synthesize_all_beats(
    beats: list[StoryboardBeat],
    work_dir: Path,
    *,
    provider: str = DEFAULT_TTS_PROVIDER,
    voice: str = DEFAULT_TTS_VOICE,
    rate: str = DEFAULT_TTS_RATE,
    cit_voice: str = CIT_TTS_VOICE,
    cit_speed: float = CIT_TTS_SPEED,
) -> list[BeatAudio]:
    """Synthesize audio sequentially for every beat in a script (auto CIT Voice Studio -> Edge TTS -> gTTS)."""
    resolved_provider, _ = resolve_tts_provider(provider)
    audio_dir = work_dir / "audio_beats"
    audio_dir.mkdir(parents=True, exist_ok=True)
    results: list[BeatAudio] = []
    for idx, beat in enumerate(beats):
        if idx > 0 and resolved_provider == "edge":
            time.sleep(0.35)
        results.append(
            synthesize_beat_audio(
                beat,
                audio_dir / f"beat_{beat.beat_index:02d}",
                provider=resolved_provider,
                voice=voice,
                rate=rate,
                cit_voice=cit_voice,
                cit_speed=cit_speed,
            )
        )
    return results
