from __future__ import annotations

from datetime import datetime
import re
import unicodedata

from tiktok_trend_radar_bot.schemas import (
    DailyRadarReport,
    ScoredTrend,
    TikTokVerificationEntry,
    UpgradeAxis,
    UpgradeBlueprint,
)


def _slugify(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text.replace("đ", "d").replace("Đ", "D"))
    ascii_text = decomposed.encode("ascii", "ignore").decode("ascii")
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "_", ascii_text.lower()).strip("_")
    return cleaned[:48] or "trend_upgrade"


def build_upgrade_blueprint(
    scored: ScoredTrend,
    verification: TikTokVerificationEntry | None = None,
) -> UpgradeBlueprint:
    """
    Layer 3 Engine: Convert a high-scoring viral AI opportunity + optional Layer 2 TikTok verification
    into a concrete 5-Axis "Beat-the-Original" Upgrade Blueprint tailored to existing local studios.
    """
    item = scored.item
    weaknesses = list(verification.original_weaknesses) if verification else []
    pain_points = list(verification.audience_pain_points) if verification else []
    saturation = verification.vn_saturation_level if verification else "unknown"

    hook_gap = (
        weaknesses[0]
        if weaknesses
        else "Bản gốc thường mất 2–3 giây đầu để nhập đề hoặc thiếu chữ neo/mỏ neo thị giác cho người tắt tiếng."
    )
    visual_gap = (
        weaknesses[1]
        if len(weaknesses) > 1
        else "Dễ biến dạng nhân vật/bối cảnh giữa các cảnh hoặc bị đè Safe Zone TikTok (mép phải 18%, đáy 25%)."
    )
    story_gap = (
        pain_points[0]
        if pain_points
        else "Bản gốc thường là clip AI ngắn cụt 8–10s thiếu cú ngoặt (Twist) hoặc chưa bản địa hóa đúng ngữ cảnh Việt Nam."
    )

    if scored.archetype == "miniature_asmr_timelapse":
        hook_upgrades = [
            "0.0–1.5s: Mở ngay khung cảnh đổ nát/trống trơn đối lập mạnh với công trình cuối (Before vs After flash 0.4s).",
            "Khóa góc máy tĩnh 45° + 2–3 mỏ neo vật lý cố định (cây nhỏ, tảng đá, dòng suối) để khung hình siêu mượt không rung.",
            "Âm thanh ASMR thuần (gõ gạch, đổ nước, cát rơi) ngay frame đầu — tuyệt đối không chèn nhạc nền át tiếng.",
        ]
        studio_cmd = (
            "Dùng skill `.agents/skills/ai-miniature-construction-asmr/SKILL.md` + Google Flow Ultra "
            "(Nano Banana 3.0 keyframe + Omni 1.2 Flash 720p 10s / Veo 3.1 - Lite 8s, nối Start/End Frame)."
        )
        poll_ideas = [
            "Tập sau bạn muốn mình xây (1) Nhà gỗ bên suối hay (2) Hầm trú ẩn dưới lòng đất? Comment số 1 hoặc 2!",
            "Đoạn nào nghe đã tai nhất: (1) Đổ bê tông hay (2) Xếp gạch ngói? Chấm điểm 1–10 nhé!",
        ]
    elif scored.archetype == "stickman_what_if_story":
        hook_upgrades = [
            "0.0–2.5s: Đập thẳng con số/giới hạn sốc ('10x phản xạ', '72 giờ phòng trắng', '1 triệu/bước') + Cover Poster 0.20s.",
            "Chèn 0.42s khoảng lặng tuyệt đối ngay trước cú Twist ở cảnh 5 (1.45x payoff) để đẩy tỷ lệ xem hết.",
            "Khóa giọng Nam miền Nam `vi-VN-NamMinhNeural` (+14%) + chuyển động 60 FPS mượt (Skia HTML5 Canvas).",
        ]
        studio_cmd = (
            "Dùng `stickman_video_bot/cli.py` hoặc `stickman_motion_bot/cli.py` (`--engine canvas --fps 60 --ratio 9:16`)."
        )
        poll_ideas = [
            "Nếu là bạn, bạn chọn (1) Nhận năng lực nhưng mất ký ức hay (2) Từ chối? Bình luận nhiều like nhất làm ngay Phần 2!",
            "Bạn nghĩ nhân vật chính sống sót nổi qua giờ thứ 72 không? (1) Có hay (2) Không?",
        ]
    elif scored.archetype == "ai_daily_life_family":
        hook_upgrades = [
            "0.0–2.0s: Vào thẳng tình huống đời thường VN gây sốc nhẹ hoặc cười ngay câu thoại đầu tiên, khung hình 9:16 sạch 0 chữ banner.",
            "Khóa nhất quán khuôn mặt + trang phục bằng bộ ảnh tham chiếu `Nano Banana 3.0` trước khi gen video.",
            "Cài một tình tiết 'đời quá thật' khiến người xem muốn tag vợ/chồng/bạn thân vào xác nhận.",
        ]
        studio_cmd = (
            "Dùng skill `.agents/skills/ai-daily-life-family-video/SKILL.md` + Tool Google Flow `Daily Life AI Studio (Auto-Gen)`."
        )
        poll_ideas = [
            "Nhà bạn có ai y hệt cảnh này không? (1) Y chang luôn hay (2) Nhà mình còn căng hơn!",
            "Theo bạn pha này ai đúng: (1) Vợ đúng 100% hay (2) Chồng bị oan?",
        ]
    elif scored.archetype == "ai_tool_workflow_carousel":
        hook_upgrades = [
            "Slide 1 / 0–3s: Hook 3 lợi ích xóa rào cản ('Miễn phí · Không cần quay · Làm trong 5 phút') + ảnh thành phẩm thật.",
            "Slide 2 / giây 10: Lộ thẳng tên Model/Repo cụ thể để tạo 'Save-Trap' (mục tiêu Save/Like >= 45–70%).",
            "Khóa cứng vùng an toàn đáy `y <= 78%` (chừa đáy >= 22%) để chữ không bao giờ bị che trên TikTok.",
        ]
        studio_cmd = (
            "Dùng `.agents/skills/ai-tool-dark-carousel-deck/SKILL.md` (6-slide Photo Mode) hoặc `custom_video_bot` (Template E/F)."
        )
        poll_ideas = [
            "Bạn muốn mình làm hướng dẫn chi tiết cách cài miễn phí trên máy cá nhân không? Comment '1' hoặc 'Quan tâm' nhé!",
            "Bạn đang dùng (1) Veo 3.1 / Google Flow hay (2) Kling / Wan? So kèo ngay bên dưới!",
        ]
    else:
        hook_upgrades = [
            "0.0–3.0s: Banner 2 tầng Trắng/Đỏ rõ lợi ích hoặc khung hình tương phản cao ngay giây 0 — không rào đón chào hỏi.",
            "Bắt buộc có 1 cú Pattern Interrupt trước mốc 45% thời lượng (đổi góc nhìn, thẻ Split VS, hoặc Red Flash).",
            "Bản địa hóa sang ngữ cảnh & tâm lý khán giả VN (hoặc tiếng Anh siêu ngắn 10–12 từ/câu cho View Ngoại).",
        ]
        studio_cmd = (
            "Đẩy link mẫu vào `Bot_tiktok_format_deep_analyzer` (`tiktok_analyzer_bot/cli.py`) để rút Skill riêng rồi dựng bằng `custom_video_bot` hoặc Google Flow Ultra."
        )
        poll_ideas = [
            "Bạn chọn phương án (1) ... hay (2) ...? Comment số bạn chọn để mình làm tiếp Phần 2!",
            "Chi tiết nào khiến bạn bất ngờ nhất trong clip? Ghi lại mốc giây bên dưới nhé!",
        ]

    axes = [
        UpgradeAxis(
            axis="1. Siết Hook 0–3s (Chặn lướt ngay cả khi tắt tiếng)",
            original_gap=hook_gap,
            better_version_plan=hook_upgrades[0],
        ),
        UpgradeAxis(
            axis="2. Nâng cấp Hình ảnh, Khóa DNA & Safe Zone",
            original_gap=visual_gap,
            better_version_plan=(
                f"{hook_upgrades[1]} Giữ sạch vùng an toàn TikTok (mép phải >= 18%, đáy >= 25%), độ phân giải chuẩn 9:16."
            ),
        ),
        UpgradeAxis(
            axis="3. Kịch bản, Twist & Bản địa hóa Chống trùng lặp",
            original_gap=story_gap,
            better_version_plan=(
                "Không copy nguyên bản: đổi bối cảnh/nhân vật sang ngữ cảnh mới, thêm Pattern Interrupt trước mốc 45% và cài 1 cú Twist ở 20% cuối."
            ),
        ),
        UpgradeAxis(
            axis="4. Âm thanh & Nhịp dựng (-14 LUFS)",
            original_gap="Bản gốc thường âm lượng không đều, nhạc nền át thoại/ASMR hoặc nhịp nghỉ chậm gây tụt retention.",
            better_version_plan=(
                "Chuẩn hóa âm lượng -14 LUFS; nếu có thuyết minh dùng giọng Nam miền Nam `vi-VN-NamMinhNeural` (+14%) hoặc giữ ASMR thuần sắc nét."
            ),
        ),
        UpgradeAxis(
            axis="5. Khai thác Comment gốc thành Phễu Tương tác",
            original_gap=(
                f"Khán giả gốc đang quan tâm: {'; '.join(pain_points[:2])}"
                if pain_points
                else "Bản gốc kết cụt, bỏ lỡ đòn bẩy kéo Comment/Save tự nhiên ở 3 giây cuối."
            ),
            better_version_plan=f"Cài CTA cụ thể 1 chạm: {poll_ideas[0]} + dùng đúng 4–5 hashtag ngách sạch (cấm #xuhuong/#viral/#fyp).",
        ),
    ]

    return UpgradeBlueprint(
        slug=_slugify(item.title),
        generated_at=datetime.now().strftime("%Y-%m-%d %H:%M"),
        source_title=item.title,
        source_url=item.url,
        source_platform=item.source,
        archetype=scored.archetype,
        archetype_label=scored.archetype_label,
        recommended_studio=scored.recommended_studio,
        recommended_skill=scored.recommended_skill,
        trend_score=scored.score.total_score,
        vn_saturation_level=saturation,
        hook_0_3s_upgrades=hook_upgrades,
        upgrade_matrix_5_axes=axes,
        comment_poll_ideas=poll_ideas,
        next_production_commands=[
            studio_cmd,
            "Kiểm duyệt QA Gate đạt Rubric >= 80/100 và kiểm tra ảnh khung hình Safe Zone trước khi đăng.",
        ],
        rubric_checklist=[
            "[ ] Hook 0–3s hiểu ngay dù tắt tiếng, không có đoạn dạo đầu thừa",
            "[ ] Khác biệt >= 60% bối cảnh/nhân vật/cốt truyện so với bản gốc (tuyệt đối không reup)",
            "[ ] Có ít nhất 1 Pattern Interrupt trước mốc 45% và 1 Twist/Payoff rõ rệt",
            "[ ] Sạch Safe Zone TikTok (phải >= 18%, đáy >= 25%), âm thanh -14 LUFS",
            "[ ] Có Poll/CTA cụ thể (1) vs (2) và đúng 4–5 hashtag ngách sạch",
        ],
    )


