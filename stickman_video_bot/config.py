from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
STICKMAN_OUTPUT_ROOT = WORKSPACE_ROOT / "output" / "stickman_videos"
STICKMAN_DATA_ROOT = WORKSPACE_ROOT / "training_data" / "stickman_video_bot"
AUDIO_CACHE_DIR = STICKMAN_DATA_ROOT / "audio_cache"

# Aspect ratios supported natively (inspired by kaomei/stickman-video-director)
RATIO_DIMENSIONS: dict[str, tuple[int, int]] = {
    "9:16": (1080, 1920),
    "16:9": (1280, 720),
    "16:9-hd": (1920, 1080),
    "1:1": (1080, 1080),
}

DEFAULT_FPS = 30
PREVIEW_MAX_SECONDS = 20.0
COVER_INTRO_SECONDS = 0.20
TIKTOK_COVER_TIMESTAMP_MS = 60

# Craft audio dynamics (inspired by cth9191/animate MIT: Silence -> Loudest Payoff)
DEFAULT_SILENCE_BEFORE_TWIST_SEC = 0.42
DEFAULT_TWIST_SFX_GAIN = 1.45

# 8 Proven Short-Form Story Formats (adapted from cth9191/animate MIT grammar/FORMATS.md + YouTube Machine retention architecture)
STORY_FORMATS: dict[str, dict[str, str]] = {
    "F1_MACHINE_STATIONS": {
        "name": "Machine / System Stations",
        "plot_engine": "Một đối tượng đi qua từng trạm xử lý theo thứ tự nhân quả rõ ràng",
        "best_for": "explainer",
        "transition_default": "match_position",
    },
    "F2_CHRONOLOGY_MORPH": {
        "name": "Chronology + Morph Chain",
        "plot_engine": "Tiến trình thời gian (Ngày 1 -> Tuần 2 -> Năm 5) kèm bộ đếm & biến hình nối cảnh",
        "best_for": "what_if",
        "transition_default": "morph_iris",
    },
    "F3_CALL_CATALOGUE": {
        "name": "Call -> Escalating Catalogue",
        "plot_engine": "Đặt câu hỏi kích thích -> chuỗi ví dụ leo thang nhanh -> gom về 1 hình chốt",
        "best_for": "explainer",
        "transition_default": "cut",
    },
    "F4_MISSION_DEADLINE": {
        "name": "Mission + Countdown Deadline",
        "plot_engine": "Mục tiêu + đồng hồ đếm ngược -> 3 rào cản -> phanh lặng -> cú ngoặt sinh tử",
        "best_for": "survival_clock",
        "transition_default": "cut",
    },
    "F5_FIXED_HERO_JOURNEY": {
        "name": "Fixed-Hero Journey",
        "plot_engine": "Nhân vật giữ mỏ neo vị trí trong khi luật chơi & thế giới biến đổi xung quanh",
        "best_for": "what_if",
        "transition_default": "match_position",
    },
    "F6_PROCESS_LOOP": {
        "name": "Flash-Forward Process Loop",
        "plot_engine": "Mở bằng kết quả sốc -> tua lại từng bước tạo ra nó -> quay lại khung đầu đã đổi trạng thái",
        "best_for": "explainer",
        "transition_default": "callback",
    },
    "F7_VARIATION_REEL": {
        "name": "Escalating Level Variations",
        "plot_engine": "Cùng 1 chủ thể đẩy qua các cấp độ tương phản (Cấp 1 -> Cấp 2 -> Cấp 3 cực hạn)",
        "best_for": "prehistoric_satire",
        "transition_default": "match_position",
    },
    "F8_CLAIM_PROOF_TRAILER": {
        "name": "Claim -> Proof -> Honest Catch",
        "plot_engine": "Tuyên bố phản trực giác -> bằng chứng trực quan -> cú twist mặt trái phũ phàng",
        "best_for": "prehistoric_satire",
        "transition_default": "cut",
    },
}

# Voice locks: Vietnamese strictly locked to Southern Vietnamese Male (no female voice!)
VOICE_PROFILES: dict[str, dict[str, str]] = {
    "vi": {
        "provider": "edge",
        "voice": "vi-VN-NamMinhNeural",
        "rate": "+14%",
        "label": "Nam miền Nam (vi-VN-NamMinhNeural)",
    },
    "en": {
        "provider": "edge",
        "voice": "en-US-AndrewMultilingualNeural",
        "rate": "+6%",
        "label": "English Cinematic Narrator (en-US-AndrewMultilingualNeural)",
    },
}

