from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from uploader_bot.config import (
    DEFAULT_MIN_RUBRIC_SCORE,
    UPLOAD_HISTORY_FILE,
    UPLOAD_STATE_FILE,
    ensure_publisher_on_path,
)
from uploader_bot.schemas import QueueItem, QueueItemStatus

ensure_publisher_on_path()

from src.db import JobDatabase, compute_file_sha256  # noqa: E402
from src.media import probe_video, validate_video_for_platforms  # noqa: E402
from src.models import ChannelConfig, JobStatus, Platform, PublishResult  # noqa: E402


class UploadStateStore:
    """
    Theo dõi trạng thái đăng theo cặp `(video_sha256, channel_key)` và `(slug, channel_key)`.
    Giúp chống đăng trùng ngay cả khi người dùng đổi giờ hẹn `scheduled_at` giữa các lần chạy.
    """

    def __init__(
        self,
        state_file: Path = UPLOAD_STATE_FILE,
        history_file: Path = UPLOAD_HISTORY_FILE,
    ) -> None:
        self.state_file = state_file
        self.history_file = history_file
        self.data: dict[str, Any] = self._load()

    def _load(self) -> dict[str, Any]:
        if self.state_file.exists():
            try:
                loaded = json.loads(self.state_file.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    loaded.setdefault("published_by_sha", {})
                    loaded.setdefault("published_by_slug", {})
                    return loaded
            except Exception:
                pass
        return {"published_by_sha": {}, "published_by_slug": {}}

    def save(self) -> None:
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        self.state_file.write_text(
            json.dumps(self.data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def get_published_channels(
        self,
        *,
        video_sha256: str | None,
        slug: str,
        publisher_db: JobDatabase | None = None,
    ) -> set[str]:
        published: set[str] = set()

        if video_sha256:
            by_sha = self.data.get("published_by_sha", {}).get(video_sha256, {})
            if isinstance(by_sha, dict):
                published.update(by_sha.keys())

        by_slug = self.data.get("published_by_slug", {}).get(slug, {})
        if isinstance(by_slug, dict):
            published.update(by_slug.keys())

        # Đồng bộ ngược với publisher/data/publisher.db nếu trước đó đăng trực tiếp qua publisher CLI
        if video_sha256 and publisher_db is not None and publisher_db.db_path.exists():
            try:
                with sqlite3.connect(publisher_db.db_path) as conn:
                    rows = conn.execute(
                        "SELECT DISTINCT channel_key FROM publish_jobs WHERE video_sha256 = ? AND status = ?",
                        (video_sha256, JobStatus.SUCCESS.value),
                    ).fetchall()
                    for (ch_key,) in rows:
                        if ch_key:
                            published.add(str(ch_key))
            except sqlite3.Error:
                pass

        return published

    def record_result(
        self,
        *,
        slug: str,
        video_sha256: str,
        video_path: Path,
        result: PublishResult,
        dry_run: bool,
    ) -> None:
        now = datetime.now(timezone.utc).isoformat()
        entry = {
            "timestamp": now,
            "slug": slug,
            "video_sha256": video_sha256,
            "video_path": str(video_path),
            "channel_key": result.channel_key,
            "platform": result.platform.value,
            "provider": result.provider.value,
            "status": result.status.value,
            "dry_run": dry_run,
            "remote_post_id": result.remote_post_id,
            "remote_url": result.remote_url,
            "scheduled_for": result.scheduled_for,
            "message": result.message,
        }

        if not dry_run:
            self.history_file.parent.mkdir(parents=True, exist_ok=True)
            with self.history_file.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry, ensure_ascii=False) + "\n")

            if result.status == JobStatus.SUCCESS:
                sha_bucket = self.data.setdefault("published_by_sha", {}).setdefault(video_sha256, {})
                sha_bucket[result.channel_key] = entry
                slug_bucket = self.data.setdefault("published_by_slug", {}).setdefault(slug, {})
                slug_bucket[result.channel_key] = entry
                self.save()

    def count_published_today(self, channel_key: str, today_iso_prefix: str) -> int:
        """Đếm số bài đã đăng/hẹn cho 1 kênh trong ngày (dựa trên upload_history.jsonl)."""
        if not self.history_file.exists():
            return 0
        count = 0
        for line in self.history_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if row.get("dry_run"):
                continue
            if row.get("channel_key") != channel_key or row.get("status") != JobStatus.SUCCESS.value:
                continue
            sched = str(row.get("scheduled_for") or row.get("timestamp") or "")
            if sched.startswith(today_iso_prefix):
                count += 1
        return count

    def list_recent_history(self, limit: int = 20) -> list[dict[str, Any]]:
        if not self.history_file.exists():
            return []
        lines = [ln.strip() for ln in self.history_file.read_text(encoding="utf-8").splitlines() if ln.strip()]
        out: list[dict[str, Any]] = []
        for ln in reversed(lines[-limit:]):
            try:
                out.append(json.loads(ln))
            except json.JSONDecodeError:
                continue
        return out

    def get_reserved_slots(self, timezone_name: str = "Asia/Ho_Chi_Minh") -> dict[str, list[datetime]]:
        """Trả về các khung giờ đã được hẹn trước đó theo từng kênh để SmartSchedulePlanner tự né trùng."""
        from src.adapters.base import to_aware_datetime

        reserved: dict[str, list[datetime]] = {}
        seen_pairs: set[tuple[str, str]] = set()
        for per_channel in self.data.get("published_by_sha", {}).values():
            if not isinstance(per_channel, dict):
                continue
            for ch_key, entry in per_channel.items():
                if not isinstance(entry, dict) or entry.get("status") != JobStatus.SUCCESS.value:
                    continue
                raw_sched = entry.get("scheduled_for")
                if not raw_sched:
                    continue
                s = str(raw_sched).strip()
                if (ch_key, s) in seen_pairs:
                    continue
                seen_pairs.add((ch_key, s))
                try:
                    parsed = datetime.fromisoformat(s[:-1] + "+00:00" if s.endswith("Z") else s)
                    aware = to_aware_datetime(parsed, timezone_name)
                    reserved.setdefault(str(ch_key), []).append(aware)
                except ValueError:
                    continue
        return reserved


def _resolve_video_path(raw_video_path: str, manifest_path: Path) -> Path:
    p = Path(raw_video_path)
    if p.exists():
        return p
    # Fallback nếu manifest ghi đường dẫn tương đối hoặc khác máy
    rel_candidate = manifest_path.parent / p.name
    if rel_candidate.exists():
        return rel_candidate
    return p


def scan_upload_queue(
    watch_dir: Path | list[Path] | tuple[Path, ...],
    channels: list[ChannelConfig],
    *,
    state_store: UploadStateStore,
    publisher_db: JobDatabase | None = None,
    min_rubric_score: int = DEFAULT_MIN_RUBRIC_SCORE,
    probe_media: bool = True,
) -> list[QueueItem]:
    """Quét một hoặc nhiều thư mục output để tìm các video có `publish_manifest.json` và đánh giá QA."""
    watch_dirs = [watch_dir] if isinstance(watch_dir, Path) else list(watch_dir)
    manifests: list[Path] = []
    for wd in watch_dirs:
        if wd.exists():
            manifests.extend(sorted(wd.glob("*/publish_manifest.json")))
    if not manifests:
        return []

    enabled_channels = {ch.key: ch for ch in channels if ch.enabled}
    items: list[QueueItem] = []

    for manifest_path in manifests:
        folder = manifest_path.parent
        slug = folder.name
        qa_issues: list[str] = []

        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except Exception as exc:
            items.append(
                QueueItem(
                    slug=slug,
                    folder=folder,
                    manifest_path=manifest_path,
                    video_path=folder / f"{slug}.mp4",
                    title=slug,
                    qa_issues=[f"Lỗi đọc publish_manifest.json: {exc}"],
                    status=QueueItemStatus.BLOCKED_QA,
                    modified_at=datetime.fromtimestamp(manifest_path.stat().st_mtime, tz=timezone.utc),
                )
            )
            continue

        video_path = _resolve_video_path(str(manifest.get("video_path", "")), manifest_path)
        title = str(manifest.get("title") or slug)

        # 1. Kiểm tra file MP4 & FFprobe
        video_sha256: str | None = None
        duration_s: float | None = None
        resolution: str | None = None
        if not video_path.exists():
            qa_issues.append(f"Thiếu file video MP4: {video_path}")
        else:
            video_sha256 = compute_file_sha256(video_path)
            if probe_media:
                try:
                    meta = probe_video(video_path)
                    duration_s = round(meta.duration_seconds, 1)
                    resolution = f"{meta.width}x{meta.height}"
                    # Kiểm tra kỹ thuật cơ bản cho các nền tảng mục tiêu
                    raw_targets = manifest.get("target_channels") or list(enabled_channels.keys())
                    target_platforms = {
                        enabled_channels[k].platform
                        for k in raw_targets
                        if k in enabled_channels
                    }
                    if not target_platforms:
                        target_platforms = {Platform.YOUTUBE, Platform.TIKTOK}
                    warnings = validate_video_for_platforms(meta, target_platforms)
                    for w in warnings:
                        qa_issues.append(f"Media warning: {w}")
                except Exception as exc:
                    qa_issues.append(f"FFprobe lỗi: {exc}")

        # 2. Kiểm tra Rubric QA từ emulator_bot (nếu có rubric.json)
        rubric_path = folder / "rubric.json"
        rubric_score: int | None = None
        rubric_passed: bool | None = None
        fatal_errors: list[str] = []
        if rubric_path.exists():
            try:
                rubric = json.loads(rubric_path.read_text(encoding="utf-8"))
                rubric_score = int(rubric.get("total_score", 0))
                rubric_passed = bool(rubric.get("passed", False))
                fatal_errors = [str(e) for e in rubric.get("fatal_errors", [])]
                if fatal_errors:
                    qa_issues.append(f"Rubric có lỗi tử huyệt: {', '.join(fatal_errors)}")
                if not rubric_passed or rubric_score < min_rubric_score:
                    qa_issues.append(
                        f"Điểm Rubric {rubric_score}/100 chưa đạt ngưỡng tối thiểu {min_rubric_score}/100."
                    )
            except Exception as exc:
                qa_issues.append(f"Lỗi đọc rubric.json: {exc}")

        # 3. Xác định kênh mục tiêu đang enabled & kênh đã đăng
        manifest_targets = manifest.get("target_channels")
        if isinstance(manifest_targets, list) and manifest_targets:
            target_keys = [str(k) for k in manifest_targets if str(k) in enabled_channels]
        else:
            target_keys = list(enabled_channels.keys())

        published_set = state_store.get_published_channels(
            video_sha256=video_sha256,
            slug=slug,
            publisher_db=publisher_db,
        )
        published_channels = [k for k in target_keys if k in published_set]
        pending_channels = [k for k in target_keys if k not in published_set]

        # 4. Kết luận trạng thái item
        hard_qa_block = (not video_path.exists()) or bool(fatal_errors) or (
            rubric_score is not None and (rubric_score < min_rubric_score or rubric_passed is False)
        )
        if hard_qa_block:
            status = QueueItemStatus.BLOCKED_QA
        elif not target_keys or not pending_channels:
            status = QueueItemStatus.PUBLISHED
        elif published_channels:
            status = QueueItemStatus.PARTIAL
        else:
            status = QueueItemStatus.READY

        mtime = max(
            manifest_path.stat().st_mtime,
            video_path.stat().st_mtime if video_path.exists() else 0.0,
        )
        items.append(
            QueueItem(
                slug=slug,
                folder=folder,
                manifest_path=manifest_path,
                video_path=video_path,
                video_sha256=video_sha256,
                title=title,
                rubric_score=rubric_score,
                rubric_passed=rubric_passed,
                fatal_errors=fatal_errors,
                qa_issues=qa_issues,
                video_duration_s=duration_s,
                video_resolution=resolution,
                manifest_scheduled_at=manifest.get("scheduled_at"),
                target_channels=target_keys,
                published_channels=published_channels,
                pending_channels=pending_channels,
                status=status,
                modified_at=datetime.fromtimestamp(mtime, tz=timezone.utc),
            )
        )

    # Sắp xếp mới nhất lên đầu
    items.sort(key=lambda x: x.modified_at, reverse=True)
    return items
