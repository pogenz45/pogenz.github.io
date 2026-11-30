from __future__ import annotations

import re

from custom_video_bot.auditor import audit_custom_script_rubric
from custom_video_bot.config import BANNED_HASHTAGS, TEMPLATE_LABELS
from custom_video_bot.schemas import CustomBeatInput, CustomVideoBrief
from emulator_bot.schemas import RubricAudit, StoryboardBeat, VideoScript


def _sanitize_hashtag(tag: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_]", "", tag.lstrip("#").lower())


def _normalize_hashtags(brief: CustomVideoBrief) -> list[str]:
    clean: list[str] = []
    seen: set[str] = set()
    for raw in brief.hashtags:
        t = _sanitize_hashtag(raw)
        if t and t not in BANNED_HASHTAGS and t not in seen:
            clean.append(t)
            seen.add(t)

    # Bổ sung fallback sạch đúng ngách nếu user truyền thiếu dưới 4 thẻ
    defaults = [_sanitize_hashtag(brief.niche), "videongan", "chiasekienthuc", "meohay", "kienthucthucchien"]
    for d in defaults:
        if len(clean) >= 4:
            break
        if d and d not in BANNED_HASHTAGS and d not in seen:
            clean.append(d)
            seen.add(d)
    return clean[:5]


def _default_beats_from_brief(brief: CustomVideoBrief) -> list[CustomBeatInput]:
    """Tự động dựng khung 5 beat đạt chuẩn Bot Content nếu user chỉ truyền topic + key_points."""
    pts = [p.strip() for p in brief.key_points if p.strip()] or [
        f"Điểm quan trọng nhất về {brief.topic}",
        "Sai lầm phổ biến khiến đa số làm mãi không hiệu quả",
        "Cách áp dụng thực tế cho kết quả rõ rệt ngay hôm nay",
    ]
    comps = [c.strip() for c in brief.comparison_pairs if c.strip()] or [
        f"Cách làm cũ -> Tốn thời gian, dễ bỏ cuộc",
        f"Cách làm mới -> {pts[0][:48]}",
        f"Tối ưu điểm yếu -> {(pts[1] if len(pts) > 1 else pts[0])[:48]}",
        f"Kết quả thực tế -> Rõ ràng, dễ kiểm chứng",
    ]
    steps = [s.strip() for s in brief.action_steps if s.strip()] or [
        f"1. Xác định rõ mục tiêu với {brief.topic[:42]}",
        f"2. Áp dụng ngay: {pts[0][:46]}",
        "3. Đo kết quả thực tế và tối ưu sau 24 giờ đầu",
    ]
    keyword = brief.keyword_comment_prompt.strip() or brief.topic.split()[0]

    grid_items = [f"{p[:36]}|Điểm cốt lõi #{i + 1}" for i, p in enumerate(pts[:6])]
    while len(grid_items) < 4:
        grid_items.append(f"Mẹo thực chiến #{len(grid_items) + 1}|Áp dụng ngay")

    return [
        CustomBeatInput(
            label="00:00-00:08 · Hook 3 Lớp",
            card_style="hook_release",
            banner_top=brief.hook_top_pill,
            banner_bottom=brief.hook_bottom_pill,
            show_banner=True,
            card_title=brief.topic[:48],
            card_subtitle=f"{brief.niche} · {brief.funnel}",
            callout_badge="ĐIỂM MẤU CHỐT",
            bullets=[f"• {p[:72]}" for p in pts[:4]],
            highlight_index=0,
            red_flash=False,
            narration=(
                f"{brief.hook_top_pill}: {brief.hook_bottom_pill}. "
                f"Nếu bạn đang quan tâm tới {brief.topic}, đừng bỏ qua chi tiết đầu tiên này."
            ),
            sfx_cue="whoosh_pop",
        ),
        CustomBeatInput(
            label="00:08-00:22 · So sánh Sai / Đúng",
            card_style="comparison",
            banner_top=brief.hook_top_pill,
            banner_bottom="Khác biệt tạo ra kết quả vượt trội",
            show_banner=True,
            card_title="CÁCH CŨ  VS  CÁCH MỚI",
            card_subtitle="Nhìn nhanh để tránh mất công làm sai ngay từ đầu",
            callout_badge="SO SÁNH THỰC TẾ",
            bullets=comps[:4],
            highlight_index=1,
            red_flash=False,
            narration=(
                f"Đa số mọi người vướng cùng một lỗi khi tiếp cận {brief.topic}. "
                f"Thay vì làm theo thói quen cũ, bạn chỉ cần đổi sang cách mới này để thấy sự khác biệt ngay lập tức."
            ),
            sfx_cue="chime_soft",
        ),
        CustomBeatInput(
            label="00:22-00:36 · Pattern Interrupt (Checklist Chi tiết)",
            card_style="game_grid",
            banner_top="TÓM TẮT CỐT LÕI",
            banner_bottom="Lưu ngay bảng này để áp dụng không bị sót",
            show_banner=True,
            card_title="BẢNG CHECKLIST THỰC CHIẾN",
            card_subtitle=brief.topic[:54],
            callout_badge="LƯU LẠI NGAY",
            bullets=grid_items[:6],
            highlight_index=0,
            red_flash=True,
            narration=(
                "Hãy dừng lại nhìn kỹ bảng tóm tắt này. "
                f"Điểm quan trọng nhất là {pts[0]}. "
                f"Kết hợp thêm {pts[1] if len(pts) > 1 else 'sự kiên trì đo lường'} thì hiệu quả tăng lên rõ rệt."
            ),
            sfx_cue="flash_hit",
        ),
        CustomBeatInput(
            label="00:36-00:48 · Hướng dẫn 3 Bước",
            card_style="steps_guide",
            banner_top="3 BƯỚC LÀM NGAY",
            banner_bottom="Làm đúng thứ tự để không bị sai thao tác",
            show_banner=True,
            card_title="QUY TRÌNH ÁP DỤNG NHANH",
            card_subtitle=brief.source_label[:54],
            callout_badge="LÀM THEO 3 BƯỚC",
            bullets=steps[:4],
            highlight_index=1,
            red_flash=False,
            narration=(
                "Để bắt tay làm ngay hôm nay, bạn chỉ cần đi đúng ba bước gọn trên màn hình. "
                "Nhớ kiểm tra kỹ bước số hai vì đây là chỗ nhiều người hay bỏ sót nhất."
            ),
            sfx_cue="step_tick",
        ),
        CustomBeatInput(
            label="00:48-00:56 · Comment Loop & CTA",
            card_style="comment_cta",
            banner_top="",
            banner_bottom="",
            show_banner=False,
            card_title="BẠN ĐÃ THỬ CÁCH NÀY CHƯA?",
            card_subtitle=f"Lưu video lại để xem lại khi cần về {brief.topic[:32]}",
            callout_badge=f"BÌNH LUẬN {keyword.upper()[:18]}",
            bullets=[
                f"Bạn đang vướng ở bước nào với {brief.topic[:28]}?",
                f"Bình luận '{keyword}' bên dưới nhé!",
                "Mình sẽ chọn câu hỏi nhiều tim nhất làm video tiếp theo.",
            ],
            highlight_index=0,
            red_flash=False,
            narration=(
                f"Bạn đã thử áp dụng cách này cho {brief.topic} chưa? "
                f"Bình luận {keyword} hoặc câu hỏi của bạn bên dưới để mình làm phần tiếp theo nhé!"
            ),
            sfx_cue="cta_pop",
        ),
    ]


