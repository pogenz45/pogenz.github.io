from __future__ import annotations

from datetime import datetime, timedelta
import hashlib
import json
import os
from pathlib import Path
import subprocess
from typing import Any
from zoneinfo import ZoneInfo

from .config import (
    ALLOWED_ZNEGOP_CHANNELS,
    DAILY_LIMIT,
    FORBIDDEN_OTHER_CHANNELS,
    PUBLISHER_DIR,
    TIKTOK_COVER_TIMESTAMP_MS,
    TIMEZONE,
    ZNEGOP_CHANNEL_KEY,
    ZNEGOP_HANDLE,
    find_ffprobe,
    find_publisher_python,
)
from .schemas import ZnegopEpisodePlan
from .state import ZnegopStateStore


def validate_znegop_channels(channels: list[str] | None = None) -> list[str]:
    targets = list(channels) if channels else [ZNEGOP_CHANNEL_KEY]
    bad = [c for c in targets if c in FORBIDDEN_OTHER_CHANNELS or c not in ALLOWED_ZNEGOP_CHANNELS]
    if bad:
        raise ValueError(
            f"CHỐT CHẶN AN TOÀN: Bot @znegop.studio chỉ được phép đăng lên {sorted(ALLOWED_ZNEGOP_CHANNELS)}; "
            f"từ chối kênh: {bad}."
        )
    return targets


def compute_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def probe_video_ffprobe(video_path: Path) -> dict[str, Any]:
    if not video_path.exists() or video_path.stat().st_size <= 0:
        raise FileNotFoundError(f"Video không tồn tại hoặc 0 bytes: {video_path}")
    ffprobe = find_ffprobe()
    if not ffprobe:
        return {"ok": True, "warning": "ffprobe not found in PATH", "size_bytes": video_path.stat().st_size}
    proc = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            str(video_path),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=True,
    )
    info = json.loads(proc.stdout)
    streams = info.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    duration = float(info.get("format", {}).get("duration") or 0.0)
    width = int(v_stream.get("width") or 0) if v_stream else 0
    height = int(v_stream.get("height") or 0) if v_stream else 0
    return {
        "ok": bool(v_stream and width > 0 and height > 0 and duration >= 5.0),
        "width": width,
        "height": height,
        "duration_sec": round(duration, 2),
        "video_codec": v_stream.get("codec_name") if v_stream else None,
        "audio_codec": a_stream.get("codec_name") if a_stream else None,
        "has_audio": a_stream is not None,
        "size_bytes": video_path.stat().st_size,
    }


def resolve_schedule_iso(scheduled_at_iso: str, *, live: bool = False) -> str:
    """Keep 09:00 / 20:00 schedule if in future; bump safely by +15m only if live run is after scheduled slot."""
    tz = ZoneInfo(TIMEZONE)
    try:
        target = datetime.fromisoformat(scheduled_at_iso)
        if target.tzinfo is None:
            target = target.replace(tzinfo=tz)
    except Exception:
        target = datetime.now(tz) + timedelta(minutes=15)

    now = datetime.now(tz)
    if live and target <= now + timedelta(minutes=3):
        target = (now + timedelta(minutes=15)).replace(second=0, microsecond=0)
    return target.strftime("%Y-%m-%dT%H:%M:%S")


