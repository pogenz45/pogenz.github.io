from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BOT_ROOT = Path(__file__).resolve().parent
DATA_ROOT = BOT_ROOT / "data"
PROTOCOL_ROOT = REPO_ROOT / "training_data" / "znegop_trend_bot"
RADAR_OUTPUT_ROOT = REPO_ROOT / "output" / "tiktok_trend_radar"
OUTPUT_ROOT = REPO_ROOT / "output" / "znegop_videos"
LOGS_ROOT = OUTPUT_ROOT / "logs"
STATE_FILE = DATA_ROOT / "state.json"
HISTORY_FILE = DATA_ROOT / "history.jsonl"

# Hard channel lock: strictly @znegop.studio (tiktok_3)
ZNEGOP_CHANNEL_KEY = "tiktok_3"
ZNEGOP_HANDLE = "@znegop.studio"
ZNEGOP_DISPLAY_NAME = "ZNEGOP STUDIO"
ALLOWED_ZNEGOP_CHANNELS = frozenset({ZNEGOP_CHANNEL_KEY})
FORBIDDEN_OTHER_CHANNELS = frozenset(
    {
        "yt_main",
        "yt_stickman",
        "tiktok_1",
        "tiktok_2",
        "tiktok_mit_family",
    }
)

# Daily schedule (Asia/Ho_Chi_Minh) — runs right after 07:30 Trend Radar
TIMEZONE = "Asia/Ho_Chi_Minh"
DAILY_AUTO_RUN_TIME = "07:45"
DAILY_LIMIT = 2
DEFAULT_SELECTION_MODE = "flow_only"  # 100% Google Flow Ultra (Nano Banana 3.0) cho cả 2 slot 09:00 & 20:00
SLOT_SCHEDULE_TIMES: dict[str, str] = {
    "morning": "09:00",
    "evening": "20:00",
}
TIKTOK_COVER_TIMESTAMP_MS = 60

# Google Flow Ultra locked long-term model stack (updated to Nano Banana 3.0)
FLOW_IMAGE_MODEL = "Nano Banana 3.0"
FLOW_VIDEO_PRIMARY_MODEL = "Omni 1.2 Flash"
FLOW_VIDEO_FALLBACK_MODEL = "Veo 3.1 - Lite"
FORBIDDEN_FLOW_MODELS = frozenset({"Omni 1.1 Flash", "Nano Banana 2.1"})

# Local $0 Remotion / TTS voice lock
DEFAULT_TTS_PROVIDER = "edge"
DEFAULT_TTS_VOICE = "vi-VN-NamMinhNeural"
DEFAULT_TTS_RATE = "+14%"

# Archetype -> Preferred Engine Track
FLOW_ARCHETYPES = frozenset(
    {
        "miniature_asmr_timelapse",
        "ai_daily_life_family",
        "impossible_asmr_visual",
        "pov_history_cinema_ai",
    }
)
LOCAL_CODE_ARCHETYPES = frozenset(
    {
        "ai_tool_workflow_carousel",
        "faceless_explainer_3d_2d",
        "stickman_what_if_story",
        "ai_affiliate_story",
    }
)

BANNED_HASHTAGS = frozenset(
    {
        "xuhuong",
        "viral",
        "virals",
        "fyp",
        "foryou",
        "foryoupage",
        "hottiktok",
        "trending",
        "trend",
        "thinhhanh",
        "thinhhanhxuhuong",
        "tiktokviral",
        "shorts",
    }
)

PUBLISHER_DIR = REPO_ROOT / "publisher"
PUBLISHER_PYTHON = PUBLISHER_DIR / ".venv" / "Scripts" / "python.exe"
PROJECT_VENV_PYTHON = REPO_ROOT / ".venv" / "Scripts" / "python.exe"
EXTERNAL_STICKMAN_SEEN_FILE = REPO_ROOT / "stickman_video_bot" / "data" / "seen_episodes.json"


def _python_is_usable(py_path: Path) -> bool:
    if not py_path.exists():
        return False
    try:
        proc = subprocess.run(
            [str(py_path), "-c", "import sys"],
            capture_output=True,
            timeout=5,
            check=False,
        )
        return proc.returncode == 0
    except Exception:
        return False


def find_project_python() -> Path:
    if _python_is_usable(PROJECT_VENV_PYTHON):
        return PROJECT_VENV_PYTHON
    return Path(sys.executable)


def find_publisher_python() -> Path:
    if _python_is_usable(PUBLISHER_PYTHON):
        return PUBLISHER_PYTHON
    return find_project_python()


def find_ffmpeg() -> str | None:
    return shutil.which("ffmpeg")


def find_ffprobe() -> str | None:
    return shutil.which("ffprobe")