def render_daily_radar_markdown(report: DailyRadarReport) -> str:
    lines: list[str] = [
        f"# Daily AI Viral Trend Radar — {report.run_date} (`$0` Free Combo)",
        "",
        f"> **Thời điểm quét:** `{report.generated_at}` · **Tổng mục thô:** `{report.total_raw_items}` · **Đã lọc nhiễu:** `{report.total_filtered_noise}` · **Top cơ hội:** `{len(report.top_opportunities)}`",
        "",
        "## 1. Trạng thái Nguồn Dữ liệu Miễn phí (Lớp 1 & Lớp 2)",
        "",
        "| Nguồn | Trạng thái |",
        "|---|---|",
    ]
    for src, st in report.source_status.items():
        lines.append(f"| `{src}` | {st} |")

    lines.extend(["", "## 2. Phân bổ Cụm Định dạng AI Đang Nổi", ""])
    if report.archetype_clusters:
        lines.append("| Nhóm định dạng (Archetype) | Số cơ hội lọt Top |")
        lines.append("|---|---:|")
        for arch, cnt in sorted(report.archetype_clusters.items(), key=lambda kv: kv[1], reverse=True):
            lines.append(f"| `{arch}` | **{cnt}** |")
    else:
        lines.append("_Chưa có cụm định dạng nào lọt ngưỡng._")

    lines.extend(
        [
            "",
            "## 3. Top Cơ hội AI Viral Đáng Làm Phiên bản Tốt Hơn",
            "",
            "| # | Điểm | Nguồn | Tiêu đề & Kênh | Chỉ số nổi bật | Xưởng dựng khớp sẵn |",
            "|---:|---:|---|---|---|---|",
        ]
    )

    for idx, entry in enumerate(report.top_opportunities[:15], start=1):
        it = entry.item
        sc = entry.score
        metrics: list[str] = []
        if it.views is not None:
            metrics.append(f"{it.views:,} views")
        if sc.breakout_ratio is not None:
            metrics.append(f"Breakout `{sc.breakout_ratio:.1f}x`")
        if sc.outlier_ratio is not None:
            metrics.append(f"Outlier `{sc.outlier_ratio:.2f}x`")
        if sc.views_per_hour is not None:
            metrics.append(f"`{sc.views_per_hour:,.0f}` v/h")
        if sc.save_to_like_pct is not None:
            metrics.append(f"Save/Like `{sc.save_to_like_pct:.1f}%`")
        metric_str = " · ".join(metrics) if metrics else "—"
        title_clean = it.title.replace("|", "-")
        author_label = it.author_handle or it.author_name or "unknown"
        lines.append(
            f"| {idx} | **{sc.total_score:.1f}** | `{it.source}` | [{title_clean}]({it.url}) (`{author_label}`) | {metric_str} | {entry.archetype_label} |"
        )

    if report.tiktok_verifications:
        lines.extend(["", "## 4. Kết quả Kiểm chứng Lớp 2 trên TikTok (Quan sát Trực tiếp)", ""])
        for v in report.tiktok_verifications:
            lines.append(f"### `{v.format_slug}` — {v.format_title}")
            lines.append(f"- **Độ bão hòa tại VN:** `{v.vn_saturation_level}` · **Truy vấn/Link:** {v.tiktok_query_or_url}")
            if v.trending_hashtags:
                lines.append(f"- **Hashtags nổi bật:** {', '.join(v.trending_hashtags)}")
            if v.trending_sounds:
                lines.append(f"- **Âm thanh nổi bật:** {', '.join(v.trending_sounds)}")
            if v.original_weaknesses:
                lines.append(f"- **Lỗ hổng bản gốc:** {' | '.join(v.original_weaknesses)}")
            if v.audience_pain_points:
                lines.append(f"- **Nhu cầu khán giả từ Comment:** {' | '.join(v.audience_pain_points)}")
            if v.notes:
                lines.append(f"- **Ghi chú:** {v.notes}")
            lines.append("")

    if report.early_news_and_tech_signals:
        lines.extend(["", "## 5. Tín hiệu Cảnh báo Sớm (Model AI & Tin xu hướng — Google News / HN)", ""])
        for sig in report.early_news_and_tech_signals[:10]:
            extra = f" ({sig.likes} pts, {sig.comments} cmts)" if sig.source == "hackernews_api" else ""
            lines.append(f"- [`{sig.source}` · `{sig.market}`] [{sig.title}]({sig.url}){extra}")

    if report.macro_google_trends:
        lines.extend(["", "## 6. Bối cảnh Tìm kiếm Vĩ mô (Google Trends RSS — Tham khảo Bắt Trend VN/US)", ""])
        for geo, topics in report.macro_google_trends.items():
            top_names = [f"{t['topic']} ({t['traffic']})" if t.get("traffic") else t["topic"] for t in topics[:8]]
            lines.append(f"- **{geo}:** " + " · ".join(top_names))

    lines.append("")
    return "\n".join(lines)


