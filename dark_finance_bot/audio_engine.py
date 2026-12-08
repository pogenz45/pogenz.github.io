from __future__ import annotations

import asyncio
import math
import re
import struct
import subprocess
import wave
from dataclasses import dataclass, field
from pathlib import Path

import edge_tts

from .config import (
    BGM_GAIN_DB,
    COVER_FLASH_FRAMES,
    OUTRO_HOLD_FRAMES,
    SCENE_PAD_FRAMES,
    TARGET_LRA,
    TARGET_LUFS,
    TARGET_TRUE_PEAK_DB,
    VIDEO_FPS,
    find_ffmpeg,
    find_ffprobe,
)
from .schemas import DarkFinanceEpisode, SubBeatSpec

SAMPLE_RATE = 44100


@dataclass
class WordTiming:
    text: str
    start_sec: float
    end_sec: float


@dataclass
class ResolvedSubBeat:
    trigger_frame: int
    action: str
    label: str
    matched_word: bool = True


@dataclass
class SceneTiming:
    scene_id: str
    audio_path: Path
    start_frame: int
    duration_frames: int
    speech_sec: float
    word_timings: list[WordTiming] = field(default_factory=list)
    resolved_sub_beats: list[ResolvedSubBeat] = field(default_factory=list)
    voice_envelope: list[float] = field(default_factory=list)


@dataclass
class MixedAudioPackage:
    mixed_wav: Path
    voice_only_wav: Path
    bgm_wav: Path
    total_frames: int
    total_duration_sec: float
    scene_timings: list[SceneTiming]


def _sanitize_tts(text: str) -> str:
    return (
        text.replace("—", ", ")
        .replace("–", ", ")
        .replace("…", "...")
        .replace("“", '"')
        .replace("”", '"')
        .replace("·", ", ")
        .strip()
    )


