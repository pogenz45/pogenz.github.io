from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from .config import CODE_ENGINE_STYLES, STICKMAN_DATA_ROOT, VOICE_PROFILES
from .idea_generator import FRESH_EPISODE_BLUEPRINTS, generate_fresh_episode
from .schemas import StickmanProject, StickmanShot
from .story_engine import (
    _attach_model_a_prompts,
    _character_for_style,
    _generate_title_variants,
    build_episode_comment_cta,
    enrich_project_story_grammar,
)

TOPIC_BANK_FILE = STICKMAN_DATA_ROOT / "stickman_topics_bank.json"
SEEN_EPISODES_FILE = Path(__file__).resolve().parent / "data" / "seen_episodes.json"

DEFAULT_STICKMAN_DAILY_LIMIT = 4
DEFAULT_TIMEZONE = "Asia/Ho_Chi_Minh"
DAILY_PILLAR_ROTATION: tuple[str, ...] = (
    "what_if",
    "explainer",
    "prehistoric_satire",
    "survival_clock",
)
DAILY_SLOT_TIMES: tuple[str, ...] = ("08:30", "12:00", "17:30", "21:00")


def _now_in_tz(tz_name: str = DEFAULT_TIMEZONE, now_dt: datetime | None = None) -> datetime:
    try:
        tz = ZoneInfo(tz_name)
    except Exception:
        # Windows environments without tzdata fallback safely to UTC+7 (Vietnam time)
        tz = timezone(timedelta(hours=7))
    if now_dt is None:
        return datetime.now(tz)
    if now_dt.tzinfo is None:
        return now_dt.replace(tzinfo=tz)
    return now_dt.astimezone(tz)


class SeenEpisodesStore:
    """Isolated anti-duplicate state store strictly for stickman_video_bot."""

    def __init__(self, path: Path = SEEN_EPISODES_FILE) -> None:
        self.path = path
        self.data: dict[str, Any] = self._load()

    def _load(self) -> dict[str, Any]:
        if self.path.exists():
            try:
                loaded = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    loaded.setdefault("seen", {})
                    loaded.setdefault("history", [])
                    return loaded
            except Exception:
                pass
        return {"seen": {}, "history": []}

    def is_seen(self, uid: str) -> bool:
        return uid in self.data.get("seen", {})

    def seen_uids(self) -> set[str]:
        return set(self.data.get("seen", {}).keys())

    def history(self) -> list[dict[str, Any]]:
        return [r for r in self.data.get("history", []) if isinstance(r, dict)]

    def last_style_id(self) -> str | None:
        hist = self.history()
        if hist:
            return hist[-1].get("style_id")
        return None

    def mark_seen(self, uid: str, meta: dict[str, Any], *, produced_at: str | None = None) -> None:
        ts = produced_at or _now_in_tz().isoformat(timespec="seconds")
        record = {"uid": uid, "produced_at": ts, **meta}
        self.data.setdefault("seen", {})[uid] = record
        self.data.setdefault("history", []).append(record)

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")


def count_today_episodes(
    store: SeenEpisodesStore,
    *,
    tz_name: str = DEFAULT_TIMEZONE,
    now_dt: datetime | None = None,
) -> dict[str, Any]:
    """Count Stickman episodes produced today in Vietnam local time (Asia/Ho_Chi_Minh)."""
    local_now = _now_in_tz(tz_name, now_dt)
    today_str = local_now.strftime("%Y-%m-%d")

    records_today: list[dict[str, Any]] = []
    seen_in_day: set[str] = set()

    # Check history first (chronological order), then fallback to seen map if history missing
    combined = list(store.history()) + list(store.data.get("seen", {}).values())
    for rec in combined:
        if not isinstance(rec, dict):
            continue
        uid = str(rec.get("uid", ""))
        if not uid or uid in seen_in_day:
            continue
        ts_raw = str(rec.get("produced_at", "")).strip()
        if not ts_raw:
            continue
        rec_date = ts_raw[:10]
        if rec_date == today_str:
            seen_in_day.add(uid)
            records_today.append(rec)

    return {
        "local_date": today_str,
        "count_today": len(records_today),
        "uids_today": [str(r.get("uid", "")) for r in records_today],
        "pillars_today": [str(r.get("archetype") or "what_if") for r in records_today],
        "styles_today": [str(r.get("style_id") or "") for r in records_today],
    }


