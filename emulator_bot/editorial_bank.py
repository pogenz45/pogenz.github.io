from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal
from zoneinfo import ZoneInfo

from custom_video_bot.auditor import audit_custom_script_rubric
from emulator_bot.checker import SeenUpdatesStore
from emulator_bot.config import (
    DEFAULT_EDITORIAL_DAILY_LIMIT,
    DEFAULT_NEWS_DAILY_LIMIT,
    MUAZ_EDITORIAL_BANK_PATH,
)
from emulator_bot.schemas import (
    RubricAudit,
    ScoreBreakdown,
    ScoredUpdate,
    StoryboardBeat,
    UpdateItem,
    VideoScript,
)

VN_TZ = ZoneInfo("Asia/Ho_Chi_Minh")
EDITORIAL_PILLAR_ORDER: tuple[str, ...] = ("explainer_tip", "head_to_head", "impossible_story")
NON_NEWS_SOURCE_IDS = {"muaz_editorial", "gta6_fallback"}


@dataclass
class DailySlotCounts:
    local_date: str
    news_count: int = 0
    editorial_count: int = 0
    gta6_count: int = 0
    editorial_pillars_today: list[str] = field(default_factory=list)
    news_uids_today: list[str] = field(default_factory=list)
    editorial_uids_today: list[str] = field(default_factory=list)

    @property
    def total_count(self) -> int:
        return self.news_count + self.editorial_count + self.gta6_count


@dataclass
class SlotDecision:
    slot_type: Literal["news", "editorial", "quota_reached"]
    preferred_pillar: str | None
    reason: str
    counts: DailySlotCounts