def build_video_script_from_brief(brief: CustomVideoBrief) -> VideoScript:
    """Chuyển đổi CustomVideoBrief thành VideoScript tương thích 100% với Remotion v4 / Pillow renderer + chấm Rubric."""
    raw_beats = brief.beats if brief.beats else _default_beats_from_brief(brief)
    beats: list[StoryboardBeat] = []
    for idx, b in enumerate(raw_beats, start=1):
        beats.append(
            StoryboardBeat(
                beat_index=idx,
                label=b.label or f"Beat {idx}",
                card_style=b.card_style,
                banner_top=b.banner_top,
                banner_bottom=b.banner_bottom,
                show_banner=b.show_banner,
                card_title=b.card_title,
                card_subtitle=b.card_subtitle,
                callout_badge=b.callout_badge,
                bullets=list(b.bullets),
                highlight_index=b.highlight_index,
                red_flash=b.red_flash,
                narration=b.narration.strip(),
                sfx_cue=b.sfx_cue,
                editorial=dict(b.editorial),
            )
        )

    hashtags = _normalize_hashtags(brief)
    keyword = brief.keyword_comment_prompt.strip() or brief.topic.split()[0]

    yt_title = (brief.youtube_title.strip() or f"{brief.hook_top_pill}: {brief.hook_bottom_pill} #shorts")[:100]
    tt_caption = brief.tiktok_caption.strip() or f"{brief.hook_bottom_pill} — bình luận {keyword} nhé!"
    yt_desc = brief.youtube_description.strip() or (
        f"{brief.topic}\n"
        + (f"Nguồn tham khảo: {brief.source_url}\n" if brief.source_url else "")
        + "\n"
        + " ".join(f"#{h}" for h in hashtags)
    )

    seeding = list(brief.seeding_24h_plan) or [
        f"Trong 24h đầu: thả tim & trả lời toàn bộ bình luận gõ '{keyword}' hoặc hỏi chi tiết về {brief.topic}.",
        "Ghim 1 bình luận tóm tắt bước quan trọng nhất hoặc đặt câu hỏi gợi mở tranh luận nhẹ.",
        "Thu hoạch top 3 bình luận nhiều tim nhất để làm kịch bản video phần kế tiếp theo [R-09].",
    ]

    resolved_theme = (
        "editorial"
        if brief.visual_theme == "editorial"
        or brief.template == "F"
        or any(b.card_style.startswith("editorial_") for b in beats)
        else "classic"
    )

    draft = VideoScript(
        uid=f"custom:{brief.slug}",
        source_name=brief.topic,
        version=brief.funnel,
        source_url=brief.source_url or brief.source_label,
        funnel=brief.funnel,
        template_name=TEMPLATE_LABELS.get(brief.template, TEMPLATE_LABELS["A"]),
        hook_top_pill=brief.hook_top_pill,
        hook_bottom_pill=brief.hook_bottom_pill,
        youtube_title=yt_title,
        youtube_description=yt_desc,
        tiktok_caption=tt_caption,
        hashtags=hashtags,
        keyword_comment_prompt=keyword,
        seeding_24h_plan=seeding,
        beats=beats,
        rubric=RubricAudit(criteria=[], total_score=0, passed=False),
        visual_theme=resolved_theme,
        accent_color=brief.accent_color,
        topic_pill=brief.topic_pill or brief.hook_top_pill,
        topic_icon=brief.topic_icon,
        cover_poster=dict(brief.cover_poster),
    )
    draft.rubric = audit_custom_script_rubric(draft)
    return draft
