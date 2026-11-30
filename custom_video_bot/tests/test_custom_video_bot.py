from __future__ import annotations

import json
from pathlib import Path

from custom_video_bot.auditor import audit_custom_script_rubric
from custom_video_bot.builder import build_video_script_from_brief
from custom_video_bot.cli import main as cli_main
from custom_video_bot.schemas import CustomBeatInput, CustomVideoBrief


def test_quick_brief_builds_valid_tofu_script_passing_rubric() -> None:
    brief = CustomVideoBrief(
        slug="meo_tang_fps_winlator",
        topic="3 cài đặt tăng FPS Winlator trên Snapdragon",
        niche="Giả lập Android",
        channel_name="CREATOR STUDIO",
        funnel="TOFU",
        template="A",
        hook_top_pill="WINLATOR TĂNG FPS",
        hook_bottom_pill="3 cài đặt ẩn giúp mượt thêm 40% trên máy tầm trung!",
        key_points=[
            "Đổi Turnip driver bản mới nhất khớp dòng GPU Adreno",
            "Tắt các nhân CPU ảo thừa để giảm nóng và tụt xung",
            "Bật DXVK 2.x kết hợp độ phân giải 720p chuẩn màn dọc",
        ],
        hashtags=["winlator", "gialapandroid", "snapdragon", "gamemobile", "xuhuong"],
        keyword_comment_prompt="Winlator",
    )

    script = build_video_script_from_brief(brief)
    # Hashtag rác `#xuhuong` phải tự bị lọc bỏ, vẫn giữ đủ 4-5 thẻ sạch!
    assert "xuhuong" not in script.hashtags
    assert 4 <= len(script.hashtags) <= 5
    assert script.rubric.passed is True
    assert script.rubric.total_score >= 80
    assert script.rubric.fatal_errors == []


def test_auditor_catches_missing_pattern_interrupt_and_banned_hashtags() -> None:
    brief = CustomVideoBrief(
        slug="bad_video",
        topic="Test fail",
        hook_top_pill="TEST",
        hook_bottom_pill="Test fail rubric",
        beats=[
            CustomBeatInput(
                card_style="hook_release",
                banner_top="TEST",
                banner_bottom="Sub",
                card_title="Title",
                callout_badge="BADGE",
                bullets=["A", "B"],
                narration="Đây là câu mở đầu thử nghiệm rất nhanh cho người xem.",
            ),
            CustomBeatInput(
                card_style="steps_guide",
                banner_top="TEST",
                banner_bottom="Sub",
                card_title="Steps",
                bullets=["1", "2"],
                narration="Bước một làm thế này bước hai làm thế kia nhưng không có đổi cảnh nào cả.",
            ),
            CustomBeatInput(
                card_style="steps_guide",
                banner_top="TEST",
                banner_bottom="Sub",
                card_title="End",
                bullets=["3"],
                narration="Kết thúc luôn không có CTA bình luận nào hết.",
            ),
        ],
        keyword_comment_prompt="",
    )
    script = build_video_script_from_brief(brief)
    # Cố tình chèn hashtag cấm để kiểm tra auditor bắt lỗi [R-08]
    script.hashtags = ["viral", "xuhuong", "hot", "test"]
    script.keyword_comment_prompt = ""
    res = audit_custom_script_rubric(script)

    assert res.passed is False
    assert any("[R-04]" in e for e in res.fatal_errors)
    assert any("[R-06]" in e for e in res.fatal_errors)
    assert any("[R-08]" in e for e in res.fatal_errors)


