from __future__ import annotations

import os
from pathlib import Path

BOT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BOT_DIR.parent
CUSTOM_OUTPUT_ROOT = PROJECT_ROOT / "output" / "custom_videos"
PUBLISHER_DIR = PROJECT_ROOT / "publisher"
REMOTION_DIR = PROJECT_ROOT / "remotion_renderer"

DEFAULT_CHANNEL_NAME = os.getenv("CUSTOM_BOT_CHANNEL_NAME", "CREATOR STUDIO")
DEFAULT_TTS_PROVIDER = os.getenv("CUSTOM_BOT_TTS_PROVIDER", os.getenv("EMULATOR_BOT_TTS_PROVIDER", "auto"))
DEFAULT_TTS_VOICE = os.getenv("CUSTOM_BOT_TTS_VOICE", "vi-VN-NamMinhNeural")
DEFAULT_TTS_RATE = os.getenv("CUSTOM_BOT_TTS_RATE", "+12%")

BANNED_HASHTAGS = {"xuhuong", "viral", "hot", "fyp", "trending"}

TEMPLATE_LABELS: dict[str, str] = {
    "A": "Template A — Demo Tính năng / Cài đặt 1 Chạm (TOFU 40–76s)",
    "B": "Template B — Giải ảo Lầm tưởng & Công cụ (Edutainment 40–60s)",
    "C": "Template C — Listicle / Phân chương Nhịp nhanh (45–115s)",
    "D": "Template D — Chuyên gia Khung Tư duy 2x2 / Ẩn dụ (BOFU 90–180s)",
    "E": "Template E — Giới thiệu Công cụ AI / SaaS & Phễu Từ khóa (BOFU 90–150s)",
    "F": "Template F — Faceless 4-Zone Tech/Emulation Micro-Diagram Explainer (@muaz_emulation · 35–50s)",
}
