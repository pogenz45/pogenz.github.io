from __future__ import annotations

from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
ANALYZER_DATA_ROOT = WORKSPACE_ROOT / "training_data" / "deep_format_analyzer"
SKILLS_ROOT = WORKSPACE_ROOT / ".agents" / "skills"

# Aligned with [R-08] & [R-12] in .agents/rules/tiktok-content-rules.md
BANNED_GENERIC_HASHTAGS = frozenset(
    {
        "#xuhuong",
        "#xuhướng",
        "#viral",
        "#hot",
        "#hottiktok",
        "#tiktokviral",
        "#fyp",
        "#foryou",
        "#foryoupage",
        "#trending",
    }
)

IDEAL_HASHTAG_MIN = 4
IDEAL_HASHTAG_MAX = 5

# Aligned with [R-05], [R-11], [R-16]
SAFE_ZONE_MIN_RIGHT_PCT = 18.0
SAFE_ZONE_MIN_BOTTOM_VIDEO_PCT = 21.0
SAFE_ZONE_MIN_BOTTOM_CAROUSEL_PCT = 22.0

# Save-to-Like ratio tiers when views are hidden on desktop detail view
HIGH_SAVE_TO_LIKE_PCT = 30.0
MEGA_SAVE_TO_LIKE_PCT = 50.0

# Aligned with workspace voice policy (auto-run-publish.md)
LOCKED_TTS_PROVIDER = "edge"
LOCKED_TTS_VOICE = "vi-VN-NamMinhNeural"
LOCKED_TTS_RATE = "+14%"

# Forbidden cross-platform CTA leaks on TikTok ([R-14])
YOUTUBE_LEAK_MARKERS = (
    "subscribe",
    "subscribed",
    "full breakdown on my youtube",
    "link in description",
    "like and subscribe",
)
