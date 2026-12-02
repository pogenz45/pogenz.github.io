"""TikTok Deep Format Analyzer Bot (`tiktok_analyzer_bot`).

Reverse-engineers observed TikTok videos & photo carousels across 3 pillars:
1. Content Anatomy (niche, funnel, 3-layer hooks, story arcs, comment psychology)
2. Production & Technical Blueprint (9:16 layout, colors, typography, motion, Safe Zone)
3. Viral & Conversion Mechanics (retention, Save/Share/Comment triggers, DM funnels)
and synthesizes reusable Antigravity Workspace Skills.
"""

from .analyzer import analyze_case_study, audit_case_integrity
from .schemas import (
    AnalysisCaseStudy,
    ContentAnatomy,
    FrameBeat,
    MechanismAnatomy,
    ObservedComment,
    ObservedPost,
    ProductionAnatomy,
)
from .synthesizer import (
    render_deep_analysis_markdown,
    render_production_blueprint_markdown,
    synthesize_skill_bundle,
)

__all__ = [
    "AnalysisCaseStudy",
    "ContentAnatomy",
    "FrameBeat",
    "MechanismAnatomy",
    "ObservedComment",
    "ObservedPost",
    "ProductionAnatomy",
    "analyze_case_study",
    "audit_case_integrity",
    "render_deep_analysis_markdown",
    "render_production_blueprint_markdown",
    "synthesize_skill_bundle",
]
