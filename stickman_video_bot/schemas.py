from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
from pathlib import Path
from typing import Any


@dataclass
class CharacterProfile:
    """Consistent stickman hero profile locked across every shot & thumbnail."""

    name: str = "Kai"
    hoodie_color: tuple[int, int, int] | None = (245, 124, 0)
    glow_eyes: bool = True
    white_gloves: bool = False
    accessory: str = "hoodie"  # hoodie | caveman_club | none
    expression_default: str = "focused"

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> CharacterProfile:
        hc = data.get("hoodie_color")
        hoodie_tuple = tuple(int(c) for c in hc) if isinstance(hc, (list, tuple)) and len(hc) == 3 else None
        return cls(
            name=str(data.get("name", "Kai")),
            hoodie_color=hoodie_tuple,
            glow_eyes=bool(data.get("glow_eyes", True)),
            white_gloves=bool(data.get("white_gloves", False)),
            accessory=str(data.get("accessory", "hoodie")),
            expression_default=str(data.get("expression_default", "focused")),
        )


@dataclass
class StickmanShot:
    """One directed shot with narration, stickman animation pose, prop & SFX cue."""

    shot_id: int
    role: str  # hook | setup | escalation | climax | twist | cliffhanger
    headline: str
    narration: str
    caption: str
    pose: str = "idle_confident"
    prop: str = "none"
    prop_label: str = ""
    sub_badge: str = ""
    camera_motion: str = "push_in"  # static | push_in | pull_out | shake | pan_right
    sfx: str = "whoosh"  # whoosh | impact_boom | bullet_zip | aura_hum | countdown_tick | ding | pop | riser | none
    emotion: str = "focused"  # focused | shocked | smug | worried | intense
    duration_hint: float = 4.5
    custom_image_path: str | None = None
    model_a_prompt: str = ""
    beat_type: str = ""  # start | build | change | travel | journey | turn | quiet | connection | title_loop
    transition_out: str = "cut"  # cut | morph_iris | match_position | callback
    focus_keywords: list[str] = field(default_factory=list)
    silence_lead_sec: float = 0.0

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> StickmanShot:
        return cls(
            shot_id=int(data["shot_id"]),
            role=str(data.get("role", "escalation")),
            headline=str(data.get("headline", "")),
            narration=str(data.get("narration", "")),
            caption=str(data.get("caption", "")),
            pose=str(data.get("pose", "idle_confident")),
            prop=str(data.get("prop", "none")),
            prop_label=str(data.get("prop_label", "")),
            sub_badge=str(data.get("sub_badge", "")),
            camera_motion=str(data.get("camera_motion", "push_in")),
            sfx=str(data.get("sfx", "whoosh")),
            emotion=str(data.get("emotion", "focused")),
            duration_hint=float(data.get("duration_hint", 4.5)),
            custom_image_path=data.get("custom_image_path"),
            model_a_prompt=str(data.get("model_a_prompt", "")),
            beat_type=str(data.get("beat_type", "")),
            transition_out=str(data.get("transition_out", "cut")),
            focus_keywords=[str(k) for k in data.get("focus_keywords", []) if str(k).strip()],
            silence_lead_sec=float(data.get("silence_lead_sec", 0.0)),
        )


@dataclass
class StickmanProject:
    """Complete stickman video project definition (Code Engine B + Model Engine A)."""

    slug: str
    title: str
    premise: str
    story_archetype: str  # what_if | explainer | survival_clock | prehistoric_satire
    style_id: str  # S1_IFVERSE_NOIR .. S8_MATH_STAGE
    ratio: str = "9:16"
    language: str = "vi"
    voice: str = "vi-VN-NamMinhNeural"
    rate: str = "+14%"
    fps: int = 30
    series_tag: str = "PART 1"
    character: CharacterProfile = field(default_factory=CharacterProfile)
    shots: list[StickmanShot] = field(default_factory=list)
    thumbnail_headline: str = "TOO SLOW."
    thumbnail_subline: str = "10X REACTION"
    title_variants: list[str] = field(default_factory=list)
    hashtags: list[str] = field(default_factory=list)
    description: str = ""
    pinned_comment: str = ""
    created_at: str = ""
    # Upgraded Story Grammar & Validation-First fields (backward compatible)
    story_format: str = "F5_FIXED_HERO_JOURNEY"
    validation_brief: dict[str, Any] = field(default_factory=dict)
    color_semantic_meaning: str = ""
    the_one_constant: str = ""
    silence_before_twist: bool = True
    end_mirrors_start: bool = True

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def save_json(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
        return path

    @classmethod
    def load_json(cls, path: Path) -> StickmanProject:
        raw = json.loads(path.read_text(encoding="utf-8"))
        return cls(
            slug=str(raw["slug"]),
            title=str(raw["title"]),
            premise=str(raw.get("premise", "")),
            story_archetype=str(raw.get("story_archetype", "what_if")),
            style_id=str(raw.get("style_id", "S1_IFVERSE_NOIR")),
            ratio=str(raw.get("ratio", "9:16")),
            language=str(raw.get("language", "vi")),
            voice=str(raw.get("voice", "vi-VN-NamMinhNeural")),
            rate=str(raw.get("rate", "+14%")),
            fps=int(raw.get("fps", 30)),
            series_tag=str(raw.get("series_tag", "PART 1")),
            character=CharacterProfile.from_dict(raw.get("character", {})),
            shots=[StickmanShot.from_dict(s) for s in raw.get("shots", [])],
            thumbnail_headline=str(raw.get("thumbnail_headline", "")),
            thumbnail_subline=str(raw.get("thumbnail_subline", "")),
            title_variants=[str(t) for t in raw.get("title_variants", [])],
            hashtags=[str(h) for h in raw.get("hashtags", [])],
            description=str(raw.get("description", "")),
            pinned_comment=str(raw.get("pinned_comment", "")),
            created_at=str(raw.get("created_at", "")),
            story_format=str(raw.get("story_format", "F5_FIXED_HERO_JOURNEY")),
            validation_brief=dict(raw.get("validation_brief", {}) or {}),
            color_semantic_meaning=str(raw.get("color_semantic_meaning", "")),
            the_one_constant=str(raw.get("the_one_constant", "")),
            silence_before_twist=bool(raw.get("silence_before_twist", True)),
            end_mirrors_start=bool(raw.get("end_mirrors_start", True)),
        )


@dataclass
class RubricAuditResult:
    total_score: int
    passed: bool
    criteria: list[dict[str, Any]]
    fatal_errors: list[str]
    warnings: list[str]
    metrics: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
