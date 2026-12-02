from __future__ import annotations

from pathlib import Path
from typing import Any

from .config import (
    LOCKED_TTS_PROVIDER,
    LOCKED_TTS_RATE,
    LOCKED_TTS_VOICE,
    SAFE_ZONE_MIN_BOTTOM_CAROUSEL_PCT,
    SAFE_ZONE_MIN_BOTTOM_VIDEO_PCT,
    SAFE_ZONE_MIN_RIGHT_PCT,
    SKILLS_ROOT,
)
from .schemas import AnalysisCaseStudy, ObservedPost


def _fmt_num(val: int | float | None, suffix: str = "") -> str:
    if val is None:
        return "`null`"
    if isinstance(val, float):
        return f"`{val:.2f}{suffix}`"
    return f"`{val:,}{suffix}`"


def render_deep_analysis_markdown(case: AnalysisCaseStudy, report: dict[str, Any]) -> str:
    """Render a comprehensive 3-pillar deep analysis Markdown report."""
    lines: list[str] = []
    totals = report["totals"]
    cp = report["comment_psychology"]

    lines.append(f"# Báo cáo Phân tích Chuyên sâu 3 Trụ cột: {case.case_title}")
    lines.append("")
    lines.append(f"> **Mã case:** `{case.case_slug}` · **Ngày phân tích:** `{case.analyzed_at}`  ")
    lines.append(f"> **Hệ sinh thái nội dung:** {case.ecosystem_theme}  ")
    lines.append(f"> **Nguyên tắc trung thực:** {report['integrity']['truthfulness_note']}")
    lines.append("")

    # 1. Quantitative overview table
    lines.append("## 1. Bảng Tổng quan Số liệu Quan sát Trực tiếp")
    lines.append("")
    lines.append(
        "| # | Kênh | Loại | Thời lượng / Slide | Views | Likes | Saves (Bookmarks) | Save/Like | Shares | Comments | Archetype |"
    )
    lines.append("|---:|---|---|---|---:|---:|---:|---:|---:|---:|---|")
    for idx, p in enumerate(case.posts, start=1):
        length_str = (
            f"{p.duration_sec}s"
            if p.duration_sec is not None
            else (f"{p.slide_count} slides" if p.slide_count is not None else "~66–68s (`null` chốt cuối)")
        )
        lines.append(
            f"| {idx} | `{p.author_handle}` (*{p.author_display_name}*) | `{p.media_type}` | {length_str} | "
            f"{_fmt_num(p.views)} | {_fmt_num(p.likes)} | {_fmt_num(p.bookmarks)} | "
            f"{_fmt_num(p.save_to_like_pct(), '%')} | {_fmt_num(p.shares)} | {_fmt_num(p.comments_count)} | "
            f"`{p.archetype_key}` |"
        )
    lines.append("")
    lines.append(
        f"- **Tổng hợp toàn cụm ({totals['posts']} bài · {totals['unique_creators']} kênh · {totals['archetype_count']} định dạng):** "
        f"`{totals['total_likes']:,}` Likes · `{totals['total_bookmarks']:,}` Saves "
        f"(**Save/Like bình quân gia quyền = `{totals['weighted_save_to_like_pct']}%`**) · "
        f"`{totals['total_shares']:,}` Shares (`{totals['weighted_share_to_like_pct']}%` Share/Like) · "
        f"`{totals['total_comments_inspected']}` bình luận gốc đã mổ xẻ."
    )
    lines.append(
        f"- **Tâm lý bình luận (Comment Psychology):** **`{cp['lead_learn_pct']}%`** là bình luận có ý định học/làm theo (`lead_learn`), "
        f"tỷ lệ chủ kênh trả lời trực tiếp = `{cp['creator_reply_rate_pct']}%`, phân bổ ý định: `{cp['intent_counts']}`."
    )
    lines.append("")

    # 2. Shared insights
    if case.shared_insights:
        lines.append("## 2. Điểm Giao nhau Cốt lõi & Chiến lược Hệ sinh thái")
        lines.append("")
        for item in case.shared_insights:
            lines.append(f"- {item}")
        lines.append("")

    # 3. Archetype synthesis across 3 pillars
    lines.append("## 3. Phân tích Chuyên sâu 3 Trụ cột theo Từng Định dạng (Archetypes)")
    lines.append("")
    for key, arc in report["archetypes"].items():
        lines.append(f"### Định dạng `{key}` ({arc['post_count']} bài · Kênh: {', '.join(arc['creators'])})")
        lines.append("")
        lines.append(
            f"- **Chỉ số nổi bật:** Save/Like trung bình **`{arc['avg_save_to_like_pct']}%`** "
            f"(min `{arc['min_save_to_like_pct']}%` – max `{arc['max_save_to_like_pct']}%`), "
            f"Share/Like trung bình **`{arc['avg_share_to_like_pct']}%`**."
        )
        lines.append(f"- **Trụ cột 1 — Cấu trúc Nội dung (Story Arcs):** {', '.join(arc['story_arcs'])}")
        lines.append(f"- **Trụ cột 2 — Bảng màu & Hệ thị giác:** {', '.join(arc['dominant_colors'])}")
        lines.append(f"- **Trụ cột 2 — Bố cục vùng màn hình:** {' | '.join(arc['layout_zones'])}")
        lines.append(f"- **Trụ cột 3 — Cơ chế Giữ chân (Retention):** {'; '.join(arc['retention_triggers'])}")
        lines.append(f"- **Trụ cột 3 — Cơ chế Kéo Lưu (Save Triggers):** {'; '.join(arc['save_triggers'])}")
        lines.append(f"- **Trụ cột 3 — Cơ chế Bình luận & Phễu Chuyển đổi:** {'; '.join(arc['comment_triggers'])} → {' / '.join(arc['conversion_funnels'])}")
        if arc["optimization_fixes"]:
            lines.append(f"- **Điểm yếu cần khắc phục khi áp dụng:** {'; '.join(arc['optimization_fixes'])}")
        lines.append("")

    # 4. Detailed per-post dissection
    lines.append("## 4. Mổ xẻ Chi tiết Từng Link Nguồn")
    lines.append("")
    for idx, p in enumerate(case.posts, start=1):
        lines.append(f"### Link #{idx}: `{p.author_handle}` — `{p.post_id}` ({p.media_type})")
        lines.append("")
        lines.append(f"- **Link gốc:** {p.input_url} → {p.resolved_url}")
        lines.append(f"- **Caption gốc:** `{p.caption}`")
        lines.append(f"- **Hashtags:** `{', '.join(p.hashtags)}` · **Âm thanh:** `{p.sound_name}` · **Nhãn/Anchor:** `{p.labels_or_anchors}`")
        if p.content:
            lines.append(
                f"- **Ngách & Phễu:** {p.content.niche} / {p.content.sub_niche} (`{p.content.funnel_stage}`) — Đối tượng: {p.content.target_audience}"
            )
            lines.append(
                f"- **Hook 3 lớp:** Visual: *{p.content.hook_visual}* | Text: *{p.content.hook_text}* | Audio: *{p.content.hook_verbal_or_audio}*"
            )
        lines.append("")
        lines.append("| Mốc / Slide | Vai trò | Bố cục Thị giác & Overlay | Chữ trên màn hình (Nguyên văn) | Cơ chế hoạt động |")
        lines.append("|---|---|---|---|---|")
        for b in p.beats:
            text_cell = " / ".join(b.burnt_in_text) if b.burnt_in_text else "*(không có chữ đáy)*"
            overlay_cell = f"{b.visual_layout}"
            if b.overlay_elements:
                overlay_cell += f" · Overlay: {', '.join(b.overlay_elements)}"
            if b.safe_zone_issue:
                overlay_cell += f" ⚠️ *{b.safe_zone_issue}*"
            lines.append(f"| `{b.position}` | {b.role} | {overlay_cell} | {text_cell} | {b.mechanics} |")
        lines.append("")
        if p.comments:
            lines.append("**Bình luận quan sát trực tiếp:**")
            for c in p.comments:
                reply_str = f" → *Creator trả lời:* `\"{c.creator_reply}\"`" if c.creator_reply else ""
                lines.append(f"- **{c.author}** (`{c.intent_tag}`, {c.likes} likes): `\"{c.text}\"`{reply_str}")
            lines.append("")

    # 5. Compliance & optimization audit
    lines.append("## 5. Kiểm toán Chuẩn Quy tắc Dự án (`[R-01]`–`[R-14]`) & Điểm Cải tiến")
    lines.append("")
    if not report["compliance_audit"]["details"]:
        lines.append("- Toàn bộ bài mẫu đều đạt chuẩn hashtag, Safe Zone và vệ sinh bản địa TikTok.")
    else:
        for item in report["compliance_audit"]["details"]:
            lines.append(f"- **`{item['post_id']}` (`{item['author_handle']}`):**")
            for w in item["hashtag_warnings"]:
                lines.append(f"  - Hashtag: {w}")
            for sz in item["safe_zone_issues"]:
                lines.append(f"  - Safe Zone: {sz}")
            for yt in item["youtube_leaks"]:
                lines.append(f"  - YouTube CTA Leak: `{yt}`")
    lines.append("")

    # 6. Recommended Skills
    if case.recommended_skills:
        lines.append("## 6. Skill Tạo Nội dung Đã Rút ra từ Case Study")
        lines.append("")
        for sk in case.recommended_skills:
            lines.append(f"- **`{sk['skill_name']}`** ({sk.get('archetype', 'all')}): {sk.get('summary', '')}")
        lines.append("")

    return "\n".join(lines).strip() + "\n"


