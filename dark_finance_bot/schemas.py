from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field, field_validator

from .config import (
    DEFAULT_BRAND_NAME,
    DEFAULT_SOURCE_LABEL,
    DEFAULT_VOICE,
    DEFAULT_VOICE_RATE,
    VALID_ACCENTS,
    VALID_PILLARS,
    VALID_POSES,
    VALID_VISUAL_TYPES,
)

AccentColor = Literal["amber", "red", "emerald", "cyan", "purple"]
AspectRatio = Literal["9:16", "16:9"]
BgmMood = Literal["luxury_piano", "thriller_pulse", "cosmic_piano"]


class CoverSpec(BaseModel):
    line1: str = Field(..., min_length=3, max_length=45)
    line2: str = Field(..., min_length=3, max_length=45)
    visual_type: str = Field(...)
    highlight_badge: str = Field(default="", max_length=48)
    accent_color: AccentColor = "amber"

    @field_validator("visual_type")
    @classmethod
    def validate_visual(cls, v: str) -> str:
        if v not in VALID_VISUAL_TYPES:
            raise ValueError(f"Unsupported cover visual_type '{v}'. Valid: {VALID_VISUAL_TYPES}")
        return v


class SceneBeat(BaseModel):
    id: str = Field(..., min_length=2, max_length=40)
    headline_line1: str = Field(..., min_length=2, max_length=34)
    headline_line2: str = Field(..., min_length=2, max_length=34)
    accent_color: AccentColor = "amber"
    visual_type: str = Field(...)
    mascot_pose: str = Field(default="explain")
    mascot_side: Literal["left", "right"] = "left"
    callout_value: str = Field(default="", max_length=64)
    callout_sub: str = Field(default="", max_length=84)
    narration: str = Field(..., min_length=10, max_length=500)

    @field_validator("visual_type")
    @classmethod
    def validate_visual(cls, v: str) -> str:
        if v not in VALID_VISUAL_TYPES:
            raise ValueError(f"Unsupported visual_type '{v}'. Valid: {VALID_VISUAL_TYPES}")
        return v

    @field_validator("mascot_pose")
    @classmethod
    def validate_pose(cls, v: str) -> str:
        if v not in VALID_POSES:
            raise ValueError(f"Unsupported mascot_pose '{v}'. Valid: {VALID_POSES}")
        return v


class DarkFinanceEpisode(BaseModel):
    episode_id: str = Field(..., min_length=3, max_length=80)
    slug: str = Field(..., min_length=3, max_length=80)
    pillar: str = Field(default="dark_finance")
    pillar_label: str = Field(default="Bí Mật Giới Siêu Giàu & Dòng Tiền Ngầm")
    playlist: str = Field(default="Bí Mật Giới Siêu Giàu")
    title: str = Field(..., min_length=6, max_length=140)
    aspect_ratio: AspectRatio = "9:16"
    accent_color: AccentColor = "amber"
    source_label: str = Field(default=DEFAULT_SOURCE_LABEL, max_length=48)
    brand_label: str = Field(default=DEFAULT_BRAND_NAME, max_length=32)
    episode_badge: str | None = Field(default=None, max_length=16)
    bgm_mood: BgmMood = "luxury_piano"
    voice: str = Field(default=DEFAULT_VOICE)
    voice_rate: str = Field(default=DEFAULT_VOICE_RATE)
    cover: CoverSpec
    caption: str = Field(..., min_length=12, max_length=320)
    hashtags: list[str] = Field(..., min_length=4, max_length=6)
    pinned_comment: str = Field(..., min_length=10, max_length=280)
    followup_part2_hook: str = Field(default="", max_length=240)
    scenes: list[SceneBeat] = Field(..., min_length=4, max_length=16)

    @field_validator("pillar")
    @classmethod
    def validate_pillar(cls, v: str) -> str:
        if v not in VALID_PILLARS:
            raise ValueError(f"Unsupported pillar '{v}'. Valid: {VALID_PILLARS}")
        return v

    @field_validator("accent_color")
    @classmethod
    def validate_accent(cls, v: str) -> str:
        if v not in VALID_ACCENTS:
            raise ValueError(f"Unsupported accent_color '{v}'")
        return v


class RubricCriterion(BaseModel):
    name: str
    score: int
    max_score: int
    notes: str


class AuditReport(BaseModel):
    episode_id: str
    total_score: int
    max_score: int = 100
    passed: bool
    fatal_flaws: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    criteria: list[RubricCriterion] = Field(default_factory=list)
    estimated_duration_sec: float = 0.0
    total_words: int = 0
