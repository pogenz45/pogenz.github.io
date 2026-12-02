from __future__ import annotations

from datetime import datetime, timedelta
import json
import os
from pathlib import Path
import subprocess
from typing import Any

from .config import STICKMAN_OUTPUT_ROOT, TIKTOK_COVER_TIMESTAMP_MS, WORKSPACE_ROOT
from .schemas import StickmanProject

DEFAULT_STICKMAN_CHANNELS = ["tiktok_2"]
PUBLISHER_PYTHON = WORKSPACE_ROOT / "publisher" / ".venv" / "Scripts" / "python.exe"


def _clean_hashtag_names(tags: list[str]) -> list[str]:
    out: list[str] = []
    for t in tags:
        clean = t.strip().lstrip("#")
        if clean and clean not in out:
            out.append(clean)
    return out[:5]


def write_publish_manifest(
    project: StickmanProject,
    video_path: Path,
    output_dir: Path,
    *,
    target_channels: list[str] | None = None,
) -> Path:
    """Write uploader_bot-compatible publish_manifest.json strictly targeting tiktok_2 (@stickman.what_if)."""
    targets = list(target_channels) if target_channels else list(DEFAULT_STICKMAN_CHANNELS)
    clean_tags = _clean_hashtag_names(project.hashtags)
    sched_dt = (datetime.now() + timedelta(minutes=30)).replace(second=0, microsecond=0).isoformat()

    short_caption = f"{project.title} — {project.pinned_comment}"
    if len(short_caption) > 190:
        short_caption = project.title

    cover_9x16 = output_dir / "cover_9x16.png"
    thumb_16x9 = output_dir / "thumbnail_16x9.png"
    chosen_thumb = cover_9x16 if cover_9x16.exists() else (thumb_16x9 if thumb_16x9.exists() else None)

    manifest: dict[str, Any] = {
        "video_path": str(video_path.resolve()),
        "title": f"{project.title} #shorts" if "#shorts" not in project.title.lower() else project.title,
        "description": project.description,
        "caption": short_caption,
        "hashtags": clean_tags,
        "tags": clean_tags + ["stickman", "whatif", "shorts"],
        "thumbnail_path": str(chosen_thumb.resolve()) if chosen_thumb else None,
        "video_cover_timestamp_ms": TIKTOK_COVER_TIMESTAMP_MS,
        "scheduled_at": sched_dt,
        "timezone": "Asia/Ho_Chi_Minh",
        "is_ai_generated": True,
        "normalize_video": False,
        "target_channels": targets,
        "channel_overrides": {
            ch: {
                "caption": short_caption,
                "hashtags": clean_tags,
                "video_cover_timestamp_ms": TIKTOK_COVER_TIMESTAMP_MS,
                "scheduled_at": sched_dt,
            }
            for ch in targets
        },
    }
    manifest_path = output_dir / "publish_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest_path


def find_publisher_python() -> Path:
    if PUBLISHER_PYTHON.exists():
        return PUBLISHER_PYTHON
    raise FileNotFoundError(f"Không tìm thấy publisher .venv Python tại {PUBLISHER_PYTHON}")


def build_stickman_upload_cmd(
    *,
    slug: str | None = None,
    live: bool = False,
    schedule_mode: str = "smart",
    channels: list[str] | None = None,
    privacy_override: str | None = None,
    watch_dir: Path = STICKMAN_OUTPUT_ROOT,
    max_videos: int = 1,
) -> list[str]:
    """Build strict uploader_bot command scoped ONLY to output/stickman_videos and tiktok_2."""
    target_channels = list(channels) if channels else list(DEFAULT_STICKMAN_CHANNELS)
    py_exe = find_publisher_python()
    cmd = [
        str(py_exe),
        "-m",
        "uploader_bot.bot",
        "run-once",
        "--watch-dir",
        str(watch_dir.resolve()),
        "--channels",
        ",".join(target_channels),
        "--schedule-mode",
        schedule_mode,
        "--max-videos",
        str(max_videos),
    ]
    if slug:
        cmd.extend(["--slug", slug])
    if live:
        cmd.append("--live")
    if privacy_override:
        cmd.extend(["--privacy-override", privacy_override])
    return cmd


def run_stickman_upload(
    *,
    slug: str | None = None,
    live: bool = False,
    schedule_mode: str = "smart",
    channels: list[str] | None = None,
    privacy_override: str | None = None,
    watch_dir: Path = STICKMAN_OUTPUT_ROOT,
    max_videos: int = 1,
) -> str:
    cmd = build_stickman_upload_cmd(
        slug=slug,
        live=live,
        schedule_mode=schedule_mode,
        channels=channels,
        privacy_override=privacy_override,
        watch_dir=watch_dir,
        max_videos=max_videos,
    )
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    proc = subprocess.run(
        cmd,
        cwd=str(WORKSPACE_ROOT),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=True,
    )
    return proc.stdout


def run_stickman_queue(*, watch_dir: Path = STICKMAN_OUTPUT_ROOT) -> str:
    py_exe = find_publisher_python()
    cmd = [
        str(py_exe),
        "-m",
        "uploader_bot.bot",
        "queue",
        "--watch-dir",
        str(watch_dir.resolve()),
    ]
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    proc = subprocess.run(
        cmd,
        cwd=str(WORKSPACE_ROOT),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=True,
    )
    return proc.stdout
