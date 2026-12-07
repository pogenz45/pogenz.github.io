from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
from pathlib import Path
from typing import Any

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
MOTION_OUTPUT_ROOT = WORKSPACE_ROOT / "output" / "stickman_motion_demos"
MOTION_AUDIO_CACHE = WORKSPACE_ROOT / "stickman_motion_bot" / "data" / "audio_cache"

RATIO_DIMENSIONS: dict[str, tuple[int, int]] = {
    "9:16": (1080, 1920),
    "16:9": (1280, 720),
    "16:9-hd": (1920, 1080),
}

VOICE_PROFILES: dict[str, dict[str, str]] = {
    "vi": {
        "voice": "vi-VN-NamMinhNeural",
        "rate": "+14%",
        "label": "Nam miền Nam (vi-VN-NamMinhNeural)",
    },
    "en": {
        "voice": "en-US-AndrewMultilingualNeural",
        "rate": "+6%",
        "label": "English Cinematic Narrator (en-US-AndrewMultilingualNeural)",
    },
}

FORBIDDEN_VIETNAMESE_VOICES = frozenset({"vi-vn-hoaimyneural", "gtts"})

WINDOWS_FONT_CANDIDATES: dict[str, list[Path]] = {
    "display": [
        Path(r"C:\Windows\Fonts\seguibl.ttf"),
        Path(r"C:\Windows\Fonts\arialbd.ttf"),
        Path(r"C:\Windows\Fonts\segoeuib.ttf"),
    ],
    "bold": [
        Path(r"C:\Windows\Fonts\segoeuib.ttf"),
        Path(r"C:\Windows\Fonts\arialbd.ttf"),
        Path(r"C:\Windows\Fonts\tahomabd.ttf"),
    ],
    "mono": [
        Path(r"C:\Windows\Fonts\consolab.ttf"),
        Path(r"C:\Windows\Fonts\segoeuib.ttf"),
    ],
}


def resolve_font_path(kind: str = "bold") -> Path:
    for p in WINDOWS_FONT_CANDIDATES.get(kind, WINDOWS_FONT_CANDIDATES["bold"]):
        if p.exists():
            return p
    raise FileNotFoundError(f"Không tìm thấy font hệ thống cho '{kind}'.")


