from __future__ import annotations

from datetime import datetime
import json
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field

SourceType = Literal[
    "youtube_rss",
    "youtube_api",
    "google_trends_rss",
    "google_news_rss",
    "hackernews_api",
    "tiktok_browser",
    "tiktok_creative_center",
]

MarketRegion = Literal["VN", "GLOBAL", "US", "MIXED"]


class YouTubeSeedChannel(BaseModel):
    handle: str
    channel_id: str
    name: str
    archetype_hint: str
    market: MarketRegion = "GLOBAL"
    subscriber_estimate: int | None = None
    notes: str = ""


class TikTokSeedTarget(BaseModel):
    handle: str
    archetype_hint: str
    market: MarketRegion = "VN"
    notes: str = ""


class WatchlistConfig(BaseModel):
    schema_version: str = "1.0"
    updated_at: str = ""
    youtube_seed_channels: list[YouTubeSeedChannel] = Field(default_factory=list)
    youtube_api_keywords: list[str] = Field(default_factory=list)
    google_news_queries: list[dict[str, str]] = Field(default_factory=list)
    google_trends_geos: list[str] = Field(default_factory=lambda: ["VN", "US"])
    hackernews_queries: list[str] = Field(default_factory=list)
    tiktok_seed_channels: list[TikTokSeedTarget] = Field(default_factory=list)
    tiktok_search_keywords_vn: list[str] = Field(default_factory=list)
    tiktok_search_keywords_global: list[str] = Field(default_factory=list)
    language_filter: Literal["vi_en_only", "all"] = "vi_en_only"
    exclude_noise_keywords: list[str] = Field(default_factory=list)

    @classmethod
    def load_json(cls, path: Path) -> "WatchlistConfig":
        return cls.model_validate_json(path.read_text(encoding="utf-8"))


class TrendItem(BaseModel):
    item_id: str
    source: SourceType
    market: MarketRegion = "GLOBAL"
    title: str
    url: str
    author_name: str = ""
    author_handle: str = ""
    published_at: str | None = None
    age_hours: float | None = None
    duration_sec: int | None = None
    views: int | None = None
    likes: int | None = None
    comments: int | None = None
    saves: int | None = None
    shares: int | None = None
    author_followers: int | None = None
    channel_median_views: float | None = None
    is_ai_labeled: bool = False
    archetype_hint: str = ""
    description: str = ""
    hashtags: list[str] = Field(default_factory=list)
    observed_comments: list[str] = Field(default_factory=list)
    raw_extra: dict[str, Any] = Field(default_factory=dict)


class ScoreBreakdown(BaseModel):
    breakout_or_outlier_pts: float = 0.0  # /30
    velocity_pts: float = 0.0  # /25
    engagement_pts: float = 0.0  # /20
    ai_confidence_pts: float = 0.0  # /10
    replicability_pts: float = 0.0  # /15
    total_score: float = 0.0  # /100
    outlier_ratio: float | None = None
    breakout_ratio: float | None = None
    views_per_hour: float | None = None
    engagement_rate_pct: float | None = None
    save_to_like_pct: float | None = None


class ScoredTrend(BaseModel):
    item: TrendItem
    archetype: str
    archetype_label: str
    recommended_studio: str
    recommended_skill: str
    score: ScoreBreakdown
    is_noise: bool = False
    noise_reason: str = ""
    why_viral_signals: list[str] = Field(default_factory=list)


class TikTokVerificationEntry(BaseModel):
    format_slug: str
    format_title: str
    tiktok_query_or_url: str
    market: MarketRegion = "VN"
    verified_at: str = Field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d"))
    vn_saturation_level: Literal["low_blue_ocean", "medium_growing", "high_saturated", "unknown"] = "unknown"
    observed_videos: list[TrendItem] = Field(default_factory=list)
    trending_sounds: list[str] = Field(default_factory=list)
    trending_hashtags: list[str] = Field(default_factory=list)
    audience_pain_points: list[str] = Field(default_factory=list)
    original_weaknesses: list[str] = Field(default_factory=list)
    notes: str = ""


class UpgradeAxis(BaseModel):
    axis: str
    original_gap: str
    better_version_plan: str


class UpgradeBlueprint(BaseModel):
    slug: str
    generated_at: str
    source_title: str
    source_url: str
    source_platform: str
    archetype: str
    archetype_label: str
    recommended_studio: str
    recommended_skill: str
    trend_score: float
    vn_saturation_level: str = "unknown"
    target_market: str = "VN + Global"
    hook_0_3s_upgrades: list[str] = Field(default_factory=list)
    upgrade_matrix_5_axes: list[UpgradeAxis] = Field(default_factory=list)
    comment_poll_ideas: list[str] = Field(default_factory=list)
    next_production_commands: list[str] = Field(default_factory=list)
    rubric_checklist: list[str] = Field(default_factory=list)


class DailyRadarReport(BaseModel):
    generated_at: str
    run_date: str
    sources_used: list[str] = Field(default_factory=list)
    source_status: dict[str, str] = Field(default_factory=dict)
    total_raw_items: int = 0
    total_filtered_noise: int = 0
    top_opportunities: list[ScoredTrend] = Field(default_factory=list)
    archetype_clusters: dict[str, int] = Field(default_factory=dict)
    macro_google_trends: dict[str, list[dict[str, str]]] = Field(default_factory=dict)
    early_news_and_tech_signals: list[TrendItem] = Field(default_factory=list)
    tiktok_verifications: list[TikTokVerificationEntry] = Field(default_factory=list)

    def save_json(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(self.model_dump(mode="json"), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    @classmethod
    def load_json(cls, path: Path) -> "DailyRadarReport":
        return cls.model_validate_json(path.read_text(encoding="utf-8"))
