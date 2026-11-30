from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


CardStyle = Literal[
    "hook_release",
    "comparison",
    "game_grid",
    "steps_guide",
    "comment_cta",
    "editorial_categories",
    "editorial_code_flow",
    "editorial_split_vs",
    "editorial_frame_chart",
    "editorial_settings_ui",
    "editorial_catch_stamp",
    "editorial_outro",
]
FunnelType = Literal["TOFU", "BOFU"]
TemplateCode = Literal["A", "B", "C", "D", "E", "F"]


class CustomBeatInput(BaseModel):
    """Một nhịp (scene) tùy biến hoàn toàn theo yêu cầu người dùng."""

    label: str = ""
    card_style: CardStyle = "hook_release"
    banner_top: str = ""
    banner_bottom: str = ""
    show_banner: bool = True
    card_title: str = Field(..., min_length=1)
    card_subtitle: str = ""
    callout_badge: str = ""
    bullets: list[str] = Field(default_factory=list)
    highlight_index: int = 0
    red_flash: bool = False
    narration: str = Field(..., min_length=5)
    sfx_cue: str = ""
    editorial: dict[str, Any] = Field(default_factory=dict)


class CustomVideoBrief(BaseModel):
    """
    Hồ sơ yêu cầu sản xuất 1 video TikTok/Shorts tùy chỉnh.
    Có thể dùng theo 2 cách:
    - Cung cấp `beats` chi tiết (do Bot_custom_video_creator soạn theo yêu cầu user)
    - Hoặc chỉ cung cấp `topic`, `hook_top_pill`, `hook_bottom_pill`, `key_points` để builder tự dựng đủ 5 beat chuẩn.
    """

    slug: str = Field(..., min_length=2, description="Tên thư mục / mã định danh không dấu, vd: so_sanh_winlator_gamenative")
    topic: str = Field(..., min_length=3, description="Chủ đề chính của video")
    niche: str = Field(default="Công nghệ & AI", description="Ngách nội dung kênh")
    channel_name: str = Field(default="CREATOR STUDIO", description="Tên thương hiệu hiện trên pill đầu video")
    source_label: str = Field(default="custom-studio", description="Nhãn nguồn xác minh hiện ở dòng cuối Safe Zone")
    source_url: str = Field(default="", description="Link nguồn tham khảo chính thức (nếu có)")

    funnel: FunnelType = "TOFU"
    template: TemplateCode = "A"

    hook_top_pill: str = Field(..., min_length=2, description="Pill trắng chữ đen in hoa ở 0-3s")
    hook_bottom_pill: str = Field(..., min_length=3, description="Pill đỏ đậm chữ trắng xóa rào cản / chốt lợi ích")

    # Dùng khi không truyền `beats` đầy đủ (quick mode)
    key_points: list[str] = Field(default_factory=list, description="Danh sách 3-6 ý chính muốn truyền tải")
    comparison_pairs: list[str] = Field(default_factory=list, description="Các cặp so sánh dạng 'Cũ -> Mới' hoặc 'Sai -> Đúng'")
    action_steps: list[str] = Field(default_factory=list, description="Các bước làm cụ thể")

    # Hoặc kịch bản beat-by-beat chi tiết do Bot/User viết sẵn
    beats: list[CustomBeatInput] = Field(default_factory=list)

    # Metadata đăng YouTube + TikTok (kế thừa R-06 & R-08)
    youtube_title: str = Field(default="", max_length=100)
    youtube_description: str = ""
    tiktok_caption: str = ""
    hashtags: list[str] = Field(default_factory=list, description="Đúng 4-5 hashtag sạch, cấm #xuhuong/#viral/#hot")
    keyword_comment_prompt: str = Field(default="", description="Từ khóa / câu hỏi kích hoạt Keyword Comment Loop [R-06]")
    seeding_24h_plan: list[str] = Field(default_factory=list)

    # Tùy chọn media & giọng đọc
    avatar_image: str | None = Field(default=None, description="Đường dẫn ảnh avatar/logo local (tùy chọn)")
    proof_image: str | None = Field(default=None, description="Đường dẫn ảnh minh họa/screenshot local (tùy chọn)")
    tts_provider: Literal["auto", "cit", "edge"] = "edge"
    voice: str = "vi-VN-NamMinhNeural"
    rate: str = "+14%"
    renderer: Literal["auto", "remotion", "pillow"] = "auto"
    visual_theme: Literal["classic", "editorial"] = "classic"
    accent_color: str = ""
    topic_pill: str = ""
    topic_icon: str = ""
    cover_poster: dict[str, Any] = Field(default_factory=dict)
    is_ai_generated: bool = True
    target_channels: list[str] = Field(default_factory=lambda: ["yt_main", "tiktok_1"])
