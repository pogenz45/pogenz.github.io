from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

VN_OFFSET_FALLBACK = timezone(timedelta(hours=7))


def get_tz(tz_name: str):
    try:
        return ZoneInfo(tz_name)
    except Exception:
        return VN_OFFSET_FALLBACK


def now_local(tz_name: str) -> datetime:
    return datetime.now(get_tz(tz_name))


class UploadStateStore:
    """Isolated 2-layer dedupe & daily quota tracker for @mit.family.vlog."""

    def __init__(self, data_dir: Path, tz_name: str = "Asia/Ho_Chi_Minh") -> None:
        self.data_dir = data_dir
        self.tz_name = tz_name
        self.state_path = data_dir / "upload_state.json"
        self.history_path = data_dir / "upload_history.jsonl"
        self.data_dir.mkdir(parents=True, exist_ok=True)

    def load_state(self) -> dict[str, Any]:
        if not self.state_path.exists():
            return {"version": 1, "published_by_key": {}, "last_published_at": None}
        raw = json.loads(self.state_path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            return {"version": 1, "published_by_key": {}, "last_published_at": None}
        raw.setdefault("published_by_key", {})
        raw.setdefault("last_published_at", None)
        return raw

    def save_state(self, state: dict[str, Any]) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.state_path.write_text(
            json.dumps(state, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    @staticmethod
    def dedupe_key(video_sha256: str, account_id: str) -> str:
        return f"{video_sha256}:{account_id}"

    def is_published(self, video_sha256: str, account_id: str) -> bool:
        if not video_sha256:
            return False
        state = self.load_state()
        return self.dedupe_key(video_sha256, account_id) in state.get("published_by_key", {})

    def read_history(self, limit: int | None = None) -> list[dict[str, Any]]:
        if not self.history_path.exists():
            return []
        entries: list[dict[str, Any]] = []
        for line in self.history_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                entries.append(json.loads(line))
            except Exception:
                continue
        if limit is not None and limit > 0:
            return entries[-limit:]
        return entries

    def count_for_date(self, date_yyyy_mm_dd: str, account_id: str) -> int:
        """Count distinct published/scheduled records targeting date_yyyy_mm_dd (local tz)."""
        tz = get_tz(self.tz_name)
        seen_keys: set[str] = set()
        for entry in self.read_history():
            if entry.get("status") not in ("SUCCESS", "SCHEDULED"):
                continue
            if entry.get("account_id") != account_id:
                continue
            target_ts = entry.get("scheduled_for") or entry.get("published_at")
            if not target_ts:
                continue
            try:
                dt = datetime.fromisoformat(str(target_ts))
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=tz)
                else:
                    dt = dt.astimezone(tz)
                if dt.strftime("%Y-%m-%d") == date_yyyy_mm_dd:
                    seen_keys.add(str(entry.get("dedupe_key") or entry.get("remote_post_id") or target_ts))
            except Exception:
                if str(target_ts).startswith(date_yyyy_mm_dd):
                    seen_keys.add(str(entry.get("dedupe_key") or target_ts))
        return len(seen_keys)

    def minutes_since_last_publish(self, now: datetime | None = None) -> float | None:
        state = self.load_state()
        last_iso = state.get("last_published_at")
        if not last_iso:
            return None
        tz = get_tz(self.tz_name)
        ref = now or now_local(self.tz_name)
        try:
            last_dt = datetime.fromisoformat(str(last_iso))
            if last_dt.tzinfo is None:
                last_dt = last_dt.replace(tzinfo=tz)
            else:
                last_dt = last_dt.astimezone(tz)
            return round((ref - last_dt).total_seconds() / 60.0, 2)
        except Exception:
            return None

    def record_publish(
        self,
        *,
        video_path: Path,
        video_sha256: str,
        account_id: str,
        username: str,
        caption: str,
        status: str,
        remote_post_id: str | None = None,
        remote_url: str | None = None,
        scheduled_for: str | None = None,
        published_at: datetime | None = None,
        moved_to: Path | None = None,
    ) -> dict[str, Any]:
        ts = published_at or now_local(self.tz_name)
        dkey = self.dedupe_key(video_sha256, account_id)
        record = {
            "dedupe_key": dkey,
            "video_name": video_path.name,
            "video_sha256": video_sha256,
            "account_id": account_id,
            "username": username,
            "caption": caption,
            "status": status,
            "remote_post_id": remote_post_id,
            "remote_url": remote_url,
            "scheduled_for": scheduled_for,
            "published_at": ts.isoformat(),
            "moved_to": str(moved_to) if moved_to else None,
        }

        state = self.load_state()
        if status in ("SUCCESS", "SCHEDULED"):
            state["published_by_key"][dkey] = record
            if scheduled_for is None:
                state["last_published_at"] = ts.isoformat()
            self.save_state(state)

        with self.history_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
        return record