def _parse_iso_to_vn_date(raw_ts: str | None) -> str | None:
    if not raw_ts:
        return None
    try:
        dt = datetime.fromisoformat(str(raw_ts).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(VN_TZ).strftime("%Y-%m-%d")
    except ValueError:
        return None


def count_today_slots(
    store: SeenUpdatesStore,
    *,
    now: datetime | None = None,
) -> DailySlotCounts:
    """Count today's rendered/published videos in Asia/Ho_Chi_Minh from seen_updates.json."""
    now_vn = (now or datetime.now(timezone.utc)).astimezone(VN_TZ)
    today_str = now_vn.strftime("%Y-%m-%d")
    counts = DailySlotCounts(local_date=today_str)

    seen_map = store.data.get("seen", {}) if isinstance(store.data, dict) else {}
    entries: list[tuple[str, str, dict[str, Any]]] = []
    for uid, meta in seen_map.items():
        if not isinstance(meta, dict):
            continue
        rec_date = _parse_iso_to_vn_date(meta.get("recorded_at"))
        if rec_date != today_str:
            continue
        entries.append((str(meta.get("recorded_at") or ""), str(uid), meta))

    entries.sort(key=lambda x: x[0])
    for _, uid, meta in entries:
        src = str(meta.get("source_id") or "").strip().lower()
        slot_tag = str(meta.get("slot_type") or "").strip().lower()
        if src == "muaz_editorial" or slot_tag == "editorial":
            counts.editorial_count += 1
            counts.editorial_uids_today.append(uid)
            pillar = str(meta.get("pillar") or "").strip()
            if pillar:
                counts.editorial_pillars_today.append(pillar)
        elif src == "gta6_fallback":
            counts.gta6_count += 1
        else:
            counts.news_count += 1
            counts.news_uids_today.append(uid)
    return counts


def _pick_next_pillar(pillars_today: list[str]) -> str:
    """Rotate cleanly across explainer_tip -> head_to_head -> impossible_story each day."""
    for pillar in EDITORIAL_PILLAR_ORDER:
        if pillar not in pillars_today:
            return pillar
    return EDITORIAL_PILLAR_ORDER[len(pillars_today) % len(EDITORIAL_PILLAR_ORDER)]


def decide_daily_slot(
    store: SeenUpdatesStore,
    *,
    now: datetime | None = None,
    news_daily_limit: int = DEFAULT_NEWS_DAILY_LIMIT,
    editorial_daily_limit: int = DEFAULT_EDITORIAL_DAILY_LIMIT,
    slot_mode: Literal["auto", "news", "editorial"] = "auto",
    ignore_daily_quota: bool = False,
    reserve_news_for_daytime: bool = True,
) -> SlotDecision:
    """
    Enforce the 1-News + 3-Editorial daily rule (4 slots/day at 02:00, 08:00, 14:00, 20:00 VN):
    - At most `news_daily_limit` (1) fresh emulator/port news video per VN calendar day.
    - The remaining `editorial_daily_limit` (3) runs produce @muaz_emulation-style 4-zone Editorial
      Micro-Diagram videos rotating across: explainer_tip -> head_to_head -> impossible_story.
    - At 02:00 VN (`hour < 6`), prefer an editorial slot first so 08:00 hunts the freshest daily news.
    """
    now_vn = (now or datetime.now(timezone.utc)).astimezone(VN_TZ)
    counts = count_today_slots(store, now=now_vn)
    next_pillar = _pick_next_pillar(counts.editorial_pillars_today)
    total_cap = news_daily_limit + editorial_daily_limit

    if slot_mode == "news":
        if not ignore_daily_quota and counts.news_count >= news_daily_limit:
            return SlotDecision(
                slot_type="quota_reached",
                preferred_pillar=next_pillar,
                reason=f"Đã đạt trần tin mới hôm nay ({counts.news_count}/{news_daily_limit} tin/ngày).",
                counts=counts,
            )
        return SlotDecision(
            slot_type="news",
            preferred_pillar=None,
            reason=f"Chế độ ép săn tin mới ({counts.news_count}/{news_daily_limit} hôm nay).",
            counts=counts,
        )

    if slot_mode == "editorial":
        if not ignore_daily_quota and counts.editorial_count >= editorial_daily_limit:
            return SlotDecision(
                slot_type="quota_reached",
                preferred_pillar=next_pillar,
                reason=f"Đã đạt trần chủ đề Editorial hôm nay ({counts.editorial_count}/{editorial_daily_limit} video/ngày).",
                counts=counts,
            )
        return SlotDecision(
            slot_type="editorial",
            preferred_pillar=next_pillar,
            reason=f"Chế độ ép Editorial kiểu @muaz_emulation (trụ cột: {next_pillar}).",
            counts=counts,
        )

    # Auto mode under 1-News + 3-Editorial policy
    if not ignore_daily_quota and counts.total_count >= total_cap:
        return SlotDecision(
            slot_type="quota_reached",
            preferred_pillar=next_pillar,
            reason=(
                f"Đã đủ hạn mức {total_cap} video hôm nay "
                f"(tin mới={counts.news_count}/{news_daily_limit}, editorial={counts.editorial_count}/{editorial_daily_limit})."
            ),
            counts=counts,
        )

    # Hard cap: once 1 news video is done today, ALL remaining runs switch to @muaz_emulation Editorial topics
    if counts.news_count >= news_daily_limit:
        return SlotDecision(
            slot_type="editorial",
            preferred_pillar=next_pillar,
            reason=(
                f"Hôm nay đã đăng đủ {counts.news_count}/{news_daily_limit} video tin mới -> "
                f"chuyển sang slot Editorial #{counts.editorial_count + 1}/{editorial_daily_limit} (trụ cột: {next_pillar})."
            ),
            counts=counts,
        )

    # Early morning 02:00 run -> use editorial slot #1 first, reserve the 1 daily news slot for 08:00 morning scan
    if reserve_news_for_daytime and now_vn.hour < 6 and counts.editorial_count < editorial_daily_limit:
        return SlotDecision(
            slot_type="editorial",
            preferred_pillar=next_pillar,
            reason=(
                f"Khung rạng sáng ({now_vn.strftime('%H:%M')} VN): chạy Editorial #{counts.editorial_count + 1}/{editorial_daily_limit} "
                f"(trụ cột: {next_pillar}) và dành suất 1 tin mới/ngày cho khung 08:00 sáng."
            ),
            counts=counts,
        )

    return SlotDecision(
        slot_type="news",
        preferred_pillar=next_pillar,
        reason=(
            f"Suất tin mới duy nhất trong ngày ({counts.news_count}/{news_daily_limit}) — "
            f"nếu không có tin >= min_score sẽ tự chuyển sang Editorial ({next_pillar})."
        ),
        counts=counts,
    )


def load_editorial_topics_bank(path: Path = MUAZ_EDITORIAL_BANK_PATH) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    raw = json.loads(path.read_text(encoding="utf-8"))
    return list(raw.get("topics", []))


def select_editorial_topic_candidate(
    *,
    seen_uids: set[str],
    preferred_pillar: str | None = None,
    bank_path: Path = MUAZ_EDITORIAL_BANK_PATH,
    now: datetime | None = None,
) -> ScoredUpdate | None:
    """Pick the next unseen @muaz_emulation-style editorial topic, honoring pillar rotation."""
    topics = load_editorial_topics_bank(bank_path)
    if not topics:
        return None

    unseen = [t for t in topics if f"muaz_editorial:{t['topic_id']}" not in seen_uids]
    if not unseen:
        return None

    chosen_topic: dict[str, Any] | None = None
    if preferred_pillar:
        matching = [t for t in unseen if t.get("pillar") == preferred_pillar]
        if matching:
            chosen_topic = matching[0]
    if chosen_topic is None:
        chosen_topic = unseen[0]

    ts = now or datetime.now(timezone.utc)
    uid = f"muaz_editorial:{chosen_topic['topic_id']}"
    pillar = str(chosen_topic.get("pillar") or "explainer_tip")
    item = UpdateItem(
        uid=uid,
        source_id="muaz_editorial",
        group="muaz_editorial",
        source_name=str(chosen_topic.get("topic_pill") or chosen_topic["title"]),
        platform=str(chosen_topic.get("platform") or "Android Emulation & AOT"),
        title=str(chosen_topic["title"]),
        version=pillar,
        published_at=ts,
        url=str(chosen_topic.get("reference_url") or "https://www.tiktok.com/@muaz_emulation"),
        raw_summary=str(chosen_topic.get("tiktok_caption") or chosen_topic["title"]),
        highlights=list(chosen_topic.get("highlights") or []),
        extra={
            "slot_type": "editorial",
            "pillar": pillar,
            "editorial_topic": chosen_topic,
        },
    )
    score = ScoreBreakdown(
        freshness=24,
        platform_heat=24,
        user_value=34,
        visual_proof=15,
        total=97,
        matched_signals=[f"muaz_editorial:{pillar}", "4_zone_micro_diagram", "evergreen_high_save"],
    )
    return ScoredUpdate(item=item, score=score, is_seen=False)


def build_editorial_video_script(scored: ScoredUpdate) -> VideoScript:
    """Convert a selected @muaz_emulation editorial topic into a validated Template F VideoScript."""
    topic = scored.item.extra.get("editorial_topic")
    if not isinstance(topic, dict):
        raise ValueError("ScoredUpdate không chứa dữ liệu editorial_topic hợp lệ.")

    beats: list[StoryboardBeat] = []
    for idx, b in enumerate(topic.get("beats", []), start=1):
        beats.append(
            StoryboardBeat(
                beat_index=idx,
                label=str(b.get("label") or f"Beat {idx}"),
                card_style=b["card_style"],
                banner_top=str(b.get("banner_top") or ""),
                banner_bottom=str(b.get("banner_bottom") or ""),
                show_banner=bool(b.get("show_banner", idx == 1)),
                card_title=str(b.get("card_title") or topic["title"]),
                card_subtitle=str(b.get("card_subtitle") or ""),
                callout_badge=str(b.get("callout_badge") or ""),
                bullets=list(b.get("bullets") or []),
                highlight_index=int(b.get("highlight_index", 0)),
                red_flash=bool(b.get("red_flash", False)),
                narration=str(b["narration"]).strip(),
                sfx_cue=str(b.get("sfx_cue") or ""),
                editorial=dict(b.get("editorial") or {}),
            )
        )

    hashtags = [str(h).lstrip("#").strip().lower() for h in topic.get("hashtags", []) if str(h).strip()][:5]
    keyword = str(topic.get("keyword_comment_prompt") or "Snapdragon hay Dimensity").strip()
    pillar = str(topic.get("pillar") or "explainer_tip")

    draft = VideoScript(
        uid=scored.item.uid,
        source_name=str(topic.get("topic_pill") or topic["title"]),
        version=pillar,
        source_url=scored.item.url,
        funnel="TOFU",
        template_name="Template F — Faceless 4-Zone Tech/Emulation Micro-Diagram Explainer (@muaz_emulation · 35–50s)",
        hook_top_pill=str(topic["hook_top_pill"]),
        hook_bottom_pill=str(topic["hook_bottom_pill"]),
        youtube_title=str(topic["youtube_title"])[:100],
        youtube_description=str(topic.get("youtube_description") or (
            f"{topic['title']}\n\n" + " ".join(f"#{h}" for h in hashtags)
        )),
        tiktok_caption=str(topic["tiktok_caption"]),
        hashtags=hashtags,
        keyword_comment_prompt=keyword,
        seeding_24h_plan=[
            f"Trong 24h đầu: trả lời các bình luận hỏi cấu hình máy/chip và từ khóa '{keyword}'.",
            "Ghim 1 bình luận gợi mở kèo test so sánh tiếp theo theo nhu cầu khán giả [R-09].",
        ],
        beats=beats,
        rubric=RubricAudit(criteria=[], total_score=0, passed=False),
        visual_theme="editorial",
        accent_color=str(topic.get("accent_color") or "#8B5CF6"),
        topic_pill=str(topic.get("topic_pill") or topic["hook_top_pill"]),
        topic_icon=str(topic.get("topic_icon") or "🎮"),
        cover_poster=dict(topic.get("cover_poster") or {}),
    )
    draft.rubric = audit_custom_script_rubric(draft)
    return draft
