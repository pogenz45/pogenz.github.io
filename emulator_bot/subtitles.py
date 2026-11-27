from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from emulator_bot.schemas import StoryboardBeat
from emulator_bot.tts import BeatAudio


@dataclass
class SubtitleCue:
    start_sec: float
    end_sec: float
    text: str


def _format_ass_time(seconds: float) -> str:
    cs_total = max(0, int(round(seconds * 100)))
    cs = cs_total % 100
    s_total = cs_total // 100
    s = s_total % 60
    m_total = s_total // 60
    m = m_total % 60
    h = m_total // 60
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def split_narration_chunks(text: str, max_words: int = 7) -> list[str]:
    """Split Vietnamese narration into crisp 4-7 word subtitle chunks at natural pauses."""
    clauses = [c.strip() for c in re.split(r"(?<=[,;:.!?])\s+", text.strip()) if c.strip()]
    chunks: list[str] = []
    for clause in clauses:
        words = clause.split()
        if len(words) <= max_words:
            chunks.append(clause)
        else:
            idx = 0
            while idx < len(words):
                remaining = len(words) - idx
                if remaining <= max_words:
                    chunks.append(" ".join(words[idx:]))
                    break
                take = max_words if remaining - max_words >= 3 else max(3, remaining // 2)
                chunks.append(" ".join(words[idx : idx + take]))
                idx += take
    return chunks


def _align_chunks_to_beat(
    beat: StoryboardBeat,
    audio: BeatAudio,
    beat_start_sec: float,
    beat_pad_sec: float,
) -> list[SubtitleCue]:
    chunks = split_narration_chunks(beat.narration, max_words=6)
    if not chunks:
        return []

    word_timings = audio.word_timings
    total_chunk_words = sum(len(c.split()) for c in chunks)

    # Use WordBoundary timestamps when count aligns reasonably well; otherwise proportional word mapping
    if word_timings and len(word_timings) >= max(3, int(total_chunk_words * 0.6)):
        cues: list[SubtitleCue] = []
        wt_idx = 0
        n_wt = len(word_timings)
        acc_words = 0
        for ci, chunk in enumerate(chunks):
            cw = len(chunk.split())
            start_pos = min(n_wt - 1, int(round((acc_words / max(1, total_chunk_words)) * n_wt)))
            acc_words += cw
            end_pos = min(n_wt - 1, max(start_pos, int(round((acc_words / max(1, total_chunk_words)) * n_wt)) - 1))

            local_start = word_timings[start_pos].start_sec
            if ci == len(chunks) - 1:
                local_end = max(audio.duration_sec, word_timings[end_pos].end_sec)
            else:
                next_pos = min(n_wt - 1, end_pos + 1)
                local_end = max(local_start + 0.25, word_timings[next_pos].start_sec - 0.02)

            cues.append(
                SubtitleCue(
                    start_sec=beat_start_sec + local_start,
                    end_sec=beat_start_sec + min(audio.duration_sec + beat_pad_sec * 0.6, local_end),
                    text=chunk,
                )
            )
            wt_idx = end_pos + 1
        _ = wt_idx
        return cues

    # Proportional timing fallback
    cursor = beat_start_sec
    usable_dur = audio.duration_sec
    cues = []
    for ci, chunk in enumerate(chunks):
        weight = len(chunk.split()) / max(1, total_chunk_words)
        seg = usable_dur * weight
        end = cursor + seg + (beat_pad_sec * 0.4 if ci == len(chunks) - 1 else 0.0)
        cues.append(SubtitleCue(start_sec=cursor, end_sec=max(cursor + 0.25, end), text=chunk))
        cursor += seg
    return cues


def build_ass_subtitles(
    beats: list[StoryboardBeat],
    beat_audios: list[BeatAudio],
    out_ass_path: Path,
    *,
    beat_pad_sec: float = 0.22,
    transition_overlap_sec: float = 0.0,
) -> Path:
    """Generate burnt-in .ass subtitles strictly inside TikTok UI Safe Zone (y=55-62%)."""
    header = """[Script Info]
Title: Emulator News TikTok Subtitles
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: SafeYellow,Arial,46,&H0000D7FF,&H0000D7FF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,4.0,2.0,2,56,210,748,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    cues: list[SubtitleCue] = []
    timeline_cursor = 0.0
    for idx, (beat, audio) in enumerate(zip(beats, beat_audios)):
        cues.extend(_align_chunks_to_beat(beat, audio, timeline_cursor, beat_pad_sec))
        clip_dur = audio.duration_sec + beat_pad_sec
        step = clip_dur - (transition_overlap_sec if idx < len(beats) - 1 else 0.0)
        timeline_cursor += step

    lines = [header.rstrip()]
    for cue in cues:
        clean_text = cue.text.replace("{", "(").replace("}", ")")
        lines.append(
            f"Dialogue: 0,{_format_ass_time(cue.start_sec)},{_format_ass_time(cue.end_sec)},SafeYellow,,0,0,0,,{clean_text}"
        )

    out_ass_path.parent.mkdir(parents=True, exist_ok=True)
    out_ass_path.write_text("\n".join(lines) + "\n", encoding="utf-8-sig")
    return out_ass_path
