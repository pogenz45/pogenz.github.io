from __future__ import annotations

import re

from .config import BANNED_HASHTAGS, FLOW_IMAGE_MODEL, FORBIDDEN_FLOW_MODELS
from .schemas import ZnegopEpisodePlan, ZnegopRubricAudit, ZnegopRubricCriterion


def audit_znegop_episode(ep: ZnegopEpisodePlan) -> ZnegopRubricAudit:
    """100-point QA Gate for @znegop.studio (tiktok_3). Requires >= 80/100 and 0 fatal errors."""
    fatal_errors: list[str] = []

    # 1. Hook 0-3s (25 pts)
    hook_pts = 0
    has_two_tier = bool(ep.hook_top_pill.strip() and ep.hook_bottom_pill.strip())
    if has_two_tier:
        hook_pts += 12
    else:
        fatal_errors.append("Thiếu Hook 2 tầng (hook_top_pill / hook_bottom_pill) cho 0–3 giây đầu.")

    first_narration = ep.script_beats[0].narration.strip() if ep.script_beats else ""
    first_clause_words = len(re.split(r"[.!?]", first_narration)[0].split()) if first_narration else 0
    if 4 <= first_clause_words <= 18:
        hook_pts += 8
    elif first_clause_words > 0:
        hook_pts += 4
    else:
        fatal_errors.append("Thiếu câu thoại/hook mở đầu ở nhịp 1.")

    if len(ep.hook_top_pill) <= 44 and len(ep.hook_bottom_pill) <= 58:
        hook_pts += 5
    else:
        hook_pts += 2

    # 2. Giá trị & Khác biệt Beat-the-Original (20 pts)
    value_pts = 0
    if len(ep.upgrade_matrix_5_axes) >= 5:
        value_pts += 12
    else:
        fatal_errors.append("Thiếu đủ 5 trục nâng cấp Beat-the-Original.")
    if len(ep.script_beats) >= 4:
        value_pts += 8
    else:
        fatal_errors.append("Kịch bản quá ngắn (< 4 nhịp).")

    # 3. Cấu trúc & Pattern Interrupt / Scene Chain (20 pts)
    struct_pts = 0
    if ep.engine_track == "google_flow_ultra":
        if ep.flow_kit and len(ep.flow_kit.scenes) >= 4:
            struct_pts += 12
        else:
            fatal_errors.append("Flow Production Kit phải có tối thiểu 4 cảnh nối xích.")
        if ep.flow_kit and bool(ep.flow_kit.dna_lock_sheet.strip()):
            struct_pts += 8
        else:
            fatal_errors.append("Thiếu bảng khóa DNA nhân vật / bối cảnh cho Google Flow.")
    else:
        has_interrupt = any(
            b.red_flash or b.card_style in ("comparison", "game_grid", "editorial_split_vs", "editorial_code_flow")
            for b in ep.script_beats[1:-1]
        )
        if has_interrupt:
            struct_pts += 10
        else:
            fatal_errors.append("Thiếu Pattern Interrupt (comparison / game_grid / red_flash) giữa video.")
        total_words = sum(len(b.narration.split()) for b in ep.script_beats)
        est_sec = total_words / 3.5
        if 32.0 <= est_sec <= 72.0:
            struct_pts += 10
        elif 24.0 <= est_sec <= 80.0:
            struct_pts += 7
        else:
            struct_pts += 4

    # 4. Kỹ thuật Safe Zone, Model chuẩn (Nano Banana 3.0, cấm Omni 1.1 Flash) & Audio -14 LUFS (15 pts)
    tech_pts = 0
    if ep.engine_track == "google_flow_ultra":
        if ep.flow_kit is None:
            fatal_errors.append("Thiếu flow_kit cho nhánh Google Flow Ultra.")
        else:
            if ep.flow_kit.image_model.strip() == FLOW_IMAGE_MODEL:
                tech_pts += 6
            else:
                fatal_errors.append(
                    f"Model tạo ảnh bắt buộc phải là '{FLOW_IMAGE_MODEL}' (đang dùng '{ep.flow_kit.image_model}')."
                )
            kit_dump = ep.flow_kit.model_dump_json()
            forbidden_found = [m for m in FORBIDDEN_FLOW_MODELS if m.lower() in kit_dump.lower() and m not in ep.flow_kit.forbidden_models]
            # Check primary/fallback/scene models explicitly
            scene_models = [s.video_model for s in ep.flow_kit.scenes] + [
                ep.flow_kit.video_primary_model,
                ep.flow_kit.video_fallback_model,
                ep.flow_kit.image_model,
            ]
            bad_models = [m for m in scene_models if m in FORBIDDEN_FLOW_MODELS]
            if bad_models:
                fatal_errors.append(f"Phát hiện model bị cấm trong Flow Kit: {bad_models}")
            else:
                tech_pts += 5
            if ep.flow_kit.aspect_ratio == "9:16" and "google-flow-download-cleanup.md" in ep.flow_kit.cleanup_rule:
                tech_pts += 4
            else:
                fatal_errors.append("Flow Kit phải khóa tỷ lệ 9:16 và gắn quy chuẩn tải + dọn Google Flow.")
    else:
        if "vi-VN-NamMinhNeural" in ep.voice_profile:
            tech_pts += 8
        else:
            fatal_errors.append("Nhánh cục bộ bắt buộc khóa giọng Nam miền Nam vi-VN-NamMinhNeural.")
        if all(bool(b.narration.strip()) for b in ep.script_beats):
            tech_pts += 7
        else:
            fatal_errors.append("Có nhịp kịch bản bị trống lời thoại.")

    # 5. Poll (1) vs (2), Caption sạch TikTok & 4-5 Hashtag sạch (20 pts)
    cta_pts = 0
    if "(1)" in ep.comment_poll_cta and "(2)" in ep.comment_poll_cta:
        cta_pts += 8
    elif ep.comment_poll_cta.strip():
        cta_pts += 4
    else:
        fatal_errors.append("Thiếu Poll bình luận cụ thể (1) vs (2).")

    cap_low = ep.tiktok_caption.lower()
    if "subscribe" in cap_low or "youtube" in cap_low:
        fatal_errors.append("Caption TikTok không được chứa CTA ngoại lai ('youtube'/'subscribe').")
    cap_words = len(ep.tiktok_caption.split())
    if 4 <= cap_words <= 24:
        cta_pts += 6
    elif cap_words > 0:
        cta_pts += 3
    else:
        fatal_errors.append("Caption TikTok đang trống.")

    clean_tags = [h.lstrip("#").strip().lower() for h in ep.hashtags if h.strip()]
    banned_hits = [h for h in clean_tags if h in BANNED_HASHTAGS]
    if 4 <= len(clean_tags) <= 5 and not banned_hits:
        cta_pts += 6
    else:
        fatal_errors.append(
            f"Hashtag chưa đúng 4–5 thẻ sạch (hiện {len(clean_tags)} thẻ, thẻ cấm={banned_hits})."
        )

    criteria = [
        ZnegopRubricCriterion(
            name="1. Hook 0–3s & 2-Tier Visual Anchor",
            max_score=25,
            score=hook_pts,
            notes=f"2-tier={has_two_tier}, câu mở {first_clause_words} từ.",
        ),
        ZnegopRubricCriterion(
            name="2. Giá trị & 5 Trục Beat-the-Original",
            max_score=20,
            score=value_pts,
            notes=f"{len(ep.upgrade_matrix_5_axes)} trục nâng cấp, {len(ep.script_beats)} nhịp.",
        ),
        ZnegopRubricCriterion(
            name="3. Cấu trúc Pattern Interrupt / Flow Chain",
            max_score=20,
            score=struct_pts,
            notes=f"Track={ep.engine_track}.",
        ),
        ZnegopRubricCriterion(
            name="4. Kỹ thuật Safe Zone, Model chuẩn & Audio",
            max_score=15,
            score=tech_pts,
            notes=f"Image={ep.flow_kit.image_model if ep.flow_kit else 'Remotion v4'}, Voice={ep.voice_profile}.",
        ),
        ZnegopRubricCriterion(
            name="5. Poll (1) vs (2), Caption & Hashtag sạch",
            max_score=20,
            score=cta_pts,
            notes=f"{len(clean_tags)} hashtag sạch, caption {cap_words} từ.",
        ),
    ]
    total = sum(c.score for c in criteria)
    checks = {
        "has_two_tier_hook": has_two_tier,
        "has_5_axes_upgrade": len(ep.upgrade_matrix_5_axes) >= 5,
        "clean_tiktok_caption": ("subscribe" not in cap_low and "youtube" not in cap_low),
        "clean_4_5_hashtags": (4 <= len(clean_tags) <= 5 and not banned_hits),
        "model_compliance": (
            ep.engine_track != "google_flow_ultra"
            or (ep.flow_kit is not None and ep.flow_kit.image_model == FLOW_IMAGE_MODEL)
        ),
    }
    passed = total >= 80 and not fatal_errors and all(checks.values())
    return ZnegopRubricAudit(
        criteria=criteria,
        total_score=total,
        fatal_errors=fatal_errors,
        checks=checks,
        passed=passed,
    )
