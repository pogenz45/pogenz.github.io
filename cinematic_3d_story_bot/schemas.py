from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field

WorldKitName = Literal[
    "street_paris_1925",
    "table_map_paris_1925",
    "interior_crillon_1925",
    "eiffel_plaza_1925",
    "train_europe_1925",
    "police_office_paris_1925",
    "chicago_1920s_night",
]

AudioMoodName = Literal[
    "mystery",
    "story",
    "tension",
    "climax",
    "chase",
    "resolution",
]

AmbienceName = Literal[
    "none",
    "paris_night",
    "paris_day",
    "indoor_room",
    "train_ride",
    "tension_heartbeat",
    "chicago_night",
]

TransitionName = Literal["none", "fade", "whip_left", "whip_right", "iris"]

ExpressionName = Literal["neutral", "smug", "shocked", "worried", "determined", "whisper", "suspicious"]
HatStyle = Literal["top_hat", "bowler", "beret", "kepi", "lady_hat", "fedora", "none"]
PropKind = Literal[
    "none",
    "newspaper",
    "decree",
    "briefcase",
    "cash_stack",
    "wanted_poster",
    "magnifying_glass",
    "stamp",
]


class CameraPath3D(BaseModel):
    start_pos: list[float] = Field(default_factory=lambda: [0.0, 2.4, 9.5])
    end_pos: list[float] = Field(default_factory=lambda: [1.6, 2.5, 8.6])
    start_look: list[float] = Field(default_factory=lambda: [0.0, 2.0, 0.0])
    end_look: list[float] = Field(default_factory=lambda: [0.6, 2.0, 0.0])
    fov: float = 42.0
    bg_blur_px: float = 2.0


class Character2DPlacement(BaseModel):
    char_id: str
    name: str
    screen_x: float = 0.5  # 0..1 normalized
    walk_from_x: float | None = None  # optional smooth walk-in start X (triggers walking leg/arm cycle!)
    screen_y: float = 0.80  # foot position 0..1 normalized
    scale: float = 1.0
    facing: Literal["right", "left"] = "right"
    coat_color: str = "#1E3A5F"
    vest_color: str = "#D9A441"
    tie_color: str = "#B91C1C"
    hair_color: str = "#3B2314"
    hat: HatStyle = "top_hat"
    mustache: bool = True
    glasses: bool = False
    is_female: bool = False
    expression: ExpressionName = "neutral"
    gesture: Literal["idle", "point_up", "hold_prop", "open_hands", "thinking", "shock_raise", "walk"] = "idle"
    speaking: bool = True
    prop: PropKind = "none"
    prop_title: str = ""
    prop_subtitle: str = ""
    enter_from: Literal["none", "left", "right", "bottom"] = "none"


class Scene3D(BaseModel):
    scene_id: str
    chapter_label: str
    pill_badge: str
    world_kit: WorldKitName
    time_of_day: Literal["night", "day", "dusk", "warm_indoor"] = "night"
    weather: Literal["snow", "dust", "none"] = "snow"
    camera: CameraPath3D = Field(default_factory=CameraPath3D)
    camera_beat_cuts: list[dict[str, Any]] = Field(default_factory=list)
    characters: list[Character2DPlacement] = Field(default_factory=list)
    world_extra: dict[str, Any] = Field(default_factory=dict)
    infographic: dict[str, Any] = Field(default_factory=dict)
    foreground_desk: bool = False
    foreground_desk_theme: Literal["mahogany", "police"] = "mahogany"
    chapter_intro_sec: float = 0.0
    chapter_intro_title: str = ""
    chapter_intro_subtitle: str = ""
    transition_in: TransitionName = "fade"
    transition_out: TransitionName = "fade"
    hero_callout: str = ""
    hero_callout_accent: str = "#FACC15"
    narration: str
    mood: AudioMoodName = "story"
    ambience: AmbienceName = "none"
    sfx_cue: Literal["whoosh", "paper", "coins", "knock", "stamp", "train_whistle", "payoff_boom", "none"] = "whoosh"
    silence_before_sec: float = 0.0
    pause_after_sec: float = 0.35
    chapter_index: int = 1


class ChapterOutline(BaseModel):
    chapter_number: int
    time_range: str
    title: str
    world_kits: list[WorldKitName]
    narrative_goal: str
    open_loop_or_twist: str


class StoryProject(BaseModel):
    slug: str
    title: str
    series_title: str = "HỒ SƠ LỊCH SỬ KỲ LẠ"
    episode_badge: str = "TẬP PILOT · CHƯƠNG 1"
    language: Literal["vi", "en"] = "vi"
    ratio: Literal["16:9", "16:9_720p", "9:16"] = "16:9"
    fps: int = 30
    burn_subtitles: bool = True
    thumbnail_kicker: str = "PARIS · 1925"
    thumbnail_headline: str = "BÁN THÁP EIFFEL"
    thumbnail_subline: str = "VÀ QUAY LẠI BÁN LẦN HAI"
    thumbnail_variants: list[dict[str, Any]] = Field(default_factory=list)
    youtube_description: str = ""
    hashtags: list[str] = Field(default_factory=list)
    full_8_chapter_outline: list[ChapterOutline] = Field(default_factory=list)
    scenes: list[Scene3D] = Field(default_factory=list)

    def save_json(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(self.model_dump(mode="json"), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    @classmethod
    def load_json(cls, path: Path) -> "StoryProject":
        return cls.model_validate_json(path.read_text(encoding="utf-8"))
