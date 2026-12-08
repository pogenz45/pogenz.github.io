from __future__ import annotations

import math
import re
from typing import Iterable

from tiktok_trend_radar_bot.config import DEFAULT_FALLBACK_STUDIO, FORMAT_STUDIO_MAP
from tiktok_trend_radar_bot.schemas import ScoreBreakdown, ScoredTrend, TrendItem

ARCHETYPE_RULES: list[tuple[str, tuple[str, ...]]] = [
    (
        "miniature_asmr_timelapse",
        (
            "miniature",
            "diorama",
            "tiny house",
            "mini village",
            "mini bridge",
            "mini house",
            "mini construction",
            "timelapse",
            "time lapse",
            "construction",
            "house build",
            "interior renovation",
            "mô hình mini",
            "xây nhà mini",
        ),
    ),
    (
        "impossible_asmr_visual",
        (
            "asmr",
            "crystal",
            "glass fruit",
            "lava",
            "mukbang",
            "slicing",
            "oddly satisfying",
            "crunch",
            "cutting glass",
        ),
    ),
    (
        "stickman_what_if_story",
        (
            "what if",
            "stickman",
            "người que",
            "supervillain",
            "iq",
            "muscle memory",
            "reaction time",
            "survival",
            "white room",
            "ifverse",
            "stickknows",
        ),
    ),
    (
        "ai_daily_life_family",
        (
            "cat story",
            "kitten",
            "family",
            "gia đình",
            "đời thường",
            "vợ chồng",
            "mẹ chồng",
            "linhmit",
            "animal story",
            "dog rescue",
            "pet ",
            "mèo ai",
        ),
    ),
    (
        "pov_history_cinema_ai",
        (
            "pov",
            "ancient",
            "titanic",
            "history",
            "lịch sử",
            "roman",
            "medieval",
            "trailer",
            "short film",
            "ai film",
            "cinematic",
            "time travel",
        ),
    ),
    (
        "ai_affiliate_story",
        (
            "affiliate",
            "giỏ hàng",
            "review sản phẩm",
            "unboxing",
            "tiktok shop",
            "product showcase",
            "gia dụng",
        ),
    ),
    (
        "ai_tool_workflow_carousel",
        (
            "veo",
            "kling",
            "sora",
            "seedance",
            "runway",
            "midjourney",
            "gemini",
            "claude",
            "upscale",
            "ai video model",
            "project genie",
            "happywan",
            "prompt",
            "workflow",
            "claude code",
            "github",
            "open-source",
            "tool",
        ),
    ),
    (
        "faceless_explainer_3d_2d",
        (
            "explained",
            "how ",
            "why ",
            "brain",
            "military",
            "tài chính",
            "kinh tế",
            "giải thích",
            "giả lập",
            "emulator",
            "facts",
        ),
    ),
]

AI_CONFIDENCE_KEYWORDS: tuple[str, ...] = (
    "ai ",
    " ai",
    "#ai",
    "aivideo",
    "veo",
    "kling",
    "sora",
    "runway",
    "seedance",
    "midjourney",
    "nano banana",
    "google flow",
    "hailuo",
    "pika",
    "wan",
    "faceless",
    "stickman",
    "miniature",
    "diorama",
    "asmr",
    "what if",
    "pov",
    "hoạt hình",
    "người que",
    "timelapse",
    "giải thích",
)


def classify_archetype(item: TrendItem) -> str:
    """Classify an observed trend item into one of the 8 studio-mapped archetypes."""
    haystack = " ".join(
        [
            item.title,
            item.description[:400],
            " ".join(item.hashtags),
            item.author_name,
            item.author_handle,
        ]
    ).lower()

    best_archetype = ""
    best_hits = 0
    for archetype, keywords in ARCHETYPE_RULES:
        hits = sum(
            1
            for kw in keywords
            if re.search(rf"(?<![a-z0-9]){re.escape(kw.strip())}(?![a-z0-9])", haystack)
        )
        if hits > best_hits:
            best_hits = hits
            best_archetype = archetype

    if best_hits >= 1:
        return best_archetype
    if item.archetype_hint and item.archetype_hint in FORMAT_STUDIO_MAP:
        return item.archetype_hint
    return "general_ai_viral"


NON_LATIN_SCRIPT_RE = re.compile(
    r"[\u0400-\u052F\u0600-\u06FF\u0900-\u0DFF\u0E00-\u0E7F\u3040-\u30FF\u4E00-\u9FFF\uAC00-\uD7AF]"
)

EXCLUDED_LANGUAGE_TAGS: tuple[str, ...] = (
    "hindi",
    "tamil",
    "telugu",
    "malayalam",
    "urdu",
    "bhojpuri",
    "marathi",
    "punjabi",
    "bangla",
    "bengali",
    "gujarati",
    "kannada",
    "odia",
    "indonesian",
    "bahasa",
    "arabic",
    "russian",
)


