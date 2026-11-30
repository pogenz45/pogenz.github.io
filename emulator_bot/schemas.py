from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class SourceEntry(BaseModel):
    """Cấu hình một nguồn theo dõi trong sources_registry.json."""

    id: str
    group: str
    name: str
    platform: str
    type: str
    enabled: bool = True
    url: str = ""
    urls: list[str] = Field(default_factory=list)
    repo: str | None = None
    base_url: str | None = None
    api_url: str | None = None
    atom_url: str | None = None
    website: str | None = None
    unofficial_fork: bool = False
    include_keywords: list[str] = Field(default_factory=list)
    exclude_keywords: list[str] = Field(default_factory=list)
    verified_status: str = "unverified"
    focus: str = ""


class UpdateItem(BaseModel):
    """Một bản cập nhật / phát hành thực tế thu thập từ nguồn đã xác minh."""

    uid: str = Field(..., description="Khóa định danh duy nhất dùng chống trùng lặp: <source_id>:<version_or_slug>")
    source_id: str
    group: Literal["apkvision", "ios_ports", "native_aot", "android_ios_emulators", "gta6_fallback", "muaz_editorial"]
    source_name: str
    platform: str
    title: str
    version: str
    published_at: datetime | None = None
    url: str
    raw_summary: str = ""
    highlights: list[str] = Field(default_factory=list)
    assets: list[dict[str, Any]] = Field(default_factory=list)
    extra: dict[str, Any] = Field(default_factory=dict)


class ScoreBreakdown(BaseModel):
    """Chi tiết điểm Viral Potential Score (0-100)."""

    freshness: int = Field(..., ge=0, le=25)
    platform_heat: int = Field(..., ge=0, le=25)
    user_value: int = Field(..., ge=0, le=35)
    visual_proof: int = Field(..., ge=0, le=15)
    total: int = Field(..., ge=0, le=100)
    matched_signals: list[str] = Field(default_factory=list)


class ScoredUpdate(BaseModel):
    """Bản cập nhật kèm điểm độ nóng và trạng thái seen."""

    item: UpdateItem
    score: ScoreBreakdown
    is_seen: bool = False


class CheckReport(BaseModel):
    """Báo cáo tổng hợp 1 phiên quét nguồn."""

    checked_at: datetime
    sources_checked: int
    sources_blocked: list[dict[str, str]] = Field(default_factory=list)
    sources_errors: list[dict[str, str]] = Field(default_factory=list)
    updates: list[ScoredUpdate] = Field(default_factory=list)


CardStyleLiteral = Literal[
    "hook_release",
    "comparison",
    "game_grid",
    "steps_guide",
    "comment_cta",
    "editorial_categories",
    "editorial_code_flow",
    "editorial_split_vs",
    "editorial_frame_chart",
    "editorial_settings_ui",
    "editorial_catch_stamp",
    "editorial_outro",
]


class StoryboardBeat(BaseModel):
    """Một nhịp kịch bản + hình ảnh + lời thoại đồng bộ theo thời gian."""

    beat_index: int
    label: str
    card_style: CardStyleLiteral
    banner_top: str
    banner_bottom: str
    show_banner: bool = True
    card_title: str
    card_subtitle: str = ""
    callout_badge: str = ""
    bullets: list[str] = Field(default_factory=list)
    highlight_index: int = 0
    red_flash: bool = False
    narration: str
    sfx_cue: str = ""
    editorial: dict[str, Any] = Field(default_factory=dict)


class RubricCriterion(BaseModel):
    """Một tiêu chí chấm điểm trong Rubric 100 điểm."""

    name: str
    max_score: int
    score: int
    notes: str


class RubricAudit(BaseModel):
    """Kết quả tự kiểm duyệt kịch bản theo tiktok-trend-video-creator + R-10."""

    criteria: list[RubricCriterion]
    total_score: int
    fatal_errors: list[str] = Field(default_factory=list)
    anti_flop_checks: dict[str, bool] = Field(default_factory=dict)
    passed: bool


class VideoScript(BaseModel):
    """Kịch bản hoàn chỉnh chuẩn TOFU 40-65s."""

    uid: str
    source_name: str
    version: str
    source_url: str
    funnel: Literal["TOFU", "BOFU"] = "TOFU"
    template_name: str = "Template A — Demo Tính năng / Cập nhật Nóng (TOFU)"
    hook_top_pill: str
    hook_bottom_pill: str
    youtube_title: str = Field(..., max_length=100)
    youtube_description: str
    tiktok_caption: str
    hashtags: list[str] = Field(..., min_length=4, max_length=5)
    keyword_comment_prompt: str
    seeding_24h_plan: list[str] = Field(default_factory=list)
    beats: list[StoryboardBeat]
    rubric: RubricAudit
    visual_theme: Literal["classic", "editorial"] = "classic"
    accent_color: str = ""
    topic_pill: str = ""
    topic_icon: str = ""
    cover_poster: dict[str, Any] = Field(default_factory=dict)


class RenderResult(BaseModel):
    """Kết quả render video MP4 và manifest đầu ra."""

    uid: str
    output_dir: str
    video_path: str
    manifest_path: str
    script_path: str
    rubric_path: str
    duration_seconds: float
    width: int
    height: int
    fps: float
    video_codec: str
    audio_codec: str | None
    size_bytes: int
    tts_engine: str
    sample_frames: list[str] = Field(default_factory=list)
