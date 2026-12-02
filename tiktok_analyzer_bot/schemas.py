from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
from pathlib import Path
import re
from typing import Any

from .config import (
    BANNED_GENERIC_HASHTAGS,
    HIGH_SAVE_TO_LIKE_PCT,
    IDEAL_HASHTAG_MAX,
    IDEAL_HASHTAG_MIN,
    MEGA_SAVE_TO_LIKE_PCT,
    YOUTUBE_LEAK_MARKERS,
)

GLUED_HASHTAG_RE = re.compile(r"#[A-Za-z0-9_À-ỹ]+#[A-Za-z0-9_À-ỹ]+")


@dataclass
class FrameBeat:
    """Single directly observed timestamp (video) or slide (photo_carousel)."""

    position: str
    role: str
    visual_layout: str
    burnt_in_text: list[str] = field(default_factory=list)
    overlay_elements: list[str] = field(default_factory=list)
    mechanics: str = ""
    safe_zone_issue: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> FrameBeat:
        return cls(
            position=str(data.get("position", "")),
            role=str(data.get("role", "")),
            visual_layout=str(data.get("visual_layout", "")),
            burnt_in_text=[str(x) for x in data.get("burnt_in_text", [])],
            overlay_elements=[str(x) for x in data.get("overlay_elements", [])],
            mechanics=str(data.get("mechanics", "")),
            safe_zone_issue=data.get("safe_zone_issue"),
        )


@dataclass
class ObservedComment:
    """Directly observed audience comment & optional creator reply."""

    author: str
    text: str
    likes: int = 0
    handle: str | None = None
    posted: str | None = None
    intent_tag: str = "other"
    creator_reply: str | None = None
    extra_replies: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ObservedComment:
        return cls(
            author=str(data.get("author", "")),
            text=str(data.get("text", "")),
            likes=int(data.get("likes", 0) or 0),
            handle=data.get("handle"),
            posted=data.get("posted"),
            intent_tag=str(data.get("intent_tag", "other")),
            creator_reply=data.get("creator_reply"),
            extra_replies=[str(x) for x in data.get("extra_replies", [])],
        )


@dataclass
class ContentAnatomy:
    """Pillar 1: Content positioning, 3-layer hook, story arc, audience."""

    niche: str
    sub_niche: str
    funnel_stage: str  # TOFU | MOFU | BOFU | HYBRID_TOFU_BOFU
    hook_visual: str
    hook_text: str
    hook_verbal_or_audio: str
    story_arc_type: str
    value_proposition: str
    target_audience: str
    tone: str = ""
    referenced_subject: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ContentAnatomy:
        return cls(
            niche=str(data.get("niche", "")),
            sub_niche=str(data.get("sub_niche", "")),
            funnel_stage=str(data.get("funnel_stage", "TOFU")),
            hook_visual=str(data.get("hook_visual", "")),
            hook_text=str(data.get("hook_text", "")),
            hook_verbal_or_audio=str(data.get("hook_verbal_or_audio", "")),
            story_arc_type=str(data.get("story_arc_type", "")),
            value_proposition=str(data.get("value_proposition", "")),
            target_audience=str(data.get("target_audience", "")),
            tone=str(data.get("tone", "")),
            referenced_subject=data.get("referenced_subject"),
        )


@dataclass
class ProductionAnatomy:
    """Pillar 2: Reverse-engineered visual, editing, audio & automation specs."""

    media_type: str  # video | photo_carousel
    aspect_ratio: str = "9:16"
    background_style: str = ""
    color_palette: list[str] = field(default_factory=list)
    typography: str = ""
    layout_zones: list[str] = field(default_factory=list)
    motion_and_pointers: list[str] = field(default_factory=list)
    audio_design: str = ""
    watermark: str | None = None
    automation_pipeline: str = ""
    safe_zone_issues: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ProductionAnatomy:
        return cls(
            media_type=str(data.get("media_type", "video")),
            aspect_ratio=str(data.get("aspect_ratio", "9:16")),
            background_style=str(data.get("background_style", "")),
            color_palette=[str(x) for x in data.get("color_palette", [])],
            typography=str(data.get("typography", "")),
            layout_zones=[str(x) for x in data.get("layout_zones", [])],
            motion_and_pointers=[str(x) for x in data.get("motion_and_pointers", [])],
            audio_design=str(data.get("audio_design", "")),
            watermark=data.get("watermark"),
            automation_pipeline=str(data.get("automation_pipeline", "")),
            safe_zone_issues=[str(x) for x in data.get("safe_zone_issues", [])],
        )


