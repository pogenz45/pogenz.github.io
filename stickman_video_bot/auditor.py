from __future__ import annotations

from typing import Any

from PIL import ImageFont

from .config import (
    BANNED_GENERIC_HASHTAGS,
    CODE_ENGINE_STYLES,
    FORBIDDEN_VIETNAMESE_VOICES,
    RATIO_DIMENSIONS,
    STORY_FORMATS,
    resolve_font_path,
)
from .schemas import RubricAuditResult, StickmanProject


def _check_font_glyphs(texts: list[str]) -> list[str]:
    issues: list[str] = []
    try:
        font_bold = ImageFont.truetype(str(resolve_font_path("bold")), 44)
        font_display = ImageFont.truetype(str(resolve_font_path("display")), 54)
    except Exception as exc:
        return [f"Không nạp được font hệ thống: {exc}"]

    for text in texts:
        cleaned = (text or "").strip()
        if not cleaned:
            continue
        for f_name, f_obj in (("bold", font_bold), ("display", font_display)):
            bbox = f_obj.getbbox(cleaned)
            if not bbox or (bbox[2] - bbox[0]) <= 0:
                issues.append(f"Font {f_name} không vẽ được chuỗi '{cleaned[:30]}'")
    return issues


def audit_stickman_project(project: StickmanProject) -> RubricAuditResult:
    """100-Point Stickman Director QA Gate (required >= 80/100 and 0 fatal errors)."""
    fatal_errors: list[str] = []
    warnings: list[str] = []
    criteria: list[dict[str, Any]] = []

    if project.style_id not in CODE_ENGINE_STYLES:
        fatal_errors.append(f"style_id '{project.style_id}' không hợp lệ.")
    if project.ratio not in RATIO_DIMENSIONS:
        fatal_errors.append(f"ratio '{project.ratio}' không hỗ trợ.")
    if not project.shots:
        fatal_errors.append("Kịch bản chưa có cảnh (shots) nào.")

    # Strict Vietnamese voice lock: NEVER female voice / gTTS
    if project.language == "vi":
        v_low = project.voice.strip().lower()
        if v_low in FORBIDDEN_VIETNAMESE_VOICES or "hoaimy" in v_low or "gtts" in v_low:
            fatal_errors.append(
                f"Vi phạm khóa giọng nói tiếng Việt: '{project.voice}' bị cấm; bắt buộc dùng 'vi-VN-NamMinhNeural'."
            )
        elif v_low != "vi-vn-namminhneural":
            warnings.append(f"Khuyến nghị khóa đúng 'vi-VN-NamMinhNeural' cho tiếng Việt (hiện dùng '{project.voice}').")

    # 1. Hook 0-3s Strength (25 pts)
    hook_score = 0
    if project.shots:
        first = project.shots[0]
        if first.headline.strip() and len(first.headline.split()) <= 5:
            hook_score += 9
        else:
            warnings.append("Shot 1 headline nên cực ngắn (1–5 từ) để đọc trong 1 giây.")
        if first.caption.strip():
            hook_score += 8
        else:
            fatal_errors.append("Shot 1 thiếu phụ đề (caption) ngay giây 0–3.")
        if first.prop != "none" and first.sfx != "none":
            hook_score += 8
        else:
            hook_score += 4
            warnings.append("Shot 1 nên có đạo cụ thị giác (prop) và SFX mở đầu để chặn lướt.")
    criteria.append({"name": "Hook 0–3s & Xung đột Mở đầu", "score": hook_score, "max_score": 25})

    # 2. Story Arc: Setup -> Escalation -> Twist/Climax -> Cliffhanger (20 pts)
    roles = {s.role for s in project.shots}
    arc_score = 0
    if "hook" in roles:
        arc_score += 5
    if "escalation" in roles or "setup" in roles:
        arc_score += 5
    if "twist" in roles or "climax" in roles:
        arc_score += 5
    if "cliffhanger" in roles:
        arc_score += 5
    else:
        warnings.append("Nên có cảnh kết 'cliffhanger' kèm câu hỏi bình luận 1/2 hoặc mở sang Phần 2.")
    criteria.append({"name": "Cấu trúc Leo thang, Cú Twist & Series", "score": arc_score, "max_score": 20})

    # 3. Pacing, Shot Density & Animation Variety (20 pts)
    pacing_score = 0
    shot_count = len(project.shots)
    total_hint = sum(s.duration_hint for s in project.shots)
    avg_shot = (total_hint / shot_count) if shot_count else 0.0
    unique_poses = len({s.pose for s in project.shots})
    unique_props = len({s.prop for s in project.shots if s.prop != "none"})

    if shot_count >= 5:
        pacing_score += 6
    elif shot_count >= 3:
        pacing_score += 3
    else:
        fatal_errors.append(f"Quá ít cảnh ({shot_count}); cần tối thiểu 4–6 cảnh để giữ nhịp hình.")

    if 3.0 <= avg_shot <= 7.0:
        pacing_score += 7
    else:
        pacing_score += 3
        warnings.append(f"Thời lượng trung bình mỗi cảnh ({avg_shot:.1f}s) nên nằm trong 3.5–6.5s.")

    if unique_poses >= 4 and unique_props >= 3:
        pacing_score += 7
    elif unique_poses >= 3:
        pacing_score += 4
    else:
        warnings.append("Nên đa dạng tối thiểu 4 dáng diễn (pose) và 3 đạo cụ khác nhau.")
    criteria.append({"name": "Nhịp Cắt Cảnh & Đa dạng Chuyển động Stickman", "score": pacing_score, "max_score": 20})

    # 4. Visual Grammar, Caption Brevity & Font Glyph Coverage (20 pts)
    visual_score = 0
    all_texts = [project.thumbnail_headline, project.thumbnail_subline] + [
        t for s in project.shots for t in (s.headline, s.caption)
    ]
    font_issues = _check_font_glyphs(all_texts)
    if not font_issues:
        visual_score += 10
    else:
        fatal_errors.extend(font_issues)

    long_captions = [s.shot_id for s in project.shots if len(s.caption.replace("\n", " ")) > 52]
    if not long_captions:
        visual_score += 10
    else:
        visual_score += 5
        warnings.append(f"Phụ đề hơi dài ở shot {long_captions} (nên <= 48 ký tự / 2 dòng để sạch Safe Zone).")
    criteria.append({"name": "Hiển thị Font Tiếng Việt/Anh & Safe Zone", "score": visual_score, "max_score": 20})

    # 5. Packaging: Thumbnail 2-3 Words, 5 Titles & 4-5 Clean Hashtags (15 pts)
    pack_score = 0
    if project.thumbnail_headline.strip() and len(project.thumbnail_headline.split()) <= 4:
        pack_score += 5
    else:
        warnings.append("Thumbnail headline nên chỉ 2–4 từ cực đậm theo chuẩn @IfverseTales ('TOO SLOW.').")

    if len(project.title_variants) >= 3:
        pack_score += 5
    else:
        warnings.append("Nên chuẩn bị 5 biến thể tiêu đề theo 30 khung tâm lý YouTube.")

    norm_tags = [t.strip().lower() for t in project.hashtags if t.strip()]
    banned = [t for t in norm_tags if t in BANNED_GENERIC_HASHTAGS]
    if banned:
        fatal_errors.append(f"Chứa hashtag rác bị cấm theo [R-08]: {', '.join(banned)}")
    elif 4 <= len(norm_tags) <= 5:
        pack_score += 5
    else:
        pack_score += 2
        warnings.append(f"Số lượng hashtag ({len(norm_tags)}) nên đúng 4–5 thẻ ngách sạch.")
    criteria.append({"name": "Đóng gói Thumbnail, Tiêu đề & Hashtag Sạch", "score": pack_score, "max_score": 15})

    # Quantitative Artistic Craft & Story Grammar checks (cth9191/animate MIT + YouTube Machine)
    total_words = sum(len((s.narration or "").split()) for s in project.shots)
    est_wps = round(total_words / max(1.0, total_hint), 2) if total_words else 0.0
    if est_wps > 4.6:
        warnings.append(f"Tốc độ lời đọc ước tính ({est_wps:.2f} từ/s) hơi dồn; nên giữ 2.0–4.2 từ/s để khớp hình từng từ.")
    elif total_words > 0 and est_wps < 1.1:
        warnings.append(f"Tốc độ lời đọc ước tính ({est_wps:.2f} từ/s) hơi chậm; nên nén câu cho nhịp giữ chân sắc hơn.")

    has_twist = "twist" in roles
    has_silence_before_twist = (
        not has_twist
        or bool(getattr(project, "silence_before_twist", True))
        or any(s.role == "twist" and float(getattr(s, "silence_lead_sec", 0.0) or 0.0) >= 0.2 for s in project.shots)
    )
    if has_twist and not has_silence_before_twist:
        warnings.append("Tập có cảnh Twist nhưng chưa bật Silence -> Loudest Payoff (nên giữ khoảng lặng 0.35–0.5s trước cú ngoặt).")

    story_fmt = str(getattr(project, "story_format", "F5_FIXED_HERO_JOURNEY") or "")
    if story_fmt and story_fmt not in STORY_FORMATS:
        warnings.append(f"story_format '{story_fmt}' chưa nằm trong 8 khung chuẩn STORY_FORMATS.")

    preset = CODE_ENGINE_STYLES.get(project.style_id)
    total_score = sum(c["score"] for c in criteria)
    passed = (total_score >= 80) and (len(fatal_errors) == 0)

    return RubricAuditResult(
        total_score=total_score,
        passed=passed,
        criteria=criteria,
        fatal_errors=fatal_errors,
        warnings=warnings,
        metrics={
            "shot_count": shot_count,
            "estimated_total_sec": round(total_hint, 1),
            "avg_shot_sec": round(avg_shot, 2),
            "estimated_words_per_sec": est_wps,
            "unique_poses": unique_poses,
            "unique_props": unique_props,
            "voice": project.voice,
            "ratio": project.ratio,
            "story_format": story_fmt,
            "has_silence_before_twist": has_silence_before_twist,
            "color_semantics_locked": bool(getattr(project, "color_semantic_meaning", "")),
            "the_one_constant_locked": bool(getattr(project, "the_one_constant", "")),
            "end_mirrors_start": bool(getattr(project, "end_mirrors_start", True)),
            "validation_brief_ready": bool(getattr(project, "validation_brief", {})),
            "boil_on_2s": bool(preset.boil_on_2s) if preset else False,
        },
    )