def write_znegop_publish_manifest(
    ep: ZnegopEpisodePlan,
    video_path: Path,
    *,
    live: bool = False,
) -> Path:
    """Write publisher-compatible publish_manifest.json strictly locked to tiktok_3 (@znegop.studio)."""
    targets = validate_znegop_channels([ZNEGOP_CHANNEL_KEY])
    sched_iso = resolve_schedule_iso(ep.scheduled_at_iso, live=live)
    clean_tags = [t.lstrip("#").strip().lower() for t in ep.hashtags if t.strip()][:5]
    ep_dir = Path(ep.output_dir) if ep.output_dir else video_path.parent
    manifest_path = ep_dir / "publish_manifest.json"

    manifest: dict[str, Any] = {
        "video_path": str(video_path.resolve()),
        "title": ep.title_vi[:100],
        "description": ep.tiktok_caption,
        "caption": ep.tiktok_caption,
        "hashtags": clean_tags,
        "tags": clean_tags,
        "video_cover_timestamp_ms": TIKTOK_COVER_TIMESTAMP_MS,
        "scheduled_at": sched_iso,
        "timezone": TIMEZONE,
        "is_ai_generated": True,
        "normalize_video": False,
        "dry_run": not live,
        "target_channels": targets,
        "channel_overrides": {
            ZNEGOP_CHANNEL_KEY: {
                "caption": ep.tiktok_caption,
                "hashtags": clean_tags,
                "video_cover_timestamp_ms": TIKTOK_COVER_TIMESTAMP_MS,
                "scheduled_at": sched_iso,
            }
        },
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest_path


def publish_znegop_episode(
    ep: ZnegopEpisodePlan,
    state: ZnegopStateStore,
    *,
    run_date: str,
    live: bool = False,
    force: bool = False,
) -> dict[str, Any]:
    """Validate QA Gate + ffprobe + daily cap + anti-duplication, then invoke publisher strictly for tiktok_3."""
    validate_znegop_channels([ZNEGOP_CHANNEL_KEY])

    if ep.rubric is None or not ep.rubric.passed or ep.rubric.total_score < 80:
        raise ValueError(
            f"QA Gate KHÔNG ĐẠT cho {ep.slug}: score={ep.rubric.total_score if ep.rubric else 0}, "
            f"fatal={ep.rubric.fatal_errors if ep.rubric else ['missing rubric']}"
        )

    if not ep.video_path:
        raise FileNotFoundError(
            f"Slot '{ep.slot}' ({ep.slug}) chưa có video MP4 (engine={ep.engine_track}, status={ep.status})."
        )
    video_path = Path(ep.video_path)
    probe = probe_video_ffprobe(video_path)
    if not probe.get("ok"):
        raise ValueError(f"Video không đạt chuẩn ffprobe: {probe}")

    sha = compute_sha256(video_path)
    ep.video_sha256 = sha

    if live and not force:
        if state.is_sha_published(sha):
            return {
                "status": "SKIPPED_DUPLICATE_SHA",
                "slot": ep.slot,
                "slug": ep.slug,
                "channel": ZNEGOP_CHANNEL_KEY,
                "video_sha256": sha,
            }
        if state.remaining_live_quota(run_date, daily_limit=DAILY_LIMIT) <= 0:
            return {
                "status": "SKIPPED_DAILY_LIMIT",
                "slot": ep.slot,
                "slug": ep.slug,
                "channel": ZNEGOP_CHANNEL_KEY,
                "daily_limit": DAILY_LIMIT,
            }

    manifest_path = write_znegop_publish_manifest(ep, video_path, live=live)
    ep.manifest_path = str(manifest_path)

    py_exe = find_publisher_python()
    cmd = [
        str(py_exe),
        "-m",
        "src.cli",
        "publish-manifest",
        str(manifest_path.resolve()),
    ]
    if not live:
        cmd.append("--dry-run")

    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    proc = subprocess.run(
        cmd,
        cwd=str(PUBLISHER_DIR),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=True,
    )

    ep.status = "SCHEDULED_LIVE" if live else "DRY_RUN_READY"
    ep.save_json(Path(ep.output_dir) / "episode_plan.json")
    state.mark_published(
        date_str=run_date,
        slot=ep.slot,
        slug=ep.slug,
        video_sha256=sha,
        scheduled_at=resolve_schedule_iso(ep.scheduled_at_iso, live=live),
        live=live,
        detail=proc.stdout.strip(),
    )
    return {
        "status": ep.status,
        "slot": ep.slot,
        "slug": ep.slug,
        "channel": f"{ZNEGOP_CHANNEL_KEY} ({ZNEGOP_HANDLE})",
        "live": live,
        "scheduled_at": resolve_schedule_iso(ep.scheduled_at_iso, live=live),
        "manifest_path": str(manifest_path),
        "video_sha256": sha,
        "probe": probe,
        "publisher_stdout": proc.stdout.strip(),
    }


def check_tiktok3_ready() -> dict[str, Any]:
    """Read-only check via publisher/uploader_bot doctor for tiktok_3 (@znegop.studio), zero secrets exposed."""
    py_exe = find_publisher_python()
    if not PUBLISHER_DIR.exists():
        return {"ready": False, "detail": "Thư mục publisher/ không tồn tại."}
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    try:
        proc = subprocess.run(
            [str(py_exe), "-m", "uploader_bot.bot", "doctor"],
            cwd=str(PUBLISHER_DIR.parent),
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=25,
            check=False,
        )
        out = proc.stdout or ""
        has_t3 = "tiktok_3" in out and "@znegop" in out
        ready = has_t3 and ("active=True" in out or "sẵn sàng" in out)
        return {
            "ready": ready,
            "channel_key": ZNEGOP_CHANNEL_KEY,
            "handle": ZNEGOP_HANDLE,
            "detail": "Kết nối Zernio tiktok_3 (@znegop.studio) sẵn sàng." if ready else "Không xác nhận được tiktok_3 sẵn sàng từ uploader_bot doctor.",
        }
    except Exception as exc:
        return {"ready": False, "channel_key": ZNEGOP_CHANNEL_KEY, "detail": f"Lỗi kiểm tra: {exc}"}
