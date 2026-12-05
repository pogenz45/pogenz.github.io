from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

BOT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BOT_DIR.parent
REGISTRY_PATH = PROJECT_ROOT / "training_data" / "emulator_news_bot" / "sources_registry.json"
GTA6_TOPICS_BANK_PATH = PROJECT_ROOT / "training_data" / "emulator_news_bot" / "gta6_topics_bank.json"
MUAZ_EDITORIAL_BANK_PATH = PROJECT_ROOT / "training_data" / "emulator_news_bot" / "muaz_editorial_topics_bank.json"
DEFAULT_DAILY_TOTAL_CAP = 2
DEFAULT_NEWS_DAILY_LIMIT = 1
DEFAULT_EDITORIAL_DAILY_LIMIT = 2
DEFAULT_MAJOR_NEWS_MIN_SCORE = 85
SEEN_UPDATES_PATH = BOT_DIR / "data" / "seen_updates.json"
OUTPUT_ROOT = PROJECT_ROOT / "output" / "emulator_news"
PUBLISHER_DIR = PROJECT_ROOT / "publisher"
REMOTION_DIR = PROJECT_ROOT / "remotion_renderer"

DEFAULT_FFMPEG = Path(r"D:\App\ffmpeg\ffmpeg-8.0.1-essentials_build\bin\ffmpeg.exe")
DEFAULT_FFPROBE = Path(r"D:\App\ffmpeg\ffmpeg-8.0.1-essentials_build\bin\ffprobe.exe")

# Video / Audio Master Specifications (matched to publisher/src/media.py)
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
VIDEO_FPS = 30
TARGET_LUFS = -14.0

# TikTok UI Safe Zone vertical bands (percentage of 1920px height)
BANNER_TOP_Y_PCT = 0.145        # ~278px (clear of top nav)
CARD_STAGE_TOP_PCT = 0.265      # ~509px
CARD_STAGE_BOTTOM_PCT = 0.528   # ~1014px
SUBTITLE_TOP_PCT = 0.545        # ~1046px
SUBTITLE_BOTTOM_PCT = 0.625     # ~1200px
PROGRESS_TOP_PCT = 0.640        # ~1229px
RIGHT_SAFE_MARGIN_PX = 200      # ~18.5% right clearance for TikTok icon bar
BOTTOM_SAFE_TOP_PX = 1440       # 75% height -> bottom 25% kept clean

# TTS & Renderer Defaults — Khóa cứng 1 giọng duy nhất: Giọng Nam Miền Nam (vi-VN-NamMinhNeural)
LOCKED_SOUTHERN_MALE_VOICE = "vi-VN-NamMinhNeural"
DEFAULT_TTS_PROVIDER = os.getenv("EMULATOR_BOT_TTS_PROVIDER", "edge")  # edge (locked single voice) | auto | cit
DEFAULT_TTS_VOICE = LOCKED_SOUTHERN_MALE_VOICE
DEFAULT_TTS_RATE = os.getenv("EMULATOR_BOT_TTS_RATE", "+14%")
CIT_TTS_BASE_URL = os.getenv("CIT_TTS_BASE_URL", "http://127.0.0.1:8001").rstrip("/")
CIT_TTS_VOICE = os.getenv("CIT_TTS_VOICE", "Hải Đăng")
CIT_TTS_SPEED = float(os.getenv("CIT_TTS_SPEED", "1.08"))
CIT_TTS_API_KEY = os.getenv("CIT_TTS_API_KEY", "").strip()
CHANNEL_NAME = os.getenv("EMULATOR_BOT_CHANNEL_NAME", "EMULATOR NEWS")

# Scorer Platform Weights (0-25 points)
PLATFORM_HEAT_WEIGHTS: dict[str, int] = {
    "peanuts_native": 25,
    "nx2android": 24,
    "nx2android_x": 20,
    "eden": 24,
    "eden_nightly": 19,
    "nxnative": 24,
    "banana_native": 23,
    "apkvision_ports": 23,
    "android_ports_news": 21,
    "ios_ports_news": 23,
    "toucharcade_ios_ports": 21,
    "pocketgamer_ios_ports": 20,
    "melonx": 22,
    "banana_native_unofficial": 16,
    "citron": 16,
    "gta6_fallback": 25,
    # Paused non-Switch/non-Port emulators (kept for backward compatibility)
    "gamenative": 24,
    "azahar": 24,
    "winlator": 24,
    "winlator_cmod": 20,
    "delta_ios": 20,
    "provenance_ios": 19,
    "ppsspp": 19,
    "dolphin": 19,
    "folium_ios": 17,
    "rpcsx_android": 18,
    "vita3k_android": 16,
}