def detect_unsupported_language(item: TrendItem) -> tuple[bool, str]:
    """Filter non-VN/EN scripts (Hindi, Tamil, Malayalam, Arabic, CJK, Cyrillic, Thai...) cleanly."""
    probe = f"{item.title} {' '.join(item.hashtags)}"
    if NON_LATIN_SCRIPT_RE.search(probe):
        return True, "Ngôn ngữ ngoài hệ Việt/Anh (chữ phi Latinh)"
    lower_probe = probe.lower()
    for tag in EXCLUDED_LANGUAGE_TAGS:
        if re.search(rf"(?<![a-z0-9]){re.escape(tag)}(?![a-z0-9])", lower_probe):
            return True, f"Nhãn ngôn ngữ ngoài VN/EN ('{tag}')"
    return False, ""


def detect_noise(
    item: TrendItem,
    exclude_keywords: Iterable[str],
    language_filter: str = "vi_en_only",
) -> tuple[bool, str]:
    """Filter out obvious non-viral, unsupported-language, or irrelevant noise items."""
    if language_filter == "vi_en_only":
        bad_lang, lang_reason = detect_unsupported_language(item)
        if bad_lang:
            return True, lang_reason
    text = f"{item.title} {item.description[:250]}".lower()
    for kw in exclude_keywords:
        clean = kw.strip().lower()
        if clean and clean in text:
            return True, f"Khớp từ khóa loại trừ '{clean}'"
    if item.source in ("youtube_rss", "youtube_api") and item.views is not None and item.views < 500:
        return True, f"Lượt xem quá thấp ({item.views} < 500)"
    return False, ""


