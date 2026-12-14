from __future__ import annotations

from datetime import datetime
import json
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from .config import (
    DAILY_LIMIT,
    EXTERNAL_STICKMAN_SEEN_FILE,
    HISTORY_FILE,
    STATE_FILE,
    TIMEZONE,
)


def now_local() -> datetime:
    return datetime.now(ZoneInfo(TIMEZONE))


def today_str() -> str:
    return now_local().strftime("%Y-%m-%d")


class ZnegopStateStore:
    """Isolated state & 2-layer anti-duplication store for @znegop.studio (tiktok_3)."""

    def __init__(self, state_path: Path = STATE_FILE, history_path: Path = HISTORY_FILE) -> None:
        self.state_path = state_path
        self.history_path = history_path
        self.data: dict[str, Any] = self._load()

    def _load(self) -> dict[str, Any]:
        if self.state_path.exists():
            try:
                raw = json.loads(self.state_path.read_text(encoding="utf-8"))
                if isinstance(raw, dict):
                    raw.setdefault("used_source_urls", [])
                    raw.setdefault("used_slugs", [])
                    raw.setdefault("published_sha256", [])
                    raw.setdefault("daily_published", {})
                    raw.setdefault("daily_planned", {})
                    return raw
            except Exception:
                pass
        return {
            "used_source_urls": [],
            "used_slugs": [],
            "published_sha256": [],
            "daily_published": {},
            "daily_planned": {},
        }

    def save(self) -> None:
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        self.state_path.write_text(
            json.dumps(self.data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def append_history(self, event: dict[str, Any]) -> None:
        self.history_path.parent.mkdir(parents=True, exist_ok=True)
        entry = {"timestamp": now_local().isoformat(timespec="seconds"), **event}
        with self.history_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")

    def is_source_used(self, source_url: str) -> bool:
        return source_url.strip() in set(self.data.get("used_source_urls", []))

    def is_sha_published(self, video_sha256: str) -> bool:
        return bool(video_sha256) and video_sha256 in set(self.data.get("published_sha256", []))

    def published_count_for_date(self, date_str: str) -> int:
        items = self.data.get("daily_published", {}).get(date_str, [])
        return len(items) if isinstance(items, list) else 0

    def remaining_live_quota(self, date_str: str, daily_limit: int = DAILY_LIMIT) -> int:
        return max(0, daily_limit - self.published_count_for_date(date_str))

    def release_unpublished_planned_for_date(self, date_str: str) -> list[str]:
        """Release source URLs & slugs that were ONLY planned on `date_str` and never published live."""
        day_planned = self.data.get("daily_planned", {}).get(date_str)
        if not isinstance(day_planned, dict) or not day_planned:
            return []

        published_slugs = {
            str(x.get("slug") or "")
            for x in self.data.get("daily_published", {}).get(date_str, [])
            if isinstance(x, dict)
        }
        other_day_urls: set[str] = set()
        for d_key, slots_map in self.data.get("daily_planned", {}).items():
            if d_key == date_str or not isinstance(slots_map, dict):
                continue
            for meta in slots_map.values():
                if isinstance(meta, dict) and meta.get("source_url"):
                    other_day_urls.add(str(meta["source_url"]))

        released_urls: list[str] = []
        remaining_slots: dict[str, Any] = {}
        for slot_name, meta in day_planned.items():
            if not isinstance(meta, dict):
                continue
            slug = str(meta.get("slug") or "")
            url = str(meta.get("source_url") or "")
            if slug and slug in published_slugs:
                remaining_slots[slot_name] = meta
                continue
            if url and url not in other_day_urls and url in self.data.get("used_source_urls", []):
                self.data["used_source_urls"] = [u for u in self.data["used_source_urls"] if u != url]
                released_urls.append(url)
            if slug and slug in self.data.get("used_slugs", []):
                self.data["used_slugs"] = [s for s in self.data["used_slugs"] if s != slug]

        if remaining_slots:
            self.data["daily_planned"][date_str] = remaining_slots
        else:
            self.data.get("daily_planned", {}).pop(date_str, None)
        self.save()
        if released_urls:
            self.append_history(
                {
                    "action": "RELEASED_UNPUBLISHED_PLAN",
                    "date": date_str,
                    "released_urls": released_urls,
                }
            )
        return released_urls

    def mark_planned(self, date_str: str, slot: str, slug: str, source_url: str, engine_track: str) -> None:
        if source_url and source_url not in self.data["used_source_urls"]:
            self.data["used_source_urls"].append(source_url)
        if slug and slug not in self.data["used_slugs"]:
            self.data["used_slugs"].append(slug)
        day_map = self.data.setdefault("daily_planned", {}).setdefault(date_str, {})
        day_map[slot] = {
            "slug": slug,
            "source_url": source_url,
            "engine_track": engine_track,
            "planned_at": now_local().isoformat(timespec="seconds"),
        }
        self.save()
        self.append_history(
            {
                "action": "PLANNED",
                "date": date_str,
                "slot": slot,
                "slug": slug,
                "engine_track": engine_track,
                "source_url": source_url,
            }
        )

    def mark_published(
        self,
        date_str: str,
        slot: str,
        slug: str,
        video_sha256: str,
        scheduled_at: str,
        live: bool,
        detail: str = "",
    ) -> None:
        action = "SCHEDULED_LIVE" if live else "DRY_RUN_OK"
        if live:
            if video_sha256 and video_sha256 not in self.data["published_sha256"]:
                self.data["published_sha256"].append(video_sha256)
            day_list = self.data.setdefault("daily_published", {}).setdefault(date_str, [])
            if not any(x.get("slot") == slot and x.get("slug") == slug for x in day_list):
                day_list.append(
                    {
                        "slot": slot,
                        "slug": slug,
                        "video_sha256": video_sha256,
                        "scheduled_at": scheduled_at,
                        "published_at": now_local().isoformat(timespec="seconds"),
                    }
                )
            self.save()
        self.append_history(
            {
                "action": action,
                "date": date_str,
                "slot": slot,
                "slug": slug,
                "video_sha256": video_sha256,
                "scheduled_at": scheduled_at,
                "detail": detail[:300],
            }
        )

    def read_recent_history(self, limit: int = 20) -> list[dict[str, Any]]:
        if not self.history_path.exists():
            return []
        lines = [ln.strip() for ln in self.history_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        out: list[dict[str, Any]] = []
        for ln in lines[-limit:]:
            try:
                out.append(json.loads(ln))
            except Exception:
                continue
        return out


def load_external_stickman_titles_readonly() -> set[str]:
    """Read-only check of stickman_video_bot seen titles so @znegop.studio avoids overlapping @stickman.what_if."""
    if not EXTERNAL_STICKMAN_SEEN_FILE.exists():
        return set()
    try:
        raw = json.loads(EXTERNAL_STICKMAN_SEEN_FILE.read_text(encoding="utf-8"))
        titles: set[str] = set()
        if isinstance(raw, dict):
            entries = raw.get("episodes") or raw.get("seen") or raw.values()
            if isinstance(entries, dict):
                entries = entries.values()
            for item in entries:
                if isinstance(item, dict):
                    t = str(item.get("title") or item.get("slug") or "").strip().lower()
                    if t:
                        titles.add(t)
        return titles
    except Exception:
        return set()
