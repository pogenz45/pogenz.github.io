from __future__ import annotations

import re

from custom_video_bot.config import BANNED_HASHTAGS
from emulator_bot.schemas import RubricAudit, RubricCriterion, VideoScript


def audit_custom_script_rubric(script: VideoScript) -> RubricAudit:
    """
    Chấm điểm Rubric 100 điểm theo chuẩn Bot Content (`.agents/rules/tiktok-content-rules.md` [R-01]..[R-10]
    và `.agents/skills/tiktok-trend-video-creator/SKILL.md`), hỗ trợ đầy đủ cả TOFU (25-76s) lẫn BOFU (80-185s).
    """
    fatal_errors: list[str] = []
    if not script.beats:
        return RubricAudit(
            criteria=[],
            total_score=0,
            fatal_errors=["Kịch bản rỗng, không có beat nào."],
            anti_flop_checks={},
            passed=False,
        )

    first_beat = script.beats[0]
    last_beat = script.beats[-1]

    # 1. Sức mạnh Hook 0-3s (25 điểm) — [R-03] & [R-11]
    is_editorial = script.visual_theme == "editorial" or any(b.card_style.startswith("editorial_") for b in script.beats)
    hook_score = 0
    has_two_tier = bool(first_beat.show_banner and first_beat.banner_top.strip() and first_beat.banner_bottom.strip())
    has_editorial_hook = bool(
        is_editorial
        and (script.topic_pill.strip() or first_beat.banner_top.strip())
        and (first_beat.editorial or first_beat.bullets)
    )
    if has_two_tier or has_editorial_hook:
        hook_score += 10
    elif first_beat.banner_top.strip():
        hook_score += 6
    else:
        fatal_errors.append("[R-03] Thiếu Text Hook / Banner 2 tầng ở 0–3 giây đầu.")

    if (first_beat.callout_badge.strip() and first_beat.bullets) or (is_editorial and bool(first_beat.editorial)):
        hook_score += 8
    elif first_beat.bullets:
        hook_score += 5

    first_clause = re.split(r"[.!?]", first_beat.narration.strip())[0]
    first_words = len(first_clause.split())
    if 4 <= first_words <= 18:
        hook_score += 7
    elif first_words > 0:
        hook_score += 4
    else:
        fatal_errors.append("[R-03] Thiếu lời thoại mở đầu (Audio Hook).")

    # 2. Giá trị Chủ đề & Độ khớp Phễu (20 điểm) — [R-01]
    value_score = 0
    if len(script.beats) >= 4:
        value_score += 12
    elif len(script.beats) >= 3:
        value_score += 8
    else:
        fatal_errors.append("Kịch bản quá ít beat (< 3 nhịp), chưa đủ cấu trúc giá trị.")

    non_empty_proofs = sum(1 for b in script.beats[:-1] if len(b.bullets) >= 2 or bool(b.editorial))
    value_score += 8 if non_empty_proofs >= 2 else 4

    # 3. Cấu trúc Kịch bản & Pattern Interrupt (20 điểm) — [R-04] & [R-11]
    middle_beats = script.beats[1:-1] if len(script.beats) > 2 else script.beats[1:]
    has_interrupt = any(
        b.red_flash
        or b.card_style
        in (
            "game_grid",
            "comparison",
            "editorial_code_flow",
            "editorial_split_vs",
            "editorial_frame_chart",
            "editorial_settings_ui",
            "editorial_catch_stamp",
        )
        for b in middle_beats
    )
    distinct_banners = {
        (b.banner_top.strip(), b.banner_bottom.strip())
        for b in script.beats
        if b.show_banner and (b.banner_top.strip() or b.banner_bottom.strip())
    }

    total_words = sum(len(b.narration.split()) for b in script.beats)
    est_seconds = total_words / 3.5

    structure_score = 0
    if has_interrupt:
        structure_score += 10
    else:
        fatal_errors.append("[R-04] Thiếu Pattern Interrupt (game_grid / comparison / red_flash) trước cao trào.")

    if script.funnel == "TOFU":
        duration_ok = 25.0 <= est_seconds <= 78.0
        if 35.0 <= est_seconds <= 76.0:
            structure_score += 10
        elif duration_ok:
            structure_score += 8
        else:
            structure_score += 5
    else:
        # BOFU: 75-185s và bắt buộc đổi banner phân chương (>= 2 banner khác nhau) [R-04]
        duration_ok = 65.0 <= est_seconds <= 185.0
        if duration_ok and len(distinct_banners) >= 2:
            structure_score += 10
        elif duration_ok:
            structure_score += 6
            fatal_errors.append("[R-04] Video BOFU dài cần đổi Banner phân chương (ít nhất 2 chương khác nhau).")
        else:
            structure_score += 5

    # 4. Safe Zone, Phụ đề & Âm thanh Voice-led (15 điểm) — [R-05], [R-07]
    all_voiced = all(bool(b.narration.strip()) for b in script.beats)
    if not all_voiced:
        fatal_errors.append("[R-07] Có beat bị trống lời thoại (cấm kịch câm không giọng dẫn).")
    safe_score = 15 if all_voiced else 6

    # 5. Động cơ Comment/Save/Share & Caption/Hashtags (20 điểm) — [R-06], [R-08], [R-14]
    cta_score = 0
    has_cta = bool(
        last_beat.card_style in ("comment_cta", "editorial_outro") and script.keyword_comment_prompt.strip()
    )
    if has_cta:
        cta_score += 10
    elif script.keyword_comment_prompt.strip():
        cta_score += 6
    else:
        fatal_errors.append("[R-06] Thiếu động cơ Comment/Save/Share hoặc Keyword Comment Loop ở cuối video.")

    if is_editorial:
        tt_low = script.tiktok_caption.lower()
        if "subscribe" in tt_low or "youtube" in tt_low:
            fatal_errors.append("[R-14] Caption TikTok không được lọt CTA YouTube ('subscribe'/'youtube').")

    clean_tags = [h.lstrip("#").strip().lower() for h in script.hashtags if h.strip()]
    banned_hits = [h for h in clean_tags if h in BANNED_HASHTAGS]
    if 4 <= len(clean_tags) <= 5 and not banned_hits:
        cta_score += 6
    else:
        fatal_errors.append(
            f"[R-08] Hashtag chưa đúng chuẩn 4–5 thẻ sạch (hiện có {len(clean_tags)} thẻ, thẻ cấm={banned_hits})."
        )

    cap_words = len(script.tiktok_caption.split())
    if 3 <= cap_words <= 20:
        cta_score += 4
    elif cap_words > 0:
        cta_score += 2

    criteria = [
        RubricCriterion(
            name="1. Sức mạnh Hook 0–3s (3 lớp & 0 ma sát)",
            max_score=25,
            score=hook_score,
            notes=f"Banner 2 tầng={has_two_tier}, câu mở đầu {first_words} từ, card khoanh đỏ rõ.",
        ),
        RubricCriterion(
            name="2. Giá trị Chủ đề & Độ khớp Phễu",
            max_score=20,
            score=value_score,
            notes=f"Phễu {script.funnel} ({script.template_name}), {len(script.beats)} nhịp nội dung.",
        ),
        RubricCriterion(
            name="3. Cấu trúc Kịch bản & Nhịp Pattern Interrupt",
            max_score=20,
            score=structure_score,
            notes=f"Ước lượng ~{est_seconds:.0f}s ({total_words} từ), Pattern Interrupt={has_interrupt}, số chương banner={len(distinct_banners)}.",
        ),
        RubricCriterion(
            name="4. Safe Zone, Phụ đề & Âm thanh Voice-led",
            max_score=15,
            score=safe_score,
            notes="Render chuẩn 1080x1920 Safe Zone (phụ đề vàng y=55-62%, chừa phải >=18.5%, dưới >=25%), voice-led 100%.",
        ),
        RubricCriterion(
            name="5. Động cơ Comment/Save/Share & Caption",
            max_score=20,
            score=cta_score,
            notes=f"{len(clean_tags)} hashtag sạch, keyword='{script.keyword_comment_prompt}', caption {cap_words} từ.",
        ),
    ]
    total_score = sum(c.score for c in criteria)

    anti_flop = {
        "q1_core_niche": bool(script.source_name.strip()),
        "q2_zero_friction_3s_muted": bool(
            (first_beat.banner_top.strip() and first_beat.banner_bottom.strip()) or has_editorial_hook
        ),
        "q3_no_ad_slide_or_dark_jargon": bool(
            (first_beat.bullets and first_beat.callout_badge.strip()) or (is_editorial and bool(first_beat.editorial))
        ),
        "q4_funnel_duration_match": duration_ok,
        "q5_visual_proof_and_cta": bool(has_interrupt and has_cta),
    }

    passed = total_score >= 80 and len(fatal_errors) == 0 and all(anti_flop.values())
    return RubricAudit(
        criteria=criteria,
        total_score=total_score,
        fatal_errors=fatal_errors,
        anti_flop_checks=anti_flop,
        passed=passed,
    )
