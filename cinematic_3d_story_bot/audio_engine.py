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

_PUNCT_STRIP_RE = re.compile(r"^[\s\"'“”‘’(\[]+|[\s\"'“”‘’.,!?;:…—–)\]]+$")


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


def _norm_tok(tok: str) -> str:
    return _PUNCT_STRIP_RE.sub("", tok).lower()


def align_punctuation_to_words(narration: str, raw_words: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    Restore natural punctuation (.,!?;:…) and original proper-noun spelling (Hôtel, André)
    from `narration` onto Edge TTS WordBoundary tokens without breaking timing sync.
    """
    if not raw_words or not narration.strip():
        return list(raw_words)

    # Expand special TTS phonetic replacements so indices align cleanly while restoring display form
    src_tokens = [t for t in re.findall(r"\S+", narration.strip()) if t]
    if not src_tokens:
        return list(raw_words)

    # Build expanded match table: each entry is (expected_norm_parts, display_token)
    expanded: list[tuple[list[str], str]] = []
    for tok in src_tokens:
        core = _norm_tok(tok)
        if core == "hôtel":
            expanded.append((["hô", "ten"], tok))
        elif core == "andré":
            expanded.append((["an", "đơ", "rê"], tok))
        elif "-" in core and len(core) > 2:
            parts = [p for p in core.split("-") if p]
            expanded.append((parts or [core], tok))
        else:
            expanded.append(([core], tok))

    aligned: list[dict[str, Any]] = []
    n_w = len(raw_words)
    n_e = len(expanded)
    wi = 0
    ei = 0

    while wi < n_w:
        w = raw_words[wi]
        wn = _norm_tok(str(w.get("word", "")))

        if ei >= n_e:
            aligned.append(dict(w))
            wi += 1
            continue

        matched = False
        # Try matching expanded[ei..ei+3]
        for look_e in range(ei, min(n_e, ei + 4)):
            parts, disp = expanded[look_e]
            plen = len(parts)
            if plen == 1:
                if wn == parts[0] or (wn and parts[0] and (wn.startswith(parts[0]) or parts[0].startswith(wn))):
                    aligned.append({"word": disp, "start": w["start"], "end": w["end"]})
                    wi += 1
                    ei = look_e + 1
                    matched = True
                    break
            else:
                # Multi-word phonetic expansion (e.g. "Hô ten" -> "Hôtel", "An đơ rê" -> "André")
                if wi + plen <= n_w:
                    cand_parts = [_norm_tok(str(raw_words[wi + k].get("word", ""))) for k in range(plen)]
                    if cand_parts == parts or (cand_parts[0] == parts[0] and cand_parts[-1] == parts[-1]):
                        aligned.append(
                            {
                                "word": disp,
                                "start": raw_words[wi]["start"],
                                "end": raw_words[wi + plen - 1]["end"],
                            }
                        )
                        wi += plen
                        ei = look_e + 1
                        matched = True
                        break
                # Sometimes Edge TTS returns hyphenated single token "An-đơ-rê"
                if wn.replace("-", "") == "".join(parts):
                    aligned.append({"word": disp, "start": w["start"], "end": w["end"]})
                    wi += 1
                    ei = look_e + 1
                    matched = True
                    break

        if not matched:
            aligned.append(dict(w))
            wi += 1

    return aligned


def _format_srt_timestamp(sec: float) -> str:
    ms_total = max(0, int(round(sec * 1000.0)))
    hh = ms_total // 3_600_000
    rem = ms_total % 3_600_000
    mm = rem // 60_000
    rem %= 60_000
    ss = rem // 1000
    ms = rem % 1000
    return f"{hh:02d}:{mm:02d}:{ss:02d},{ms:03d}"


def export_srt(scene_timings: list[dict[str, Any]], srt_path: Path) -> Path:
    """Export clean, natural punctuated clause subtitles (.srt) for YouTube CC & SEO."""
    blocks: list[str] = []
    cue_idx = 1
    for st in scene_timings:
        words = st.get("words") or []
        if not words:
            continue
        chunks: list[list[dict[str, Any]]] = []
        cur: list[dict[str, Any]] = []
        cur_chars = 0

        def _flush() -> None:
            nonlocal cur, cur_chars
            if cur:
                chunks.append(cur)
                cur = []
                cur_chars = 0

        for w in words:
            tok = str(w.get("word", "")).strip()
            if not tok:
                continue
            if len(cur) >= 9 or (len(cur) >= 4 and cur_chars + len(tok) + 1 > 48):
                _flush()
            cur.append(w)
            cur_chars += len(tok) + (1 if len(cur) > 1 else 0)
            if re.search(r"[.?!…:;]$", tok) or (re.search(r"[,—–]$", tok) and len(cur) >= 4):
                _flush()
        _flush()

        # Merge tiny 1-2 word tail orphan if previous didn't end a sentence
        merged: list[list[dict[str, Any]]] = []
        for ch in chunks:
            if merged and len(ch) <= 2:
                prev = merged[-1]
                prev_last = str(prev[-1].get("word", ""))
                joined_len = len(" ".join(str(x["word"]) for x in prev + ch))
                if not re.search(r"[.?!…]$", prev_last) and joined_len <= 56:
                    merged[-1] = prev + ch
                    continue
            merged.append(ch)

        for ci, ch in enumerate(merged):
            t0 = float(ch[0]["start"])
            t1 = max(t0 + 0.30, float(ch[-1]["end"]) + 0.06)
            if ci + 1 < len(merged):
                next_t0 = float(merged[ci + 1][0]["start"])
                if t1 > next_t0 - 0.015:
                    t1 = max(t0 + 0.12, next_t0 - 0.015)
            line = " ".join(str(x["word"]) for x in ch)
            blocks.append(f"{cue_idx}\n{_format_srt_timestamp(t0)} --> {_format_srt_timestamp(t1)}\n{line}\n")
            cue_idx += 1

    srt_path.parent.mkdir(parents=True, exist_ok=True)
    srt_path.write_text("\n".join(blocks), encoding="utf-8")
    return srt_path


async def _synthesize_edge_line(
    text: str,
    voice: str,
    rate: str,
    out_mp3: Path,
    words_cache: Path,
) -> list[dict[str, Any]]:
    if out_mp3.exists() and out_mp3.stat().st_size > 1000 and words_cache.exists():
        cached_words = json.loads(words_cache.read_text(encoding="utf-8"))
        return align_punctuation_to_words(text, cached_words)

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
                else:
                    words = align_punctuation_to_words(text, words)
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


def _lowpass_inplace(buf: list[float], alpha: float) -> None:
    """Gentle 1-pole IIR lowpass filter for warm documentary sound (removes harsh digital sine edge)."""
    if not buf:
        return
    y = buf[0]
    inv = 1.0 - alpha
    for i in range(len(buf)):
        y = y * inv + buf[i] * alpha
        buf[i] = y


def _build_mood_tile(mood: str, sr: int) -> list[float]:
    """Build a warm, lush 16-second seamless tile tailored to each documentary mood."""
    two_pi = 2.0 * math.pi
    sin = math.sin
    exp = math.exp
    pi = math.pi
    tile_dur = 16.0
    n = int(tile_dur * sr)
    tile = [0.0] * n

    if mood == "mystery":
        chords = [
            (146.83, 220.00, 293.66, 349.23),  # Dm
            (130.81, 196.00, 261.63, 329.63),  # C
            (116.54, 174.61, 233.08, 293.66),  # Bb
            (110.00, 164.81, 220.00, 277.18),  # A7
        ]
        for i in range(n):
            t = i / sr
            ci = int(t // 4.0) % 4
            cl = t - ci * 4.0
            env = sin(pi * cl / 4.0) ** 0.45
            f0, f1, f2, f3 = chords[ci]
            # Warm cello/pad (fundamental + soft 2nd harmonic)
            pad = (
                0.38 * sin(two_pi * f0 * t)
                + 0.14 * sin(two_pi * f0 * 2.0 * t)
                + 0.16 * (sin(two_pi * f1 * t) + sin(two_pi * f2 * t) + 0.7 * sin(two_pi * f3 * t))
            )
            # Slow harp-like arpeggio every 1.0s
            pt = t % 1.0
            nf = chords[ci][(int(t) % 3) + 1] * 2.0
            harp = exp(-pt * 5.2) * (sin(two_pi * nf * t) + 0.25 * sin(two_pi * nf * 2.0 * t))
            tile[i] = pad * 0.085 * env + harp * 0.038
        _lowpass_inplace(tile, 0.22)
    elif mood == "story":
        # Light Parisian 3/4 waltz pulse feel (warm storytelling — no monotony!)
        chords = [
            (174.61, 220.00, 261.63, 349.23),  # F
            (146.83, 220.00, 261.63, 329.63),  # Dm7
            (116.54, 174.61, 233.08, 293.66),  # Bb
            (130.81, 196.00, 261.63, 329.63),  # C
        ]
        beat_len = 0.6667
        for i in range(n):
            t = i / sr
            ci = int(t // 4.0) % 4
            cl = t - ci * 4.0
            env = sin(pi * cl / 4.0) ** 0.35
            f0, f1, f2, f3 = chords[ci]
            beat_idx = int(t / beat_len) % 3
            bt = t % beat_len
            if beat_idx == 0:
                # Warm acoustic bass on beat 1
                waltz = 0.095 * exp(-bt * 4.8) * (sin(two_pi * f0 * t) + 0.3 * sin(two_pi * f0 * 2.0 * t))
            else:
                # Soft pizzicato chord on beats 2 & 3
                waltz = 0.036 * exp(-bt * 9.5) * (sin(two_pi * f1 * t) + sin(two_pi * f2 * t) + sin(two_pi * f3 * t))
            pad = 0.048 * env * (sin(two_pi * f0 * t) + 0.5 * sin(two_pi * f2 * t))
            tile[i] = pad + waltz
        _lowpass_inplace(tile, 0.28)
    elif mood == "tension":
        # Suspenseful dark pedal + ticking watch pulse (Ch.5 Wife Suspicion / Confrontation!)
        for i in range(n):
            t = i / sr
            # Low ominous D2 / Eb2 minor-second alternating every 8s
            base_f = 73.42 if t < 8.0 else 77.78
            drone = 0.095 * (sin(two_pi * base_f * t) + 0.45 * sin(two_pi * base_f * 2.0 * t))
            swell = 0.5 + 0.5 * sin(two_pi * 0.25 * t)
            shimmer = 0.025 * swell * sin(two_pi * 440.0 * t) + 0.022 * swell * sin(two_pi * 466.16 * t)
            # Subtle pocket-watch tick every 0.5s
            tk = t % 0.5
            tick = 0.055 * exp(-tk * 85.0) * sin(two_pi * 1650.0 * tk)
            tile[i] = drone + shimmer + tick
        _lowpass_inplace(tile, 0.25)
    elif mood == "climax":
        # Dramatic psychological twist swell (Ch.6 Bribe Twist!)
        chords = [
            (146.83, 220.00, 293.66, 349.23),  # Dm
            (116.54, 174.61, 233.08, 349.23),  # Bb
            (196.00, 233.08, 293.66, 392.00),  # Gm
            (110.00, 164.81, 277.18, 329.63),  # A7
        ]
        for i in range(n):
            t = i / sr
            ci = int(t // 4.0) % 4
            cl = t - ci * 4.0
            env = sin(pi * cl / 4.0) ** 0.35
            f0, f1, f2, f3 = chords[ci]
            sub = 0.09 * sin(two_pi * (f0 * 0.5) * t)
            strings = 0.068 * env * (sin(two_pi * f1 * t) + sin(two_pi * f2 * t) + sin(two_pi * f3 * t))
            pt = t % 0.5
            pulse = 0.038 * exp(-pt * 7.5) * sin(two_pi * f0 * 2.0 * t)
            tile[i] = sub + strings + pulse
        _lowpass_inplace(tile, 0.24)
    elif mood == "chase":
        # Urgent rhythmic ostinato for Orient Express escape & Police ambush (Ch.7!)
        notes = [146.83, 146.83, 174.61, 164.81, 130.81, 130.81, 146.83, 110.00]
        step_dur = 0.25
        for i in range(n):
            t = i / sr
            step = int(t / step_dur) % len(notes)
            st_t = t % step_dur
            nf = notes[step]
            accent = 1.35 if (step % 4 == 0) else 0.78
            ost = 0.072 * accent * exp(-st_t * 11.5) * (sin(two_pi * nf * t) + 0.35 * sin(two_pi * nf * 2.0 * t))
            pad = 0.042 * sin(two_pi * 73.42 * t)
            tile[i] = ost + pad
        _lowpass_inplace(tile, 0.30)
    else:
        # "resolution" — warm reflective documentary outro (Ch.8 / End Screen!)
        chords = [
            (146.83, 220.00, 261.63, 329.63),  # Dm9
            (116.54, 174.61, 220.00, 293.66),  # Bbmaj7
            (130.81, 196.00, 246.94, 329.63),  # Cmaj7
            (174.61, 220.00, 261.63, 349.23),  # F
        ]
        for i in range(n):
            t = i / sr
            ci = int(t // 4.0) % 4
            cl = t - ci * 4.0
            env = sin(pi * cl / 4.0) ** 0.45
            f0, f1, f2, f3 = chords[ci]
            warm_pad = 0.078 * env * (sin(two_pi * f0 * t) + 0.65 * sin(two_pi * f1 * t) + 0.55 * sin(two_pi * f2 * t) + 0.45 * sin(two_pi * f3 * t))
            pt = t % 1.0
            nf = chords[ci][(int(t) % 3) + 1] * 2.0
            piano = 0.042 * exp(-pt * 4.5) * sin(two_pi * nf * t)
            tile[i] = warm_pad + piano
        _lowpass_inplace(tile, 0.22)

    return tile


def _synthesize_procedural_bgm_and_sfx(
    total_duration: float,
    scene_timings: list[dict[str, Any]],
    out_wav: Path,
) -> None:
    """
    Multi-mood warm documentary BGM + scene ambience/foley (train clack, heartbeat, footsteps,
    chapter chimes) + voice-aware ducking + deterministic synced SFX cues.
    Runs in ~1 second even for 15-minute episodes at $0 cost.
    """
    sr = 22050
    two_pi = 2.0 * math.pi
    sin = math.sin
    exp = math.exp
    pi = math.pi

    n_samples = max(1, int(math.ceil(total_duration * sr)))
    buf = [0.0] * n_samples

    # 1. Pre-build only the mood tiles actually used by this project
    used_moods = {str(st.get("mood") or "mystery") for st in scene_timings} or {"mystery"}
    tiles = {m: _build_mood_tile(m, sr) for m in used_moods}
    tile_len = int(16.0 * sr)

    # 2. Stitch mood tiles per scene with smooth 0.7s crossfade overlap
    xfade_n = int(0.7 * sr)
    if not scene_timings:
        default_tile = _build_mood_tile("mystery", sr)
        for i in range(n_samples):
            buf[i] = default_tile[i % tile_len]
    else:
        for s_idx, st in enumerate(scene_timings):
            mood = str(st.get("mood") or "mystery")
            tile = tiles[mood]
            a = max(0, int(float(st["start"]) * sr))
            b = min(n_samples, int(float(st["end"]) * sr))
            prev_mood = str(scene_timings[s_idx - 1].get("mood") or "mystery") if s_idx > 0 else mood
            prev_tile = tiles.get(prev_mood, tile)
            need_xfade = s_idx > 0 and prev_mood != mood

            for i in range(a, b):
                v = tile[i % tile_len]
                if need_xfade and (i - a) < xfade_n:
                    u = (i - a) / xfade_n
                    w_new = 0.5 - 0.5 * math.cos(pi * u)
                    v = prev_tile[i % tile_len] * (1.0 - w_new) + v * w_new
                buf[i] = v

    # 3. Dynamic voice-aware ducking (duck slightly under speech, swell smoothly during pauses/chapter cards/end screen)
    for st in scene_timings:
        a = max(0, int(float(st["start"]) * sr))
        b = min(n_samples, int(float(st["end"]) * sr))
        sp_a = max(a, int(float(st.get("speech_start", st["start"])) * sr))
        sp_b = min(b, int(float(st.get("speech_end", st["end"])) * sr))
        sb = float(st.get("silence_before", 0.0))
        intro_sec = float(st.get("chapter_intro_sec", 0.0))
        is_end_screen = bool(st.get("is_end_screen", False))

        # Swell slightly during Chapter Card or End Screen, duck gently under voiceover
        for i in range(a, b):
            if sp_a <= i < sp_b:
                buf[i] *= 0.72
            elif is_end_screen or (intro_sec > 0.1 and (i - a) < int(intro_sec * sr)):
                buf[i] *= 1.18
            else:
                buf[i] *= 0.92

        # Dramatic silence-before-payoff drop (only when NOT a chapter intro card!)
        if sb > 0.05 and intro_sec <= 0.05:
            drop_b = min(n_samples, int((float(st["start"]) + sb) * sr))
            for i in range(a, drop_b):
                buf[i] *= 0.10

    # 4. Global soft fade-in / fade-out
    fade_in_n = min(n_samples, int(1.0 * sr))
    for i in range(fade_in_n):
        buf[i] *= i / fade_in_n
    fade_out_n = min(n_samples, int(1.8 * sr))
    for k in range(fade_out_n):
        buf[n_samples - 1 - k] *= k / fade_out_n

    # 5. Scene Ambience & Foley Beds (train rail clack, tense heartbeat, night air, footsteps, chapter chime!)
    seed = 987654321
    for st in scene_timings:
        a = max(0, int(float(st["start"]) * sr))
        b = min(n_samples, int(float(st["end"]) * sr))
        amb = str(st.get("ambience") or "none")

        if amb == "train_ride":
            # Rhythmic vintage steam-train rail clack ("chug-a-chug-a") softly underneath!
            lp = 0.0
            for i in range(a, b):
                tk = (i - a) / sr
                seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
                noise = (seed / 0x7FFFFFFF) * 2.0 - 1.0
                lp = lp * 0.84 + noise * 0.16
                cycle = tk % 0.85
                clack = exp(-((cycle - 0.08) ** 2) / 0.0014) + 0.8 * exp(-((cycle - 0.24) ** 2) / 0.0014)
                buf[i] += lp * (0.018 + 0.068 * clack)
        elif amb == "tension_heartbeat":
            # Subtle low cinematic heartbeat ("lub-dub")
            for i in range(a, b):
                tk = (i - a) / sr
                cyc = tk % 0.96
                hb = 0.0
                if cyc < 0.14:
                    hb = exp(-cyc * 28.0) * sin(two_pi * 56.0 * cyc)
                elif 0.20 <= cyc < 0.34:
                    u = cyc - 0.20
                    hb = 0.72 * exp(-u * 30.0) * sin(two_pi * 50.0 * u)
                buf[i] += hb * 0.14
        elif amb in ("paris_night", "chicago_night"):
            # Ultra-gentle low-passed night atmosphere texture
            lp = 0.0
            for i in range(a, b):
                seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
                noise = (seed / 0x7FFFFFFF) * 2.0 - 1.0
                lp = lp * 0.94 + noise * 0.06
                buf[i] += lp * 0.014

        # Auto subtle cobblestone/wood footsteps whenever a character walks in!
        if st.get("has_walk_in"):
            walk_base = float(st.get("speech_start", st["start"]))
            for step_k in range(5):
                step_idx = int((walk_base + 0.18 + step_k * 0.36) * sr)
                sn = int(0.065 * sr)
                for k in range(sn):
                    idx = step_idx + k
                    if idx >= n_samples:
                        break
                    tk = k / sr
                    buf[idx] += 0.075 * exp(-tk * 48.0) * sin(two_pi * (145.0 - tk * 600.0) * tk)

        # Warm cinematic chapter-card chime when a Chapter Title Card opens!
        if float(st.get("chapter_intro_sec", 0.0)) > 0.1:
            cn = int(1.35 * sr)
            for k in range(cn):
                idx = a + k
                if idx >= n_samples:
                    break
                tk = k / sr
                env = min(1.0, tk / 0.05) * exp(-tk * 2.6)
                buf[idx] += env * (
                    0.12 * sin(two_pi * 146.83 * tk)
                    + 0.08 * sin(two_pi * 293.66 * tk)
                    + 0.05 * sin(two_pi * 440.0 * tk)
                )

    # 6. Overlay short deterministic synced SFX cues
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
                buf[idx] += (0.15 * (sin(pi * u) ** 1.5)) * sin(two_pi * freq * (k / sr))
        elif cue == "paper":
            n = int(0.22 * sr)
            pseed = 1234567
            for k in range(n):
                idx = start_idx + k
                if idx >= n_samples:
                    break
                pseed = (pseed * 1103515245 + 12345) & 0x7FFFFFFF
                noise = (pseed / 0x7FFFFFFF) * 2.0 - 1.0
                u = k / n
                buf[idx] += (0.14 * sin(pi * u) * exp(-u * 2.8)) * noise
        elif cue == "coins":
            n = int(0.35 * sr)
            for k in range(n):
                idx = start_idx + k
                if idx >= n_samples:
                    break
                tk = k / sr
                buf[idx] += (0.13 * exp(-tk * 10.0)) * (sin(two_pi * 2400 * tk) + 0.6 * sin(two_pi * 3650 * tk))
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
                buf[idx] += 0.14 * env * (sin(two_pi * 587.33 * tk) + 0.75 * sin(two_pi * 698.46 * tk))
        elif cue == "payoff_boom":
            n = int(0.76 * sr)
            for k in range(n):
                idx = start_idx + k
                if idx >= n_samples:
                    break
                tk = k / sr
                sub_f = 98.0 * exp(-tk * 5.0) + 36.0
                sub = 0.48 * exp(-tk * 3.9) * sin(two_pi * sub_f * tk)
                chord_stab = 0.20 * exp(-tk * 5.2) * (
                    sin(two_pi * 293.66 * tk) + sin(two_pi * 349.23 * tk) + sin(two_pi * 440.0 * tk)
                )
                buf[idx] += sub + chord_stab

    _write_wav_float(out_wav, buf, sr)


def _master_two_pass_loudnorm(
    ffmpeg: str,
    voice_full_wav: Path,
    bgm_sfx_wav: Path,
    raw_mix_wav: Path,
    master_wav: Path,
) -> None:
    """Mix voice + BGM/SFX and perform true 2-pass linear loudnorm to exact -14.0 LUFS."""
    # Step A: Mix raw stereo 48kHz WAV
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-i",
            str(voice_full_wav),
            "-i",
            str(bgm_sfx_wav),
            "-filter_complex",
            "[0:a]volume=1.0[v];[1:a]volume=0.88[b];[v][b]amix=inputs=2:duration=first:dropout_transition=2:normalize=0[out]",
            "-map",
            "[out]",
            "-ar",
            str(SAMPLE_RATE),
            "-ac",
            "2",
            "-c:a",
            "pcm_s16le",
            str(raw_mix_wav),
        ],
        capture_output=True,
        check=True,
    )

    # Step B: Pass 1 measurement
    p1 = subprocess.run(
        [
            ffmpeg,
            "-y",
            "-i",
            str(raw_mix_wav),
            "-af",
            "loudnorm=I=-14.0:TP=-1.5:LRA=7:print_format=json",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    m = re.search(r"\{\s*\"input_i\"[\s\S]*?\}", p1.stderr)
    if m:
        stats = json.loads(m.group(0))
        ln_filter = (
            f"loudnorm=I=-14.0:TP=-1.5:LRA=7:"
            f"measured_I={stats['input_i']}:measured_LRA={stats['input_lra']}:"
            f"measured_TP={stats['input_tp']}:measured_thresh={stats['input_thresh']}:"
            f"offset={stats['target_offset']}:linear=true"
        )
    else:
        ln_filter = "loudnorm=I=-14.0:TP=-1.5:LRA=7"

    # Step C: Pass 2 exact linear mastering
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-i",
            str(raw_mix_wav),
            "-af",
            ln_filter,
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


def build_story_audio(project: StoryProject, work_dir: Path) -> dict[str, Any]:
    """
    Synthesize per-scene Edge TTS voiceover with punctuation-aligned WordBoundary timestamps,
    build synchronized timeline, generate multi-mood procedural BGM + Ambience/Foley + SFX,
    and master with 2-pass linear loudnorm to exact -14.0 LUFS.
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
            if not sc.narration.strip():
                # Silent musical/end-screen scene (no TTS call needed!)
                results.append((Path(""), []))
                continue
            h = hashlib.sha256(f"{voice}|{rate}|{sc.narration}".encode("utf-8")).hexdigest()[:12]
            mp3_path = audio_dir / f"tts_{h}.mp3"
            words_path = audio_dir / f"tts_{h}.words.json"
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
        intro_sec = max(0.0, float(sc.chapter_intro_sec))
        lead_silence = max(float(sc.silence_before_sec), intro_sec)
        tail_pause = max(0.25, float(sc.pause_after_sec))
        is_end_screen = bool(sc.infographic and sc.infographic.get("kind") == "end_screen")

        padded_wav = audio_dir / f"scene_{idx:02d}_padded.wav"
        if not sc.narration.strip():
            # Pure musical/end-screen segment (duration = lead_silence + tail_pause, e.g. 14s)
            seg_dur = max(4.0, lead_silence + tail_pause)
            speech_dur = 0.0
            subprocess.run(
                [
                    ffmpeg,
                    "-y",
                    "-f",
                    "lavfi",
                    "-i",
                    f"anullsrc=r={SAMPLE_RATE}:cl=mono",
                    "-t",
                    f"{seg_dur:.3f}",
                    "-c:a",
                    "pcm_s16le",
                    str(padded_wav),
                ],
                capture_output=True,
                check=True,
            )
        else:
            speech_dur = _probe_duration(mp3_path)
            seg_dur = lead_silence + speech_dur + tail_pause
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

        global_words = [
            {
                "word": w["word"],
                "start": round(cursor + lead_silence + w["start"], 4),
                "end": round(cursor + lead_silence + w["end"], 4),
            }
            for w in raw_words
        ]

        has_walk_in = any(c.walk_from_x is not None for c in sc.characters)
        scene_timings.append(
            {
                "scene_id": sc.scene_id,
                "start": round(cursor, 4),
                "speech_start": round(cursor + lead_silence, 4),
                "speech_end": round(cursor + lead_silence + speech_dur, 4),
                "end": round(cursor + seg_dur, 4),
                "duration": round(seg_dur, 4),
                "silence_before": round(lead_silence, 4),
                "chapter_intro_sec": round(intro_sec, 4),
                "is_end_screen": is_end_screen,
                "mood": sc.mood,
                "ambience": sc.ambience,
                "has_walk_in": has_walk_in,
                "sfx_cue": sc.sfx_cue,
                "words": global_words,
            }
        )
        cursor += seg_dur

    total_duration = round(cursor, 3)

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

    bgm_sfx_wav = audio_dir / "bgm_sfx.wav"
    _synthesize_procedural_bgm_and_sfx(total_duration, scene_timings, bgm_sfx_wav)

    raw_mix_wav = audio_dir / "raw_mix.wav"
    master_wav = audio_dir / "master_14lufs.wav"
    _master_two_pass_loudnorm(ffmpeg, voice_full_wav, bgm_sfx_wav, raw_mix_wav, master_wav)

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