def render_upgrade_blueprint_markdown(bp: UpgradeBlueprint) -> str:
    lines: list[str] = [
        f"# Bản Thiết kế Nâng cấp 5 Trục (Beat-the-Original): {bp.source_title}",
        "",
        f"> **Slug:** `{bp.slug}` · **Ngày tạo:** `{bp.generated_at}` · **Điểm Radar:** **`{bp.trend_score:.1f}/100`** · **Độ bão hòa VN:** `{bp.vn_saturation_level}`",
        f"> **Nguồn gốc:** [{bp.source_url}]({bp.source_url}) (`{bp.source_platform}`)",
        f"> **Nhóm định dạng:** `{bp.archetype}` ({bp.archetype_label})",
        f"> **Xưởng sản xuất khớp sẵn:** {bp.recommended_studio}",
        f"> **Skill liên kết:** `{bp.recommended_skill}`",
        "",
        "## 1. Ma trận Nâng cấp 5 Trục (Vì sao bản của mình sẽ tốt hơn bản gốc)",
        "",
        "| Trục nâng cấp | Lỗ hổng của bản gốc | Phương án làm bản tốt hơn |",
        "|---|---|---|",
    ]
    for ax in bp.upgrade_matrix_5_axes:
        lines.append(f"| **{ax.axis}** | {ax.original_gap} | {ax.better_version_plan} |")

    lines.extend(["", "## 2. Gợi ý 3 Đòn bẩy Hook 0–3s & Thực thi", ""])
    for h in bp.hook_0_3s_upgrades:
        lines.append(f"- {h}")

    lines.extend(["", "## 3. Mẫu Poll / CTA Bình luận Kéo Tương tác", ""])
    for p in bp.comment_poll_ideas:
        lines.append(f"- {p}")

    lines.extend(["", "## 4. Bước Sản xuất Tiếp theo trong Hệ sinh thái Dự án", ""])
    for step in bp.next_production_commands:
        lines.append(f"1. {step}")

    lines.extend(["", "## 5. Checklist Chống Trùng lặp & QA Gate (`>= 80/100`)", ""])
    for ck in bp.rubric_checklist:
        lines.append(f"- {ck}")

    if bp.archetype in ("stickman_what_if_story", "faceless_explainer_3d_2d", "pov_history_cinema_ai"):
        lines.extend(
            [
                "",
                "## 6. Chuẩn Bổ sung Nếu Triển khai Video Dài YouTube `16:9` (Playbook `@anongvn`)",
                "",
                "- **30 giây đầu chuẩn `21` đối thủ triệu view:** Có chữ neo ngay giây `0`, tối đa `1` lần đổi hình giây `0–10` và `4` lần giây `10–30`, vào thẳng giọng (không dạo nhạc trước), hình hiện đúng con số/đồ vật vừa nói, không ghép ảnh nhỏ trên nền mờ.",
                "- **Ăn cột đề xuất bên phải & SEO:** Giữ độ giống tiêu đề `Jaccard 0.20–0.50` với video thắng trong cùng thị trường và luôn tải kèm file `.srt` khi đăng YouTube.",
                "- **Thang 3 Cấp & Kỷ luật cắt lỗ:** `Cấp 0 > 500 imp` (`10` clip chưa qua → đổi mail) → `Cấp 1 >= 100 sub` (`7/10` clip cùng 1 tiểu tuyến bé; `10` clip chưa qua → đổi tuyến) → `Cấp 2: 1.000 sub + 4.000 giờ` (cổng dừng cứng video `#20` nếu chưa có clip `> 50K` view; chắc 1 kênh BKT trước khi nhân bản).",
            ]
        )

    lines.append("")
    return "\n".join(lines)
