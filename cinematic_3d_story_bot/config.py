from __future__ import annotations

import os
from pathlib import Path
import shutil

REPO_ROOT = Path(__file__).resolve().parent.parent
BOT_ROOT = Path(__file__).resolve().parent
WEB_RUNTIME_ROOT = BOT_ROOT / "web_runtime"
OUTPUT_ROOT = REPO_ROOT / "output" / "cinematic_3d_stories"

FFMPEG_CANDIDATES = (
    Path(r"D:\App\ffmpeg\ffmpeg-8.0.1-essentials_build\bin\ffmpeg.exe"),
    Path(r"C:\ffmpeg\bin\ffmpeg.exe"),
)

CHROME_CANDIDATES = (
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
)

RATIO_DIMENSIONS: dict[str, tuple[int, int]] = {
    "16:9": (1920, 1080),
    "16:9_720p": (1280, 720),
    "9:16": (1080, 1920),
}

VOICE_PROFILES: dict[str, dict[str, str]] = {
    "vi": {
        "voice": "vi-VN-NamMinhNeural",
        "rate": "+10%",
    },
    "en": {
        "voice": "en-US-AndrewMultilingualNeural",
        "rate": "+5%",
    },
}


def find_ffmpeg() -> str:
    found = shutil.which("ffmpeg")
    if found:
        return found
    for cand in FFMPEG_CANDIDATES:
        if cand.exists():
            return str(cand)
    raise FileNotFoundError("Không tìm thấy ffmpeg.exe trên máy.")


def find_ffprobe() -> str:
    found = shutil.which("ffprobe")
    if found:
        return found
    for cand in FFMPEG_CANDIDATES:
        probe = cand.with_name("ffprobe.exe")
        if probe.exists():
            return str(probe)
    raise FileNotFoundError("Không tìm thấy ffprobe.exe trên máy.")


def find_headless_browser() -> Path:
    for p in CHROME_CANDIDATES:
        if p.exists():
            return p
    raise FileNotFoundError("Không tìm thấy Google Chrome hoặc Microsoft Edge.")


def find_three_module_js() -> Path:
    p = WEB_RUNTIME_ROOT / "node_modules" / "three" / "build" / "three.module.min.js"
    if p.exists():
        return p
    alt = WEB_RUNTIME_ROOT / "node_modules" / "three" / "build" / "three.module.js"
    if alt.exists():
        return alt
    raise FileNotFoundError(
        f"Không tìm thấy Three.js module tại {p}. Hãy chạy 'npm install' trong {WEB_RUNTIME_ROOT}."
    )