def render_production_blueprint_markdown(case: AnalysisCaseStudy, report: dict[str, Any]) -> str:
    """Render technical production & automation blueprint for reproducing observed formats."""
    lines: list[str] = []
    lines.append(f"# Bản Thiết kế Kỹ thuật Sản xuất (`production_blueprint.md`): {case.case_title}")
    lines.append("")
    lines.append(
        f"> **Chuẩn giọng đọc mặc định dự án (nếu là video có voice-over):** "
        f"`{LOCKED_TTS_PROVIDER}` · `{LOCKED_TTS_VOICE}` (`{LOCKED_TTS_RATE}`) — khóa cứng giọng Nam miền Nam, không fallback giọng nữ."
    )
    lines.append(
        f"> **Chuẩn Safe Zone chống đè UI TikTok:** chừa mép phải `>= {int(SAFE_ZONE_MIN_RIGHT_PCT)}%`, "
        f"mép dưới video `>= {int(SAFE_ZONE_MIN_BOTTOM_VIDEO_PCT)}%`, "
        f"mép dưới Photo Carousel `>= {int(SAFE_ZONE_MIN_BOTTOM_CAROUSEL_PCT)}%` (tránh cả author overlay lẫn dải chấm slide)."
    )
    lines.append("")

    for key, arc in report["archetypes"].items():
        arc_posts: list[ObservedPost] = [p for p in case.posts if p.archetype_key == key]
        sample_prod = next((p.production for p in arc_posts if p.production is not None), None)
        lines.append(f"## Blueprint `{key}` ({', '.join(arc['media_types'])})")
        lines.append("")
        if sample_prod:
            lines.append(f"- **Tỷ lệ khung hình:** `{sample_prod.aspect_ratio}` (`1080×1920`)")
            lines.append(f"- **Nền & Canvas:** {sample_prod.background_style}")
            lines.append(f"- **Bảng màu chuẩn:** {', '.join(arc['dominant_colors'])}")
            lines.append(f"- **Typography:** {sample_prod.typography}")
            lines.append(f"- **Phân vùng bố cục:**")
            for z in arc["layout_zones"]:
                lines.append(f"  - {z}")
            if sample_prod.motion_and_pointers:
                lines.append(f"- **Chuyển động, Con trỏ & Micro-Animation:**")
                for m in sample_prod.motion_and_pointers:
                    lines.append(f"  - {m}")
            lines.append(f"- **Thiết kế Âm thanh:** {sample_prod.audio_design}")
            if sample_prod.watermark:
                lines.append(f"- **Watermark định vị thương hiệu:** {sample_prod.watermark}")
            lines.append(f"- **Pipeline Tự động hóa trong `AI_video_tiktok`:** {sample_prod.automation_pipeline}")
            if arc["optimization_fixes"]:
                lines.append("- **Bắt buộc nâng cấp so với bản mẫu gốc:**")
                for fix in arc["optimization_fixes"]:
                    lines.append(f"  - {fix}")
            lines.append("")

    return "\n".join(lines).strip() + "\n"


