from __future__ import annotations

from array import array
import asyncio
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
from typing import Any
import wave

import edge_tts

from cinematic_3d_story_bot.config import VOICE_PROFILES, find_ffmpeg, find_ffprobe
from cinematic_3d_story_bot.schemas import StoryProject

SAMPLE_RATE = 48000


def _probe_duration(audio_path: Path) -> float:
    ffprobe = find_ffprobe()
    proc = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(audio_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(proc.stdout.strip())


def _sanitize_tts_text(text: str) -> str:
    cleaned = (
        text.replace("—", ", ")
        .replace("–", ", ")
        .replace("…", "...")
        .replace("“", '"')
        .replace("”", '"')
        .replace("Hôtel", "Hô ten")
        .replace("André", "An-đơ-rê")
    )
    return " ".join(cleaned.split()).strip()


def _estimate_word_timings(text: str, duration_sec: float) -> list[dict[str, Any]]:
    tokens = [tok for tok in re.findall(r"\S+", text.strip()) if tok]
    if not tokens or duration_sec <= 0:
        return []
    weights = [max(1.0, float(len(tok)) ** 0.72) for tok in tokens]
    total_w = sum(weights) or 1.0
    cur = 0.02
    usable = max(0.25, duration_sec * 0.96)
    out = []
    for tok, w in zip(tokens, weights):
        seg = usable * (w / total_w)
        out.append({"word": tok, "start": round(cur, 4), "end": round(cur + seg, 4)})
        cur += seg
    return out


async def _synthesize_edge_line(
    text: str,
    voice: str,
    rate: str,
    out_mp3: Path,
    words_cache: Path,
) -> list[dict[str, Any]]:
    if out_mp3.exists() and out_mp3.stat().st_size > 1000 and words_cache.exists():
        return json.loads(words_cache.read_text(encoding="utf-8"))

    clean_text = _sanitize_tts_text(text)
    last_err: Exception | None = None
    tmp_mp3 = out_mp3.with_suffix(".tmp.mp3")
    backoffs = [1.0, 2.0, 3.0, 4.5, 6.0, 8.0, 10.0, 12.0]
    for attempt in range(len(backoffs)):
        boundary = "WordBoundary" if attempt in (0, 1, 2, 4, 6) else "SentenceBoundary"
        try:
            comm = edge_tts.Communicate(text=clean_text, voice=voice, rate=rate, boundary=boundary)
            words: list[dict[str, Any]] = []
            with tmp_mp3.open("wb") as f:
                async for chunk in comm.stream():
                    ctype = chunk.get("type")
                    if ctype == "audio":
                        f.write(chunk["data"])
                    elif ctype == "WordBoundary":
                        start_s = float(chunk.get("offset", 0)) / 10_000_000.0
                        dur_s = float(chunk.get("duration", 0)) / 10_000_000.0
                        w_text = str(chunk.get("text", "")).strip()
                        if w_text:
                            words.append(
                                {
                                    "word": w_text,
                                    "start": round(start_s, 4),
                                    "end": round(start_s + max(0.04, dur_s), 4),
                                }
                            )
            if tmp_mp3.exists() and tmp_mp3.stat().st_size > 500:
                tmp_mp3.replace(out_mp3)
                if not words:
                    dur = _probe_duration(out_mp3)
                    words = _estimate_word_timings(text, dur)
                words_cache.write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
                return words
        except Exception as exc:
            last_err = exc
            if tmp_mp3.exists():
                try:
                    tmp_mp3.unlink()
                except OSError:
                    pass
            await asyncio.sleep(backoffs[attempt])

    raise RuntimeError(f"Edge TTS failed after {len(backoffs)} retries: {last_err}")


def _write_wav_float(path: Path, samples: list[float], sample_rate: int = SAMPLE_RATE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = array("h", (int(max(-1.0, min(1.0, s)) * 32767) for s in samples))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())


def _synthesize_procedural_bgm_and_sfx(
    total_duration: float,
    scene_timings: list[dict[str, Any]],
    out_wav: Path,
) -> None:
    """
    Fast (<0.5s even for 20-minute videos) procedural Parisian minor ambient bed + synced SFX cues.
    Synthesizes a seamless 16-second ambient tile at 22.05kHz, repeats it to total_duration,
    applies Silence->Payoff ducking, overlays crisp short SFX bursts, and writes 22.05kHz WAV
    (FFmpeg upsamples smoothly to 48kHz stereo during -14 LUFS mastering).
    """
    sr = 22050
    two_pi = 2.0 * math.pi
    chords = [
        (146.83, 220.00, 293.66, 349.23),  # Dm
        (116.54, 174.61, 233.08, 293.66),  # Bb
        (196.00, 233.08, 293.66, 392.00),  # Gm
        (110.00, 164.81, 220.00, 277.18),  # A7
    ]
    chord_len = 4.0
    tile_dur = chord_len * len(chords)  # 16.0s seamless loop
    tile_samples = int(tile_dur * sr)
    tile = [0.0] * tile_samples

    sin = math.sin
    exp = math.exp
    pi = math.pi

    for i in range(tile_samples):
        t = i / sr
        c_idx = int(t // chord_len) % len(chords)
        c_local = t - c_idx * chord_len
        bar_env = sin(pi * (c_local / chord_len)) ** 0.45
        f0, f1, f2, f3 = chords[c_idx]
        pad = 0.36 * sin(two_pi * f0 * t) + 0.18 * (sin(two_pi * f1 * t) + sin(two_pi * f2 * t) + sin(two_pi * f3 * t))
        pulse_t = t % 0.8
        note_f = chords[c_idx][(int(t / 0.8) % 3) + 1] * 2.0
        pluck = exp(-pulse_t * 7.5) * sin(two_pi * note_f * t)
        tile[i] = pad * 0.08 * bar_env + pluck * 0.04

    n_samples = int(math.ceil(total_duration * sr))
    reps = (n_samples // tile_samples) + 1
    buf = (tile * reps)[:n_samples]

    # Soft fade-in / fade-out
    fade_in_n = min(n_samples, int(1.2 * sr))
    for i in range(fade_in_n):
        buf[i] *= i / fade_in_n
    fade_out_n = min(n_samples, int(1.5 * sr))
    for k in range(fade_out_n):
        idx = n_samples - 1 - k
        buf[idx] *= k / fade_out_n

    # Duck heavily during Silence -> Loudest Payoff windows
    for st in scene_timings:
        sb = float(st.get("silence_before", 0.0))
        if sb > 0.05:
            a = max(0, int(float(st["start"]) * sr))
            b = min(n_samples, int((float(st["start"]) + sb) * sr))
            for i in range(a, b):
                buf[i] *= 0.08

    # Overlay short deterministic synced SFX cues
    for st in scene_timings:
        cue = st.get("sfx_cue", "none")
        if cue == "none":
            continue
        trigger_t = max(0.0, float(st["speech_start"]) - (0.06 if cue == "payoff_boom" else 0.02))
        start_idx = int(trigger_t * sr)

        if cue == "whoosh":
            n = int(0.28 * sr)
            for k in range(n):
                idx = start_idx + k
                if idx >= n_samples:
                    break
                u = k / n
                freq = 180.0 + 420.0 * sin(pi * u)
                buf[idx] += (0.16 * (sin(pi * u) ** 1.5)) * sin(two_pi * freq * (k / sr))
        elif cue == "paper":
            n = int(0.22 * sr)
            seed = 1234567
            for k in range(n):
                idx = start_idx + k
                if idx >= n_samples:
                    break
                seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
                noise = (seed / 0x7FFFFFFF) * 2.0 - 1.0
                u = k / n
                buf[idx] += (0.14 * sin(pi * u) * exp(-u * 2.8)) * noise
        elif cue == "coins":
            n = int(0.35 * sr)
            for k in range(n):
                idx = start_idx + k
                if idx >= n_samples:
                    break
                tk = k / sr
                buf[idx] += (0.14 * exp(-tk * 10.0)) * (sin(two_pi * 2400 * tk) + 0.6 * sin(two_pi * 3650 * tk))
        elif cue in ("stamp", "knock"):
            n = int(0.26 * sr)
            for k in range(n):
                idx = start_idx + k
                if idx >= n_samples:
                    break
                tk = k / sr
                freq = 130.0 * exp(-tk * 12.0) + 48.0
                buf[idx] += (0.34 * exp(-tk * 16.0)) * sin(two_pi * freq * tk)
        elif cue == "train_whistle":
            n = int(0.65 * sr)
            for k in range(n):
                idx = start_idx + k
                if idx >= n_samples:
                    break
                u = k / n
                env = sin(pi * u) ** 0.6
                tk = k / sr
                # Vintage steam train minor-third whistle (D5 + F5)
                buf[idx] += 0.14 * env * (sin(two_pi * 587.33 * tk) + 0.75 * sin(two_pi * 698.46 * tk))
        elif cue == "payoff_boom":
            n = int(0.72 * sr)
            for k in range(n):
                idx = start_idx + k
                if idx >= n_samples:
                    break
                tk = k / sr
                sub_f = 95.0 * exp(-tk * 5.0) + 38.0
                sub = 0.45 * exp(-tk * 4.2) * sin(two_pi * sub_f * tk)
                chord_stab = 0.18 * exp(-tk * 5.5) * (
                    sin(two_pi * 293.66 * tk) + sin(two_pi * 349.23 * tk) + sin(two_pi * 440.0 * tk)
                )
                buf[idx] += sub + chord_stab

    _write_wav_float(out_wav, buf, sr)


def build_story_audio(project: StoryProject, work_dir: Path) -> dict[str, Any]:
    """
    Synthesize per-scene Edge TTS voiceover with WordBoundary timestamps,
    build synchronized timeline, generate procedural BGM + SFX, and mix master to -14 LUFS.
    """
    work_dir.mkdir(parents=True, exist_ok=True)
    audio_dir = work_dir / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)

    profile = VOICE_PROFILES.get(project.language, VOICE_PROFILES["vi"])
    voice = profile["voice"]
    rate = profile["rate"]

    ffmpeg = find_ffmpeg()
    scene_timings: list[dict[str, Any]] = []
    concat_wav_parts: list[Path] = []

    cursor = 0.0

    async def _gen_all() -> list[tuple[Path, list[dict[str, Any]]]]:
        results = []
        total_sc = len(project.scenes)
        for idx, sc in enumerate(project.scenes, start=1):
            h = hashlib.sha256(f"{voice}|{rate}|{sc.narration}".encode("utf-8")).hexdigest()[:12]
            mp3_path = audio_dir / f"tts_{h}.mp3"
            words_path = audio_dir / f"tts_{h}.words.json"
            # Reuse legacy index-prefixed cache files if already synthesized for this exact narration hash
            if not (mp3_path.exists() and mp3_path.stat().st_size > 1000 and words_path.exists()):
                legacy_mp3s = [p for p in audio_dir.glob(f"*_{h}.mp3") if p.stat().st_size > 1000]
                if legacy_mp3s:
                    cand_mp3 = legacy_mp3s[0]
                    cand_words = cand_mp3.with_suffix(".words.json")
                    if cand_words.exists():
                        mp3_path = cand_mp3
                        words_path = cand_words
            was_cached = mp3_path.exists() and mp3_path.stat().st_size > 1000 and words_path.exists()
            words = await _synthesize_edge_line(sc.narration, voice, rate, mp3_path, words_path)
            if not was_cached:
                print(f"[audio] TTS {idx:02d}/{total_sc} ({sc.scene_id}) OK", flush=True)
                await asyncio.sleep(0.45)
            results.append((mp3_path, words))
        return results

    raw_tts = asyncio.run(_gen_all())

    for idx, (sc, (mp3_path, raw_words)) in enumerate(zip(project.scenes, raw_tts), start=1):
        speech_dur = _probe_duration(mp3_path)
        lead_silence = max(0.0, float(sc.silence_before_sec))
        tail_pause = max(0.2, float(sc.pause_after_sec))
        seg_dur = lead_silence + speech_dur + tail_pause

        # Convert scene MP3 -> padded 48kHz mono WAV with exact lead_silence + tail_pause
        padded_wav = audio_dir / f"scene_{idx:02d}_padded.wav"
        delay_ms = int(round(lead_silence * 1000))
        af_chain = f"adelay={delay_ms}|{delay_ms},apad=pad_dur={tail_pause:.3f},atrim=0:{seg_dur:.3f}"
        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-i",
                str(mp3_path),
                "-af",
                af_chain,
                "-ar",
                str(SAMPLE_RATE),
                "-ac",
                "1",
                str(padded_wav),
            ],
            capture_output=True,
            check=True,
        )
        concat_wav_parts.append(padded_wav)

        # Shift word boundaries to global timeline
        global_words = [
            {
                "word": w["word"],
                "start": round(cursor + lead_silence + w["start"], 4),
                "end": round(cursor + lead_silence + w["end"], 4),
            }
            for w in raw_words
        ]

        scene_timings.append(
            {
                "scene_id": sc.scene_id,
                "start": round(cursor, 4),
                "speech_start": round(cursor + lead_silence, 4),
                "speech_end": round(cursor + lead_silence + speech_dur, 4),
                "end": round(cursor + seg_dur, 4),
                "duration": round(seg_dur, 4),
                "silence_before": round(lead_silence, 4),
                "sfx_cue": sc.sfx_cue,
                "words": global_words,
            }
        )
        cursor += seg_dur

    total_duration = round(cursor, 3)

    # Concatenate voice track
    concat_list = audio_dir / "voice_concat.txt"
    concat_list.write_text(
        "\n".join(f"file '{p.resolve().as_posix()}'" for p in concat_wav_parts),
        encoding="utf-8",
    )
    voice_full_wav = audio_dir / "voice_full.wav"
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_list),
            "-c:a",
            "pcm_s16le",
            "-ar",
            str(SAMPLE_RATE),
            "-ac",
            "1",
            str(voice_full_wav),
        ],
        capture_output=True,
        check=True,
    )

    # Procedural BGM + SFX track
    bgm_sfx_wav = audio_dir / "bgm_sfx.wav"
    _synthesize_procedural_bgm_and_sfx(total_duration, scene_timings, bgm_sfx_wav)

    # Mix voice + BGM/SFX and master to -14 LUFS stereo 48kHz WAV
    master_wav = audio_dir / "master_14lufs.wav"
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-i",
            str(voice_full_wav),
            "-i",
            str(bgm_sfx_wav),
            "-filter_complex",
            "[0:a]volume=1.0[v];[1:a]volume=0.85[b];[v][b]amix=inputs=2:duration=first:dropout_transition=2,loudnorm=I=-14:TP=-1.5:LRA=9[out]",
            "-map",
            "[out]",
            "-ar",
            str(SAMPLE_RATE),
            "-ac",
            "2",
            "-c:a",
            "pcm_s16le",
            str(master_wav),
        ],
        capture_output=True,
        check=True,
    )

    meta = {
        "voice": voice,
        "rate": rate,
        "total_duration": total_duration,
        "master_audio_path": str(master_wav),
        "scene_timings": scene_timings,
    }
    (work_dir / "audio_timeline.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return meta
