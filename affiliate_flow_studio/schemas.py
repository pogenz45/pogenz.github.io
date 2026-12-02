from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field

BlueprintCode = Literal["A1", "A2", "A3"]
FlowModelKey = Literal["veo_3_1_lite", "omni_1_2_flash_720p"]
JobStatus = Literal[
    "planned",
    "clips_partial",
    "clips_ready",
    "rendered",
    "error",
]


class AffiliateJobInput(BaseModel):
    product_name: str = Field(..., min_length=2, max_length=120)
    ad_brief: str = Field(..., min_length=10, max_length=2000)
    target_audience: str = Field(default="Người tiêu dùng trẻ, mẹ bỉm & dân văn phòng Việt Nam", max_length=200)
    key_benefits: list[str] = Field(default_factory=list)
    price_or_offer: str = Field(default="", max_length=120)
    product_visual_notes: str = Field(default="", max_length=400)
    model_visual_notes: str = Field(default="", max_length=400)
    blueprint: BlueprintCode = "A1"
    flow_model: FlowModelKey = "veo_3_1_lite"
    outputs_per_scene: int = Field(default=2, ge=1, le=4)
    voice: str = "vi-VN-NamMinhNeural"
    voice_rate: str = "+12%"
    flow_project_url: str = "https://flow.google.com/"
    use_nano_banana_keyframes: bool = True


class DNARegistry(BaseModel):
    character_dna: str
    product_dna: str
    style_and_lighting_dna: str
    consistency_rules: list[str]


class ScenePlan(BaseModel):
    scene_index: int
    role: str
    duration_sec: int
    top_pill_text: str
    subtitle_text: str
    voiceover_vi: str
    camera_motion: str
    nano_banana_prompt: str
    flow_video_prompt: str
    flow_mode_recommended: Literal["Khung hình", "Thành phần"] = "Khung hình"
    show_cart_hint: bool = False
    cart_hint_text: str = ""
    real_product_broll_tip: str = ""
    clip_filename: str | None = None
    keyframe_filename: str | None = None


class RubricCriterion(BaseModel):
    name: str
    score: int
    max_score: int
    note: str


class RubricReport(BaseModel):
    total_score: int
    passed: bool
    fatal_errors: list[str] = Field(default_factory=list)
    criteria: list[RubricCriterion] = Field(default_factory=list)


class CreditEstimate(BaseModel):
    image_model: str
    image_credits: int
    video_model_ui: str
    video_resolution: str
    scene_duration_sec: int
    scenes_count: int
    outputs_per_scene: int
    credits_per_clip: int
    total_video_credits: int
    estimated_videos_per_23700: int


class AffiliateJobManifest(BaseModel):
    job_id: str
    created_at: str
    status: JobStatus = "planned"
    input: AffiliateJobInput
    product_image: str
    model_image: str | None = None
    real_broll_clip: str | None = None
    bgm_audio: str | None = None
    dna: DNARegistry
    hook_top_pill: str
    tiktok_caption: str
    hashtags: list[str]
    cta_comment_question: str
    credit_estimate: CreditEstimate
    rubric: RubricReport
    scenes: list[ScenePlan]
    final_video_file: str | None = None
    preview_video_file: str | None = None
    qa_sheet_file: str | None = None
    render_meta: dict = Field(default_factory=dict)
    agent_trigger_command: str = ""
