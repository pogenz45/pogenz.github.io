from __future__ import annotations

from datetime import datetime, timedelta
import json
import os
from pathlib import Path
import subprocess
import sys
from typing import Any

from .config import STICKMAN_OUTPUT_ROOT, TIKTOK_COVER_TIMESTAMP_MS, WORKSPACE_ROOT
from .schemas import StickmanProject
from .story_engine import build_episode_comment_cta

DEFAULT_STICKMAN_CHANNELS = ["tiktok_2", "yt_stickman"]
FORBIDDEN_EMULATOR_CHANNELS = frozenset({"yt_main", "tiktok_1"})
PUBLISHER_PYTHON = WORKSPACE_ROOT / "publisher" / ".venv" / "Scripts" / "python.exe"


def _validate_stickman_channels(channels: list[str]) -> list[str]:
    blocked = [ch for ch in channels if ch in FORBIDDEN_EMULATOR_CHANNELS]
    if blocked:
        raise ValueError(
            f"Cấm gửi video Stickman sang kênh thuộc emulator_bot: {blocked}. "
            "Chỉ cho phép kênh của nhánh Stickman (vd: tiktok_2, yt_stickman)."
        )
    return channels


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
    """Write uploader_bot-compatible publish_manifest.json scoped strictly to Stickman channels (tiktok_2 + yt_stickman)."""
    targets = _validate_stickman_channels(
        list(target_channels) if target_channels else list(DEFAULT_STICKMAN_CHANNELS)
    )
    clean_tags = _clean_hashtag_names(project.hashtags)
    sched_dt = (datetime.now() + timedelta(minutes=30)).replace(second=0, microsecond=0).isoformat()

    _, short_caption = build_episode_comment_cta(
        title=project.title,
        shots=project.shots,
        archetype=project.story_archetype,
        language=project.language,
        explicit_pinned_comment=project.pinned_comment,
    )

    is_vertical_short = project.ratio == "9:16"
    base_title = project.title.strip()
    if is_vertical_short and "#shorts" not in base_title.lower():
        if len(base_title) > 91:
            base_title = base_title[:90].rstrip() + "…"
        yt_title = f"{base_title} #shorts"
    else:
        yt_title = base_title[:100]

    cover_9x16 = output_dir / "cover_9x16.png"
    thumb_16x9 = output_dir / "thumbnail_16x9.png"
    if project.ratio in ("16:9", "16:9-hd"):
        chosen_thumb = thumb_16x9 if thumb_16x9.exists() else (cover_9x16 if cover_9x16.exists() else None)
    else:
        chosen_thumb = cover_9x16 if cover_9x16.exists() else (thumb_16x9 if thumb_16x9.exists() else None)

    yt_desc = project.description.strip()
    tag_line = " ".join(f"#{t}" for t in clean_tags)
    if tag_line and tag_line not in yt_desc:
        yt_desc = f"{yt_desc}\n\n{tag_line}" if yt_desc else tag_line
    if is_vertical_short and "#shorts" not in yt_desc.lower():
        yt_desc = f"{yt_desc} #shorts".strip()

    extra_tags = ["stickman", "whatif", "shorts" if is_vertical_short else "animation"]
    yt_tags = list(dict.fromkeys([*clean_tags, *extra_tags]))

    channel_overrides: dict[str, dict[str, Any]] = {}
    for ch in targets:
        if ch.startswith("yt_"):
            channel_overrides[ch] = {
                "title": yt_title,
                "description": yt_desc,
                "tags": yt_tags,
                "scheduled_at": sched_dt,
            }
        else:
            channel_overrides[ch] = {
                "caption": short_caption,
                "hashtags": clean_tags,
                "video_cover_timestamp_ms": TIKTOK_COVER_TIMESTAMP_MS,
                "scheduled_at": sched_dt,
            }

    manifest: dict[str, Any] = {
        "video_path": str(video_path.resolve()),
        "title": yt_title,
        "description": yt_desc,
        "caption": short_caption,
        "hashtags": clean_tags,
        "tags": yt_tags,
        "thumbnail_path": str(chosen_thumb.resolve()) if chosen_thumb else None,
        "video_cover_timestamp_ms": TIKTOK_COVER_TIMESTAMP_MS,
        "scheduled_at": sched_dt,
        "timezone": "Asia/Ho_Chi_Minh",
        "is_ai_generated": True,
        "normalize_video": False,
        "target_channels": targets,
        "channel_overrides": channel_overrides,
    }
    manifest_path = output_dir / "publish_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest_path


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


def find_publisher_python() -> Path:
    if _python_is_usable(PUBLISHER_PYTHON):
        return PUBLISHER_PYTHON
    current_py = Path(sys.executable)
    if _python_is_usable(current_py):
        return current_py
    raise FileNotFoundError(f"Không tìm thấy Python khả dụng tại {PUBLISHER_PYTHON} hoặc {current_py}")


def build_stickman_upload_cmd(
    *,
    slug: str | None = None,
    live: bool = False,
    schedule_mode: str = "now",
    channels: list[str] | None = None,
    privacy_override: str | None = None,
    watch_dir: Path = STICKMAN_OUTPUT_ROOT,
    max_videos: int = 1,
) -> list[str]:
    """Build strict uploader_bot command scoped ONLY to output/stickman_videos and Stickman channels."""
    target_channels = _validate_stickman_channels(
        list(channels) if channels else list(DEFAULT_STICKMAN_CHANNELS)
    )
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
    schedule_mode: str = "now",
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
