from __future__ import annotations

import shutil
from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
WORKSPACE_ROOT = PACKAGE_DIR.parent
REMOTION_STUDIO_DIR = PACKAGE_DIR / "remotion_studio"
REMOTION_PUBLIC_DIR = REMOTION_STUDIO_DIR / "public"
REMOTION_JOBS_DIR = REMOTION_PUBLIC_DIR / "jobs"

TRAINING_DATA_DIR = WORKSPACE_ROOT / "training_data" / "dark_finance_bot"
PILOT_SCRIPTS_DIR = TRAINING_DATA_DIR / "pilot_scripts"
OUTPUT_ROOT = WORKSPACE_ROOT / "output" / "dark_finance_videos"

# Clean unbranded defaults (optional custom brand/source can still be passed via JSON)
DEFAULT_BRAND_NAME = ""
DEFAULT_HANDLE = ""
DEFAULT_SOURCE_LABEL = ""
DEFAULT_VOICE = "vi-VN-NamMinhNeural"
DEFAULT_VOICE_RATE = "+8%"
VIDEO_FPS = 30
COVER_FLASH_FRAMES = 6  # 0.20s embedded cover poster for crisp TikTok/Shorts thumbnails
SCENE_PAD_FRAMES = 10   # 0.33s natural breathing pause between narrative beats
OUTRO_HOLD_FRAMES = 24  # 0.80s calm hold after final CTA narration

# Audio mix targets
TARGET_LUFS = -14.0
TARGET_TRUE_PEAK_DB = -1.5
TARGET_LRA = 9.0
BGM_GAIN_DB = -21.0

# Content QA rules ([R-01]..[R-17])
FORBIDDEN_VOICES = ("vi-VN-HoaiMyNeural", "gtts")
BANNED_HASHTAGS = (
    "#xuhuong",
    "#xuhuong1212",
    "#viral",
    "#fyp",
    "#foryou",
    "#foryoupage",
    "#hottiktok",
    "#tiktokviral",
    "#hot",
)
VALID_ACCENTS = ("amber", "red", "emerald", "cyan", "purple")
VALID_PILLARS = ("dark_finance", "what_if", "macro_ai", "parable_mindset", "trading_story")
VALID_POSES = (
    "explain",
    "point_up",
    "think",
    "shrug",
    "hold_card",
    "alert",
    "lean_desk",
    "hold_phone",
    "compare",
    "cta_invite",
)
VALID_VISUAL_TYPES = (
    "salary_vs_wealth",
    "tax_shield",
    "borrow_loop",
    "vs_balance",
    "asset_pyramid",
    "vault_lock",
    "bank_phone",
    "cash_stack",
    "checklist_audit",
    "clock_alert",
    "robot_economy",
    "poll_cta",
)


def find_ffmpeg() -> str:
    return shutil.which("ffmpeg") or "ffmpeg"


def find_ffprobe() -> str:
    return shutil.which("ffprobe") or "ffprobe"


def find_npx() -> str:
    return shutil.which("npx.cmd") or shutil.which("npx") or "npx"


def find_remotion_cli() -> Path | None:
    """Prefer isolated studio node_modules; fall back to workspace Remotion binary if present."""
    candidates = [
        REMOTION_STUDIO_DIR / "node_modules" / ".bin" / "remotion.cmd",
        REMOTION_STUDIO_DIR / "node_modules" / ".bin" / "remotion",
        WORKSPACE_ROOT / "remotion_renderer" / "node_modules" / ".bin" / "remotion.cmd",
        WORKSPACE_ROOT / "remotion_renderer" / "node_modules" / ".bin" / "remotion",
    ]
    for path in candidates:
        if path.exists():
            return path
    return None


def find_remotion_chrome() -> Path | None:
    """Reuse an already-downloaded chrome-headless-shell binary so Remotion skips re-downloading."""
    search_roots = [
        REMOTION_STUDIO_DIR / "node_modules" / ".remotion" / "chrome-headless-shell",
        WORKSPACE_ROOT / "remotion_renderer" / "node_modules" / ".remotion" / "chrome-headless-shell",
    ]
    for root in search_roots:
        if not root.exists():
            continue
        for exe in root.rglob("chrome-headless-shell.exe"):
            return exe
        for exe in root.rglob("chrome-headless-shell"):
            if exe.is_file():
                return exe
    return None
