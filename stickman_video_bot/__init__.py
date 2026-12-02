"""Isolated Stickman Video Director Bot (`stickman_video_bot`).

A completely independent branch/pipeline for producing viral faceless stickman
videos inspired by @IfverseTales, @stickknowsmedia, and kaomei/stickman-video-director
(MIT), with ZERO impact on emulator_bot, remotion_renderer, custom_video_bot, or uploader_bot.
"""

from .auditor import audit_stickman_project
from .schemas import CharacterProfile, RubricAuditResult, StickmanProject, StickmanShot
from .story_engine import build_project_from_topic, export_model_a_prompt_pack, export_publishing_kit

__all__ = [
    "CharacterProfile",
    "RubricAuditResult",
    "StickmanProject",
    "StickmanShot",
    "audit_stickman_project",
    "build_project_from_topic",
    "export_model_a_prompt_pack",
    "export_publishing_kit",
]
