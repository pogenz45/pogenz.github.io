from __future__ import annotations

import os
import sys
from pathlib import Path


WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
PUBLISHER_DIR = WORKSPACE_ROOT / "publisher"
DEFAULT_WATCH_DIR = WORKSPACE_ROOT / "output" / "emulator_news"
CUSTOM_VIDEOS_WATCH_DIR = WORKSPACE_ROOT / "output" / "custom_videos"
DEFAULT_WATCH_DIRS: tuple[Path, ...] = (DEFAULT_WATCH_DIR, CUSTOM_VIDEOS_WATCH_DIR)
UPLOADER_DATA_DIR = Path(__file__).resolve().parent / "data"
UPLOAD_STATE_FILE = UPLOADER_DATA_DIR / "upload_state.json"
UPLOAD_HISTORY_FILE = UPLOADER_DATA_DIR / "upload_history.jsonl"

DEFAULT_TIMEZONE = "Asia/Ho_Chi_Minh"

# Khung giờ vàng đề xuất tại Việt Nam (HH:MM) theo thói quen xem TikTok/Shorts
DEFAULT_GOLDEN_SLOTS = ("11:30", "18:30", "20:30")

# Ngưỡng an toàn chống spam (thấp hơn trần cứng TikTok 15 bài/24h & YouTube 100 bài/ngày)
DEFAULT_DAILY_CAPS: dict[str, int] = {
    "tiktok": 4,
    "youtube": 6,
}

DEFAULT_MIN_RUBRIC_SCORE = 80
DEFAULT_MIN_GAP_MINUTES = 120
DEFAULT_TIKTOK2_DELAY_MINUTES = 90


def ensure_publisher_on_path() -> None:
    """Đảm bảo `publisher/` nằm trong sys.path để tái sử dụng `src.*` trực tiếp."""
    pub_str = str(PUBLISHER_DIR)
    if pub_str not in sys.path:
        sys.path.insert(0, pub_str)


def _is_usable_python(exe: Path) -> bool:
    """Kiểm tra python thực thi được và (nếu là venv) base Python trong pyvenv.cfg truy cập được."""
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
    """Ưu tiên Python khả dụng trong `publisher/.venv`, fallback sang interpreter hiện tại."""
    env_py = os.getenv("PUBLISHER_PYTHON", "").strip()
    if env_py and _is_usable_python(Path(env_py)):
        return Path(env_py)
    candidates = [
        PUBLISHER_DIR / ".venv" / "Scripts" / "python.exe",
        PUBLISHER_DIR / ".venv" / "bin" / "python",
    ]
    for cand in candidates:
        if _is_usable_python(cand):
            return cand
    return Path(sys.executable)