def probe_duration_sec(media_path: Path) -> float:
    cmd = [
        find_ffprobe(),
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(media_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return max(0.4, float(res.stdout.strip()))


async def _synth_edge_tts_file(
    text: str,
    out_mp3: Path,
    voice: str,
    rate: str,
    max_attempts: int = 5,
) -> list[WordTiming]:
    """Stream Edge TTS with WordBoundary timestamps and resilient retry on transient drops."""
    clean_text = _sanitize_tts(text)
    last_err: Exception | None = None
    for attempt in range(1, max_attempts + 1):
        try:
            communicate = edge_tts.Communicate(
                clean_text,
                voice=voice,
                rate=rate,
                boundary="WordBoundary",
            )
            audio_chunks = bytearray()
            words: list[WordTiming] = []
            async for chunk in communicate.stream():
                ctype = chunk.get("type")
                if ctype == "audio":
                    audio_chunks.extend(chunk["data"])
                elif ctype == "WordBoundary":
                    start_s = float(chunk.get("offset", 0)) / 1e7
                    dur_s = float(chunk.get("duration", 0)) / 1e7
                    wtxt = str(chunk.get("text", "")).strip()
                    if wtxt:
                        words.append(WordTiming(text=wtxt, start_sec=start_s, end_sec=start_s + dur_s))
            if not audio_chunks:
                raise RuntimeError("Edge TTS returned empty audio stream")
            out_mp3.write_bytes(bytes(audio_chunks))
            return words
        except Exception as exc:
            last_err = exc
            if attempt < max_attempts:
                wait_sec = min(12.0, 1.5 * (2 ** (attempt - 1)))
                print(
                    f"[dark_finance_bot] Edge TTS retry {attempt}/{max_attempts - 1} in {wait_sec:.1f}s ({type(exc).__name__})",
                    flush=True,
                )
                await asyncio.sleep(wait_sec)
    raise RuntimeError(f"Edge TTS failed after {max_attempts} attempts: {last_err}") from last_err


def _norm_tokens(text: str) -> list[str]:
    return [t for t in re.findall(r"[^\W_]+", (text or "").lower(), flags=re.UNICODE) if t]


def resolve_sub_beat_frames(
    sub_beats: list[SubBeatSpec],
    word_timings: list[WordTiming],
    speech_sec: float,
    duration_frames: int,
    fps: int = VIDEO_FPS,
) -> list[ResolvedSubBeat]:
    """Map each sub_beat trigger_phrase to its exact spoken frame inside 0..duration_frames."""
    if not sub_beats:
        return []
    wt_tokens = [(_norm_tokens(w.text)[0] if _norm_tokens(w.text) else "", w.start_sec) for w in word_timings]
    resolved: list[ResolvedSubBeat] = []
    last_frame = 0

    for sb in sub_beats:
        phrase_toks = _norm_tokens(sb.trigger_phrase)
        matched_sec: float | None = None
        if phrase_toks and wt_tokens:
            plen = len(phrase_toks)
            for idx in range(0, max(0, len(wt_tokens) - plen + 1)):
                window = [wt_tokens[idx + k][0] for k in range(plen)]
                if window == phrase_toks:
                    cand_frame = int(round(wt_tokens[idx][1] * fps))
                    if cand_frame >= max(0, last_frame - 6):
                        matched_sec = wt_tokens[idx][1]
                        break
            # Relaxed single-keyword fallback inside phrase if exact multi-word missed
            if matched_sec is None and plen > 1:
                key_tok = max(phrase_toks, key=len)
                for tok, sec in wt_tokens:
                    if tok == key_tok and int(round(sec * fps)) >= last_frame:
                        matched_sec = sec
                        break

        if matched_sec is not None:
            t_frame = max(0, min(duration_frames - 12, int(round(matched_sec * fps))))
            resolved.append(ResolvedSubBeat(trigger_frame=t_frame, action=sb.action, label=sb.label, matched_word=True))
            last_frame = t_frame
        else:
            fallback_f = max(0, min(duration_frames - 12, int(round(sb.fallback_pct * speech_sec * fps))))
            t_frame = max(last_frame + 10, fallback_f) if resolved else fallback_f
            t_frame = min(duration_frames - 12, t_frame)
            resolved.append(ResolvedSubBeat(trigger_frame=t_frame, action=sb.action, label=sb.label, matched_word=False))
            last_frame = t_frame

    return resolved


def extract_voice_envelope(wav_path: Path, num_frames: int, fps: int = VIDEO_FPS) -> list[float]:
    """Compute smooth per-frame normalized voice RMS amplitude (0.0..1.0) in pure Python."""
    if num_frames <= 0 or not wav_path.exists():
        return []
    with wave.open(str(wav_path), "rb") as wf:
        sr = wf.getframerate()
        nch = wf.getnchannels()
        sw = wf.getsampwidth()
        total_samples = wf.getnframes()
        raw = wf.readframes(total_samples)

    if sw != 2 or total_samples == 0:
        return [0.0] * num_frames

    samples_per_frame = max(1, int(round(sr / fps)))
    stride = max(1, samples_per_frame // 24)  # subsample ~24 points/frame -> ultra-fast (<20ms/video)
    raw_rms: list[float] = []
    bytes_per_sample_frame = 2 * nch

    for f in range(num_frames):
        s_start = f * samples_per_frame
        s_end = min(total_samples, s_start + samples_per_frame)
        if s_start >= total_samples:
            raw_rms.append(0.0)
            continue
        acc = 0.0
        cnt = 0
        for s in range(s_start, s_end, stride):
            pos = s * bytes_per_sample_frame
            if pos + 2 <= len(raw):
                val = struct.unpack_from("<h", raw, pos)[0] / 32768.0
                acc += val * val
                cnt += 1
        raw_rms.append(math.sqrt(acc / cnt) if cnt > 0 else 0.0)

    peak = max(raw_rms) if raw_rms else 0.0
    if peak < 1e-4:
        return [0.0] * num_frames

    # Normalize against 92nd percentile so loud spikes don't flatten normal speech gestures
    sorted_vals = sorted(raw_rms)
    ref_peak = max(1e-4, sorted_vals[int(len(sorted_vals) * 0.92)])
    norm = [min(1.0, v / ref_peak) for v in raw_rms]

    # 11-frame triangular-weighted low-pass filter (~0.37s inertia -> silky human gesture motion, zero twitch)
    smooth: list[float] = []
    radius = 5
    for i in range(len(norm)):
        w_sum = 0.0
        v_sum = 0.0
        for d in range(-radius, radius + 1):
            j = i + d
            if 0 <= j < len(norm):
                w = float(radius + 1 - abs(d))
                w_sum += w
                v_sum += norm[j] * w
        smooth.append(round(v_sum / max(1e-6, w_sum), 3))
    return smooth


def generate_ambient_bgm_wav(
    out_wav: Path,
    duration_sec: float,
    mood: str = "luxury_piano",
    scene_change_secs: list[float] | None = None,
) -> Path:
    """Fast pure-Python copyright-free dark cinematic piano/pad BGM (4-bar seamless loop + FFmpeg extend)."""
    # Chord progressions in Hz (A minor / D minor / C minor atmospheric piano intervals)
    if mood == "thriller_pulse":
        chords = [
            (110.00, 130.81, 164.81, 246.94),
            (103.83, 130.81, 164.81, 220.00),
            (98.00, 123.47, 146.83, 220.00),
            (87.31, 110.00, 130.81, 196.00),
        ]
        bar_sec = 4.0
        pulse_hz = 2.0
    elif mood == "cosmic_piano":
        chords = [
            (130.81, 196.00, 246.94, 329.63),
            (110.00, 164.81, 220.00, 261.63),
            (87.31, 130.81, 174.61, 261.63),
            (98.00, 146.83, 196.00, 293.66),
        ]
        bar_sec = 4.5
        pulse_hz = 1.0
    else:  # luxury_piano
        chords = [
            (110.00, 164.81, 220.00, 261.63),
            (87.31, 130.81, 174.61, 220.00),
            (130.81, 164.81, 196.00, 246.94),
            (98.00, 146.83, 196.00, 246.94),
        ]
        bar_sec = 4.0
        pulse_hz = 1.25

    # Generate only ONE 4-bar cycle (16-18s at 22050 Hz -> ~8x faster, then FFmpeg loops & resamples to 44100 Hz)
    loop_sec = min(duration_sec, bar_sec * len(chords))
    synth_sr = 22050
    loop_samples = max(synth_sr, int(math.ceil(loop_sec * synth_sr)))
    two_pi = 2.0 * math.pi
    loop_wav = out_wav.with_name(out_wav.stem + "_loop.wav")
    out_wav.parent.mkdir(parents=True, exist_ok=True)

    frames = bytearray(loop_samples * 4)
    offset = 0
    for i in range(loop_samples):
        t = i / synth_sr
        chord_idx = int(t / bar_sec) % len(chords)
        bar_pos = t % bar_sec
        c = chords[chord_idx]

        attack = min(1.0, bar_pos / 0.08)
        piano_env = attack * math.exp(-bar_pos * 0.72)

        arp_idx = int((bar_pos / bar_sec) * 4) % 4
        arp_pos = bar_pos % (bar_sec / 4.0)
        arp_env = min(1.0, arp_pos / 0.025) * math.exp(-arp_pos * 2.6)
        arp_freq = c[arp_idx] * 2.0

        pad = (
            0.26 * math.sin(two_pi * c[0] * t)
            + 0.18 * math.sin(two_pi * c[1] * t)
            + 0.14 * math.sin(two_pi * c[2] * t)
            + 0.10 * math.sin(two_pi * c[3] * t)
        ) * (0.55 + 0.45 * piano_env)

        arp = (
            0.20 * math.sin(two_pi * arp_freq * t)
            + 0.06 * math.sin(two_pi * arp_freq * 2.0 * t)
        ) * arp_env

        sub_pulse = 0.08 * math.sin(two_pi * (c[0] * 0.5) * t) * (
            0.7 + 0.3 * math.sin(two_pi * pulse_hz * t)
        )

        # Tiny edge cross-taper for click-free loop seam
        edge = 1.0
        if t < 0.04:
            edge = t / 0.04
        elif t > loop_sec - 0.04:
            edge = max(0.0, (loop_sec - t) / 0.04)

        base_l = (pad + arp * 0.92 + sub_pulse) * edge * 0.42
        base_r = (pad + arp * 1.08 + sub_pulse) * edge * 0.42

        sl = max(-32767, min(32767, int(base_l * 32767)))
        sr = max(-32767, min(32767, int(base_r * 32767)))
        struct.pack_into("<hh", frames, offset, sl, sr)
        offset += 4

    with wave.open(str(loop_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(synth_sr)
        wf.writeframes(frames)

    fade_out_start = max(0.2, duration_sec - 1.2)
    subprocess.run(
        [
            find_ffmpeg(),
            "-y",
            "-stream_loop",
            "-1",
            "-i",
            str(loop_wav),
            "-t",
            f"{duration_sec:.4f}",
            "-af",
            f"afade=t=in:st=0:d=0.8,afade=t=out:st={fade_out_start:.3f}:d=1.2",
            "-ar",
            str(SAMPLE_RATE),
            "-ac",
            "2",
            str(out_wav),
        ],
        check=True,
        capture_output=True,
    )
    loop_wav.unlink(missing_ok=True)
    return out_wav


def build_episode_audio(
    episode: DarkFinanceEpisode,
    work_dir: Path,
    external_voice_wav: Path | None = None,
) -> MixedAudioPackage:
    """Synthesize per-scene Vietnamese Edge TTS, align exact frame timeline, and mix -14 LUFS audio."""
    work_dir.mkdir(parents=True, exist_ok=True)
    ffmpeg = find_ffmpeg()

    scene_timings: list[SceneTiming] = []
    cur_frame = COVER_FLASH_FRAMES
    concat_parts: list[Path] = []

    if external_voice_wav and external_voice_wav.exists():
        # Optional human / ElevenLabs single-track mode: split duration proportionally by word count
        total_speech_sec = probe_duration_sec(external_voice_wav)
        weights = [max(1, len(s.narration.split())) for s in episode.scenes]
        w_sum = sum(weights)
        for s, w in zip(episode.scenes, weights):
            seg_sec = total_speech_sec * (w / w_sum)
            dur_f = max(VIDEO_FPS * 3, int(round(seg_sec * VIDEO_FPS)))
            scene_timings.append(
                SceneTiming(
                    scene_id=s.id,
                    audio_path=external_voice_wav,
                    start_frame=cur_frame,
                    duration_frames=dur_f,
                    speech_sec=seg_sec,
                )
            )
            cur_frame += dur_f
        total_frames = cur_frame + OUTRO_HOLD_FRAMES
        total_dur_sec = total_frames / VIDEO_FPS
        voice_only_wav = work_dir / "voice_only.wav"
        delay_ms = int(round((COVER_FLASH_FRAMES / VIDEO_FPS) * 1000))
        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-i",
                str(external_voice_wav),
                "-af",
                f"adelay={delay_ms}|{delay_ms},apad=whole_dur={total_dur_sec:.3f}",
                "-ar",
                str(SAMPLE_RATE),
                "-ac",
                "2",
                str(voice_only_wav),
            ],
            check=True,
            capture_output=True,
        )
    else:
        # Synthesize each scene cleanly with Edge TTS (vi-VN-NamMinhNeural) + WordBoundary timestamps
        scene_words_map: dict[str, list[WordTiming]] = {}

        async def _run_all() -> None:
            for idx, scene in enumerate(episode.scenes):
                mp3_path = work_dir / f"scene_{idx:02d}_{scene.id}.mp3"
                words = await _synth_edge_tts_file(
                    text=scene.narration,
                    out_mp3=mp3_path,
                    voice=episode.voice,
                    rate=episode.voice_rate,
                )
                scene_words_map[scene.id] = words
                if idx < len(episode.scenes) - 1:
                    await asyncio.sleep(0.45)

        asyncio.run(_run_all())

        # Create cover flash lead silence (0.20s)
        lead_sil = work_dir / "lead_silence.wav"
        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-f",
                "lavfi",
                "-i",
                f"anullsrc=r={SAMPLE_RATE}:cl=stereo",
                "-t",
                f"{COVER_FLASH_FRAMES / VIDEO_FPS:.3f}",
                str(lead_sil),
            ],
            check=True,
            capture_output=True,
        )
        concat_parts.append(lead_sil)

        for idx, scene in enumerate(episode.scenes):
            mp3_path = work_dir / f"scene_{idx:02d}_{scene.id}.mp3"
            wav_path = work_dir / f"scene_{idx:02d}_{scene.id}.wav"
            speech_sec = probe_duration_sec(mp3_path)
            is_last = idx == len(episode.scenes) - 1
            pad_frames = OUTRO_HOLD_FRAMES if is_last else SCENE_PAD_FRAMES
            speech_frames = max(VIDEO_FPS * 2, int(math.ceil(speech_sec * VIDEO_FPS)))
            dur_frames = speech_frames + pad_frames
            exact_seg_sec = dur_frames / VIDEO_FPS

            subprocess.run(
                [
                    ffmpeg,
                    "-y",
                    "-i",
                    str(mp3_path),
                    "-af",
                    f"apad=whole_dur={exact_seg_sec:.4f}",
                    "-t",
                    f"{exact_seg_sec:.4f}",
                    "-ar",
                    str(SAMPLE_RATE),
                    "-ac",
                    "2",
                    str(wav_path),
                ],
                check=True,
                capture_output=True,
            )

            w_timings = scene_words_map.get(scene.id, [])
            resolved_sbs = resolve_sub_beat_frames(
                sub_beats=scene.sub_beats,
                word_timings=w_timings,
                speech_sec=speech_sec,
                duration_frames=dur_frames,
                fps=VIDEO_FPS,
            )
            envelope = extract_voice_envelope(wav_path, num_frames=dur_frames, fps=VIDEO_FPS)

            scene_timings.append(
                SceneTiming(
                    scene_id=scene.id,
                    audio_path=wav_path,
                    start_frame=cur_frame,
                    duration_frames=dur_frames,
                    speech_sec=speech_sec,
                    word_timings=w_timings,
                    resolved_sub_beats=resolved_sbs,
                    voice_envelope=envelope,
                )
            )
            concat_parts.append(wav_path)
            cur_frame += dur_frames

        total_frames = cur_frame
        total_dur_sec = total_frames / VIDEO_FPS

        # Concatenate exact frame-aligned voice track
        concat_list = work_dir / "voice_concat.txt"
        concat_list.write_text(
            "\n".join(f"file '{p.resolve().as_posix()}'" for p in concat_parts),
            encoding="utf-8",
        )
        voice_only_wav = work_dir / "voice_only.wav"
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
                "-ar",
                str(SAMPLE_RATE),
                "-ac",
                "2",
                str(voice_only_wav),
            ],
            check=True,
            capture_output=True,
        )

    # Synthesize matching dark ambient BGM + subtle transition chimes
    scene_change_secs = [st.start_frame / VIDEO_FPS for st in scene_timings[1:]]
    bgm_wav = work_dir / "bgm_ambient.wav"
    generate_ambient_bgm_wav(
        out_wav=bgm_wav,
        duration_sec=total_dur_sec,
        mood=episode.bgm_mood,
        scene_change_secs=scene_change_secs,
    )

    # Mix voice + quiet cinematic BGM and normalize to -14 LUFS broadcast standard
    mixed_wav = work_dir / "final_audio_mix.wav"
    filter_complex = (
        f"[0:a]highpass=f=75,acompressor=threshold=-18dB:ratio=2.5:attack=10:release=120[v];"
        f"[1:a]volume={BGM_GAIN_DB}dB[b];"
        f"[v][b]amix=inputs=2:duration=first:dropout_transition=2:normalize=0,"
        f"loudnorm=I={TARGET_LUFS}:TP={TARGET_TRUE_PEAK_DB}:LRA={TARGET_LRA}[out]"
    )
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-i",
            str(voice_only_wav),
            "-i",
            str(bgm_wav),
            "-filter_complex",
            filter_complex,
            "-map",
            "[out]",
            "-ar",
            str(SAMPLE_RATE),
            "-ac",
            "2",
            "-t",
            f"{total_dur_sec:.4f}",
            str(mixed_wav),
        ],
        check=True,
        capture_output=True,
    )

    return MixedAudioPackage(
        mixed_wav=mixed_wav,
        voice_only_wav=voice_only_wav,
        bgm_wav=bgm_wav,
        total_frames=total_frames,
        total_duration_sec=round(total_dur_sec, 2),
        scene_timings=scene_timings,
    )