def test_bofu_script_requires_chapter_banner_change() -> None:
    long_text = (
        "Khi xây kênh chuyên gia, sai lầm lớn nhất là cố chạy theo video giải trí đại chúng thay vì định vị rõ vấn đề của khách hàng mục tiêu. "
        "Bạn cần chia nội dung theo khung tư duy hai chiều rõ ràng để người xem tự soi thấy chính mình ngay trong năm giây đầu tiên. "
        "Nhiều chủ doanh nghiệp làm cả trăm video nhưng không có nổi một tin nhắn hỏi dịch vụ vì khán giả chỉ thấy vui chứ không thấy lý do phải tin tưởng và trả tiền cho bạn."
    )
    brief = CustomVideoBrief(
        slug="bofu_framework",
        topic="Khung tư duy 2x2 xây kênh ra khách",
        funnel="BOFU",
        template="D",
        hook_top_pill="KÊNH CHƯA RA KHÁCH?",
        hook_bottom_pill="Dùng khung tư duy 2x2 lọc đúng tệp khách trả tiền",
        beats=[
            CustomBeatInput(
                card_style="hook_release",
                banner_top="CHƯƠNG 1 · CHẨN ĐOÁN",
                banner_bottom="Tại sao nhiều view nhưng không có đơn?",
                card_title="NỖI ĐAU CHỦ DOANH NGHIỆP",
                callout_badge="CHƯƠNG 1/4",
                bullets=["View cao nhưng lệch tệp", "Chưa có khung chứng minh chuyên môn"],
                narration=long_text,
            ),
            CustomBeatInput(
                card_style="comparison",
                banner_top="CHƯƠNG 2 · MA TRẬN 2x2",
                banner_bottom="Phân tách nhóm xem giải trí vs nhóm sẵn sàng mua",
                card_title="TRỤC NÓI/LÀM & BIẾT/THÂN",
                callout_badge="CHƯƠNG 2/4",
                bullets=["Chỉ nói lý thuyết -> Khách lướt qua", "Cho thấy quy trình thật -> Khách inbox"],
                narration=long_text,
            ),
            CustomBeatInput(
                card_style="game_grid",
                banner_top="CHƯƠNG 3 · 4 NHÓM NỘI DUNG",
                banner_bottom="Chọn đúng vai trò để giữ uy tín chuyên gia",
                card_title="4 CỘT NỘI DUNG BOFU",
                callout_badge="CHƯƠNG 3/4",
                bullets=["Gỡ rối|Trả lời câu hỏi hóc búa", "Người thợ|Show quá trình làm thật", "Dẫn chuyện|Case study thật", "Trong cuộc|Minh bạch chi phí"],
                red_flash=True,
                narration=long_text,
            ),
            CustomBeatInput(
                card_style="comment_cta",
                show_banner=False,
                card_title="BẠN ĐANG Ở Ô NÀO TRONG MA TRẬN?",
                callout_badge="BÌNH LUẬN 2X2",
                bullets=["Bình luận '2X2' để nhận mẫu checklist!", "Lưu lại để kiểm tra kênh của bạn"],
                narration="Bạn đang thuộc nhóm nội dung nào trong bốn nhóm vừa rồi? Bình luận hai nhân hai bên dưới để mình gửi checklist chi tiết nhé!",
            ),
        ],
        hashtags=["xaykenh", "videomarketing", "chuyengia", "kinhdoanh"],
        keyword_comment_prompt="2X2",
    )
    script = build_video_script_from_brief(brief)
    assert script.rubric.passed is True
    assert script.rubric.total_score >= 90


def test_cli_init_brief_and_audit_roundtrip(tmp_path: Path) -> None:
    out_brief = tmp_path / "demo_brief.json"
    rc_init = cli_main(
        [
            "init-brief",
            "--slug",
            "demo_cli_test",
            "--topic",
            "Cách chọn điện thoại chơi giả lập mượt dưới 6 triệu",
            "--hook-top",
            "MÁY DƯỚI 6 TRIỆU",
            "--hook-bottom",
            "Chọn đúng chip này để chiến game giả lập 60 FPS!",
            "--out",
            str(out_brief),
        ]
    )
    assert rc_init == 0
    assert out_brief.exists()
    data = json.loads(out_brief.read_text(encoding="utf-8"))
    assert len(data["beats"]) == 5

    rc_audit = cli_main(["audit", str(out_brief)])
    assert rc_audit == 0


def test_editorial_template_f_demo_brief_passes_rubric_and_blocks_youtube_cta_bleed() -> None:
    demo_path = Path("training_data/custom_video_bot/examples/demo_editorial_port_decomp_recomp.json")
    brief = CustomVideoBrief.model_validate_json(demo_path.read_text(encoding="utf-8"))
    script = build_video_script_from_brief(brief)

    assert script.visual_theme == "editorial"
    assert script.topic_pill == "Port vs Decomp vs Recomp"
    assert script.cover_poster.get("ribbonText") == "PORT · DECOMP · RECOMP"
    assert script.rubric.passed is True
    assert script.rubric.total_score >= 95
    assert script.rubric.fatal_errors == []

    # Kiểm tra rule [R-14]: phát hiện rò rỉ CTA YouTube trong caption TikTok editorial
    script.tiktok_caption = "Like and subscribe on my YouTube channel for more!"
    res_bad = audit_custom_script_rubric(script)
    assert res_bad.passed is False
    assert any("[R-14]" in e for e in res_bad.fatal_errors)
