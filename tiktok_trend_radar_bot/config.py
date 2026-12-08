from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parent.parent
BOT_ROOT = Path(__file__).resolve().parent
DATA_ROOT = REPO_ROOT / "training_data" / "tiktok_trend_radar_bot"
DEFAULT_WATCHLIST_PATH = DATA_ROOT / "watchlist.json"
OUTPUT_ROOT = REPO_ROOT / "output" / "tiktok_trend_radar"
ENV_PATH = BOT_ROOT / ".env"

# Load optional isolated .env (never reads publisher/.env or mit_family_uploader_bot/.env)
if ENV_PATH.exists():
    load_dotenv(ENV_PATH, override=False)

DEFAULT_USER_AGENT = "AI_Video_TikTok_TrendRadar/0.1 (+https://github.com/local-research)"

# 8 AI / Faceless viral format archetypes mapped directly to existing studios in AI_video_tiktok
FORMAT_STUDIO_MAP: dict[str, dict[str, str | int]] = {
    "miniature_asmr_timelapse": {
        "label": "AI Miniature Construction ASMR / Timelapse",
        "studio": "Google Flow Ultra — Mini Build ASMR / House X5 Timelapse Studio (Nano Banana 2.1 + Omni 1.2 Flash / Veo 3.1 - Lite)",
        "skill": ".agents/skills/ai-miniature-construction-asmr/SKILL.md",
        "replicability_score": 15,
    },
    "ai_daily_life_family": {
        "label": "AI Daily Life / Family / Animal Micro-Comedy",
        "studio": "Google Flow Ultra — Daily Life AI Studio (Auto-Gen) + mit_family_uploader_bot",
        "skill": ".agents/skills/ai-daily-life-family-video/SKILL.md",
        "replicability_score": 15,
    },
    "stickman_what_if_story": {
        "label": "Stickman What-If / Survival / History Storytelling",
        "studio": "stickman_video_bot / stickman_motion_bot (Chrome Skia 2D Canvas 60 FPS + vi-VN-NamMinhNeural)",
        "skill": ".agents/skills/stickman-video-studio/SKILL.md",
        "replicability_score": 15,
    },
    "impossible_asmr_visual": {
        "label": "Impossible AI ASMR / Crystal / Oddly Satisfying",
        "studio": "Google Flow Ultra (Nano Banana 2.1 keyframe + Veo 3.1 - Lite / Omni 1.2 Flash native ASMR audio)",
        "skill": ".agents/skills/ai-miniature-construction-asmr/SKILL.md",
        "replicability_score": 14,
    },
    "pov_history_cinema_ai": {
        "label": "POV History / Cinematic AI Micro-Story",
        "studio": "Google Flow Ultra (Nano Banana 2.1 + Veo 3.1 - Lite / Omni 1.2 Flash) + custom_video_bot narration",
        "skill": ".agents/skills/ai-daily-life-family-video/SKILL.md",
        "replicability_score": 13,
    },
    "ai_tool_workflow_carousel": {
        "label": "AI Tool / New Model / Open-Source Workflow Breakdown",
        "studio": "custom_video_bot (Template E/F) hoặc 6-Slide Dark Carousel (ai-tool-dark-carousel-deck)",
        "skill": ".agents/skills/ai-tool-dark-carousel-deck/SKILL.md",
        "replicability_score": 14,
    },
    "faceless_explainer_3d_2d": {
        "label": "Faceless Visual Explainer / Curiosity / Finance",
        "studio": "custom_video_bot (Remotion v4 Template F) / dark_finance_bot / stickman_motion_bot",
        "skill": ".agents/skills/faceless-tech-explainer-video/SKILL.md",
        "replicability_score": 13,
    },
    "ai_affiliate_story": {
        "label": "Traffic-First AI Affiliate Story / Product Hook",
        "studio": "new-style-ai-affiliate-video (Affiliate Pro 10s + Character/Product DNA Lock)",
        "skill": ".agents/skills/new-style-ai-affiliate-video/SKILL.md",
        "replicability_score": 14,
    },
}

DEFAULT_FALLBACK_STUDIO: dict[str, str | int] = {
    "label": "General AI / Short-Form Viral Format",
    "studio": "Bot_tiktok_format_deep_analyzer -> custom_video_bot hoặc Google Flow Ultra",
    "skill": ".agents/skills/tiktok-deep-format-analyzer/SKILL.md",
    "replicability_score": 10,
}


def get_youtube_radar_api_key() -> str:
    """Return optional isolated YouTube Data API v3 Read-Only key."""
    return os.getenv("YOUTUBE_RADAR_API_KEY", "").strip()