@dataclass
class MechanismAnatomy:
    """Pillar 3: Retention, interaction, algorithm & conversion mechanics."""

    retention_triggers: list[str] = field(default_factory=list)
    save_triggers: list[str] = field(default_factory=list)
    comment_triggers: list[str] = field(default_factory=list)
    share_triggers: list[str] = field(default_factory=list)
    conversion_funnel: str = ""
    strengths: list[str] = field(default_factory=list)
    weaknesses: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> MechanismAnatomy:
        return cls(
            retention_triggers=[str(x) for x in data.get("retention_triggers", [])],
            save_triggers=[str(x) for x in data.get("save_triggers", [])],
            comment_triggers=[str(x) for x in data.get("comment_triggers", [])],
            share_triggers=[str(x) for x in data.get("share_triggers", [])],
            conversion_funnel=str(data.get("conversion_funnel", "")),
            strengths=[str(x) for x in data.get("strengths", [])],
            weaknesses=[str(x) for x in data.get("weaknesses", [])],
        )


@dataclass
class ObservedPost:
    """Complete directly observed TikTok video or photo carousel post."""

    post_id: str
    input_url: str
    resolved_url: str
    author_handle: str
    author_display_name: str
    posted_date: str | None
    media_type: str  # video | photo_carousel
    archetype_key: str
    duration_sec: int | None
    slide_count: int | None
    views: int | None
    likes: int
    comments_count: int
    bookmarks: int
    shares: int
    sound_name: str | None
    labels_or_anchors: str | None
    caption: str
    hashtags: list[str] = field(default_factory=list)
    tiktok_ai_summary: str | None = None
    beats: list[FrameBeat] = field(default_factory=list)
    comments: list[ObservedComment] = field(default_factory=list)
    content: ContentAnatomy | None = None
    production: ProductionAnatomy | None = None
    mechanism: MechanismAnatomy | None = None
    notes: str | None = None

    def save_to_like_pct(self) -> float | None:
        if self.likes <= 0:
            return None
        return round((self.bookmarks / self.likes) * 100.0, 2)

    def share_to_like_pct(self) -> float | None:
        if self.likes <= 0:
            return None
        return round((self.shares / self.likes) * 100.0, 2)

    def comment_to_like_pct(self) -> float | None:
        if self.likes <= 0:
            return None
        return round((self.comments_count / self.likes) * 100.0, 2)

    def save_tier(self) -> str:
        ratio = self.save_to_like_pct()
        if ratio is None:
            return "unknown"
        if ratio >= MEGA_SAVE_TO_LIKE_PCT:
            return "mega_save_trap"
        if ratio >= HIGH_SAVE_TO_LIKE_PCT:
            return "high_save_blueprint"
        return "standard"

    def hashtag_audit(self) -> dict[str, Any]:
        glued = GLUED_HASHTAG_RE.findall(self.caption or "")
        normalized = [tag.strip().lower() for tag in self.hashtags if tag.strip()]
        banned = [tag for tag in normalized if tag in BANNED_GENERIC_HASHTAGS]
        clean_niche = [tag for tag in normalized if tag not in BANNED_GENERIC_HASHTAGS]
        warnings: list[str] = []
        if glued:
            warnings.append(f"Hashtag dính liền thiếu dấu cách trong caption: {', '.join(glued)}")
        if banned:
            warnings.append(f"Chứa hashtag chung chung bị cấm theo [R-08]: {', '.join(banned)}")
        if len(normalized) < IDEAL_HASHTAG_MIN or len(normalized) > IDEAL_HASHTAG_MAX:
            warnings.append(
                f"Số lượng hashtag ({len(normalized)}) ngoài khung tối ưu {IDEAL_HASHTAG_MIN}–{IDEAL_HASHTAG_MAX} theo [R-08]/[R-12]"
            )
        return {
            "count": len(normalized),
            "glued_tags": glued,
            "banned_tags": banned,
            "clean_niche_tags": clean_niche,
            "compliant": len(glued) == 0 and len(banned) == 0 and IDEAL_HASHTAG_MIN <= len(normalized) <= IDEAL_HASHTAG_MAX,
            "warnings": warnings,
        }

    def safe_zone_audit(self) -> dict[str, Any]:
        issues: list[str] = []
        if self.production:
            issues.extend(self.production.safe_zone_issues)
        for beat in self.beats:
            if beat.safe_zone_issue:
                issues.append(f"[{beat.position}] {beat.safe_zone_issue}")
        return {
            "passed": len(issues) == 0,
            "issue_count": len(issues),
            "issues": issues,
        }

    def youtube_leak_audit(self) -> list[str]:
        corpus_parts = [self.caption or ""]
        for beat in self.beats:
            corpus_parts.extend(beat.burnt_in_text)
        haystack = " ".join(corpus_parts).lower()
        return [marker for marker in YOUTUBE_LEAK_MARKERS if marker in haystack]

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ObservedPost:
        return cls(
            post_id=str(data["post_id"]),
            input_url=str(data["input_url"]),
            resolved_url=str(data["resolved_url"]),
            author_handle=str(data["author_handle"]),
            author_display_name=str(data.get("author_display_name", "")),
            posted_date=data.get("posted_date"),
            media_type=str(data.get("media_type", "video")),
            archetype_key=str(data.get("archetype_key", data.get("media_type", "video"))),
            duration_sec=data.get("duration_sec"),
            slide_count=data.get("slide_count"),
            views=data.get("views"),
            likes=int(data.get("likes", 0) or 0),
            comments_count=int(data.get("comments_count", 0) or 0),
            bookmarks=int(data.get("bookmarks", 0) or 0),
            shares=int(data.get("shares", 0) or 0),
            sound_name=data.get("sound_name"),
            labels_or_anchors=data.get("labels_or_anchors"),
            caption=str(data.get("caption", "")),
            hashtags=[str(x) for x in data.get("hashtags", [])],
            tiktok_ai_summary=data.get("tiktok_ai_summary"),
            beats=[FrameBeat.from_dict(b) for b in data.get("beats", [])],
            comments=[ObservedComment.from_dict(c) for c in data.get("comments", [])],
            content=ContentAnatomy.from_dict(data["content"]) if data.get("content") else None,
            production=ProductionAnatomy.from_dict(data["production"]) if data.get("production") else None,
            mechanism=MechanismAnatomy.from_dict(data["mechanism"]) if data.get("mechanism") else None,
            notes=data.get("notes"),
        )


@dataclass
class AnalysisCaseStudy:
    """Container for a deep multi-link TikTok analysis case study."""

    case_slug: str
    case_title: str
    ecosystem_theme: str
    analyzed_at: str
    source_urls: list[str]
    posts: list[ObservedPost] = field(default_factory=list)
    shared_insights: list[str] = field(default_factory=list)
    recommended_skills: list[dict[str, str]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def save_json(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
        return path

    @classmethod
    def load_json(cls, path: Path) -> AnalysisCaseStudy:
        raw = json.loads(path.read_text(encoding="utf-8"))
        return cls(
            case_slug=str(raw["case_slug"]),
            case_title=str(raw["case_title"]),
            ecosystem_theme=str(raw.get("ecosystem_theme", "")),
            analyzed_at=str(raw.get("analyzed_at", "")),
            source_urls=[str(u) for u in raw.get("source_urls", [])],
            posts=[ObservedPost.from_dict(p) for p in raw.get("posts", [])],
            shared_insights=[str(s) for s in raw.get("shared_insights", [])],
            recommended_skills=[dict(s) for s in raw.get("recommended_skills", [])],
        )
