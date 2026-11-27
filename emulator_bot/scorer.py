from __future__ import annotations

from datetime import datetime, timezone

from emulator_bot.config import PLATFORM_HEAT_WEIGHTS
from emulator_bot.schemas import ScoreBreakdown, ScoredUpdate, UpdateItem

USER_VALUE_SIGNALS: list[tuple[tuple[str, ...], int, str]] = [
    (("60 fps", "60fps", "120 fps", "fps boost", "performance boost", "faster", "mượt", "speedup"), 7, "Tăng FPS / Hiệu năng"),
    (("new game", "new games", "includes ", "android port", "full port", "ios port", "iphone port", "ipad port", "console port", "mobile port", "iphone launch", "launches on iphone", "switch"), 7, "Hỗ trợ game mới / Port mới"),
    (("mali", "adreno", "turnip", "powervr", "snapdragon", "dimensity", "apple silicon", "iphone", "ios", "ipad", "jit-less", "fastinterp", "metal"), 6, "Mở rộng hỗ trợ GPU/Chip/iOS"),
    (("android 12", "android 13", "android", "per-game", "in-game menu", "menus", "rom bundle", "touchscreen", "controller", "app store"), 5, "Tính năng/tương thích mới"),
    (("fix", "fixed", "crash", "sound", "shader", "thermal", "heat", "opengl", "vulkan", "aot", "easter egg", "hidden", "secret"), 5, "Sửa lỗi crash/âm thanh/chi tiết ẩn"),
    (("pirate warriors", "final fantasy", "batman", "arkham", "mafia", "disco elysium", "mario", "zelda", "pokemon", "pokémon", "hogwarts", "nier", "witcher", "gta", "resident evil", "death stranding", "assassin", "hitman", "no man's sky", "red dead"), 5, "Tựa game AAA/nổi tiếng"),
]


def score_update(item: UpdateItem, *, now: datetime | None = None) -> ScoreBreakdown:
    """Chấm điểm Viral Potential Score (0–100) dựa trên độ mới, sức nóng dự án, giá trị user và độ giàu visual."""
    ref_now = now or datetime.now(timezone.utc)

    # 1. Freshness (0–25 pts)
    freshness = 4
    matched_signals: list[str] = []
    if item.published_at is not None:
        pub = item.published_at if item.published_at.tzinfo else item.published_at.replace(tzinfo=timezone.utc)
        age_hours = max(0.0, (ref_now - pub).total_seconds() / 3600.0)
        if age_hours <= 24:
            freshness = 25
            matched_signals.append(f"Siêu mới ({age_hours:.1f}h)")
        elif age_hours <= 72:
            freshness = 21
            matched_signals.append(f"Mới trong 72h ({age_hours:.0f}h)")
        elif age_hours <= 168:
            freshness = 14
            matched_signals.append("Trong 7 ngày")
        elif age_hours <= 720:
            freshness = 8

    # 2. Platform / Project Heat (0–25 pts)
    platform_heat = PLATFORM_HEAT_WEIGHTS.get(item.source_id, 15)
    if item.extra.get("prerelease") and platform_heat > 18:
        platform_heat -= 2

    # 3. User Value & Changelog Impact (0–35 pts)
    blob = f"{item.title}\n{item.raw_summary}\n" + "\n".join(item.highlights)
    lower_blob = blob.lower()
    user_value = 0
    for keywords, pts, label in USER_VALUE_SIGNALS:
        if any(kw in lower_blob for kw in keywords):
            user_value += pts
            matched_signals.append(label)
    user_value = min(35, user_value)

    # 4. Visual & Story Proof Richness (0–15 pts)
    visual_proof = 3
    if len(item.highlights) >= 5:
        visual_proof += 5
    elif len(item.highlights) >= 2:
        visual_proof += 3
    if item.assets:
        visual_proof += 4
        matched_signals.append(f"Có file build chính thức ({len(item.assets)})")
    if item.version and item.version != "unknown":
        visual_proof += 3
    visual_proof = min(15, visual_proof)

    total = min(100, freshness + platform_heat + user_value + visual_proof)
    return ScoreBreakdown(
        freshness=freshness,
        platform_heat=platform_heat,
        user_value=user_value,
        visual_proof=visual_proof,
        total=total,
        matched_signals=matched_signals,
    )


def rank_updates(
    updates: list[UpdateItem],
    seen_uids: set[str] | None = None,
    *,
    now: datetime | None = None,
) -> list[ScoredUpdate]:
    seen_set = seen_uids or set()
    scored = [
        ScoredUpdate(
            item=u,
            score=score_update(u, now=now),
            is_seen=(u.uid in seen_set),
        )
        for u in updates
    ]
    scored.sort(key=lambda x: (not x.is_seen, x.score.total), reverse=True)
    return scored
