from __future__ import annotations

from datetime import datetime, timedelta
from typing import Literal

from uploader_bot.config import (
    DEFAULT_GOLDEN_SLOTS,
    DEFAULT_MIN_GAP_MINUTES,
    DEFAULT_TIKTOK2_DELAY_MINUTES,
    DEFAULT_TIMEZONE,
    ensure_publisher_on_path,
)

ensure_publisher_on_path()

from src.adapters.base import to_aware_datetime  # noqa: E402


ScheduleMode = Literal["smart", "manifest", "now"]


class SmartSchedulePlanner:
    """
    Bộ điều phối lịch đăng thông minh cho hàng đợi nhiều video:
    - Chế độ `now`: đăng ngay lập tức (scheduled_at = None).
    - Chế độ `manifest`: tôn trọng giờ trong manifest nếu còn ở tương lai >= 10 phút và không đụng slot;
      nếu đã quá khứ hoặc trùng sát nhau thì tự đẩy sang khung giờ vàng kế tiếp.
    - Chế độ `smart`: tự động phân bổ vào khung giờ vàng VN (11:30, 18:30, 20:30),
      đảm bảo giãn cách tối thiểu `min_gap_minutes` giữa các video trên cùng 1 kênh
      và tự lệch `tiktok_2` trễ thêm `tiktok2_delay_minutes`.
    """

    def __init__(
        self,
        *,
        timezone_name: str = DEFAULT_TIMEZONE,
        golden_slots: tuple[str, ...] = DEFAULT_GOLDEN_SLOTS,
        min_gap_minutes: int = DEFAULT_MIN_GAP_MINUTES,
        tiktok2_delay_minutes: int = DEFAULT_TIKTOK2_DELAY_MINUTES,
        now_dt: datetime | None = None,
        existing_reservations: dict[str, list[datetime]] | None = None,
    ) -> None:
        self.timezone_name = timezone_name
        self.golden_slots = golden_slots
        self.min_gap_minutes = min_gap_minutes
        self.tiktok2_delay_minutes = tiktok2_delay_minutes
        self._now = (
            to_aware_datetime(now_dt, timezone_name)
            if now_dt is not None
            else to_aware_datetime(datetime.now(), timezone_name)
        )
        self._reserved: dict[str, list[datetime]] = {}
        if existing_reservations:
            for ch_key, dts in existing_reservations.items():
                self._reserved[ch_key] = [to_aware_datetime(dt, timezone_name) for dt in dts]

    def _is_slot_free(self, channel_key: str, candidate: datetime) -> bool:
        gap = timedelta(minutes=self.min_gap_minutes)
        for existing in self._reserved.get(channel_key, []):
            if abs(candidate - existing) < gap:
                return False
        return True

    def _reserve(self, channel_key: str, dt: datetime) -> None:
        self._reserved.setdefault(channel_key, []).append(dt)

    def _next_golden_slot(self, channel_key: str, earliest: datetime) -> datetime:
        parsed_slots: list[tuple[int, int]] = []
        for s in self.golden_slots:
            hh, mm = s.split(":", 1)
            parsed_slots.append((int(hh), int(mm)))
        parsed_slots.sort()

        start_date = earliest.date()
        for day_offset in range(0, 30):
            day = start_date + timedelta(days=day_offset)
            for hh, mm in parsed_slots:
                cand = earliest.replace(
                    year=day.year,
                    month=day.month,
                    day=day.day,
                    hour=hh,
                    minute=mm,
                    second=0,
                    microsecond=0,
                )
                if cand < earliest:
                    continue
                if self._is_slot_free(channel_key, cand):
                    return cand

        # Fallback tuyệt đối nếu cấu hình slots rỗng
        cand = earliest
        while not self._is_slot_free(channel_key, cand):
            cand += timedelta(minutes=self.min_gap_minutes)
        return cand

    def allocate_for_video(
        self,
        *,
        channels: list[str],
        mode: ScheduleMode,
        manifest_scheduled_at: str | None = None,
        manifest_overrides_schedule: dict[str, str] | None = None,
    ) -> dict[str, tuple[datetime | None, str]]:
        """
        Trả về dict `{channel_key: (scheduled_dt_or_None, reason)}` cho 1 video.
        """
        if mode == "now":
            return {ch: (None, "Đăng ngay (--schedule-mode now)") for ch in channels}

        min_future = self._now + timedelta(minutes=15)
        result: dict[str, tuple[datetime | None, str]] = {}
        base_tiktok1_dt: datetime | None = None

        # Ưu tiên phân bổ theo thứ tự ổn định (tiktok_1 trước tiktok_2 để tính độ trễ)
        ordered = sorted(channels, key=lambda k: (1 if k == "tiktok_2" else 0, k))

        for ch in ordered:
            override_raw = (manifest_overrides_schedule or {}).get(ch)
            raw_str = override_raw or manifest_scheduled_at

            if mode == "manifest" and raw_str:
                try:
                    parsed = to_aware_datetime(datetime.fromisoformat(raw_str), self.timezone_name)
                    if parsed >= min_future and self._is_slot_free(ch, parsed):
                        self._reserve(ch, parsed)
                        if ch == "tiktok_1":
                            base_tiktok1_dt = parsed
                        result[ch] = (parsed, "Giữ nguyên giờ hợp lệ từ publish_manifest.json")
                        continue
                    reason_prefix = (
                        "Giờ manifest đã quá khứ/quá sát"
                        if parsed < min_future
                        else "Giờ manifest trùng slot video khác"
                    )
                except ValueError:
                    reason_prefix = "Giờ manifest sai định dạng"
            else:
                reason_prefix = "Xếp tự động theo khung giờ vàng VN"

            # Tính mốc sớm nhất cho kênh này
            earliest = min_future
            if ch == "tiktok_2" and base_tiktok1_dt is not None:
                shifted = base_tiktok1_dt + timedelta(minutes=self.tiktok2_delay_minutes)
                if shifted >= earliest and self._is_slot_free(ch, shifted):
                    self._reserve(ch, shifted)
                    result[ch] = (
                        shifted,
                        f"Lệch +{self.tiktok2_delay_minutes} phút sau tiktok_1 (chống đăng trùng giây)",
                    )
                    continue
                earliest = max(earliest, shifted)

            chosen = self._next_golden_slot(ch, earliest)
            self._reserve(ch, chosen)
            if ch == "tiktok_1":
                base_tiktok1_dt = chosen
            result[ch] = (chosen, f"{reason_prefix} -> {chosen.strftime('%Y-%m-%d %H:%M')}")

        return result
