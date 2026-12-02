from __future__ import annotations

import asyncio
import concurrent.futures
import json
import re
import subprocess
import time
from pathlib import Path

import edge_tts

from affiliate_flow_studio.config import find_ffmpeg, find_ffprobe


def _normalize_vietnamese_for_speech(text: str) -> str:
    s = " ".join(text.strip().split())
    s = re.sub(r"(\d+)\s*[kK]\b", r"\1 nghìn", s)
    s = re.sub(r"(\d+)\s*[lL]\b", r"\1 lít", s)
    s = re.sub(r"(\d+)\s*[mM][lL]\b", r"\1 mi li lít", s)
    s = s.replace("—", ", ").replace("·", ", ").replace("->", " thành ")
    return s


async def _edge_tts_to_file(text: str, out_path: Path, voice: str) -> None:
    comm = edge_tts.Communicate(
        text=text,
        voice=voice,
        rate="+0%",
        connect_timeout=6,
        receive_timeout=10,
    )
    chunks: list[bytes] = []
    async for ch in comm.stream():
        if ch.get("type") == "audio":
            chunks.append(ch["data"])
    if not chunks:
        raise RuntimeError("Edge TTS returned 0 audio bytes.")
    out_path.write_bytes(b"".join(chunks))


def _parse_rate_to_tempo(rate: str) -> float:
    m = re.match(r"^\s*([+-]?\d+)\s*%\s*$", rate or "")
    if not m:
        return 1.0
    pct = int(m.group(1))
    tempo = 1.0 + (pct / 100.0)
    return max(0.7, min(1.5, tempo))


def probe_duration_sec(media_path: Path) -> float:
    ffprobe = find_ffprobe()
    cmd = [
        ffprobe,
        "-v",
        "quiet",
        "-print_format",
        "json",
        "-show_format",
        str(media_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
    info = json.loads(proc.stdout)
    return float(info.get("format", {}).get("duration", 0.0))


def _run_async_tts(text: str, out_path: Path, voice: str) -> None:
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = None

    if loop and loop.is_running():
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
            pool.submit(asyncio.run, _edge_tts_to_file(text, out_path, voice)).result()
    else:
        asyncio.run(_edge_tts_to_file(text, out_path, voice))


def _fallback_gtts(text: str, out_path: Path) -> None:
    from gtts import gTTS

    tts = gTTS(text=text, lang="vi", slow=False)
    tts.save(str(out_path))


def synthesize_voiceover(
    text: str,
    out_path: Path,
    *,
    voice: str = "vi-VN-NamMinhNeural",
    rate: str = "+12%",
    retries: int = 3,
) -> tuple[Path, float]:
    """
    Tạo giọng đọc tiếng Việt độc lập:
      1. Ưu tiên Microsoft Edge TTS (vi-VN-NamMinhNeural / vi-VN-HoaiMyNeural) có retry chống throttle.
      2. Nếu Edge TTS tạm nghẽn mạng liên tục -> fallback sang gTTS tiếng Việt để render không bao giờ sập.
      3. Chỉnh nhịp nói mượt bằng FFmpeg `atempo`.
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)
    clean_text = _normalize_vietnamese_for_speech(text)
    if not clean_text:
        raise ValueError("Lời thoại rỗng, không thể tạo voiceover.")

    raw_path = out_path.with_name(f"{out_path.stem}_raw{out_path.suffix}")
    edge_ok = False
    last_err: Exception | None = None

    for attempt in range(1, max(1, retries) + 1):
        try:
            _run_async_tts(clean_text, raw_path, voice)
            if raw_path.exists() and raw_path.stat().st_size > 500:
                edge_ok = True
                break
        except Exception as exc:
            last_err = exc
            time.sleep(min(2.5, 0.45 * attempt))

    if not edge_ok:
        try:
            _fallback_gtts(clean_text, raw_path)
        except Exception as g_exc:
            raise RuntimeError(f"TTS thất bại (Edge: {last_err}; gTTS: {g_exc})")

    tempo = _parse_rate_to_tempo(rate)
    # Nếu fallback sang gTTS (nhịp đọc vốn hơi chậm hơn Edge) thì đẩy nhẹ thêm 6% cho tự nhiên
    if not edge_ok:
        tempo = min(1.35, max(1.16, tempo + 0.06))

    if abs(tempo - 1.0) >= 0.02:
        ffmpeg = find_ffmpeg()
        subprocess.run(
            [
                ffmpeg, "-y",
                "-i", str(raw_path),
                "-filter:a", f"atempo={tempo:.3f}",
                "-c:a", "libmp3lame", "-q:a", "2",
                str(out_path),
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        raw_path.unlink(missing_ok=True)
    else:
        raw_path.replace(out_path)

    dur = probe_duration_sec(out_path)
    return out_path, dur