def decide_daily_stickman_slot(
    store: SeenEpisodesStore,
    *,
    daily_limit: int = DEFAULT_STICKMAN_DAILY_LIMIT,
    tz_name: str = DEFAULT_TIMEZONE,
    now_dt: datetime | None = None,
) -> dict[str, Any]:
    """Decide today's Stickman daily quota status & next content pillar (4 posts/day default covering all 4 pillars daily)."""
    counts = count_today_episodes(store, tz_name=tz_name, now_dt=now_dt)
    count_today = int(counts["count_today"])
    limit_reached = (daily_limit > 0) and (count_today >= daily_limit)
    slot_index = count_today + 1

    pillars_done_today = set(counts["pillars_today"])
    if 0 < daily_limit < len(DAILY_PILLAR_ROTATION):
        # Rotate smoothly across all 4 pillars over multi-day cycles (e.g. Day 1: what_if + explainer, Day 2: prehistoric_satire + survival_clock)
        hist = store.history()
        last_pillar = str(hist[-1].get("archetype") or "") if hist else ""
        if last_pillar in DAILY_PILLAR_ROTATION:
            start_idx = (DAILY_PILLAR_ROTATION.index(last_pillar) + 1) % len(DAILY_PILLAR_ROTATION)
        else:
            start_idx = 0
        ordered_cycle = [
            DAILY_PILLAR_ROTATION[(start_idx + offset) % len(DAILY_PILLAR_ROTATION)]
            for offset in range(len(DAILY_PILLAR_ROTATION))
        ]
        preferred_pillar = next(
            (p for p in ordered_cycle if p not in pillars_done_today),
            ordered_cycle[0],
        )
    else:
        preferred_pillar = next(
            (p for p in DAILY_PILLAR_ROTATION if p not in pillars_done_today),
            DAILY_PILLAR_ROTATION[count_today % len(DAILY_PILLAR_ROTATION)],
        )
    avoid_style = store.last_style_id()
    slot_time_hint = DAILY_SLOT_TIMES[min(count_today, len(DAILY_SLOT_TIMES) - 1)]

    if limit_reached:
        reason = (
            f"Đã đạt trần {count_today}/{daily_limit} video Stickman hôm nay ({counts['local_date']}) "
            f"cho kênh tiktok_2 (@stickman.what_if)."
        )
    else:
        reason = (
            f"Slot #{slot_index}/{daily_limit} hôm nay ({counts['local_date']}, khung ~{slot_time_hint}) "
            f"-> ưu tiên trụ cột '{preferred_pillar}'"
            + (f", tránh lặp style '{avoid_style}'." if avoid_style else ".")
        )

    return {
        "local_date": counts["local_date"],
        "daily_limit": daily_limit,
        "count_today": count_today,
        "remaining_today": max(0, daily_limit - count_today) if daily_limit > 0 else 999,
        "limit_reached": limit_reached,
        "slot_index": slot_index,
        "slot_time_hint": slot_time_hint,
        "preferred_pillar": preferred_pillar,
        "avoid_style": avoid_style,
        "counts": counts,
        "reason": reason,
    }


def load_topic_bank(bank_path: Path = TOPIC_BANK_FILE) -> list[dict[str, Any]]:
    if not bank_path.exists():
        return []
    raw = json.loads(bank_path.read_text(encoding="utf-8"))
    return list(raw.get("episodes", []))