FORBIDDEN_VIETNAMESE_VOICES = frozenset({"vi-vn-hoaimyneural", "gtts"})

# Hashtag hygiene aligned with [R-08]
BANNED_GENERIC_HASHTAGS = frozenset(
    {
        "#xuhuong",
        "#xuhướng",
        "#viral",
        "#hot",
        "#hottiktok",
        "#tiktokviral",
        "#fyp",
        "#foryou",
    }
)


@dataclass(frozen=True)
class StylePreset:
    style_id: str
    name: str
    kaomei_equivalent: str
    description: str
    bg_top: tuple[int, int, int]
    bg_bottom: tuple[int, int, int]
    accent_primary: tuple[int, int, int]
    accent_secondary: tuple[int, int, int]
    text_primary: tuple[int, int, int]
    text_highlight: tuple[int, int, int]
    stick_color: tuple[int, int, int]
    head_fill: tuple[int, int, int]
    eye_color: tuple[int, int, int]
    default_hoodie: tuple[int, int, int] | None
    ambience_profile: str
    light_mode: bool = False
    scanlines: bool = False
    white_gloves: bool = False
    boil_on_2s: bool = False
    spring_motion: bool = True
    paper_grain: bool = False
    cutout_sleeves: bool = True
    color_semantics_default: str = ""


