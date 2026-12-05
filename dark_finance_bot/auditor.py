from __future__ import annotations

import re

from .config import BANNED_HASHTAGS, DEFAULT_VOICE, FORBIDDEN_VOICES
from .schemas import AuditReport, DarkFinanceEpisode, RubricCriterion


def _word_count(text: str) -> int:
    return len([w for w in re.findall(r"\S+", (text or "").strip()) if w])


def audit_episode(episode: DarkFinanceEpisode) -> AuditReport:
    """Score a Dark Starry Vector episode against the 100-point Rubric ([R-01]..[R-17])."""
    fatal_flaws: list[str] = []
    warnings: list[str] = []
    criteria: list[RubricCriterion] = []

    total_words = sum(_word_count(s.narration) for s in episode.scenes)
    # Vietnamese Edge TTS at +8% averages ~3.9 syllables(words)/sec + ~0.4s beat pause per scene
    est_dur = round(total_words / 3.9 + len(episode.scenes) * 0.4 + 1.0, 1)

    # 1. Hook 0-3s & Cover Card Strength (25 pts)
    hook_score = 0
    s1 = episode.scenes[0]
    hook_notes: list[str] = []
    if _word_count(s1.headline_line1) <= 5 and _word_count(s1.headline_line2) <= 5:
        hook_score += 8
        hook_notes.append("Kinetic headline 0–3s ngắn gọn (<= 5 từ/dòng)")
    else:
        warnings.append("Tiêu đề cảnh 1 hơi dài (> 5 từ/dòng), nên rút gọn cho dễ quét trong 2s.")
        hook_score += 4

    has_number_or_contrast = bool(
        re.search(r"\d|một đô|tỷ|triệu|phần trăm|không|nhưng|nếu", s1.narration.lower())
    )
    if has_number_or_contrast:
        hook_score += 9
        hook_notes.append("Lời mở đầu đánh thẳng con số / nghịch lý / giả định")
    else:
        fatal_flaws.append("Cảnh mở đầu thiếu con số định lượng, nghịch lý hoặc câu hỏi gây dừng lướt ([R-03]).")

    if episode.cover.line1.strip() and episode.cover.line2.strip() and episode.cover.highlight_badge.strip():
        hook_score += 8
        hook_notes.append("Ảnh bìa Quote-Border 2 tầng + badge đầy đủ")
    else:
        warnings.append("Ảnh bìa thiếu highlight_badge; nên bổ sung để tăng CTR lưới profile.")
        hook_score += 5

    criteria.append(RubricCriterion(name="Hook 0–3s & Ảnh bìa Quote-Border", score=hook_score, max_score=25, notes="; ".join(hook_notes)))

    # 2. Trojan-Horse Topic & Pillar Alignment (20 pts)
    pillar_score = 0
    pillar_notes: list[str] = []
    if episode.pillar in ("dark_finance", "what_if", "macro_ai"):
        pillar_score += 14
        pillar_notes.append(f"Đúng 1 trong 3 Mỏ vàng thắng 94.4% view ({episode.pillar})")
    elif episode.pillar == "trading_story":
        pillar_score += 10
        pillar_notes.append("Nhánh Trading bọc truyện nhân vật/hậu trường")
    else:
        pillar_score += 7
        warnings.append("Trụ cột ngụ ngôn có mức đột phá thấp hơn 3 Mỏ vàng chính ([R-17]).")

    dry_trading_pattern = re.search(r"tín hiệu canh bán|chỉ báo rsi|fibonacci|cắt lỗ gồng lời", episode.title.lower())
    if dry_trading_pattern:
        fatal_flaws.append("Chủ đề thiên về dạy kỹ thuật trading khô khan — nhóm đáy view trên kênh gốc ([R-17]).")
    else:
        pillar_score += 6
        pillar_notes.append("Không rơi vào bẫy bài giảng trading khô hoặc đạo lý sáo rỗng")

    criteria.append(RubricCriterion(name="Chủ đề Ngựa thành Troy & Độ khớp Phễu", score=pillar_score, max_score=20, notes="; ".join(pillar_notes)))

    # 3. Structure, Pacing & Visual Variety (20 pts)
    struct_score = 0
    struct_notes: list[str] = []
    unique_visuals = {s.visual_type for s in episode.scenes}
    unique_poses = {s.mascot_pose for s in episode.scenes}
    if len(episode.scenes) >= 6:
        struct_score += 8
        struct_notes.append(f"{len(episode.scenes)} cảnh đổi nhịp đều (mỗi ~{round(est_dur / len(episode.scenes), 1)}s)")
    else:
        struct_score += 5
        warnings.append("Ít hơn 6 cảnh có thể làm chậm nhịp thị giác.")

    if len(unique_visuals) >= 5:
        struct_score += 7
        struct_notes.append(f"{len(unique_visuals)} đồ họa SVG khác nhau tránh lặp hình")
    else:
        struct_score += 4
        warnings.append("Nên dùng tối thiểu 5 loại đồ họa SVG khác nhau giữa các cảnh.")

    if 60.0 <= est_dur <= 280.0:
        struct_score += 5
        struct_notes.append(f"Thời lượng ước tính {est_dur}s nằm đúng vùng vàng Long-form (>60s)")
    elif est_dur < 45.0:
        warnings.append(f"Thời lượng ước tính {est_dur}s khá ngắn cho mục tiêu quỹ thưởng >1 phút.")
        struct_score += 2
    else:
        struct_score += 4

    if len(unique_poses) < 3:
        warnings.append("Nên thay đổi ít nhất 3 dáng Mascot để khung hình sinh động hơn.")

    criteria.append(RubricCriterion(name="Cấu trúc Kịch bản, Nhịp dựng & Đồ họa", score=struct_score, max_score=20, notes="; ".join(struct_notes)))

    # 4. Safe Zone, Voice Lock & Branding Hygiene (15 pts)
    tech_score = 0
    tech_notes: list[str] = []
    if episode.voice.lower() in {v.lower() for v in FORBIDDEN_VOICES}:
        fatal_flaws.append(f"Giọng đọc '{episode.voice}' vi phạm khóa cứng giọng Nam miền Nam ({DEFAULT_VOICE}).")
    elif episode.voice == DEFAULT_VOICE:
        tech_score += 8
        tech_notes.append(f"Khóa đúng giọng Nam miền Nam ({DEFAULT_VOICE}, {episode.voice_rate})")
    else:
        tech_score += 5
        warnings.append(f"Đang dùng giọng tùy chỉnh '{episode.voice}' thay vì mặc định '{DEFAULT_VOICE}'.")

    if episode.source_label.strip():
        tech_score += 4
        tech_notes.append(f"Có nhãn nguồn an toàn pháp lý ('{episode.source_label}')")
    else:
        warnings.append("Thiếu source_label góc trên trái ('Nguồn: Tổng hợp').")

    if episode.aspect_ratio in ("9:16", "16:9"):
        tech_score += 3
        tech_notes.append(f"Khung hình chuẩn {episode.aspect_ratio} + chân trời Safe Zone y=72%")

    criteria.append(RubricCriterion(name="Safe Zone, Khóa Giọng & Vệ sinh Thương hiệu", score=tech_score, max_score=15, notes="; ".join(tech_notes)))

    # 5. Comment / Follow Funnel & Clean Hashtags (20 pts)
    cta_score = 0
    cta_notes: list[str] = []
    last_scene = episode.scenes[-1]
    if last_scene.visual_type == "poll_cta" or re.search(r"bình luận|chọn số|1 hay 2|1, 2", last_scene.narration.lower()):
        cta_score += 8
        cta_notes.append("Có cảnh Kết Poll chọn phe kích bình luận & Follow (vá lỗi 0.24% Follow của kênh gốc)")
    else:
        fatal_flaws.append("Thiếu CTA chọn phe / câu hỏi tương tác ở cảnh cuối ([R-06], [R-17]).")

    if len(episode.pinned_comment.strip()) >= 20:
        cta_score += 5
        cta_notes.append("Đã soạn sẵn Bình luận ghim 24h đầu")
    else:
        warnings.append("Cần bổ sung pinned_comment câu hỏi mở thay vì thả icon.")

    lower_tags = [t.strip().lower() for t in episode.hashtags]
    bad_tags = [t for t in lower_tags if t in BANNED_HASHTAGS or " " in t or not t.startswith("#")]
    if bad_tags:
        fatal_flaws.append(f"Hashtag chứa thẻ rác/cấm hoặc sai định dạng ([R-08]): {bad_tags}")
    elif 4 <= len(lower_tags) <= 5:
        cta_score += 7
        cta_notes.append(f"Đúng {len(lower_tags)} hashtag ngách sạch không spam")
    else:
        cta_score += 4
        warnings.append(f"Nên giữ đúng 4–5 hashtag sạch (hiện có {len(lower_tags)}).")

    criteria.append(RubricCriterion(name="Phễu Bình luận / Follow & Hashtag sạch", score=cta_score, max_score=20, notes="; ".join(cta_notes)))

    total_score = sum(c.score for c in criteria)
    passed = total_score >= 80 and len(fatal_flaws) == 0

    return AuditReport(
        episode_id=episode.episode_id,
        total_score=total_score,
        passed=passed,
        fatal_flaws=fatal_flaws,
        warnings=warnings,
        criteria=criteria,
        estimated_duration_sec=est_dur,
        total_words=total_words,
    )
