from __future__ import annotations

import asyncio
import math
import struct
import subprocess
import wave
from dataclasses import dataclass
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
from .schemas import DarkFinanceEpisode

SAMPLE_RATE = 44100


@dataclass
class SceneTiming:
    scene_id: str
    audio_path: Path
    start_frame: int
    duration_frames: int
    speech_sec: float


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


async def _synth_edge_tts_file(text: str, out_mp3: Path, voice: str, rate: str) -> None:
    communicate = edge_tts.Communicate(_sanitize_tts(text), voice=voice, rate=rate)
    await communicate.save(str(out_mp3))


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
        # Synthesize each scene cleanly with Edge TTS (vi-VN-NamMinhNeural)
        async def _run_all() -> None:
            for idx, scene in enumerate(episode.scenes):
                mp3_path = work_dir / f"scene_{idx:02d}_{scene.id}.mp3"
                await _synth_edge_tts_file(
                    text=scene.narration,
                    out_mp3=mp3_path,
                    voice=episode.voice,
                    rate=episode.voice_rate,
                )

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

            scene_timings.append(
                SceneTiming(
                    scene_id=scene.id,
                    audio_path=wav_path,
                    start_frame=cur_frame,
                    duration_frames=dur_frames,
                    speech_sec=speech_sec,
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