def score_trend_item(
    item: TrendItem,
    exclude_keywords: Iterable[str] = (),
    language_filter: str = "vi_en_only",
) -> ScoredTrend:
    """Compute a transparent 0-100 Viral Potential Score tailored for AI short-form replication."""
    is_noise, noise_reason = detect_noise(item, exclude_keywords, language_filter=language_filter)
    archetype = classify_archetype(item)
    studio_meta = FORMAT_STUDIO_MAP.get(archetype, DEFAULT_FALLBACK_STUDIO)

    why_signals: list[str] = []

    # 1. Breakout / Outlier Score (/30 pts)
    outlier_ratio: float | None = None
    breakout_ratio: float | None = None
    breakout_pts = 0.0

    if item.views is not None and item.author_followers and item.author_followers > 0:
        breakout_ratio = round(item.views / item.author_followers, 2)
    if item.views is not None and item.channel_median_views and item.channel_median_views > 0:
        outlier_ratio = round(item.views / item.channel_median_views, 2)

    if breakout_ratio is not None and breakout_ratio >= 1.0:
        # Small-account breakout: 1x -> 12pts, 5x -> 22pts, 20x+ -> 30pts
        breakout_pts = min(30.0, 12.0 + math.log10(max(1.0, breakout_ratio)) * 14.0)
        if breakout_ratio >= 5.0:
            why_signals.append(f"Small-Account Breakout mạnh ({breakout_ratio:.1f}x views/followers)")
    if outlier_ratio is not None:
        # Outlier vs channel median: 1x -> 10pts, 2x -> 17pts, 5x -> 25pts, 10x+ -> 30pts
        outlier_pts = min(30.0, max(4.0, 10.0 + math.log2(max(0.25, outlier_ratio)) * 6.5))
        if outlier_pts > breakout_pts:
            breakout_pts = outlier_pts
        if outlier_ratio >= 2.0:
            why_signals.append(f"Outlier vượt trội kênh gốc ({outlier_ratio:.2f}x median)")

    if breakout_pts == 0.0:
        if item.views is not None:
            # Fallback by absolute views on log scale when neither followers nor median is known
            breakout_pts = min(22.0, max(3.0, math.log10(max(10, item.views)) * 3.5))
        elif item.likes is not None and item.likes > 0:
            breakout_pts = min(20.0, max(4.0, math.log10(max(10, item.likes)) * 4.5))
        else:
            breakout_pts = 8.0

    # 2. Velocity Score (/25 pts) — moderated when a mega-channel video underperforms its own median
    views_per_hour: float | None = None
    velocity_pts = 0.0
    if item.views is not None and item.age_hours is not None and item.age_hours > 0:
        effective_hours = max(1.0, item.age_hours)
        views_per_hour = round(item.views / effective_hours, 1)
        # 50 v/h -> ~10 pts, 500 v/h -> ~17 pts, 5,000+ v/h -> ~25 pts
        raw_velocity = min(25.0, max(2.0, math.log10(max(1.0, views_per_hour)) * 6.2))
        if outlier_ratio is not None and outlier_ratio < 1.25:
            # Prevent mega-channels' routine/below-median uploads from drowning out smaller true breakouts
            raw_velocity *= 0.65
        velocity_pts = raw_velocity
        if item.age_hours <= 72 and views_per_hour >= 300 and (outlier_ratio is None or outlier_ratio >= 1.25):
            why_signals.append(f"Tốc độ tăng tốc nhanh ({views_per_hour:,.0f} views/giờ trong {item.age_hours:.0f}h)")
    elif item.source in ("tiktok_browser", "tiktok_creative_center"):
        # Desktop TikTok often hides views; estimate freshness/momentum from saves & likes
        if item.saves and item.saves >= 100:
            velocity_pts = min(22.0, 10.0 + math.log10(item.saves) * 3.5)
        elif item.likes and item.likes >= 100:
            velocity_pts = min(18.0, 8.0 + math.log10(item.likes) * 3.0)
        else:
            velocity_pts = 10.0
    else:
        velocity_pts = 8.0

    # 3. Engagement Score (/20 pts)
    engagement_rate_pct: float | None = None
    save_to_like_pct: float | None = None
    engagement_pts = 0.0

    if item.likes and item.likes > 0 and item.saves is not None:
        save_to_like_pct = round((item.saves / item.likes) * 100.0, 2)

    if item.views and item.views > 0:
        weighted = (
            (item.likes or 0)
            + (item.comments or 0) * 5
            + (item.saves or 0) * 4
            + (item.shares or 0) * 5
        )
        engagement_rate_pct = round((weighted / item.views) * 100.0, 2)
        # 2% -> 8 pts, 5% -> 14 pts, 10%+ -> 20 pts
        engagement_pts = min(20.0, max(2.0, engagement_rate_pct * 2.2))
        if engagement_rate_pct >= 5.0:
            why_signals.append(f"Tỷ lệ tương tác cao ({engagement_rate_pct:.1f}%)")
    elif save_to_like_pct is not None:
        # TikTok high-save benchmark: 40%+ Save/Like is top tier
        engagement_pts = min(20.0, max(5.0, save_to_like_pct * 0.45))
        if save_to_like_pct >= 30.0:
            why_signals.append(f"Tỷ lệ Save/Like cực tốt ({save_to_like_pct:.1f}%)")
    else:
        engagement_pts = 6.0

    if save_to_like_pct is not None and save_to_like_pct >= 40.0:
        engagement_pts = min(20.0, engagement_pts + 3.0)
        if not any("Save/Like" in s for s in why_signals):
            why_signals.append(f"Save-Trap mạnh ({save_to_like_pct:.1f}% Save/Like)")

    # 4. AI-Native / Faceless Confidence (/10 pts)
    haystack = f"{item.title} {item.description[:400]} {' '.join(item.hashtags)} {item.archetype_hint}".lower()
    ai_hits = sum(1 for kw in AI_CONFIDENCE_KEYWORDS if kw in haystack)
    ai_pts = 10.0 if item.is_ai_labeled else min(10.0, 3.0 + ai_hits * 2.0)
    if item.is_ai_labeled:
        why_signals.append("Có nhãn AI-generated trực tiếp")
    elif ai_hits >= 2:
        why_signals.append("Định dạng AI / Faceless rõ rệt")

    # 5. Studio Replicability Fit (/15 pts)
    replicability_pts = float(studio_meta["replicability_score"])
    why_signals.append(f"Khớp xưởng sẵn có: {studio_meta['label']}")

    total = round(breakout_pts + velocity_pts + engagement_pts + ai_pts + replicability_pts, 1)
    total = min(100.0, total)

    breakdown = ScoreBreakdown(
        breakout_or_outlier_pts=round(breakout_pts, 1),
        velocity_pts=round(velocity_pts, 1),
        engagement_pts=round(engagement_pts, 1),
        ai_confidence_pts=round(ai_pts, 1),
        replicability_pts=round(replicability_pts, 1),
        total_score=total,
        outlier_ratio=outlier_ratio,
        breakout_ratio=breakout_ratio,
        views_per_hour=views_per_hour,
        engagement_rate_pct=engagement_rate_pct,
        save_to_like_pct=save_to_like_pct,
    )

    return ScoredTrend(
        item=item,
        archetype=archetype,
        archetype_label=str(studio_meta["label"]),
        recommended_studio=str(studio_meta["studio"]),
        recommended_skill=str(studio_meta["skill"]),
        score=breakdown,
        is_noise=is_noise,
        noise_reason=noise_reason,
        why_viral_signals=why_signals,
    )