CODE_ENGINE_STYLES: dict[str, StylePreset] = {
    "S1_IFVERSE_NOIR": StylePreset(
        style_id="S1_IFVERSE_NOIR",
        name="Ifverse Dark 'What If' Cinema",
        kaomei_equivalent="A6 Amber Noir / @IfverseTales",
        description="Nền tối điện ảnh + người que đen mắt trắng phát sáng mặc áo hoodie cam/vàng, chữ Trắng-Vàng cực đậm (chuẩn @IfverseTales 4.6M & Infinite Aura 159K).",
        bg_top=(11, 13, 22),
        bg_bottom=(24, 20, 34),
        accent_primary=(255, 214, 0),
        accent_secondary=(255, 115, 29),
        text_primary=(255, 255, 255),
        text_highlight=(255, 214, 0),
        stick_color=(16, 18, 26),
        head_fill=(14, 16, 24),
        eye_color=(255, 255, 255),
        default_hoodie=(245, 124, 0),
        ambience_profile="noir_drone",
        color_semantics_default="Vàng #FFD600 = năng lực đột biến & điểm bùng nổ cao trào",
    ),
    "S2_MINIMAL_WHITEBOARD": StylePreset(
        style_id="S2_MINIMAL_WHITEBOARD",
        name="Minimal Sketch Whiteboard",
        kaomei_equivalent="B1 Minimal Line Art",
        description="Nền giấy trắng ngà tối giản, nét mực đen đậm rung tay (boil on 2s) + màu nhấn đỏ son #EC4338, mũi tên & bóng đèn giải thích khoa học/tâm lý/AI.",
        bg_top=(250, 248, 242),
        bg_bottom=(238, 234, 224),
        accent_primary=(236, 67, 56),
        accent_secondary=(37, 99, 235),
        text_primary=(24, 24, 28),
        text_highlight=(236, 67, 56),
        stick_color=(24, 24, 28),
        head_fill=(255, 255, 255),
        eye_color=(24, 24, 28),
        default_hoodie=None,
        ambience_profile="warm_room",
        light_mode=True,
        boil_on_2s=True,
        color_semantics_default="Đỏ son #EC4338 = quy luật cốt lõi & ngoại lệ quan trọng",
    ),
    "S3_RETRO_TV": StylePreset(
        style_id="S3_RETRO_TV",
        name="Retro CRT Broadcast Glow",
        kaomei_equivalent="B3 Retro TV",
        description="Màn hình CRT xanh đen cổ điển kèm vệt scanline, người que phát sáng xanh lam/vàng đồng cho chủ đề sự thật lạ, tâm lý & bí ẩn.",
        bg_top=(8, 16, 26),
        bg_bottom=(16, 30, 44),
        accent_primary=(56, 189, 248),
        accent_secondary=(250, 204, 21),
        text_primary=(240, 249, 255),
        text_highlight=(56, 189, 248),
        stick_color=(232, 245, 255),
        head_fill=(15, 28, 42),
        eye_color=(56, 189, 248),
        default_hoodie=(30, 64, 175),
        ambience_profile="crt_hum",
        scanlines=True,
        color_semantics_default="Xanh lam #38BDF8 = dữ liệu bí ẩn & tín hiệu phát hiện",
    ),
    "S4_SURVIVAL_CLOCK": StylePreset(
        style_id="S4_SURVIVAL_CLOCK",
        name="Survival Thriller & Death Clock",
        kaomei_equivalent="B4 Survival Thriller",
        description="Bầu trời hoàng hôn đỏ thẫm tương phản cao, đồng hồ đếm ngược đỏ phát sáng, người que đầu trắng găng tay trắng cho truyện sinh tồn/giật gân.",
        bg_top=(28, 12, 18),
        bg_bottom=(74, 22, 24),
        accent_primary=(239, 68, 68),
        accent_secondary=(251, 191, 36),
        text_primary=(255, 255, 255),
        text_highlight=(248, 113, 113),
        stick_color=(14, 14, 18),
        head_fill=(248, 248, 250),
        eye_color=(18, 18, 22),
        default_hoodie=None,
        ambience_profile="thriller_pulse",
        white_gloves=True,
        color_semantics_default="Đỏ thẫm #EF4444 = thời gian sinh tử & mối đe dọa trực diện",
    ),
    "S5_PREHISTORIC_CAVE": StylePreset(
        style_id="S5_PREHISTORIC_CAVE",
        name="Prehistoric Cave Dark Comedy",
        kaomei_equivalent="A3 Prehistoric Cave / @stickknowsmedia",
        description="Nền tường đá đất son cổ đại, người que tiền sử nét mực thô rung tay (boil on 2s) + gậy/lửa trại cho châm biếm lịch sử, công sở và ngụ ngôn hài đen.",
        bg_top=(219, 191, 148),
        bg_bottom=(184, 146, 102),
        accent_primary=(194, 65, 12),
        accent_secondary=(120, 53, 15),
        text_primary=(36, 22, 14),
        text_highlight=(185, 28, 28),
        stick_color=(34, 22, 16),
        head_fill=(235, 212, 176),
        eye_color=(34, 22, 16),
        default_hoodie=None,
        ambience_profile="warm_room",
        light_mode=True,
        boil_on_2s=True,
        paper_grain=True,
        color_semantics_default="Cam đất #C2410C = nghịch lý châm biếm & trò đùa lịch sử",
    ),
    "S6_CROSSHATCH_INK": StylePreset(
        style_id="S6_CROSSHATCH_INK",
        name="Crosshatch Ink Sketchbook",
        kaomei_equivalent="cth9191/animate Crosshatch Ink (MIT)",
        description="Giấy kem ấm #F4ECD9 + nét mực nâu #3A2417 rung tay (line boil on 2s), đổ bóng gạch chéo crosshatch, nhân vật áo đất nung #D97757 & điểm nhấn đỏ kế hoạch #D4382C.",
        bg_top=(244, 236, 217),
        bg_bottom=(233, 222, 198),
        accent_primary=(212, 56, 44),
        accent_secondary=(217, 119, 87),
        text_primary=(58, 36, 23),
        text_highlight=(212, 56, 44),
        stick_color=(58, 36, 23),
        head_fill=(251, 246, 234),
        eye_color=(58, 36, 23),
        default_hoodie=(217, 119, 87),
        ambience_profile="warm_room",
        light_mode=True,
        boil_on_2s=True,
        paper_grain=True,
        color_semantics_default="Đất nung #D97757 = nhân vật chính; Đỏ mực #D4382C = bản kế hoạch & điểm ngoặt",
    ),
    "S7_CUT_PAPER": StylePreset(
        style_id="S7_CUT_PAPER",
        name="Torn Cut-Paper Collage",
        kaomei_equivalent="cth9191/animate Cut Paper (MIT)",
        description="Thế giới giấy cắt thủ công nhiều lớp có mép xé, bóng đổ mềm & họa tiết kẻ sọc/chấm bi trên nền giấy kem #FBF6EA, nhân vật cam #EC7A4F giàu biểu cảm (boil on 2s).",
        bg_top=(251, 246, 234),
        bg_bottom=(240, 230, 208),
        accent_primary=(236, 122, 79),
        accent_secondary=(63, 159, 154),
        text_primary=(42, 29, 24),
        text_highlight=(214, 78, 42),
        stick_color=(42, 29, 24),
        head_fill=(255, 250, 240),
        eye_color=(42, 29, 24),
        default_hoodie=(236, 122, 79),
        ambience_profile="warm_room",
        light_mode=True,
        boil_on_2s=True,
        paper_grain=True,
        color_semantics_default="Cam giấy #EC7A4F = tia sáng/nhân vật trung tâm; Xanh ngọc #3F9F9A = bối cảnh biến chuyển",
    ),
    "S8_MATH_STAGE": StylePreset(
        style_id="S8_MATH_STAGE",
        name="Manim Math & Data Stage",
        kaomei_equivalent="cth9191/animate Math / Manim (MIT)",
        description="Sân khấu đen phẳng #0E0E10 chuẩn 3Blue1Brown/Manim, hệ trục tọa độ #29ABCA sắc nét (0 grain, 0 boil, mượt on 1s), mã hóa màu biến số Đỏ-Xanh-Vàng cực chuẩn Explainer & YouTube View Ngoại.",
        bg_top=(14, 14, 16),
        bg_bottom=(14, 14, 16),
        accent_primary=(247, 217, 111),
        accent_secondary=(88, 196, 221),
        text_primary=(255, 255, 255),
        text_highlight=(247, 217, 111),
        stick_color=(235, 242, 250),
        head_fill=(14, 14, 16),
        eye_color=(88, 196, 221),
        default_hoodie=(46, 134, 171),
        ambience_profile="crt_hum",
        light_mode=False,
        boil_on_2s=False,
        paper_grain=False,
        color_semantics_default="Vàng #F7D96F = kết quả/đáp án; Đỏ #FC6255 = biến số 1; Xanh lá #83C167 = biến số 2; Xanh dương #2E86AB = nhân vật quan sát",
    ),
}