def append_episodes_to_bank(
    new_episodes: list[dict[str, Any]],
    bank_path: Path = TOPIC_BANK_FILE,
) -> int:
    """Safely append non-duplicate generated episodes into stickman_topics_bank.json (additive only)."""
    if bank_path.exists():
        raw = json.loads(bank_path.read_text(encoding="utf-8"))
    else:
        raw = {"channel": "tiktok_2 (@stickman.what_if)", "episodes": []}
    existing = list(raw.get("episodes", []))
    existing_uids = {str(ep.get("uid", "")) for ep in existing}
    added = 0
    for ep in new_episodes:
        uid = str(ep.get("uid", ""))
        if uid and uid not in existing_uids:
            existing.append(ep)
            existing_uids.add(uid)
            added += 1
    if added > 0:
        raw["episodes"] = existing
        bank_path.parent.mkdir(parents=True, exist_ok=True)
        bank_path.write_text(json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8")
    return added


def select_next_episode(
    store: SeenEpisodesStore,
    *,
    bank_path: Path = TOPIC_BANK_FILE,
    target_uid: str | None = None,
    preferred_style: str | None = None,
    preferred_pillar: str | None = None,
    allow_seen: bool = False,
) -> dict[str, Any] | None:
    """Select the next unseen episode from stickman_topics_bank.json, rotating pillar & visual style cleanly."""
    episodes = load_topic_bank(bank_path)
    if not episodes:
        return None

    if target_uid:
        for ep in episodes:
            if ep.get("uid") == target_uid or ep.get("slug") == target_uid:
                if allow_seen or not store.is_seen(ep["uid"]):
                    return ep
                return None
        return None

    candidates = episodes if allow_seen else [ep for ep in episodes if not store.is_seen(ep["uid"])]
    if not candidates:
        return None

    if preferred_pillar:
        pillared = [ep for ep in candidates if ep.get("story_archetype") == preferred_pillar]
        if pillared:
            candidates = pillared
        else:
            return None

    if preferred_style:
        styled = [ep for ep in candidates if ep.get("style_id") == preferred_style]
        if styled:
            return styled[0]

    # Rotate away from last used visual style when multiple unseen options exist
    last_style = store.last_style_id()
    if last_style and len(candidates) > 1:
        diff_style = [ep for ep in candidates if ep.get("style_id") != last_style]
        if diff_style:
            return diff_style[0]

    return candidates[0]


def select_or_generate_next_episode(
    store: SeenEpisodesStore,
    *,
    bank_path: Path = TOPIC_BANK_FILE,
    target_uid: str | None = None,
    preferred_pillar: str | None = None,
    preferred_style: str | None = None,
    allow_seen: bool = False,
    prefer_fresh: bool = False,
) -> tuple[dict[str, Any] | None, str]:
    """
    2-tier episode selector for the 4-posts/day Stickman engine:
      1. Tier 1: Unseen curated episode in stickman_topics_bank.json matching preferred_pillar (unless prefer_fresh=True).
      2. Tier 2: Guaranteed-fresh auto-generated episode via idea_generator.py (never runs out of topics!).
    Returns (episode_dict, source_label) where source_label is 'bank' or 'auto_generated'.
    """
    if target_uid:
        ep = select_next_episode(
            store,
            bank_path=bank_path,
            target_uid=target_uid,
            preferred_style=preferred_style,
            allow_seen=allow_seen,
        )
        if ep is not None:
            return ep, "bank"
        for fresh_ep in FRESH_EPISODE_BLUEPRINTS:
            if fresh_ep.get("uid") == target_uid or fresh_ep.get("slug") == target_uid:
                if allow_seen or not store.is_seen(fresh_ep["uid"]):
                    return dict(fresh_ep), "auto_generated"
                return None, "seen"
        return None, "not_found"

    if not prefer_fresh:
        bank_ep = select_next_episode(
            store,
            bank_path=bank_path,
            preferred_style=preferred_style,
            preferred_pillar=preferred_pillar,
            allow_seen=allow_seen,
        )
        if bank_ep is not None:
            return bank_ep, "bank"

    # Tier 2: Auto-generate a brand-new, non-duplicate captivating Stickman episode!
    pillar = preferred_pillar or DAILY_PILLAR_ROTATION[0]
    avoid_style = store.last_style_id()
    generated = generate_fresh_episode(
        pillar=pillar,
        seen_uids=store.seen_uids(),
        seen_records=store.history(),
        avoid_style=avoid_style,
    )
    if preferred_style and preferred_style in CODE_ENGINE_STYLES:
        generated["style_id"] = preferred_style
    return generated, "auto_generated"


def episode_to_project(
    episode: dict[str, Any],
    *,
    ratio: str = "9:16",
    language: str = "vi",
    style_override: str | None = None,
) -> StickmanProject:
    """Convert a curated or auto-generated episode entry into a full StickmanProject."""
    style_id = style_override or str(episode.get("style_id", "S1_IFVERSE_NOIR"))
    if style_id not in CODE_ENGINE_STYLES:
        style_id = "S1_IFVERSE_NOIR"

    voice_cfg = VOICE_PROFILES[language]
    character = _character_for_style(style_id)
    shots = [StickmanShot.from_dict(s) for s in episode.get("shots", [])]
    premise = str(episode.get("premise") or episode.get("title") or "")
    archetype = str(episode.get("story_archetype", "what_if"))
    series_tag = str(episode.get("series_tag", "PART 1"))

    title_variants = episode.get("title_variants") or _generate_title_variants(premise, archetype, language, series_tag)
    hashtags = [str(h) for h in episode.get("hashtags", [])] or [
        "#stickmanwhatif",
        "#hoathinhnguoique",
        "#dieugixayraneu",
        "#khampha",
        "#kechuyen",
    ]
    main_title = str(episode.get("title") or title_variants[0])
    pinned_comment, _ = build_episode_comment_cta(
        title=main_title,
        shots=shots,
        archetype=archetype,
        language=language,
        explicit_pinned_comment=episode.get("pinned_comment"),
    )
    description = (
        f"{main_title}\n\n"
        f"{pinned_comment}\n"
        + " ".join(hashtags)
    )

    project = StickmanProject(
        slug=str(episode["slug"]),
        title=main_title,
        premise=premise,
        story_archetype=archetype,
        style_id=style_id,
        ratio=ratio,
        language=language,
        voice=voice_cfg["voice"],
        rate=voice_cfg["rate"],
        fps=30,
        series_tag=series_tag,
        character=character,
        shots=shots,
        thumbnail_headline=str(episode.get("thumbnail_headline", "WHAT IF?")),
        thumbnail_subline=str(episode.get("thumbnail_subline", "")),
        title_variants=list(title_variants),
        hashtags=hashtags,
        description=description,
        pinned_comment=pinned_comment,
        created_at=datetime.now().strftime("%Y-%m-%d %H:%M"),
    )
    enrich_project_story_grammar(project, story_format=episode.get("story_format"))
    _attach_model_a_prompts(project)
    return project
