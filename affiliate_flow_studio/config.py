from __future__ import annotations

import shutil
from pathlib import Path

STUDIO_ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = STUDIO_ROOT.parent
OUTPUT_ROOT = PROJECT_ROOT / "output" / "affiliate_flow"
FONTS_DIR = STUDIO_ROOT / "assets" / "fonts"
STATIC_DIR = STUDIO_ROOT / "static"

# Khung hình chuẩn TikTok / Reels / Shorts 9:16
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
VIDEO_FPS = 30

# Khóa cứng Safe Zone Giỏ hàng TikTok Shop (<= 71% chiều cao = 1363 px)
SAFE_TOP_PILL_Y_PCT = 0.115        # y = 11.5% -> 18.0%
SAFE_SUBTITLE_MAX_Y_PCT = 0.710    # Đáy phụ đề tuyệt đối <= 71% (1363 px)
SAFE_RIGHT_MARGIN_PCT = 0.180      # Chừa cột icon phải >= 18%
SAFE_LEFT_MARGIN_PCT = 0.055       # Lề trái 5.5%

# Cấu hình Google Flow Ultra (quan sát trực tiếp ngày 2026-12-02)
GOOGLE_FLOW_DEFAULT_URL = "https://flow.google.com/"
GOOGLE_FLOW_IMAGE_MODEL = "Nano Banana 2.1"

FLOW_VIDEO_PRESETS: dict[str, dict] = {
    "veo_3_1_lite": {
        "label": "Veo 3.1 - Lite (Khuyên dùng · 8s · 5 credit/clip)",
        "ui_model_name": "Veo 3.1 - Lite",
        "duration_sec": 8,
        "resolution": "auto",
        "credits_per_clip": 5,
        "default_outputs": 2,
        "note": "Tối ưu sản lượng: 4 cảnh x2 = 40 tín dụng/video (~592 video từ 23.700 tín dụng Ultra).",
    },
    "omni_1_2_flash_720p": {
        "label": "Omni 1.2 Flash 720p (Chất lượng cao · 10s · 30 credit/clip)",
        "ui_model_name": "Omni 1.2 Flash",
        "duration_sec": 10,
        "resolution": "720p",
        "credits_per_clip": 30,
        "default_outputs": 1,
        "note": "Độ dài 10s/cảnh, 720p sắc nét: 4 cảnh x1 = 120 tín dụng/video (~197 video từ 23.700 tín dụng Ultra).",
    },
}

VOICE_PRESETS: dict[str, str] = {
    "vi-VN-NamMinhNeural": "Nam miền Nam — Tự nhiên, tin cậy (NamMinhNeural)",
    "vi-VN-HoaiMyNeural": "Nữ miền Bắc/Nam — Review nhẹ nhàng (HoaiMyNeural)",
}

BANNED_HASHTAGS = {"xuhuong", "viral", "hot", "fyp", "foryou", "foryoupage", "trending"}
HYPE_RED_FLAGS = ["tiền tỷ", "tien ty", "giàu sau 1 đêm", "auto triệu đơn", "bán hành", "affilate"]


def find_ffmpeg() -> str:
    found = shutil.which("ffmpeg")
    if found:
        return found
    raise FileNotFoundError("Không tìm thấy ffmpeg trong PATH.")


def find_ffprobe() -> str:
    found = shutil.which("ffprobe")
    if found:
        return found
    raise FileNotFoundError("Không tìm thấy ffprobe trong PATH.")


def get_font_path(weight: str = "bold") -> Path:
    mapping = {
        "black": FONTS_DIR / "BeVietnamPro-Black.ttf",
        "bold": FONTS_DIR / "BeVietnamPro-Bold.ttf",
        "regular": FONTS_DIR / "BeVietnamPro-Regular.ttf",
    }
    candidate = mapping.get(weight, mapping["bold"])
    if candidate.exists():
        return candidate
    for fallback in (
        Path(r"C:\Windows\Fonts\arialbd.ttf"),
        Path(r"C:\Windows\Fonts\segoeuib.ttf"),
        Path(r"C:\Windows\Fonts\tahoma.ttf"),
    ):
        if fallback.exists():
            return fallback
    raise FileNotFoundError("Không tìm thấy font tiếng Việt (.ttf).")
