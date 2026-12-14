from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field

SlotName = Literal["morning", "evening"]
EngineTrack = Literal["local_remotion", "google_flow_ultra"]
SelectionMode = Literal["hybrid", "local_only", "flow_only"]
EpisodeStatus = Literal[
    "PLANNED",
    "PENDING_FLOW_GEN",
    "RENDERED",
    "QA_FAILED",
    "DRY_RUN_READY",
    "SCHEDULED_LIVE",
]


class UpgradeAxisSpec(BaseModel):
    axis: str
    original_gap: str
    better_version_plan: str


class ScriptBeatSpec(BaseModel):
    index: int
    label: str
    card_style: str
    banner_top: str = ""
    banner_bottom: str = ""
    card_title: str
    card_subtitle: str = ""
    callout_badge: str = ""
    bullets: list[str] = Field(default_factory=list)
    red_flash: bool = False
    narration: str
    sfx_cue: str = ""


class FlowScenePrompt(BaseModel):
    scene_index: int
    duration_sec: int = 10
    keyframe_model: str = "Nano Banana 3.0"
    video_model: str = "Omni 1.2 Flash"
    fallback_video_model: str = "Veo 3.1 - Lite"
    keyframe_prompt: str
    video_prompt: str
    camera_and_anchors: str
    audio_cue: str
    chain_instruction: str


class FlowProductionKit(BaseModel):
    image_model: str = "Nano Banana 3.0"
    video_primary_model: str = "Omni 1.2 Flash"
    video_fallback_model: str = "Veo 3.1 - Lite"
    forbidden_models: list[str] = Field(default_factory=lambda: ["Omni 1.1 Flash"])
    aspect_ratio: str = "9:16"
    target_duration_sec: int = 45
    workflow_style: str = ""
    dna_lock_sheet: str = ""
    cleanup_rule: str = ".agents/rules/google-flow-download-cleanup.md"
    scenes: list[FlowScenePrompt] = Field(default_factory=list)
    post_process_note: str = ""


class ZnegopRubricCriterion(BaseModel):
    name: str
    max_score: int
    score: int
    notes: str = ""


class ZnegopRubricAudit(BaseModel):
    criteria: list[ZnegopRubricCriterion] = Field(default_factory=list)
    total_score: int = 0
    fatal_errors: list[str] = Field(default_factory=list)
    checks: dict[str, bool] = Field(default_factory=dict)
    passed: bool = False


class ZnegopEpisodePlan(BaseModel):
    slot: SlotName
    scheduled_time: str  # "09:00" or "20:00"
    scheduled_at_iso: str  # "YYYY-MM-DDT09:00:00"
    slug: str
    engine_track: EngineTrack
    status: EpisodeStatus = "PLANNED"

    source_item_id: str
    source_title: str
    source_url: str
    source_platform: str
    source_author: str = ""
    source_archetype: str
    source_archetype_label: str = ""
    radar_score: float = 0.0
    vn_saturation_level: str = "unknown"

    title_vi: str
    hook_top_pill: str
    hook_bottom_pill: str
    tiktok_caption: str
    hashtags: list[str] = Field(default_factory=list)
    comment_poll_cta: str
    voice_profile: str = "vi-VN-NamMinhNeural (+14%)"

    upgrade_matrix_5_axes: list[UpgradeAxisSpec] = Field(default_factory=list)
    script_beats: list[ScriptBeatSpec] = Field(default_factory=list)
    flow_kit: FlowProductionKit | None = None
    rubric: ZnegopRubricAudit | None = None

    output_dir: str = ""
    brief_json_path: str = ""
    flow_prompts_md_path: str = ""
    video_path: str = ""
    video_sha256: str = ""
    manifest_path: str = ""
    extra: dict[str, Any] = Field(default_factory=dict)

    def save_json(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(self.model_dump(mode="json"), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    @classmethod
    def load_json(cls, path: Path) -> "ZnegopEpisodePlan":
        return cls.model_validate_json(path.read_text(encoding="utf-8"))


class DailyZnegopPlan(BaseModel):
    run_date: str
    generated_at: str
    radar_source_path: str
    mode: SelectionMode = "flow_only"
    channel_key: str = "tiktok_3"
    channel_handle: str = "@znegop.studio"
    daily_limit: int = 2
    episodes: list[ZnegopEpisodePlan] = Field(default_factory=list)

    def save_json(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(self.model_dump(mode="json"), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    @classmethod
    def load_json(cls, path: Path) -> "DailyZnegopPlan":
        return cls.model_validate_json(path.read_text(encoding="utf-8"))
