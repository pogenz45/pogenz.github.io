from __future__ import annotations

import os
from pathlib import Path
import shutil
import sys

BOT_DIR = Path(__file__).resolve().parent
WORKSPACE_ROOT = BOT_DIR.parent
DEFAULT_OUTPUT_DIR = WORKSPACE_ROOT / "output" / "downloaded_videos"
DEFAULT_DATA_DIR = BOT_DIR / "data"
DEFAULT_LINKS_FILE = BOT_DIR / "links.txt"
DEFAULT_ARCHIVE_FILE = DEFAULT_DATA_DIR / "download_archive.txt"
DEFAULT_FAILED_FILE = DEFAULT_DATA_DIR / "failed_links.txt"


def find_ffmpeg_dir() -> Path | None:
    """Locate a directory containing ffmpeg (and ideally ffprobe)."""
    env_dir = os.environ.get("FFMPEG_DIR", "").strip()
    if env_dir:
        candidate = Path(env_dir)
        if candidate.is_file():
            return candidate.parent
        if candidate.is_dir() and (
            (candidate / "ffmpeg").exists() or (candidate / "ffmpeg.exe").exists()
        ):
            return candidate

    ffmpeg_in_path = shutil.which("ffmpeg")
    if ffmpeg_in_path:
        return Path(ffmpeg_in_path).resolve().parent

    # Try static_ffmpeg installed in current Python environment
    try:
        import static_ffmpeg  # type: ignore

        static_ffmpeg.add_paths()
        found = shutil.which("ffmpeg")
        if found:
            return Path(found).resolve().parent
    except Exception:
        pass

    # Fallback: check cached static_ffmpeg binaries inside workspace venvs
    exe_name = "ffmpeg.exe" if sys.platform == "win32" else "ffmpeg"
    search_roots = (
        BOT_DIR / ".venv",
        WORKSPACE_ROOT / ".venv",
        WORKSPACE_ROOT / "publisher" / ".venv",
    )
    for root in search_roots:
        if not root.exists():
            continue
        for match in root.glob(f"**/static_ffmpeg/bin/**/{exe_name}"):
            if match.is_file():
                return match.parent

    return None


def find_node_path() -> Path | None:
    """Locate Node.js binary for yt-dlp YouTube JS runtime support."""
    node_in_path = shutil.which("node")
    if node_in_path:
        return Path(node_in_path).resolve()

    home = Path.home()
    candidates = [
        home / ".local" / "node" / "bin" / "node",
        Path("/opt/homebrew/bin/node"),
        Path("/usr/local/bin/node"),
    ]
    if sys.platform == "win32":
        candidates.extend(
            [
                Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "nodejs" / "node.exe",
                home / "AppData" / "Local" / "Programs" / "nodejs" / "node.exe",
            ]
        )

    for candidate in candidates:
        if candidate.is_file():
            return candidate.resolve()
    return None