@dataclass
class ActorTrack:
    """One animated stickman actor moving in World Space with 2-Bone IK & costume."""

    actor_id: str
    role_label: str = ""
    costume: str = "general_vn"  # general_vn | soldier_vn | enemy_general | enemy_soldier | scholar | villager
    facing: int = 1  # 1 = right, -1 = left
    scale: float = 1.0
    start_x: float = 350.0  # World X (nominal 1000-wide world stage)
    end_x: float = 350.0
    ground_offset_y: float = 0.0  # Offset relative to stage ground (e.g. standing on ship deck)
    action: str = "talk_gesturing"
    # Supported actions:
    # walk_to | run_to | march_charge | talk_gesturing | point_map | hammer_stake |
    # sword_command | panic_jump | raise_flag | salute | row_boat | cheer_victory
    emotion: str = "focused"  # focused | proud | fierce | worried | shocked | smug
    speaking: bool = False
    hand_prop: str = "none"  # none | sword | spear | war_flag | torch | hammer | scroll | pointer_stick
    look_target_x: float | None = None
    look_target_y: float | None = None
    emote: str = "none"  # none | exclaim | question | sweat | anger | spark
    phase_offset: float = 0.0

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ActorTrack:
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class WorldProp:
    """Interactive world-space prop animated independently of actors."""

    prop_type: str  # warship | light_boat | wooden_stakes | map_table | war_banner | castle_flag | fire_blaze
    x: float = 500.0
    y_offset: float = 0.0
    end_x: float | None = None
    scale: float = 1.0
    label: str = ""
    state: str = "normal"  # normal | rising | piercing | burning | hidden_tide

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> WorldProp:
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class CameraTrack:
    """World-to-screen camera choreography (pan, zoom, dramatic crash-zoom, impact shake)."""

    start_x: float = 500.0
    end_x: float = 500.0
    start_y: float = 500.0
    end_y: float = 500.0
    start_zoom: float = 1.0
    end_zoom: float = 1.04
    shake_intensity: float = 0.0
    shake_start_sec: float = 0.0
    shake_duration_sec: float = 0.65

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> CameraTrack:
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class MotionScene:
    """One fully choreographed animated scene with multiple actors, parallax set, camera & audio cues."""

    scene_id: int
    role: str  # hook | setup | escalation | climax | twist | cliffhanger
    year_tag: str
    headline: str
    narration: str
    caption: str
    background: str = "ancient_river_ambush"
    # Backgrounds: ancient_river_ambush | map_war_room | night_village_rain | battlefield_dusk | ancient_palace
    weather: str = "none"  # none | rain | embers | wind_leaves | mist
    tide_level: float = 0.5  # 0.0 = low tide (stakes exposed), 1.0 = high tide (stakes hidden)
    tide_end_level: float | None = None
    actors: list[ActorTrack] = field(default_factory=list)
    props: list[WorldProp] = field(default_factory=list)
    camera: CameraTrack = field(default_factory=CameraTrack)
    sfx: str = "war_drum_boom"
    ambience: str = "river_night"
    silence_lead_sec: float = 0.0
    duration_hint: float = 5.5
    focus_keywords: list[str] = field(default_factory=list)
    visual_cue: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> MotionScene:
        return cls(
            scene_id=int(data["scene_id"]),
            role=str(data.get("role", "setup")),
            year_tag=str(data.get("year_tag", "")),
            headline=str(data.get("headline", "")),
            narration=str(data.get("narration", "")),
            caption=str(data.get("caption", "")),
            background=str(data.get("background", "ancient_river_ambush")),
            weather=str(data.get("weather", "none")),
            tide_level=float(data.get("tide_level", 0.5)),
            tide_end_level=float(data["tide_end_level"]) if data.get("tide_end_level") is not None else None,
            actors=[ActorTrack.from_dict(a) for a in data.get("actors", [])],
            props=[WorldProp.from_dict(p) for p in data.get("props", [])],
            camera=CameraTrack.from_dict(data.get("camera", {})),
            sfx=str(data.get("sfx", "war_drum_boom")),
            ambience=str(data.get("ambience", "river_night")),
            silence_lead_sec=float(data.get("silence_lead_sec", 0.0)),
            duration_hint=float(data.get("duration_hint", 5.5)),
            focus_keywords=[str(k) for k in data.get("focus_keywords", [])],
            visual_cue=dict(data.get("visual_cue", {}) or {}),
        )


@dataclass
class MotionProject:
    """Complete standalone stickman motion storytelling project."""

    slug: str
    title: str
    era_badge: str
    thumbnail_headline: str
    thumbnail_subline: str
    ratio: str = "9:16"
    language: str = "vi"
    voice: str = "vi-VN-NamMinhNeural"
    rate: str = "+14%"
    fps: int = 30
    boil_on_2s: bool = True
    supersample: int = 2
    silence_before_twist: bool = True
    canvas_theme: str = "bach_dang_938"
    series_tag: str = ""
    episode_label: str = ""
    scenes: list[MotionScene] = field(default_factory=list)
    hashtags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def save_json(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
        return path

    @classmethod
    def load_json(cls, path: Path) -> MotionProject:
        raw = json.loads(path.read_text(encoding="utf-8"))
        return cls(
            slug=str(raw["slug"]),
            title=str(raw["title"]),
            era_badge=str(raw.get("era_badge", "LỊCH SỬ")),
            thumbnail_headline=str(raw.get("thumbnail_headline", "LỊCH SỬ")),
            thumbnail_subline=str(raw.get("thumbnail_subline", "")),
            ratio=str(raw.get("ratio", "9:16")),
            language=str(raw.get("language", "vi")),
            voice=str(raw.get("voice", "vi-VN-NamMinhNeural")),
            rate=str(raw.get("rate", "+14%")),
            fps=int(raw.get("fps", 30)),
            boil_on_2s=bool(raw.get("boil_on_2s", True)),
            supersample=int(raw.get("supersample", 2)),
            silence_before_twist=bool(raw.get("silence_before_twist", True)),
            canvas_theme=str(raw.get("canvas_theme", "bach_dang_938")),
            series_tag=str(raw.get("series_tag", "")),
            episode_label=str(raw.get("episode_label", "")),
            scenes=[MotionScene.from_dict(s) for s in raw.get("scenes", [])],
            hashtags=[str(h) for h in raw.get("hashtags", [])],
        )