def find_ffmpeg() -> Path:
    """Resolve ffmpeg binary path on Windows/Linux."""
    env_bin = os.getenv("FFMPEG_BIN")
    if env_bin and Path(env_bin).exists():
        return Path(env_bin)
    found = shutil.which("ffmpeg")
    if found:
        return Path(found)
    if DEFAULT_FFMPEG.exists():
        return DEFAULT_FFMPEG
    raise RuntimeError("Không tìm thấy `ffmpeg` trong PATH hoặc D:\\App\\ffmpeg.")


def find_ffprobe() -> Path:
    """Resolve ffprobe binary path on Windows/Linux."""
    env_bin = os.getenv("FFPROBE_BIN")
    if env_bin and Path(env_bin).exists():
        return Path(env_bin)
    found = shutil.which("ffprobe")
    if found:
        return Path(found)
    if DEFAULT_FFPROBE.exists():
        return DEFAULT_FFPROBE
    raise RuntimeError("Không tìm thấy `ffprobe` trong PATH hoặc D:\\App\\ffmpeg.")


def _is_usable_python(exe: Path) -> bool:
    """Return True if exe exists and (if inside a venv) its base home Python is accessible."""
    try:
        if not exe.is_file():
            return False
        cfg = exe.parent.parent / "pyvenv.cfg"
        if cfg.is_file():
            for line in cfg.read_text(encoding="utf-8", errors="ignore").splitlines():
                if line.strip().lower().startswith("home"):
                    _, _, raw_home = line.partition("=")
                    home_dir = Path(raw_home.strip())
                    base_bin = home_dir / ("python.exe" if os.name == "nt" else "python")
                    if not base_bin.is_file():
                        return False
                    break
        return True
    except OSError:
        return False


def find_publisher_python() -> Path:
    """Resolve usable python executable inside publisher/.venv if available."""
    env_py = os.getenv("PUBLISHER_PYTHON", "").strip()
    if env_py and _is_usable_python(Path(env_py)):
        return Path(env_py)
    for cand in (
        PUBLISHER_DIR / ".venv" / "Scripts" / "python.exe",
        PUBLISHER_DIR / ".venv" / "bin" / "python",
    ):
        if _is_usable_python(cand):
            return cand
    return Path(sys.executable)


def find_remotion_chrome() -> Path | None:
    """Locate Remotion's bundled chrome-headless-shell binary (never user Chrome)."""
    base = REMOTION_DIR / "node_modules" / ".remotion" / "chrome-headless-shell"
    if not base.exists():
        return None
    for candidate in base.rglob("chrome-headless-shell*"):
        if candidate.is_file() and candidate.name in ("chrome-headless-shell.exe", "chrome-headless-shell"):
            return candidate
    return None


def find_npx() -> Path:
    """Resolve accessible npx binary (npx.cmd on Windows), avoiding broken/foreign junctions."""
    npx_names = ("npx.cmd", "npx") if os.name == "nt" else ("npx",)

    def _accessible_file(p: Path) -> bool:
        try:
            return p.is_file()
        except OSError:
            return False

    env_npx = os.getenv("NPX_BIN", "").strip()
    if env_npx and _accessible_file(Path(env_npx)):
        return Path(env_npx)

    env_node_dir = os.getenv("NODE_DIR", "").strip()
    candidate_dirs: list[Path] = []
    if env_node_dir:
        candidate_dirs.append(Path(env_node_dir))

    # User-local Node installs first (e.g., %LOCALAPPDATA%\Programs\nodejs_v20)
    local_app = os.getenv("LOCALAPPDATA", "").strip()
    if local_app:
        programs_dir = Path(local_app) / "Programs"
        try:
            if programs_dir.is_dir():
                for sub in sorted(programs_dir.glob("nodejs*"), reverse=True):
                    candidate_dirs.append(sub)
        except OSError:
            pass

    for name in npx_names:
        found = shutil.which(name)
        if found:
            fp = Path(found)
            if _accessible_file(fp):
                # Also verify sibling node.exe is accessible on Windows
                if os.name != "nt" or _accessible_file(fp.parent / "node.exe"):
                    return fp

    if os.name == "nt":
        candidate_dirs.append(Path(r"C:\Program Files\nodejs"))

    for d in candidate_dirs:
        try:
            if not d.is_dir():
                continue
        except OSError:
            continue
        if os.name == "nt" and not _accessible_file(d / "node.exe"):
            continue
        for name in npx_names:
            cand = d / name
            if _accessible_file(cand):
                return cand

    raise RuntimeError("Không tìm thấy `npx` / Node.js khả dụng trong PATH hoặc %LOCALAPPDATA%\\Programs\\nodejs*.")


def is_remotion_ready() -> bool:
    """Return True if remotion_renderer/node_modules and package.json are installed."""
    return (REMOTION_DIR / "package.json").exists() and (REMOTION_DIR / "node_modules" / "remotion").exists()