MODEL_ENGINE_A_STYLES: dict[str, dict[str, str]] = {
    "A1": {"name": "Classic Black & White", "good_for": "Khoa học, phát triển bản thân, phân tích kinh doanh"},
    "A2": {"name": "Modern Pop", "good_for": "Công cụ AI, sản phẩm công nghệ, phiêu lưu màu sắc"},
    "A3": {"name": "Prehistoric Cave", "good_for": "Châm biếm công sở, hài đen, ngụ ngôn (@stickknowsmedia)"},
    "A4": {"name": "Cozy Storytelling", "good_for": "Cảm xúc đời thường, các mối quan hệ, trưởng thành"},
    "A5": {"name": "Historical Cartoon", "good_for": "Lịch sử thế giới, văn minh cổ đại, đời sống cổ nhân"},
    "A6": {"name": "Amber Noir", "good_for": "Giả định 'What If', giật gân có cú twist (@IfverseTales)"},
    "A7": {"name": "Rubber Hose Animation", "good_for": "Hài phi lý, ngụ ngôn cổ điển, nhịp nhạc vui"},
    "A8": {"name": "Studio Ghibli", "good_for": "Hành trình cảm xúc, phiêu lưu đời thường"},
    "A9": {"name": "Voxel Sandbox", "good_for": "Phiêu lưu khối hộp, giải đố, giải cứu"},
}

WINDOWS_FONT_CANDIDATES = {
    "display": [
        Path(r"C:\Windows\Fonts\seguibl.ttf"),
        Path(r"C:\Windows\Fonts\arialbd.ttf"),
        Path(r"C:\Windows\Fonts\segoeuib.ttf"),
    ],
    "bold": [
        Path(r"C:\Windows\Fonts\segoeuib.ttf"),
        Path(r"C:\Windows\Fonts\arialbd.ttf"),
        Path(r"C:\Windows\Fonts\tahomabd.ttf"),
    ],
    "mono": [
        Path(r"C:\Windows\Fonts\consolab.ttf"),
        Path(r"C:\Windows\Fonts\segoeuib.ttf"),
    ],
}


def resolve_font_path(kind: str = "bold") -> Path:
    for candidate in WINDOWS_FONT_CANDIDATES.get(kind, WINDOWS_FONT_CANDIDATES["bold"]):
        if candidate.exists():
            return candidate
    raise FileNotFoundError(f"Không tìm thấy font hệ thống cho nhóm '{kind}'.")
