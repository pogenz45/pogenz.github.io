from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
import json
from pathlib import Path
import shutil
from typing import Any

from .caption_utils import ResolvedCaptionMeta, resolve_video_caption
from .config import ALLOWED_PRIVACY_LEVELS, LOCKED_ACCOUNT_ID, MitFamilyConfig
from .media import SUPPORTED_VIDEO_EXTS, VideoProbeResult, find_ffprobe, probe_video_file
from .state import UploadStateStore, get_tz, now_local
from .zernio_client import ZernioClientError, ZernioDirectClient


@dataclass
class QueueEntry:
    video_path: Path
    probe: VideoProbeResult
    caption_meta: ResolvedCaptionMeta
    already_published: bool
    status: str  # READY | ALREADY_PUBLISHED | QA_FAILED


class MitFamilyUploaderBot:
    """Standalone 4-posts/day auto-publisher for TikTok @mit.family.vlog."""

    def __init__(
        self,
        config: MitFamilyConfig,
        *,
        client: ZernioDirectClient | None = None,
    ) -> None:
        self.config = config
        self.config.ensure_directories()
        self.store = UploadStateStore(config.data_dir, tz_name=config.timezone)
        self._injected_client = client

    def _client(self) -> ZernioDirectClient:
        if self._injected_client is not None:
            return self._injected_client
        return ZernioDirectClient(
            api_key=self.config.resolve_api_key(),
            base_url=self.config.zernio_base_url,
        )

    def doctor(self) -> dict[str, Any]:
        api_key = self.config.resolve_api_key()
        ffprobe_path = find_ffprobe()
        result: dict[str, Any] = {
            "channel_key": self.config.channel_key,
            "username": self.config.username,
            "display_name": self.config.display_name,
            "locked_account_id": self.config.account_id,
            "api_key_configured": bool(api_key),
            "api_key_env": self.config.api_key_env,
            "env_file_exists": self.config.env_path.exists(),
            "ffprobe_ready": bool(ffprobe_path),
            "inbox_dir": str(self.config.inbox_dir),
            "published_dir": str(self.config.published_dir),
            "daily_limit": self.config.daily_limit,
            "schedule_slots": self.config.schedule_slots,
            "zernio_connected": False,
            "account_active": False,
            "remote_username": None,
            "ready": False,
            "message": "",
        }
        if not api_key:
            result["message"] = (
                f"Chưa có {self.config.api_key_env} trong {self.config.env_path} (hoặc biến môi trường)."
            )
            return result

        try:
            accounts = self._client().list_accounts()
            matched = next(
                (a for a in accounts if str(a.get("_id") or a.get("id") or "") == self.config.account_id),
                None,
            )
            if matched is None:
                result["message"] = (
                    f"API key hợp lệ nhưng không tìm thấy account_id={self.config.account_id} (@mit.family.vlog)."
                )
                return result
            result["zernio_connected"] = True
            result["account_active"] = bool(matched.get("isActive", True))
            result["remote_username"] = matched.get("username") or matched.get("displayName")
            result["ready"] = result["account_active"]
            result["message"] = (
                f"Sẵn sàng đăng bài lên @{result['remote_username']} ({self.config.account_id})."
                if result["ready"]
                else f"Tài khoản @{result['remote_username']} đang bị tắt (isActive=false) trên Zernio."
            )
        except ZernioClientError as exc:
            result["message"] = str(exc)
        return result

    def scan_inbox(self) -> list[QueueEntry]:
        files = sorted(
            [
                p
                for p in self.config.inbox_dir.iterdir()
                if p.is_file() and p.suffix.lower() in SUPPORTED_VIDEO_EXTS
            ],
            key=lambda p: (p.stat().st_mtime, p.name.lower()),
        )
        entries: list[QueueEntry] = []
        for fpath in files:
            probe = probe_video_file(fpath)
            cap = resolve_video_caption(fpath, default_hashtags=self.config.default_hashtags)
            published = self.store.is_published(probe.sha256, self.config.account_id)
            if not probe.qa_passed:
                status = "QA_FAILED"
            elif published:
                status = "ALREADY_PUBLISHED"
            else:
                status = "READY"
            entries.append(
                QueueEntry(
                    video_path=fpath,
                    probe=probe,
                    caption_meta=cap,
                    already_published=published,
                    status=status,
                )
            )
        return entries

    def slot_status(self, now: datetime | None = None) -> dict[str, Any]:
        ref = now or now_local(self.config.timezone)
        today_str = ref.strftime("%Y-%m-%d")
        used_today = self.store.count_for_date(today_str, self.config.account_id)
        remaining_today = max(0, self.config.daily_limit - used_today)
        mins_since_last = self.store.minutes_since_last_publish(now=ref)

        entries = self.scan_inbox()
        ready_entries = [e for e in entries if e.status == "READY"]
        failed_entries = [e for e in entries if e.status == "QA_FAILED"]
        dup_entries = [e for e in entries if e.status == "ALREADY_PUBLISHED"]

        next_slot = self._next_slot_after(ref)
        low_stock_warning = (
            f"Kho inbox còn {len(ready_entries)} video sẵn sàng (< {self.config.daily_limit} bài/ngày). "
            "Hãy gen thêm trên Google Flow Tool 'Daily Life AI Studio (Auto-Gen)' và thả vào inbox."
            if len(ready_entries) < self.config.daily_limit
            else None
        )

        return {
            "channel": self.config.username,
            "account_id": self.config.account_id,
            "local_now": ref.isoformat(),
            "date": today_str,
            "published_today": used_today,
            "daily_limit": self.config.daily_limit,
            "remaining_today": remaining_today,
            "schedule_slots": self.config.schedule_slots,
            "next_slot": next_slot.strftime("%Y-%m-%d %H:%M"),
            "min_gap_minutes": self.config.min_gap_minutes,
            "minutes_since_last_publish": mins_since_last,
            "inbox_ready_count": len(ready_entries),
            "inbox_duplicate_count": len(dup_entries),
            "inbox_qa_failed_count": len(failed_entries),
            "next_video": ready_entries[0].video_path.name if ready_entries else None,
            "low_stock_warning": low_stock_warning,
        }

    def _next_slot_after(self, ref: datetime) -> datetime:
        tz = get_tz(self.config.timezone)
        base = ref.astimezone(tz) if ref.tzinfo else ref.replace(tzinfo=tz)
        for day_offset in range(0, 7):
            day = base.date() + timedelta(days=day_offset)
            for slot_str in sorted(self.config.schedule_slots):
                hh, mm = (int(x) for x in slot_str.split(":"))
                cand = datetime(day.year, day.month, day.day, hh, mm, 0, tzinfo=tz)
                if cand > base + timedelta(minutes=1):
                    return cand
        return base + timedelta(hours=2)

    def plan_future_slots(self, count: int, now: datetime | None = None) -> list[datetime]:
        """Generate upcoming 4x/day slot datetimes respecting existing daily counts."""
        tz = get_tz(self.config.timezone)
        ref = now or now_local(self.config.timezone)
        base = ref.astimezone(tz) if ref.tzinfo else ref.replace(tzinfo=tz)
        slots: list[datetime] = []
        planned_per_day: dict[str, int] = {}

        for day_offset in range(0, 30):
            if len(slots) >= count:
                break
            day = base.date() + timedelta(days=day_offset)
            day_str = day.strftime("%Y-%m-%d")
            existing = self.store.count_for_date(day_str, self.config.account_id)
            used = existing + planned_per_day.get(day_str, 0)
            for slot_str in sorted(self.config.schedule_slots):
                if len(slots) >= count or used >= self.config.daily_limit:
                    break
                hh, mm = (int(x) for x in slot_str.split(":"))
                cand = datetime(day.year, day.month, day.day, hh, mm, 0, tzinfo=tz)
                if cand <= base + timedelta(minutes=5):
                    continue
                slots.append(cand)
                used += 1
                planned_per_day[day_str] = planned_per_day.get(day_str, 0) + 1
        return slots

    def _move_published_files(self, video_path: Path) -> Path:
        self.config.published_dir.mkdir(parents=True, exist_ok=True)
        stamp = now_local(self.config.timezone).strftime("%Y%m%d_%H%M%S")
        dest_video = self.config.published_dir / video_path.name
        if dest_video.exists():
            dest_video = self.config.published_dir / f"{video_path.stem}_{stamp}{video_path.suffix}"
        shutil.move(str(video_path), str(dest_video))

        for side_ext in (".json", ".txt"):
            side = video_path.with_suffix(side_ext)
            if side.exists():
                dest_side = dest_video.with_suffix(side_ext)
                shutil.move(str(side), str(dest_side))
        return dest_video

    def run_once(
        self,
        *,
        live: bool = False,
        file_name: str | None = None,
        privacy_override: str | None = None,
        schedule_at: str | None = None,
        ignore_gap: bool = False,
        force: bool = False,
        no_move: bool = False,
        now: datetime | None = None,
    ) -> dict[str, Any]:
        if privacy_override and privacy_override not in ALLOWED_PRIVACY_LEVELS:
            raise ValueError(f"privacy_override không hợp lệ: {privacy_override}")

        ref = now or now_local(self.config.timezone)
        today_str = ref.strftime("%Y-%m-%d")
        used_today = self.store.count_for_date(today_str, self.config.account_id)

        if not force and used_today >= self.config.daily_limit:
            return {
                "mode": "LIVE" if live else "DRY_RUN",
                "action": "SKIPPED_DAILY_LIMIT",
                "message": (
                    f"Hôm nay ({today_str}) đã đủ trần {used_today}/{self.config.daily_limit} bài trên "
                    f"{self.config.username}. Bỏ qua an toàn."
                ),
            }

        mins_since = self.store.minutes_since_last_publish(now=ref)
        if (
            not force
            and not ignore_gap
            and schedule_at is None
            and mins_since is not None
            and mins_since < self.config.min_gap_minutes
        ):
            wait_left = round(self.config.min_gap_minutes - mins_since, 1)
            return {
                "mode": "LIVE" if live else "DRY_RUN",
                "action": "SKIPPED_MIN_GAP",
                "message": (
                    f"Bài gần nhất vừa đăng cách đây {mins_since:.1f} phút (< {self.config.min_gap_minutes} phút). "
                    f"Cần đợi thêm ~{wait_left} phút để chống spam TikTok."
                ),
            }

        entries = self.scan_inbox()
        candidates = [e for e in entries if e.status == "READY" or (force and e.probe.qa_passed)]
        if file_name:
            candidates = [e for e in candidates if e.video_path.name == file_name or e.video_path.stem == file_name]

        if not candidates:
            return {
                "mode": "LIVE" if live else "DRY_RUN",
                "action": "SKIPPED_EMPTY_INBOX",
                "message": (
                    f"Chưa có video READY nào trong {self.config.inbox_dir}. "
                    "Thả file .mp4 từ Google Flow 'Daily Life AI Studio (Auto-Gen)' vào thư mục inbox để bot tự đăng."
                ),
            }

        chosen = candidates[0]
        privacy = privacy_override or chosen.caption_meta.privacy or self.config.default_privacy
        is_aigc = self.config.is_aigc if chosen.caption_meta.is_aigc is None else chosen.caption_meta.is_aigc
        cover_ts = (
            self.config.video_cover_timestamp_ms
            if chosen.caption_meta.video_cover_timestamp_ms is None
            else chosen.caption_meta.video_cover_timestamp_ms
        )

        payload_preview = ZernioDirectClient.build_post_payload(
            account_id=LOCKED_ACCOUNT_ID,
            caption=chosen.caption_meta.full_caption,
            media_url=f"<PRESIGN_UPLOAD:{chosen.video_path.name}>",
            privacy=privacy,
            allow_comment=self.config.allow_comment,
            allow_duet=self.config.allow_duet,
            allow_stitch=self.config.allow_stitch,
            is_aigc=is_aigc,
            video_cover_timestamp_ms=cover_ts,
            scheduled_for=schedule_at,
            timezone_name=self.config.timezone,
        )

        if not live:
            return {
                "mode": "DRY_RUN",
                "action": "WOULD_PUBLISH",
                "video_file": str(chosen.video_path),
                "video_sha256": chosen.probe.sha256,
                "duration_sec": chosen.probe.duration_sec,
                "resolution": (
                    f"{chosen.probe.width}x{chosen.probe.height}"
                    if chosen.probe.width and chosen.probe.height
                    else None
                ),
                "caption_source": chosen.caption_meta.source,
                "caption": chosen.caption_meta.full_caption,
                "payload_preview": payload_preview,
                "message": "Mô phỏng DRY-RUN thành công (chưa đăng thật). Thêm --live để xuất bản lên @mit.family.vlog.",
            }

        doc = self.doctor()
        if not doc["ready"]:
            return {
                "mode": "LIVE",
                "action": "BLOCKED_NOT_READY",
                "message": doc["message"],
            }

        resp = self._client().publish_video(
            video_path=chosen.video_path,
            account_id=self.config.account_id,
            caption=chosen.caption_meta.full_caption,
            privacy=privacy,
            allow_comment=self.config.allow_comment,
            allow_duet=self.config.allow_duet,
            allow_stitch=self.config.allow_stitch,
            is_aigc=is_aigc,
            video_cover_timestamp_ms=cover_ts,
            scheduled_for=schedule_at,
            timezone_name=self.config.timezone,
        )

        moved_to: Path | None = None
        if self.config.move_after_publish and not no_move:
            moved_to = self._move_published_files(chosen.video_path)

        status_label = "SCHEDULED" if schedule_at else "SUCCESS"
        record = self.store.record_publish(
            video_path=chosen.video_path,
            video_sha256=chosen.probe.sha256,
            account_id=self.config.account_id,
            username=self.config.username,
            caption=chosen.caption_meta.full_caption,
            status=status_label,
            remote_post_id=resp.get("remote_post_id"),
            remote_url=resp.get("remote_url"),
            scheduled_for=resp.get("scheduled_for"),
            published_at=ref,
            moved_to=moved_to,
        )

        return {
            "mode": "LIVE",
            "action": status_label,
            "record": record,
            "message": f"Đã gửi video '{chosen.video_path.name}' lên {self.config.username} ({status_label}).",
        }

    def schedule_batch(
        self,
        *,
        live: bool = False,
        max_videos: int = 4,
        privacy_override: str | None = None,
        no_move: bool = False,
        now: datetime | None = None,
    ) -> dict[str, Any]:
        entries = [e for e in self.scan_inbox() if e.status == "READY"][: max(1, max_videos)]
        if not entries:
            return {
                "mode": "LIVE" if live else "DRY_RUN",
                "count": 0,
                "items": [],
                "message": f"Không có video READY trong {self.config.inbox_dir}.",
            }
        slots = self.plan_future_slots(len(entries), now=now)
        results: list[dict[str, Any]] = []
        for entry, slot_dt in zip(entries, slots):
            sched_str = slot_dt.strftime("%Y-%m-%dT%H:%M:%S")
            res = self.run_once(
                live=live,
                file_name=entry.video_path.name,
                privacy_override=privacy_override,
                schedule_at=sched_str,
                ignore_gap=True,
                force=True,
                no_move=no_move,
                now=now,
            )
            results.append({"slot": sched_str, "video": entry.video_path.name, "result": res})
        return {
            "mode": "LIVE" if live else "DRY_RUN",
            "count": len(results),
            "items": results,
            "message": f"Đã xử lý xếp lịch {len(results)} video theo 4 khung giờ vàng/ngày cho {self.config.username}.",
        }

    def import_downloads(
        self,
        *,
        source_dir: Path | None = None,
        pattern: str = "*.mp4",
        move: bool = False,
    ) -> dict[str, Any]:
        src = source_dir or (Path.home() / "Downloads")
        if not src.exists():
            return {"imported": [], "skipped": [], "message": f"Không tìm thấy thư mục nguồn: {src}"}
        imported: list[str] = []
        skipped: list[str] = []
        for candidate in sorted(src.glob(pattern)):
            if not candidate.is_file():
                continue
            dest = self.config.inbox_dir / candidate.name
            if dest.exists():
                skipped.append(candidate.name)
                continue
            if move:
                shutil.move(str(candidate), str(dest))
            else:
                shutil.copy2(str(candidate), str(dest))
            imported.append(candidate.name)
        return {
            "source_dir": str(src),
            "inbox_dir": str(self.config.inbox_dir),
            "imported": imported,
            "skipped": skipped,
            "message": f"Đã nạp {len(imported)} video vào inbox (bỏ qua {len(skipped)} file trùng tên).",
        }

    def prepare_caption(
        self,
        *,
        video_file: str,
        caption: str,
        hashtags: list[str] | None = None,
        privacy: str | None = None,
        video_cover_timestamp_ms: int | None = None,
    ) -> Path:
        target = self.config.inbox_dir / video_file
        if not target.exists():
            raise FileNotFoundError(f"Không tìm thấy video '{video_file}' trong {self.config.inbox_dir}")
        sidecar = target.with_suffix(".json")
        payload: dict[str, Any] = {
            "caption": caption.strip(),
            "hashtags": hashtags if hashtags else self.config.default_hashtags,
        }
        if privacy:
            if privacy not in ALLOWED_PRIVACY_LEVELS:
                raise ValueError(f"privacy không hợp lệ: {privacy}")
            payload["privacy"] = privacy
        if video_cover_timestamp_ms is not None:
            payload["video_cover_timestamp_ms"] = int(video_cover_timestamp_ms)
        sidecar.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return sidecar
