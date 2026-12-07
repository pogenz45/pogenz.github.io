from __future__ import annotations

import math
import struct
import wave
from pathlib import Path

SAMPLE_RATE = 48_000


def synthesize_tech_bgm(
    dest_wav: Path,
    duration_sec: float,
    *,
    bpm: float = 112.0,
    seed_offset: int = 0,
) -> Path:
    """Synthesize a clean, royalty-free dark-tech / gaming ambient pulse bed (48kHz stereo WAV).

    Designed to sit subtly underneath Vietnamese voice-over (-23 dB with gentle ducking)
    so short-form tech explainers feel alive without ever clashing with narration.
    """
    dur = max(4.0, float(duration_sec) + 0.35)
    total_samples = int(dur * SAMPLE_RATE)
    beat_sec = 60.0 / bpm
    bar_sec = beat_sec * 4.0

    # D minor modern tech progression (Dm -> Bb -> F -> C) in Hz
    chords: list[tuple[float, list[float]]] = [
        (73.42, [293.66, 349.23, 440.00, 523.25]),  # Dm7
        (58.27, [233.08, 293.66, 349.23, 440.00]),  # Bbmaj7
        (87.31, [261.63, 349.23, 440.00, 523.25]),  # Fmaj7
        (65.41, [261.63, 329.63, 392.00, 523.25]),  # Cadd9
    ]
    shift = seed_offset % len(chords)
    chords = chords[shift:] + chords[:shift]

    arp_pattern = (0, 2, 1, 3, 2, 1, 3, 2)
    eighth_sec = beat_sec / 2.0
    fade_in_samples = int(0.25 * SAMPLE_RATE)
    fade_out_samples = int(0.45 * SAMPLE_RATE)

    dest_wav.parent.mkdir(parents=True, exist_ok=True)
    two_pi = 2.0 * math.pi

    chunk_frames = 4096
    with wave.open(str(dest_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)

        for start in range(0, total_samples, chunk_frames):
            end = min(total_samples, start + chunk_frames)
            buf = bytearray((end - start) * 4)
            pos = 0

            for i in range(start, end):
                t = i / SAMPLE_RATE
                bar_idx = int(t // bar_sec) % len(chords)
                bar_pos = t % bar_sec
                beat_pos = t % beat_sec
                eighth_idx = int(t // eighth_sec)
                eighth_pos = t % eighth_sec

                bass_hz, notes = chords[bar_idx]

                # 1. Warm sub-bass pad with smooth bar cross-envelope
                pad_env = math.sin(math.pi * min(1.0, bar_pos / bar_sec)) ** 0.35
                bass = (
                    0.34 * math.sin(two_pi * bass_hz * t)
                    + 0.14 * math.sin(two_pi * (bass_hz * 2.0) * t)
                ) * (0.65 + 0.35 * pad_env)

                # 2. Soft low-mid glass chord shimmer (stereo slightly detuned)
                n0, n1 = notes[0], notes[2]
                pad_l = (
                    0.13 * math.sin(two_pi * n0 * t)
                    + 0.09 * math.sin(two_pi * n1 * t)
                ) * pad_env
                pad_r = (
                    0.13 * math.sin(two_pi * (n0 * 1.002) * t)
                    + 0.09 * math.sin(two_pi * (n1 * 0.998) * t)
                ) * pad_env

                # 3. Gentle tech pluck arpeggio on eighth notes (fast soft decay, subtle stereo ping-pong)
                arp_note = notes[arp_pattern[eighth_idx % len(arp_pattern)]]
                arp_env = math.exp(-eighth_pos * 10.5) * min(1.0, eighth_pos / 0.008)
                arp_sig = (
                    0.18 * math.sin(two_pi * arp_note * t)
                    + 0.05 * math.sin(two_pi * arp_note * 2.0 * t)
                ) * arp_env
                pan = 0.62 if (eighth_idx % 2 == 0) else 0.38

                # 4. Very soft muted pulse thump on quarter beats (keeps pace moving forward)
                kick = 0.0
                if beat_pos < 0.09:
                    k_freq = 44.0 + 70.0 * math.exp(-beat_pos * 48.0)
                    kick = 0.24 * math.sin(two_pi * k_freq * beat_pos) * math.exp(-beat_pos * 28.0)

                left = bass + pad_l + arp_sig * pan + kick
                right = bass + pad_r + arp_sig * (1.0 - pan) + kick

                # Global smooth fade-in / fade-out
                gain = 1.0
                if i < fade_in_samples:
                    gain *= i / max(1, fade_in_samples)
                rem = total_samples - 1 - i
                if rem < fade_out_samples:
                    gain *= rem / max(1, fade_out_samples)

                # Soft clip + scale to safe headroom
                l_val = max(-0.95, min(0.95, left * gain * 0.85))
                r_val = max(-0.95, min(0.95, right * gain * 0.85))
                struct.pack_into("<hh", buf, pos, int(l_val * 32767), int(r_val * 32767))
                pos += 4

            wf.writeframes(buf)

    return dest_wav