def synthesize_skill_bundle(
    case: AnalysisCaseStudy,
    report: dict[str, Any],
    skill_name: str,
    archetype_filter: str = "all",
    output_dir: Path | None = None,
    overwrite: bool = False,
) -> dict[str, Path]:
    """Generate a reusable Antigravity Workspace Skill scaffold from an analyzed case study."""
    selected_posts = (
        case.posts
        if archetype_filter == "all"
        else [p for p in case.posts if p.archetype_key == archetype_filter or p.media_type == archetype_filter]
    )
    if not selected_posts:
        raise ValueError(f"Không tìm thấy bài viết nào khớp archetype_filter='{archetype_filter}'.")

    target_root = (output_dir or (SKILLS_ROOT / skill_name)).resolve()
    refs_dir = target_root / "references"
    skill_md_path = target_root / "SKILL.md"
    visual_ref_path = refs_dir / "visual-and-production-spec.md"
    script_ref_path = refs_dir / "script-and-hook-blueprints.md"

    if not overwrite and skill_md_path.exists():
        raise FileExistsError(f"Skill đã tồn tại tại {skill_md_path}; truyền overwrite=True để ghi đè.")

    media_types = sorted({p.media_type for p in selected_posts})
    creators = sorted({p.author_handle for p in selected_posts})
    save_ratios = [r for r in (p.save_to_like_pct() for p in selected_posts) if r is not None]
    avg_save = round(sum(save_ratios) / len(save_ratios), 1) if save_ratios else 0.0

    is_carousel = media_types == ["photo_carousel"]
    format_label = "9:16 Dark-Mode Infographic Photo Carousel" if is_carousel else "9:16 Faceless Case-Study Breakdown Video"
    bottom_guard = int(SAFE_ZONE_MIN_BOTTOM_CAROUSEL_PCT if is_carousel else SAFE_ZONE_MIN_BOTTOM_VIDEO_PCT)

    description = (
        f"Use this skill whenever the user asks to create, script, storyboard, design, or audit a "
        f"{format_label} inspired by {', '.join(creators)} ({case.ecosystem_theme}) with high Save/Like "
        f"architecture ({avg_save}% observed benchmark), strict TikTok Safe Zone, and native conversion funnel."
    )

    # 1. SKILL.md
    skill_lines = [
        "---",
        f"name: {skill_name}",
        "description: >-",
        f"  {description}",
        "---",
        "",
        f"# {skill_name} — Playbook Sản xuất Chuẩn Hóa",
        "",
        f"Skill được tổng hợp tự động bởi `tiktok_analyzer_bot` từ dữ liệu quan sát thực tế của **{', '.join(creators)}** "
        f"(case `{case.case_slug}`, Save/Like trung bình **`{avg_save}%`** trên `{len(selected_posts)}` bài mẫu).",
        "",
        "> **Tài liệu tham chiếu (Progressive Disclosure):**",
        "> - Quy chuẩn hình ảnh, màu sắc, bố cục & Safe Zone: [visual-and-production-spec.md](./references/visual-and-production-spec.md)",
        "> - Khung kịch bản beat-by-beat, mẫu Hook & Phễu tương tác: [script-and-hook-blueprints.md](./references/script-and-hook-blueprints.md)",
        "> - Bộ quy tắc nền toàn dự án: [tiktok-content-rules.md](../../rules/tiktok-content-rules.md)",
        "",
        "## Quy trình Sản xuất 6 Bước",
        "",
        "1. **Chốt Chủ đề & Bằng chứng Thực tế:** Xác định rõ đối tượng phân tích (kênh YouTube/case study có số liệu thật hoặc công cụ/repo AI mã nguồn mở cụ thể) và mục tiêu phễu (`TOFU` kéo Save/Reach + `BOFU` kéo DM/Comment).",
        "2. **Thiết kế Hook 0–3s / Slide 1 (0 ma sát):** Kết hợp bằng chứng thị giác trực quan (số view thật / lưới thumbnail mẫu) + tiêu đề ngắn tương phản cao.",
        f"3. **Dựng Khung dọc `1080×1920` chuẩn Safe Zone:** Tuân thủ đúng bảng màu & phân vùng tại [visual-and-production-spec.md](./references/visual-and-production-spec.md); chừa phải `>= {int(SAFE_ZONE_MIN_RIGHT_PCT)}%` và đáy `>= {bottom_guard}%` để không bị che bởi UI TikTok.",
        "4. **Triển khai Nhịp Kịch bản / Slide theo Công thức Đã Kiểm chứng:** Mở [script-and-hook-blueprints.md](./references/script-and-hook-blueprints.md) để điền đúng từng beat/slide kèm chứng cứ định lượng.",
        "5. **Cài Phễu Chuyển đổi Bản địa TikTok & 4–5 Hashtag Sạch:** Thiết kế khảo sát 1 chữ số (`Comment số 1/2/3/4`) hoặc end-card/slide chốt kéo bình luận từ khóa/DM; dùng đúng **4–5 hashtag ngách sạch** (không dính liền tag, không dùng `#xuhuong`, `#viral`, `#hottiktok`).",
        "6. **Cổng Kiểm duyệt Rubric 100 Điểm:** Chỉ xuất bản khi đạt **`>= 80/100`** và **`0` lỗi tử huyệt**.",
        "",
        "## Rubric Kiểm duyệt 100 Điểm (Bắt buộc `>= 80/100`)",
        "",
        "| Tiêu chí | Điểm | Chuẩn đạt tối đa |",
        "|---|---:|---|",
        "| 1. Sức mạnh Bằng chứng & Hook 0–3s / Slide 1 | 25 đ | Có số liệu/sản phẩm thật rõ ngay khung đầu, hiểu trong 1–2s dù tắt tiếng. |",
        "| 2. Bố cục Thị giác, Bảng màu & Safe Zone | 25 đ | Đúng khung dọc `1080×1920`, tương phản cao, 0 chữ/thẻ bị đè bởi UI đáy hoặc cột nút phải. |",
        "| 3. Mật độ Giá trị & Cấu trúc Kịch bản/Slide | 20 đ | Mạch câu chuyện logic (Hook → Chứng cứ → Quy luật/So sánh → Hành động), cô đọng không lan man. |",
        "| 4. Động cơ Save, Comment & Phễu DM | 20 đ | Có yếu tố đáng lưu (công thức/tên repo/ma trận) + lời kêu gọi tương tác siêu ít ma sát. |",
        "| 5. Vệ sinh Caption, Hashtag & Bản địa TikTok | 10 đ | Đúng 4–5 hashtag ngách sạch có dấu cách chuẩn, 0 CTA YouTube lọt sang TikTok. |",
    ]

    # 2. visual-and-production-spec.md
    visual_lines = [
        f"# Quy chuẩn Hình ảnh & Kỹ thuật Sản xuất (`{skill_name}`)",
        "",
        f"- **Định dạng:** `{', '.join(media_types)}` · Khung hình `1080×1920` (`9:16`)",
        f"- **Safe Zone bắt buộc:** Chừa phải `>= {int(SAFE_ZONE_MIN_RIGHT_PCT)}%`, chừa đáy `>= {bottom_guard}%`.",
    ]
    if not is_carousel:
        visual_lines.append(
            f"- **Giọng đọc chuẩn dự án:** `{LOCKED_TTS_PROVIDER}` · `{LOCKED_TTS_VOICE}` (`{LOCKED_TTS_RATE}` — Nam miền Nam)."
        )
    visual_lines.append("")
    for p in selected_posts:
        if not p.production:
            continue
        visual_lines.append(f"## Mẫu tham chiếu `{p.author_handle}` (`{p.post_id}`)")
        visual_lines.append(f"- **Nền:** {p.production.background_style}")
        visual_lines.append(f"- **Bảng màu:** {', '.join(p.production.color_palette)}")
        visual_lines.append(f"- **Typography:** {p.production.typography}")
        visual_lines.append("- **Phân vùng bố cục:**")
        for z in p.production.layout_zones:
            visual_lines.append(f"  - {z}")
        if p.production.motion_and_pointers:
            visual_lines.append("- **Hiệu ứng & Con trỏ:**")
            for m in p.production.motion_and_pointers:
                visual_lines.append(f"  - {m}")
        visual_lines.append(f"- **Âm thanh:** {p.production.audio_design}")
        visual_lines.append(f"- **Tự động hóa:** {p.production.automation_pipeline}")
        if p.production.safe_zone_issues:
            visual_lines.append("- **Lỗi Safe Zone trên bản gốc CẦN SỬA:**")
            for issue in p.production.safe_zone_issues:
                visual_lines.append(f"  - {issue}")
        visual_lines.append("")

    # 3. script-and-hook-blueprints.md
    script_lines = [
        f"# Khung Kịch bản, Mẫu Hook & Phễu Chuyển đổi (`{skill_name}`)",
        "",
    ]
    for p in selected_posts:
        script_lines.append(f"## Case Study `{p.author_handle}` (`{p.post_id}` · Save/Like `{p.save_to_like_pct()}%`)")
        if p.content:
            script_lines.append(f"- **Kiểu mạch truyện:** {p.content.story_arc_type}")
            script_lines.append(f"- **Hook Visual:** {p.content.hook_visual}")
            script_lines.append(f"- **Hook Text:** {p.content.hook_text}")
            script_lines.append(f"- **Hook Audio/Verbal:** {p.content.hook_verbal_or_audio}")
        if p.mechanism:
            script_lines.append(f"- **Phễu chuyển đổi:** {p.mechanism.conversion_funnel}")
        script_lines.append("")
        script_lines.append("| Mốc / Slide | Vai trò | Chữ trên màn hình | Cơ chế |")
        script_lines.append("|---|---|---|---|")
        for b in p.beats:
            script_lines.append(
                f"| `{b.position}` | {b.role} | {' / '.join(b.burnt_in_text) or '—'} | {b.mechanics} |"
            )
        script_lines.append("")

    refs_dir.mkdir(parents=True, exist_ok=True)
    skill_md_path.write_text("\n".join(skill_lines).strip() + "\n", encoding="utf-8")
    visual_ref_path.write_text("\n".join(visual_lines).strip() + "\n", encoding="utf-8")
    script_ref_path.write_text("\n".join(script_lines).strip() + "\n", encoding="utf-8")

    return {
        "skill_md": skill_md_path,
        "visual_spec": visual_ref_path,
        "script_blueprints": script_ref_path,
    }
