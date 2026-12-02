from __future__ import annotations

from datetime import datetime
import json
from pathlib import Path
from typing import Any

from .config import CODE_ENGINE_STYLES, STICKMAN_DATA_ROOT, VOICE_PROFILES
from .schemas import StickmanProject, StickmanShot
from .story_engine import _attach_model_a_prompts, _character_for_style, _generate_title_variants

TOPIC_BANK_FILE = STICKMAN_DATA_ROOT / "stickman_topics_bank.json"
SEEN_EPISODES_FILE = Path(__file__).resolve().parent / "data" / "seen_episodes.json"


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

    def last_style_id(self) -> str | None:
        hist = self.data.get("history", [])
        if hist and isinstance(hist[-1], dict):
            return hist[-1].get("style_id")
        return None

    def mark_seen(self, uid: str, meta: dict[str, Any]) -> None:
        record = {"uid": uid, "produced_at": datetime.now().isoformat(timespec="seconds"), **meta}
        self.data.setdefault("seen", {})[uid] = record
        self.data.setdefault("history", []).append(record)

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")


def load_topic_bank(bank_path: Path = TOPIC_BANK_FILE) -> list[dict[str, Any]]:
    if not bank_path.exists():
        return []
    raw = json.loads(bank_path.read_text(encoding="utf-8"))
    return list(raw.get("episodes", []))


def select_next_episode(
    store: SeenEpisodesStore,
    *,
    bank_path: Path = TOPIC_BANK_FILE,
    target_uid: str | None = None,
    preferred_style: str | None = None,
    allow_seen: bool = False,
) -> dict[str, Any] | None:
    """Select the next unseen episode, rotating visual styles cleanly so the feed stays fresh."""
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


def episode_to_project(
    episode: dict[str, Any],
    *,
    ratio: str = "9:16",
    language: str = "vi",
    style_override: str | None = None,
) -> StickmanProject:
    """Convert a curated stickman_topics_bank episode entry into a full StickmanProject."""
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
    description = (
        f"{main_title}\n\n"
        f"Bạn chọn phương án nào? Bình luận bên dưới để mình dựng ngay Phần 2 nhé!\n"
        + " ".join(hashtags)
    )
    pinned_comment = "Bạn chọn số 1 hay số 2? Bình luận nhiều like nhất mình làm ngay Phần 2!"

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
    _attach_model_a_prompts(project)
    return project
