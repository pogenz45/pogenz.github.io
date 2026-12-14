from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import unicodedata

from custom_video_bot.auditor import audit_custom_script_rubric
from custom_video_bot.builder import build_video_script_from_brief
from custom_video_bot.schemas import CustomBeatInput, CustomVideoBrief
from tiktok_trend_radar_bot.upgrader import build_upgrade_blueprint

from .auditor import audit_znegop_episode
from .config import (
    BANNED_HASHTAGS,
    DEFAULT_TTS_PROVIDER,
    DEFAULT_TTS_RATE,
    DEFAULT_TTS_VOICE,
    FLOW_IMAGE_MODEL,
    FLOW_VIDEO_FALLBACK_MODEL,
    FLOW_VIDEO_PRIMARY_MODEL,
    SLOT_SCHEDULE_TIMES,
    ZNEGOP_CHANNEL_KEY,
    ZNEGOP_DISPLAY_NAME,
)
from .schemas import (
    DailyZnegopPlan,
    FlowProductionKit,
    FlowScenePrompt,
    ScriptBeatSpec,
    UpgradeAxisSpec,
    ZnegopEpisodePlan,
)
from .selector import SelectedSlotCandidate


def slugify_vi(text: str, max_len: int = 44) -> str:
    decomposed = unicodedata.normalize("NFKD", text.replace("đ", "d").replace("Đ", "D"))
    ascii_text = decomposed.encode("ascii", "ignore").decode("ascii")
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "_", ascii_text.lower()).strip("_")
    return cleaned[:max_len].strip("_") or "znegop_trend"


def _clean_source_title(raw: str) -> str:
    # Strip hashtags and noisy symbols from YouTube titles
    no_tags = re.sub(r"#\S+", "", raw)
    no_tags = re.sub(r"\s*[|•—–-]\s*$", "", no_tags)
    no_tags = re.sub(r"\s+", " ", no_tags).strip()
    return no_tags[:90] or raw[:90]


def _clean_niche_hashtags(archetype: str, extras: list[str] | None = None) -> list[str]:
    base_map: dict[str, list[str]] = {
        "miniature_asmr_timelapse": ["mohinhmini", "xaydungmini", "timelapseai", "asmrthugian", "znegopstudio"],
        "ai_daily_life_family": ["chuyendoithuong", "videoaiviet", "kechuyenngan", "tamlygiadinh", "znegopstudio"],
        "stickman_what_if_story": ["giathuyet", "khamphakhoahoc", "tuongtuong", "kechuyen60s", "znegopstudio"],
        "ai_tool_workflow_carousel": ["congcuai", "lamvideoai", "meocongnghe", "tudonghoaai", "znegopstudio"],
        "faceless_explainer_3d_2d": ["giaithichnhanh", "kienthucthuvi", "tamlyhanhvi", "meothongminh", "znegopstudio"],
        "pov_history_cinema_ai": ["lichsupov", "dienanhai", "khamphalichsu", "kechuyen3d", "znegopstudio"],
        "impossible_asmr_visual": ["asmrthigiac", "hieuungai", "thugiantrong60s", "sangtaovideo", "znegopstudio"],
    }
    pool = list(base_map.get(archetype, ["congngheai", "lamvideoai", "kienthucso", "sangtaonoidung", "znegopstudio"]))
    if extras:
        for t in extras:
            clean = re.sub(r"[^a-z0-9_]", "", t.lstrip("#").lower())
            if clean and clean not in BANNED_HASHTAGS and clean not in pool:
                pool.insert(0, clean)
    final = [t for t in pool if t not in BANNED_HASHTAGS]
    return list(dict.fromkeys(final))[:5]


def _format_views(views: int | None) -> str:
    if not views:
        return "hàng chục nghìn"
    if views >= 1_000_000:
        return f"{views / 1_000_000:.1f} triệu"
    if views >= 1_000:
        return f"{views / 1_000:.0f} nghìn"
    return str(views)


def _build_local_content(
    cand: SelectedSlotCandidate,
) -> tuple[str, str, str, str, str, list[ScriptBeatSpec], list[str], str]:
    """Generate rich Vietnamese 5-beat script (~145-165 words -> ~42-48s) tailored for Remotion v4."""
    it = cand.scored.item
    clean_title = _clean_source_title(it.title)
    views_label = _format_views(it.views)
    br = cand.scored.score.breakout_ratio
    out_r = cand.scored.score.outlier_ratio
    metric_badge = (
        f"BREAKOUT {br:.0f}X"
        if br and br >= 5
        else (f"OUTLIER {out_r:.1f}X" if out_r and out_r >= 2 else f"{views_label.upper()} VIEW")
    )
    arch = cand.scored.archetype

    if arch == "ai_tool_workflow_carousel":
        title_vi = f"Phân tích công cụ AI đang gây sốt: {clean_title[:48]}"
        hook_top = "CÔNG CỤ AI MỚI ĐANG GÂY BÃO"
        hook_bottom = f"{clean_title[:34].upper()} — DÙNG SAO CHO RA TIỀN?"
        poll_cta = "Bạn muốn mình làm bài hướng dẫn thực chiến (1) Quy trình 5 phút hay (2) So kèo chất lượng bản cũ?"
        caption = f"Bóc tách {clean_title[:36]} — tập sau bạn chọn (1) Quy trình 5 phút hay (2) So kèo bản cũ?"
        keyword = "1"
        beats = [
            ScriptBeatSpec(
                index=1,
                label="Hook 0-3s",
                card_style="hook_release",
                banner_top=hook_top,
                banner_bottom=hook_bottom,
                card_title=clean_title[:46],
                card_subtitle=f"Đang đạt {views_label} lượt xem toàn cầu",
                callout_badge=metric_badge,
                bullets=[
                    f"Tín hiệu bùng nổ: {views_label} lượt xem chỉ trong thời gian ngắn",
                    "Không nói lý thuyết suông — đi thẳng vào cách áp dụng tạo video",
                ],
                narration=(
                    f"Chủ đề {clean_title} vừa vượt mốc {views_label} lượt xem và đang khiến giới làm video AI bàn tán cực mạnh. "
                    "Nhưng điểm đáng chú ý không nằm ở lời quảng cáo, mà ở cách bạn biến nó thành công cụ kéo view thật."
                ),
                sfx_cue="whoosh_pop",
            ),
            ScriptBeatSpec(
                index=2,
                label="So sánh Cũ vs Mới",
                card_style="comparison",
                banner_top="CÁCH LÀM CŨ VS CÁCH LÀM MỚI",
                banner_bottom="KHÁC BIỆT QUYẾT ĐỊNH TỶ LỆ LƯU VIDEO",
                card_title="VÌ SAO NHIỀU KÊNH LÀM VẪN LẸT ĐẸT?",
                card_subtitle="Đối chiếu trực tiếp 3 điểm nghẽn thường gặp",
                callout_badge="SO SÁNH THỰC TẾ",
                bullets=[
                    "Đọc tin công nghệ suông -> Người xem lướt qua sau 3 giây",
                    "Gắn ngay ví dụ thành phẩm -> Tỷ lệ Lưu tăng vọt gấp nhiều lần",
                    "Bỏ qua khóa khung hình -> Dễ lệch màu, lệch mặt giữa các cảnh",
                ],
                red_flash=True,
                narration=(
                    "Rất nhiều kênh chỉ dịch lại tin công nghệ khô khan nên người xem lướt thẳng qua sau ba giây đầu. "
                    "Bản nâng cấp phải khoe ngay kết quả trực quan, chỉ rõ giới hạn thật và quy trình áp dụng trong năm phút."
                ),
                sfx_cue="glitch_alert",
            ),
            ScriptBeatSpec(
                index=3,
                label="3 Điểm ăn tiền",
                card_style="game_grid",
                banner_top="3 ĐIỂM ĂN TIỀN CẦN LƯU NGAY",
                banner_bottom="ÁP DỤNG ĐƯỢC CHO KÊNH NHỎ TỪ CON SỐ 0",
                card_title="BỘ KHUNG ỨNG DỤNG THỰC CHIẾN",
                card_subtitle="Tối ưu chi phí và độ ổn định khung hình",
                callout_badge="SAVE-TRAP",
                bullets=[
                    "1. Khóa DNA ảnh gốc|Dùng Nano Banana 3.0 giữ chuẩn nét",
                    "2. Giữ 1 nhịp cao trào|Chặn tuột giữ chân trước giây 15",
                    "3. Định dạng 9:16 sạch|Chừa vùng an toàn đáy và mép phải",
                    "4. Kiểm chứng 24 giờ|Đo tỷ lệ Lưu trên Thích trước khi nhân bản",
                ],
                narration=(
                    "Bạn chỉ cần nhớ đúng bốn trụ cột: khóa ảnh gốc đồng nhất bằng Nano Banana ba chấm không, "
                    "cài một cú lật hình trước giây mười lăm, giữ sạch khung dọc chín mười sáu và đo tỷ lệ lưu sau hai mươi bốn giờ."
                ),
                sfx_cue="tick_pop",
            ),
            ScriptBeatSpec(
                index=4,
                label="3 Bước làm ngay",
                card_style="steps_guide",
                banner_top="3 BƯỚC THỬ NGAY HÔM NAY",
                banner_bottom="KHÔNG CẦN MÁY CẤU HÌNH QUÁ MẠNH",
                card_title="LỘ TRÌNH 5 PHÚT TRIỂN KHAI",
                card_subtitle="Áp dụng an toàn cho kênh mới",
                callout_badge="THỰC HÀNH",
                bullets=[
                    "Bước 1: Chọn đúng 1 ý tưởng đang tăng tốc trên thị trường",
                    "Bước 2: Viết lại góc nhìn Việt hóa, khác bản gốc trên 60%",
                    "Bước 3: Chốt câu hỏi chọn phe cuối video để kéo bình luận",
                ],
                narration=(
                    "Để bắt đầu ngay hôm nay, bước một chọn đúng một tín hiệu đang lên sóng. "
                    "Bước hai Việt hóa hoàn toàn kịch bản theo trải nghiệm thực tế và bước ba luôn kết bằng câu hỏi chọn hai phương án rõ ràng."
                ),
                sfx_cue="chime_soft",
            ),
            ScriptBeatSpec(
                index=5,
                label="Comment Poll CTA",
                card_style="comment_cta",
                banner_top="BẠN CHỌN PHƯƠNG ÁN NÀO?",
                banner_bottom="BÌNH LUẬN SỐ 1 HOẶC 2 BÊN DƯỚI",
                card_title="CHỌN CHỦ ĐỀ TẬP TIẾP THEO",
                card_subtitle="Bình luận nhiều tim nhất lên sóng ngay",
                callout_badge="POLL (1) VS (2)",
                bullets=[
                    "(1) Hướng dẫn quy trình 5 phút từng bước",
                    "(2) Test so kèo trực tiếp với công cụ bản cũ",
                ],
                narration=f"{poll_cta} Bình luận số bạn chọn để mình lên ngay tập tiếp theo trên Znegop Studio nhé!",
                sfx_cue="outro_hit",
            ),
        ]
    elif arch == "faceless_explainer_3d_2d":
        title_vi = f"Giải mã hiện tượng {views_label} view: {clean_title[:42]}"
        hook_top = f"VÌ SAO CLIP NÀY ĐẠT {views_label.upper()} VIEW?"
        hook_bottom = "BÓC TÁCH MẸO TÂM LÝ & CÁCH ÁP DỤNG THỰC TẾ"
        poll_cta = "Bạn thấy mẹo này (1) Quá đỉnh, áp dụng ngay hay (2) Chưa chắc hiệu quả ngoài đời?"
        caption = f"Bí mật sau hiện tượng {clean_title[:34]} — bạn thấy (1) Quá đỉnh, thử ngay hay (2) Còn nghi ngờ?"
        keyword = "1"
        beats = [
            ScriptBeatSpec(
                index=1,
                label="Hook 0-3s",
                card_style="hook_release",
                banner_top=hook_top,
                banner_bottom=hook_bottom,
                card_title=clean_title[:46],
                card_subtitle=f"Hiện tượng {views_label} lượt xem gây tranh cãi",
                callout_badge=metric_badge,
                bullets=[
                    f"Thu hút {views_label} lượt xem nhờ đánh trúng tâm lý tò mò",
                    "Sự thật phía sau khác xa cảm giác ban đầu của số đông",
                ],
                narration=(
                    f"Chỉ một tình huống tưởng rất bình thường trong {clean_title} lại thu về tới {views_label} lượt xem. "
                    "Đằng sau nó là một quy luật tâm lý hành vi cực kỳ thú vị mà ít người để ý."
                ),
                sfx_cue="whoosh_pop",
            ),
            ScriptBeatSpec(
                index=2,
                label="Ảo giác vs Sự thật",
                card_style="comparison",
                banner_top="CẢM GIÁC BAN ĐẦU VS THỰC TẾ",
                banner_bottom="CÚ BẺ LÁI KHIẾN AI CŨNG PHẢI XEM LẠI",
                card_title="TẠI SAO NÃO BỘ DỄ BỊ ĐÁNH LỪA?",
                card_subtitle="So sánh phản xạ tự nhiên và con số thực",
                callout_badge="PATTERN INTERRUPT",
                bullets=[
                    "Phản xạ bản năng -> Chọn theo cảm tính trong 2 giây đầu",
                    "Nhìn lại dữ liệu thực -> Chênh lệch lớn hơn tưởng tượng 30%",
                    "Điểm mù phổ biến -> Bỏ qua chi tiết nhỏ ở giữa quy trình",
                ],
                red_flash=True,
                narration=(
                    "Khi đứng trước lựa chọn nhanh, não bộ của chúng ta thường phản xạ theo thói quen cũ trong chưa đầy hai giây. "
                    "Nhưng chỉ cần đổi thứ tự quan sát một chút, kết quả thực tế lại chênh lệch bất ngờ."
                ),
                sfx_cue="glitch_alert",
            ),
            ScriptBeatSpec(
                index=3,
                label="3 Quy luật cốt lõi",
                card_style="game_grid",
                banner_top="3 QUY LUẬT TẠO SỨC HÚT",
                banner_bottom="LƯU LẠI ĐỂ DÙNG TRONG ĐỜI SỐNG",
                card_title="PHÂN TÍCH NHANH TRONG 15 GIÂY",
                card_subtitle="Gọn, dễ nhớ, áp dụng được ngay",
                callout_badge="PHÂN TÍCH SÂU",
                bullets=[
                    "1. Hiệu ứng mỏ neo|Con số đầu tiên định hình toàn bộ đánh giá",
                    "2. Tâm lý mất mát|Con người sợ hụt lợi ích hơn là thích thưởng",
                    "3. Khoảnh khắc bất ngờ|Đảo ngược kỳ vọng khiến người xem chia sẻ",
                    "4. Cái giá thực tế|Mọi mẹo đều có giới hạn cần biết trước",
                ],
                narration=(
                    "Bí mật nằm ở bốn yếu tố: hiệu ứng mỏ neo ngay giây mở đầu, tâm lý sợ bỏ lỡ, "
                    "một chi tiết đảo ngược kỳ vọng giữa chừng và góc nhìn trung thực chỉ rõ mặt trái thay vì thổi phồng."
                ),
                sfx_cue="tick_pop",
            ),
            ScriptBeatSpec(
                index=4,
                label="Mặt trái cần biết",
                card_style="steps_guide",
                banner_top="ĐIỀU ÍT AI NÓI THẲNG",
                banner_bottom="ÁP DỤNG THÔNG MINH ĐỂ KHÔNG PHẢN TÁC DỤNG",
                card_title="3 NGUYÊN TẮC ÁP DỤNG AN TOÀN",
                card_subtitle="Thẳng thắn — thực tế — không thần thánh hóa",
                callout_badge="THE CATCH",
                bullets=[
                    "1. Luôn kiểm chứng bối cảnh thực tế tại Việt Nam",
                    "2. Không lạm dụng quá mức gây cảm giác phản cảm",
                    "3. Biến mẹo thành thói quen nhỏ dễ duy trì mỗi ngày",
                ],
                narration=(
                    "Tuy nhiên mặt trái là không phải tình huống nào ngoài đời cũng khớp một trăm phần trăm lý thuyết. "
                    "Hãy thử nghiệm ở quy mô nhỏ trước, giữ sự tự nhiên và chỉ giữ lại điều thực sự mang lại giá trị."
                ),
                sfx_cue="chime_soft",
            ),
            ScriptBeatSpec(
                index=5,
                label="Comment Poll CTA",
                card_style="comment_cta",
                banner_top="QUAN ĐIỂM CỦA BẠN THẾ NÀO?",
                banner_bottom="CHỌN SỐ 1 HOẶC 2 ĐỂ THẢO LUẬN",
                card_title="BẠN ĐỨNG VỀ PHE NÀO?",
                card_subtitle="Comment của bạn sẽ gợi ý tập tiếp theo",
                callout_badge="POLL (1) VS (2)",
                bullets=[
                    "(1) Quá đỉnh, áp dụng thử ngay",
                    "(2) Khó hiệu quả trong bối cảnh thực tế",
                ],
                narration=f"{poll_cta} Ghi nhanh số bạn chọn ở phần bình luận để cùng kiểm chứng nhé!",
                sfx_cue="outro_hit",
            ),
        ]
    else:
        # stickman_what_if_story or general viral explainer (adapted cleanly for @znegop.studio without overlapping @stickman.what_if)
        title_vi = f"Giả thuyết gây sốc {views_label} view: {clean_title[:42]}"
        hook_top = "GIẢ THUYẾT ĐANG GÂY BÃO TOÀN CẦU"
        hook_bottom = "NẾU CHUYỆN NÀY XẢY RA THẬT TRONG 24 GIỜ?"
        poll_cta = "Nếu được chọn ngay lúc này, bạn chọn (1) Trải nghiệm thử 24 giờ hay (2) Từ chối tuyệt đối?"
        caption = f"Giả thuyết {clean_title[:36]} — bạn chọn (1) Thử 24 giờ hay (2) Từ chối tuyệt đối?"
        keyword = "1"
        beats = [
            ScriptBeatSpec(
                index=1,
                label="Hook 0-3s",
                card_style="hook_release",
                banner_top=hook_top,
                banner_bottom=hook_bottom,
                card_title=clean_title[:46],
                card_subtitle=f"Đạt {views_label} lượt xem vì đánh trúng trí tò mò",
                callout_badge=metric_badge,
                bullets=[
                    f"Hơn {views_label} người đã dừng lại vì câu hỏi mở đầu cực gắt",
                    "Đừng vội chọn phe trước khi biết cái giá thật ở cuối clip",
                ],
                narration=(
                    f"Một câu hỏi giả định trong {clean_title} vừa thu về {views_label} lượt xem vì quá cuốn. "
                    "Thoạt nghe tưởng đơn giản, nhưng hậu quả sau hai mươi bốn giờ lại đảo lộn mọi dự đoán."
                ),
                sfx_cue="whoosh_pop",
            ),
            ScriptBeatSpec(
                index=2,
                label="3 Cấp leo thang",
                card_style="comparison",
                banner_top="GIỜ ĐẦU TIÊN VS SAU 24 GIỜ",
                banner_bottom="CÀNG VỀ SAU CÀNG KHÓ LƯỜNG",
                card_title="DIỄN BIẾN LEO THANG 3 GIAI ĐOẠN",
                card_subtitle="Từ phấn khích sang áp lực cực đại",
                callout_badge="PATTERN INTERRUPT",
                bullets=[
                    "Giờ thứ 1 -> Cảm giác mới lạ, mọi thứ đều nằm trong tầm kiểm soát",
                    "Giờ thứ 12 -> Quy luật cũ phá vỡ, hệ quả dây chuyền bắt đầu lộ rõ",
                    "Giờ thứ 24 -> Xuất hiện biến số không ai lường trước được",
                ],
                red_flash=True,
                narration=(
                    "Ở giờ đầu tiên, đa số đều nghĩ mình sẽ thích nghi cực nhanh và tận dụng lợi thế. "
                    "Nhưng sang giờ thứ mười hai, hiệu ứng dây chuyền bùng phát khiến mọi tính toán ban đầu sụp đổ."
                ),
                sfx_cue="glitch_alert",
            ),
            ScriptBeatSpec(
                index=3,
                label="Góc nhìn dữ liệu",
                card_style="game_grid",
                banner_top="4 SỰ THẬT ÍT NGƯỜI BIẾT",
                banner_bottom="PHÂN TÍCH THEO GÓC NHÌN KHOA HỌC",
                card_title="ĐIỀU GÌ THỰC SỰ XẢY RA?",
                card_subtitle="Đối chiếu dữ liệu thực tế & tâm lý",
                callout_badge="DATA PROOF",
                bullets=[
                    "1. Ngưỡng chịu đựng|Cơ thể và tâm lý đều có giới hạn cứng",
                    "2. Chi phí ẩn|Mỗi lợi thế lớn đều đi kèm cái giá tương xứng",
                    "3. Hiệu ứng đám đông|Xã hội phản ứng nhanh hơn ta nghĩ",
                    "4. Cú ngoặt cuối|Lựa chọn an toàn nhất chưa chắc là đúng nhất",
                ],
                narration=(
                    "Nếu đặt lên bàn cân thực tế, có bốn rào cản lớn nhất: giới hạn thích nghi sinh học, "
                    "cái giá ẩn đi kèm, phản ứng dây chuyền của đám đông và một cú ngoặt đảo ngược toàn bộ lợi thế ban đầu."
                ),
                sfx_cue="tick_pop",
            ),
            ScriptBeatSpec(
                index=4,
                label="Cú ngoặt & Bài học",
                card_style="steps_guide",
                banner_top="CÁI GIÁ THẬT Ở PHÚT CUỐI",
                banner_bottom="BẠN CÓ CÒN MUỐN ĐÁNH ĐỔI KHÔNG?",
                card_title="3 ĐIỀU KHIẾN 80% NGƯỜI ĐỔI Ý",
                card_subtitle="Góc nhìn bất ngờ ở đoạn kết",
                callout_badge="PLOT TWIST",
                bullets=[
                    "1. Lợi thế ban đầu biến thành áp lực liên tục không lối thoát",
                    "2. Không thể quay lại trạng thái bình thường như trước",
                    "3. Người thắng cuộc là người biết dừng đúng lúc",
                ],
                narration=(
                    "Cú ngoặt lớn nhất là khi bạn nhận ra thứ tưởng là siêu lợi thế lại trở thành chiếc lồng khóa chặt chính mình. "
                    "Đó là lý do gần tám mươi phần trăm người xem đã đổi lựa chọn ở giây cuối."
                ),
                sfx_cue="chime_soft",
            ),
            ScriptBeatSpec(
                index=5,
                label="Comment Poll CTA",
                card_style="comment_cta",
                banner_top="TỚI LƯỢT BẠN QUYẾT ĐỊNH",
                banner_bottom="CHỌN SỐ 1 HOẶC 2 BÊN DƯỚI",
                card_title="BẠN CHỌN PHE NÀO?",
                card_subtitle="Bình luận nhiều like nhất làm ngay Phần 2",
                callout_badge="POLL (1) VS (2)",
                bullets=[
                    "(1) Dám thử trải nghiệm 24 giờ cho biết",
                    "(2) Từ chối tuyệt đối để giữ cuộc sống bình thường",
                ],
                narration=f"{poll_cta} Bình luận số bạn chọn để mình làm tiếp Phần hai trên Znegop Studio nhé!",
                sfx_cue="outro_hit",
            ),
        ]

    hashtags = _clean_niche_hashtags(arch)
    return title_vi, hook_top, hook_bottom, caption, poll_cta, beats, hashtags, keyword


def _stable_pick_index(seed_text: str, count: int) -> int:
    digest = hashlib.sha256(seed_text.encode("utf-8", errors="ignore")).hexdigest()
    return int(digest[:8], 16) % max(1, count)


def _select_timelapse_theme(clean_title: str, source_url: str) -> dict[str, str]:
    low = clean_title.lower()
    if any(k in low for k in ("pond", "fish", "koi", "aquarium", "pool", "waterfall")):
        return {
            "theme_id": "mini_koi_pond",
            "title_vi": "Xây hồ cá Koi mini & thác tre ASMR siêu mượt (Nano Banana 3.0)",
            "hook_top": "TỪ HỐ ĐẤT KHÔ → HỒ CÁ KOI MINI",
            "hook_bottom": "XÂY DỰNG ASMR SIÊU MƯỢT TỪNG VIÊN ĐÁ",
            "caption": "Xây hồ cá Koi mini ống tre tự rót nước trong 40s ASMR — tập sau xây (1) Hồ thủy sinh thác nước hay (2) Nhà gỗ ven suối?",
            "poll_cta": "Tập sau bạn muốn mình xây (1) Hồ thủy sinh thác nước hay (2) Nhà gỗ ven suối mini?",
            "anchors": "Fixed 45-degree studio macro tripod camera, vertical 9:16, 3 immutable anchors (left mossy bonsai maple, right river stone ledge, warm natural morning sunlight at 35 degrees), strictly locked grey river-slate & natural bamboo palette, ZERO text or watermarks.",
            "kf_c": "Ultra-photorealistic 9:16 vertical architectural macro photograph of a completed handcrafted miniature natural stone koi pond in a serene tabletop garden: crystal-clear water with 4 vivid orange-and-white miniature koi fish swimming, a tiny bamboo shishi-odoshi water-tipping fountain pouring sparkling water, lush emerald moss and pebbles, warm glowing miniature stone lantern at twilight.",
            "kf_b2": "Same locked 45-degree tripod camera and bonsai/stone anchors: dry completed stone-walled miniature pond basin with smooth grey waterproof cement lining and installed bamboo fountain spout, NO water yet, NO fish, NO lantern glow, warm afternoon daylight.",
            "kf_b1": "Same locked 45-degree tripod camera and anchors: mid-construction miniature pond with fresh wet grey mortar and neat stacked tiny river bricks forming curved pond walls and waterfall steps, raw masonry stage, no cement lining or bamboo fountain yet.",
            "kf_a2": "Same locked 45-degree tripod camera and anchors: cleanly excavated dry pit with compacted smooth gravel base ready for bricklaying, spotless edges, no bricks, no mortar, no hands or tools.",
            "kf_a1": "Same locked 45-degree tripod camera and anchors: neglected cracked dry mud patch covered in tangled dead weeds, dry leaves, and broken twigs before cleanup.",
            "v1": "00:00-00:02: Crisp locked 45-degree reveal of neglected dry weed patch; 00:02-00:09: Fast smooth timelapse cleanup — weeds pulled, dry twigs cleared, pit excavated neatly and gravel leveled by subtle timelapse tools; 00:09-00:10: Clean pause on spotless gravel pit, zero hands in frame. Pure crisp ASMR (soil digging, gravel raking, brushing), NO music, NO voice.",
            "v2": "Locked 45-degree macro timelapse. 00:00-00:09: Smooth rhythmic miniature masonry — wet mortar scooped cleanly, tiny grey bricks and river stones clicked neatly row by row into curved pond walls and waterfall steps; 00:09-00:10: Clean pause on raw masonry walls, zero tools in frame. Pure tactile ASMR (wet trowel scrape, crisp tiny brick taps), NO music, NO voice.",
            "v3": "Locked 45-degree macro timelapse. 00:00-00:09: Smooth grey cement plaster gliding across inner pond walls, tiny pebbles placed along rim, miniature bamboo shishi-odoshi fountain assembled cleanly with zero drift; 00:09-00:10: Clean pause on dry completed pond basin. Pure tactile ASMR (plaster glide, bamboo click, pebble taps), NO music, NO voice.",
            "v4": "Locked 45-degree macro timelapse. 00:00-00:06: Lush green moss tucked around stones, crystal-clear water poured steadily filling the pond as bamboo fountain tips and splashes smoothly; 00:06-00:10: Vibrant miniature koi fish glide through crystal ripples while golden twilight lantern glows softly; hold serene hero frame 00:08-00:10. Pure soothing ASMR (water pouring, bamboo clack, gentle splash), NO music, NO voice.",
        }
    if any(k in low for k in ("coastal", "beach", "sea", "ocean", "seaside", "cliff", "island")):
        return {
            "theme_id": "coastal_stone_cottage",
            "title_vi": "Cải tạo nhà đá ven biển bỏ hoang thành biệt thự hoàng hôn ASMR",
            "hook_top": "NHÀ ĐÁ VEN BIỂN BỎ HOANG → MƠ ƯỚC",
            "hook_bottom": "CẢI TẠO TIMELAPSE AI ASMR KHÔNG NHẠC NỀN",
            "caption": "Cải tạo nhà đá ven biển bỏ hoang thành biệt thự hoàng hôn 40s ASMR — tập sau làm (1) Nhà gỗ ruộng bậc thang hay (2) Làng tuyết lọ thủy tinh?",
            "poll_cta": "Tập sau bạn muốn cải tạo (1) Nhà gỗ giữa ruộng bậc thang hay (2) Căn chòi tuyết trong lọ thủy tinh?",
            "anchors": "Fixed 45-degree locked tripod camera, vertical 9:16, 3 immutable physical anchors (left weathered coastal cliff boulder, right turquoise ocean horizon & sea-grass slope, warm coastal sunset angle), strictly locked sun-bleached white limestone & warm driftwood cedar palette, ZERO text or watermarks.",
            "kf_c": "Ultra-photorealistic 9:16 vertical architectural photograph of a restored coastal Mediterranean-Vietnamese limestone cottage perched above turquoise sea waves at golden sunset: crisp white lime-plaster walls, weathered cedar pergola veranda, warm glowing amber doorway lanterns, pebble courtyard with bougainvillea and ocean reflection.",
            "kf_b2": "Same locked 45-degree tripod camera and cliff/ocean anchors: bright daylight stage with finished white limestone walls, installed cedar roof beams and glass French doors, interior lights OFF, bare stone courtyard with no furniture or flowers yet.",
            "kf_b1": "Same locked 45-degree tripod camera and anchors: mid-construction coastal cottage with rebuilt stone foundation, raw masonry wall repairs, fresh timber roof framing rising cleanly under clear coastal daylight, no white plaster or glass yet.",
            "kf_a2": "Same locked 45-degree tripod camera and anchors: cleared swept stone floor slab and sturdy base perimeter walls cleaned of debris, ready to rebuild, no workers or tools.",
            "kf_a1": "Same locked 45-degree tripod camera and anchors: collapsed salt-weathered abandoned coastal stone ruin choked with wild coastal weeds, rusted corrugated scraps, and crumbling mortar under misty daylight.",
            "v1": "00:00-00:02: Locked 45-degree reveal of crumbling coastal stone ruin above ocean; 00:02-00:09: Fast smooth timelapse cleanup — rusty scraps lifted, wild brush cleared, floor swept down to clean stone base; 00:09-00:10: Clean pause on bare foundation, zero hands or workers. Pure natural ASMR (stone scraping, sweeping, distant ocean waves), NO music, NO voice.",
            "v2": "Locked 45-degree coastal timelapse. 00:00-00:09: Fast rhythmic stone masonry and timber framing — wet lime mortar spread, coastal stones fitted neatly, warm cedar roof rafters rising into place; 00:09-00:10: Clean pause on complete frame, zero tools. Pure tactile ASMR (trowel scrape, stone clacks, wood knocks, soft sea breeze), NO music, NO voice.",
            "v3": "Locked 45-degree coastal timelapse. 00:00-00:09: Crisp white limestone plaster gliding smoothly over stone walls, terracotta roof tiles locking row by row, glass doors fitting cleanly with zero wall-color drift; 00:09-00:10: Clean pause on bright finished cottage. Pure tactile ASMR (plaster glide, tile clicks, glass fit), NO music, NO voice.",
            "v4": "Locked 45-degree coastal timelapse. 00:00-00:07: Stone courtyard pavers laid, wooden veranda seating and blooming bougainvillea placed cleanly; 00:07-00:10: Sky melts into rich golden sunset as warm amber lanterns glow against turquoise sea; hold hero shot 00:08-00:10. Pure soothing ASMR (pebble clicks, warm light click, gentle ocean waves), NO music, NO voice.",
        }
    if any(k in low for k in ("jar", "snow", "winter", "glass", "train", "terrarium", "globe")):
        return {
            "theme_id": "glass_jar_snow_village",
            "title_vi": "Xây làng tuyết mùa đông thu nhỏ trong lọ thủy tinh ASMR",
            "hook_top": "LÀNG TUYẾT MINI TRONG LỌ THỦY TINH",
            "hook_bottom": "TIMELAPSE XÂY DỰNG ASMR SIÊU THƯ GIÃN",
            "caption": "Dựng cả làng tuyết có tàu hỏa mini trong lọ thủy tinh ASMR — tập sau làm (1) Thác nước nhiệt đới hay (2) Phố cổ đèn lồng?",
            "poll_cta": "Tập sau bạn muốn xây trong lọ thủy tinh (1) Thác nước rừng nhiệt đới hay (2) Phố cổ đèn lồng thu nhỏ?",
            "anchors": "Fixed 45-degree tabletop studio macro tripod camera, vertical 9:16, 3 immutable physical anchors (thick crystal-clear open-top glass apothecary jar centered on dark walnut workbench, warm cozy workshop rim light on left, deep blurred cabin background), strictly locked snowy pine & warm amber cottage palette, ZERO text or watermarks.",
            "kf_c": "Ultra-photorealistic 9:16 macro studio photograph of a finished miniature winter snow village crafted inside a clear crystal glass jar on a dark walnut table: two tiny glowing wooden alpine cottages with warm golden windows, snow-dusted miniature pine trees, curved brass railway track with a tiny vintage steam train, delicate glowing fairy snow sparkle at twilight.",
            "kf_b2": "Same locked 45-degree macro camera and glass jar on walnut table: miniature cottages and pine trees installed inside the jar with bare dark soil and brass track laid, NO snow powder yet, cottage lights OFF, warm studio daylight.",
            "kf_b1": "Same locked 45-degree macro camera and glass jar: sculpted cork terrain hills, tiny stone bridge foundation, and miniature timber cabin frames being assembled inside the jar, no roofs or pine trees yet.",
            "kf_a2": "Same locked 45-degree macro camera and glass jar: neat layered drainage pebbles, charcoal, and smooth dark sculpting clay base inside the clean crystal jar, zero tools in frame.",
            "kf_a1": "Same locked 45-degree macro camera: completely empty dusty antique glass jar resting on the dark walnut workbench before crafting begins.",
            "v1": "00:00-00:02: Crisp macro reveal of empty crystal glass jar on walnut workbench; 00:02-00:09: Fast smooth timelapse prep — glass polished spotless, fine white pebbles and dark sculpting base poured and leveled neatly with tiny tweezers/spoon; 00:09-00:10: Clean pause on prepared jar base, zero tools. Pure macro ASMR (glass wipe, pebble pour, soft clay pat), NO music, NO voice.",
            "v2": "Locked 45-degree macro timelapse inside glass jar. 00:00-00:09: Tiny curved brass railway track pressed neatly, miniature stone bridge glued piece by piece, tiny wooden cottage frames raised cleanly; 00:09-00:10: Clean pause, zero tweezers in frame. Pure crisp ASMR (brass click, tiny wood taps), NO music, NO voice.",
            "v3": "Locked 45-degree macro timelapse inside glass jar. 00:00-00:09: Miniature pitched roofs fitted onto cottages, frosted miniature pine trees planted neatly around curved track, tiny vintage locomotive placed on rails; 00:09-00:10: Clean pause before snowfall. Pure crisp ASMR (soft foliage rustle, crisp miniature clicks), NO music, NO voice.",
            "v4": "Locked 45-degree macro timelapse inside glass jar. 00:00-00:06: Fine sparkling miniature snow dusted softly across roofs and pines; 00:06-00:10: Studio lights dim to cozy twilight as warm golden cottage windows switch on and tiny steam train glides gently around the glowing jar; hold hero frame 00:08-00:10. Pure cozy ASMR (soft snow sift, tiny switch click, gentle mechanical tick), NO music, NO voice.",
        }
    if any(k in low for k in ("rice", "field", "river", "bamboo", "village", "coconut", "tropical")):
        return {
            "theme_id": "rice_field_bamboo_pavilion",
            "title_vi": "Cải tạo chòi cũ giữa cánh đồng lúa xanh thành nhà tre mơ ước ASMR",
            "hook_top": "CHÒI CŨ GIỮA ĐỒNG LÚA → NHÀ TRE MƠ ƯỚC",
            "hook_bottom": "TIMELAPSE CẢI TẠO ASMR SIÊU MƯỢT",
            "caption": "Biến chòi mục giữa ruộng lúa thành nhà tre nghỉ dưỡng 40s ASMR — tập sau cải tạo (1) Nhà gỗ hồ sen hay (2) Quán trà sườn đồi?",
            "poll_cta": "Tập sau bạn muốn cải tạo (1) Nhà gỗ bên hồ sen hay (2) Quán trà đá trên sườn đồi?",
            "anchors": "Fixed 45-degree locked tripod camera, vertical 9:16, 3 immutable physical anchors (left tall coconut palm silhouette, right emerald green rice paddies with irrigation canal, golden Vietnamese afternoon sun), strictly locked warm honey-bamboo & natural white plaster palette, ZERO text or watermarks.",
            "kf_c": "Ultra-photorealistic 9:16 vertical architectural photograph of a serene handcrafted Vietnamese bamboo-and-white-plaster retreat house set amid lush emerald rice fields at twilight: curved thatched-and-bamboo eaves, warm glowing woven rattan pendant lamps, raised wooden veranda overlooking reflective paddy water, stone stepping path.",
            "kf_b2": "Same locked 45-degree tripod camera and coconut/rice-field anchors: finished white plaster walls, woven bamboo roof and open timber veranda installed in bright afternoon sun, lights OFF, bare dirt yard around base.",
            "kf_b1": "Same locked 45-degree tripod camera and anchors: mid-construction with raised brick stilts, poured concrete deck, and vertical honey-bamboo structural pillars & roof ribs standing cleanly, no walls or thatch yet.",
            "kf_a2": "Same locked 45-degree tripod camera and anchors: cleared flat earthen mound beside the emerald rice field with leveled stone footings ready for building, zero debris or workers.",
            "kf_a1": "Same locked 45-degree tripod camera and anchors: collapsing abandoned mud-and-thatch field hut overgrown with wild grass and broken bamboo poles amid green rice fields.",
            "v1": "00:00-00:02: Locked 45-degree reveal of collapsed abandoned hut in green rice fields; 00:02-00:09: Fast smooth timelapse cleanup — rotted thatch removed, weeds cleared, earth leveled and stone footings set neatly; 00:09-00:10: Clean pause on bare foundation pad, zero workers. Pure natural ASMR (bamboo snaps, sweeping, gentle wind in rice stalks), NO music, NO voice.",
            "v2": "Locked 45-degree architectural timelapse. 00:00-00:09: Raised brick foundation built neatly, honey-bamboo columns locked upright, bamboo roof trusses bound swiftly into place; 00:09-00:10: Clean pause on bamboo skeleton, zero tools. Pure tactile ASMR (brick taps, hollow bamboo knocks, rope tightening), NO music, NO voice.",
            "v3": "Locked 45-degree architectural timelapse. 00:00-00:09: Smooth cream-white lime plaster applied to walls, neat layered palm-thatch roof laid row by row, bamboo deck planks clicked cleanly; 00:09-00:10: Clean pause on finished sunlit retreat. Pure crisp ASMR (plaster glide, thatch rustle, wood taps), NO music, NO voice.",
            "v4": "Locked 45-degree architectural timelapse. 00:00-00:07: Stone stepping path, lotus planters, and bamboo loungers placed neatly on veranda; 00:07-00:10: Sunset melts into indigo twilight as warm woven rattan lanterns switch on reflecting over rice-field water; hold hero frame 00:08-00:10. Pure soothing ASMR (stone clicks, gentle evening crickets, soft lamp click), NO music, NO voice.",
        }

    # General renovation fallback rotating across 3 distinct architectural worlds by URL hash
    pool = [
        {
            "theme_id": "zen_garden_teahouse",
            "title_vi": "Cải tạo gian nhà cũ bỏ hoang thành trà thất sân vườn Zen ASMR",
            "hook_top": "NHÀ CŨ BỎ HOANG → TRÀ THẤT SÂN VƯỜN",
            "hook_bottom": "TIMELAPSE CẢI TẠO AI ASMR SIÊU MƯỢT",
            "caption": "Biến nhà gỗ bỏ hoang thành trà thất sân vườn Zen trong 40s ASMR — tập sau cải tạo (1) Gác mái rừng thông hay (2) Hồ cá Koi mini?",
            "poll_cta": "Tập sau bạn muốn cải tạo (1) Căn gác mái giữa rừng thông hay (2) Hồ cá Koi sân vườn mini?",
            "anchors": "Fixed 45-degree locked tripod camera, vertical 9:16, 3 immutable anchors (left sculpted red-maple bonsai tree, right moss-covered garden wall, soft golden-hour courtyard light), strictly locked warm cedar & natural sand-plaster palette, ZERO text or watermarks.",
            "kf_c": "Ultra-photorealistic 9:16 vertical architectural photograph of a restored serene cedar-and-sand-plaster garden teahouse at twilight: sliding shoji-inspired lattice doors glowing with warm amber lantern light, raked white-gravel zen garden, tiny clear stone basin reflecting warm eaves, lush moss.",
            "kf_b2": "Same locked 45-degree tripod camera and maple/wall anchors: finished sand-plaster walls, dark ceramic roof tiles and cedar sliding screens installed in warm daylight, interior lights OFF, bare unfinished soil courtyard.",
            "kf_b1": "Same locked 45-degree tripod camera and anchors: mid-construction with neat stone footing, precision-cut cedar post-and-beam frame rising cleanly, raw brick infill walls, no roof tiles or plaster yet.",
            "kf_a2": "Same locked 45-degree tripod camera and anchors: swept clean bare stone perimeter foundation and raked earth pad ready to rebuild, zero debris or tools.",
            "kf_a1": "Same locked 45-degree tripod camera and anchors: decayed overgrown abandoned wooden shed with collapsed tile roof, broken shutters, and tangled vines under overcast sky.",
            "v1": "00:00-00:02: Locked 45-degree reveal of overgrown collapsing wooden shed; 00:02-00:09: Fast smooth timelapse cleanup — vines cleared, broken tiles lifted, stone foundation swept spotless; 00:09-00:10: Clean pause on bare foundation, zero workers. Pure natural ASMR (tile clinks, sweeping bristles, dry wood snaps), NO music, NO voice.",
            "v2": "Locked 45-degree architectural timelapse. 00:00-00:09: Stone plinth leveled, cedar post-and-beam timber skeleton locked neatly together, neat brick base walls laid rhythmically; 00:09-00:10: Clean pause on timber frame, zero tools. Pure tactile ASMR (wood joinery knocks, crisp brick taps), NO music, NO voice.",
            "v3": "Locked 45-degree architectural timelapse. 00:00-00:09: Smooth sand-plaster troweled cleanly across walls, dark ceramic roof tiles aligned row by row, cedar lattice doors sliding smoothly into tracks; 00:09-00:10: Clean pause on finished teahouse. Pure crisp ASMR (plaster glide, ceramic tile clicks, sliding wood), NO music, NO voice.",
            "v4": "Locked 45-degree architectural timelapse. 00:00-00:07: White zen gravel poured and raked in calm ripples, moss mounds and stone water basin placed; 00:07-00:10: Sky deepens to blue-hour twilight as warm amber interior lanterns glow softly through lattice doors; hold serene hero shot 00:08-00:10. Pure soothing ASMR (gravel rake, water trickle, soft switch click), NO music, NO voice.",
        },
        {
            "theme_id": "pine_forest_attic_cabin",
            "title_vi": "Cải tạo nhà gỗ mục giữa rừng thông thành cabin ấm áp ASMR",
            "hook_top": "NHÀ GỖ MỤC RỪNG THÔNG → CABIN MƠ ƯỚC",
            "hook_bottom": "TIMELAPSE CẢI TẠO AI ASMR SIÊU MƯỢT",
            "caption": "Biến chòi mục giữa rừng thông thành cabin đèn vàng cực chill ASMR — tập sau cải tạo (1) Nhà đá ven biển hay (2) Hồ cá Koi thác tre?",
            "poll_cta": "Tập sau bạn muốn cải tạo (1) Nhà đá ven biển hoàng hôn hay (2) Hồ cá Koi thác tre mini?",
            "anchors": "Fixed 45-degree locked tripod camera, vertical 9:16, 3 immutable anchors (left tall pine tree trunk, right mossy forest boulder & fern slope, crisp misty highland daylight), strictly locked dark roasted-pine & warm stone palette, ZERO text or watermarks.",
            "kf_c": "Ultra-photorealistic 9:16 vertical architectural photograph of a cozy restored A-frame timber-and-stone cabin nestled in misty pine highlands at twilight: tall floor-to-ceiling triangle glass glowing with warm golden hearth light, dark cedar shingle roof, wooden deck with glowing lanterns and stone firepit.",
            "kf_b2": "Same locked 45-degree tripod camera and pine/boulder anchors: completed A-frame timber cabin with dark cedar shingles and panoramic glass front installed in crisp daylight, interior lights OFF, bare forest floor deck.",
            "kf_b1": "Same locked 45-degree tripod camera and anchors: mid-construction with stone foundation pier, triangular dark pine A-frame rafters rising cleanly, bare timber skeleton, no shingles or glass yet.",
            "kf_a2": "Same locked 45-degree tripod camera and anchors: cleared level stone base pad among pine needles ready for framing, zero debris or workers.",
            "kf_a1": "Same locked 45-degree tripod camera and anchors: rotting collapsed forest hunter shack covered in damp moss, fallen pine branches, and splintered planks.",
            "v1": "00:00-00:02: Locked 45-degree reveal of rotting forest shack among tall pines; 00:02-00:09: Fast smooth timelapse cleanup — moss and rotted planks cleared away, stone base swept spotless; 00:09-00:10: Clean pause on bare foundation pad, zero workers. Pure tactile ASMR (wood crack, pine-needle sweep, stone brush), NO music, NO voice.",
            "v2": "Locked 45-degree forest timelapse. 00:00-00:09: Stone foundation piers mortared cleanly, tall triangular pine A-frame beams raised and locked sequentially into place; 00:09-00:10: Clean pause on A-frame skeleton, zero tools. Pure crisp ASMR (heavy timber knocks, mallet taps, mortar scrape), NO music, NO voice.",
            "v3": "Locked 45-degree forest timelapse. 00:00-00:09: Dark cedar roof shingles layered swiftly row by row, tall panoramic glass panes fitted cleanly across triangle front with zero warping; 00:09-00:10: Clean pause on finished sunlit cabin. Pure crisp ASMR (shingle taps, glass seal thud), NO music, NO voice.",
            "v4": "Locked 45-degree forest timelapse. 00:00-00:07: Wooden deck planks, stone pathway, and circular firepit built cleanly; 00:07-00:10: Misty blue twilight settles among pines as warm golden hearth and deck lanterns switch on glowing warmly; hold hero frame 00:08-00:10. Pure soothing ASMR (stone clicks, gentle crackling hearth, mountain breeze), NO music, NO voice.",
        },
        {
            "theme_id": "highland_stream_sanctuary",
            "title_vi": "Cải tạo phế tích bên suối thành nhà gỗ sân vườn mơ ước ASMR",
            "hook_top": "TỪ PHẾ TÍCH → NHÀ GỖ BÊN SUỐI MƠ ƯỚC",
            "hook_bottom": "TIMELAPSE AI ASMR SIÊU MƯỢT (NANO BANANA 3.0)",
            "caption": "Biến phế tích bên suối thành nhà gỗ mơ ước trong 40s ASMR — tập sau cải tạo (1) Nhà đá ven biển hay (2) Làng tuyết lọ thủy tinh?",
            "poll_cta": "Tập sau bạn muốn mình cải tạo (1) Nhà đá ven biển hoàng hôn hay (2) Làng tuyết trong lọ thủy tinh?",
            "anchors": "Fixed 45-degree locked tripod camera, vertical 9:16, 3 immutable physical anchors (left moss boulder, right bamboo grove, foreground clear stream edge), strictly locked natural lime-white & dark teak palette, ZERO text or watermarks.",
            "kf_c": "Ultra-photorealistic 9:16 vertical architectural photograph of a tranquil Vietnamese highland timber-and-stone dream sanctuary beside a clear stream at twilight: warm lime-white plaster walls, handcrafted dark teak roof beams, glowing warm amber interior lantern light, crystal-clear water reflections, lush green ferns.",
            "kf_b2": "Same locked 45-degree tripod camera and moss boulder/bamboo/stream anchors: walls smoothly plastered in warm lime-white color, dark teak roof slats and clear glass windows installed in afternoon daylight, interior lights OFF, bare unfinished soil courtyard.",
            "kf_b1": "Same locked 45-degree tripod camera and anchors: mid-construction stage with stone foundation, neat raw brick lower walls, and precision-cut dark timber columns and structural frame rising cleanly, no plaster or roof tiles yet.",
            "kf_a2": "Same locked 45-degree tripod camera and anchors: freshly cleared bare stone foundation pad and clean soil ready to start building, no bricks, no timber columns, no workers or tools.",
            "kf_a1": "Same locked 45-degree tripod camera and anchors: decayed overgrown abandoned farmhouse ruin with weathered crumbling stone walls, collapsed mossy wooden planks, dense weeds, and rusty debris under overcast daylight.",
            "v1": "00:00-00:02: Crisp locked 45-degree reveal of overgrown abandoned ruin beside stream; 00:02-00:09: Fast smooth timelapse cleanup — weeds, moss, and rotted planks cleared away rapidly, stone foundation swept spotless; 00:09-00:10: Clean pause on bare swept stone foundation, zero workers. Pure natural ASMR (brushing, dry wood snaps, stone scraping, gentle stream), NO music, NO voice.",
            "v2": "Locked 45-degree architectural timelapse. 00:00-00:09: Fast smooth masonry and framing — wet mortar poured, bricks laid neatly row by row, dark timber columns and beams rising precisely into place; 00:09-00:10: Clean pause on completed timber and brick frame, zero tools. Pure tactile ASMR (mortar trowel scrape, crisp brick taps, wood clacks), NO music, NO voice.",
            "v3": "Locked 45-degree architectural timelapse. 00:00-00:09: Smooth lime-white plaster gliding evenly across walls with zero color drift, dark teak roof panels locking tightly overhead, gleaming glass windows sliding cleanly; 00:09-00:10: Clean pause on finished structure. Pure crisp ASMR (plaster blade glide, wood lock, subtle glass thud), NO music, NO voice.",
            "v4": "Locked 45-degree architectural timelapse. 00:00-00:07: Lush green moss garden, ferns, stepping stones, and wooden deck completing cleanly; 00:07-00:10: Sky transitions smoothly into golden blue-hour twilight as warm amber interior lanterns switch on with glowing water reflections; hold serene hero frame 00:08-00:10. Pure soothing ASMR (pebble clicks, soft switch click, twilight stream), NO music, NO voice.",
        },
    ]
    return pool[_stable_pick_index(source_url or clean_title, len(pool))]


def _select_pov_cinema_theme(source_url: str, clean_title: str) -> dict[str, str]:
    pool = [
        {
            "theme_id": "saigon_1960s_rain",
            "title_vi": "POV Điện ảnh AI: Xuyên không chiều mưa Sài Gòn thập niên 1960",
            "hook_top": "GÓC NHÌN POV KHÔNG THỂ RỜI MẮT",
            "hook_bottom": "XUYÊN KHÔNG CHIỀU MƯA SÀI GÒN 1960",
            "caption": "Tỉnh dậy giữa chiều mưa đèn neon Sài Gòn 1960 góc nhìn POV siêu thật — tập sau về (1) Hội An thế kỷ 17 hay (2) Kinh thành Huế thế kỷ 19?",
            "poll_cta": "Tập sau bạn muốn xuyên không về (1) Thương cảng Hội An thế kỷ 17 hay (2) Kinh thành Huế thế kỷ 19?",
            "dna_lock": (
                "WORLD & POV CINEMA DNA LOCK (Nano Banana 3.0): Vertical 9:16 photorealistic 35mm cinema POV framing, "
                "ZERO text banners or watermarks, authentic 1960s Saigon twilight rain-slicked boulevard glowing with warm tungsten shop lamps "
                "and vintage turquoise-amber reflections, strictly locked single first-person perspective (vintage rolled linen cuff holding a classic wooden umbrella handle) consistent across all 4 scenes."
            ),
            "kf1": "[Nano Banana 3.0 — DNA Reference + Scene 1 Opening Hook] Photorealistic 9:16 first-person POV 35mm cinema frame: stepping out from a wooden colonnade into a misty 1960s Saigon rain shower at twilight, glowing warm storefront lights reflected on wet asphalt, classic cream bicycles and vintage trishaws gliding past, vintage rolled linen sleeve holding a wooden umbrella handle at bottom-left, ZERO text or watermarks.",
            "kf2": "[Nano Banana 3.0 — Scene 2 Escalation] Same 1960s Saigon rainy twilight lighting, warm tungsten reflections, and vintage rolled linen sleeve + wooden umbrella DNA from Scene 1: walking past a bustling vintage sidewalk coffee stall with glass phin cups dripping dark coffee, gentle steam rising, retro vinyl warmth and smiling locals under striped canvas awnings, vertical 9:16, ZERO text.",
            "kf3": "[Nano Banana 3.0 — Scene 3 Cinematic Peak] Same locked 1960s Saigon wet-street neon-tungsten palette and POV sleeve DNA: arriving at an open colonial plaza as golden evening clouds break after rain, warm glowing heritage clock tower and classic vintage tram/convertible headlights shimmering across mirror-like rain puddles, breathtaking nostalgic awe reveal centered cleanly, vertical 9:16, ZERO text.",
            "kf4": "[Nano Banana 3.0 — Scene 4 Warm Finale] Same locked 1960s Saigon palette and POV DNA: sitting beside a rain-beaded wooden cafe window looking out over the glowing warm boulevard as a steaming glass of iced-milk coffee rests on the marble table, serene nostalgic twilight glow, clean bottom 25% framing, vertical 9:16, ZERO text.",
        },
        {
            "theme_id": "hoian_17c_harbor",
            "title_vi": "POV Điện ảnh AI: Xuyên không thương cảng Hội An thế kỷ 17 đêm trăng",
            "hook_top": "GÓC NHÌN POV KHÔNG THỂ RỜI MẮT",
            "hook_bottom": "THƯƠNG CẢNG HỘI AN THẾ KỶ 17 ĐÊM TRĂNG",
            "caption": "Bước vào thương cảng Hội An thế kỷ 17 rực rỡ đèn lồng đêm trăng — tập sau về (1) Sài Gòn 1960 hay (2) Kinh thành Huế thế kỷ 19?",
            "poll_cta": "Tập sau bạn muốn xuyên không về (1) Sài Gòn thập niên 1960 hay (2) Kinh thành Huế thế kỷ 19?",
            "dna_lock": (
                "WORLD & POV CINEMA DNA LOCK (Nano Banana 3.0): Vertical 9:16 photorealistic 35mm cinema POV framing, "
                "ZERO text banners or watermarks, authentic 17th-century Hoi An ancient merchant harbor with ochre plaster walls, mossy tiled roofs, "
                "warm crimson-gold silk lanterns reflecting on Thu Bon river under silver moonlight, strictly locked single first-person perspective (indigo woven sleeve holding a warm bamboo oil lamp) across all 4 scenes."
            ),
            "kf1": "[Nano Banana 3.0 — DNA Reference + Scene 1 Opening Hook] Photorealistic 9:16 first-person POV 35mm cinema frame: emerging through an ancient mossy yellow-walled archway into 17th-century Hoi An trading port at twilight, warm crimson and gold silk lanterns swaying softly above damp stone slabs, indigo sleeve holding a bamboo oil lamp at bottom-left, ZERO text.",
            "kf2": "[Nano Banana 3.0 — Scene 2 Escalation] Same 17th-century Hoi An golden-lantern lighting and indigo sleeve + oil lamp DNA from Scene 1: gliding along lively ancient riverside merchant stalls filled with gleaming glazed ceramics, rolled silk fabrics, and aromatic spice baskets under warm lantern light, vertical 9:16, ZERO text.",
            "kf3": "[Nano Banana 3.0 — Scene 3 Cinematic Peak] Same locked 17th-century Hoi An moonlit palette and POV DNA: stepping onto the iconic wooden covered bridge overlooking the wide silver river as majestic wooden merchant junks with glowing lantern sails drift slowly through golden river mist, breathtaking awe reveal, vertical 9:16, ZERO text.",
            "kf4": "[Nano Banana 3.0 — Scene 4 Warm Finale] Same locked Hoi An river palette and POV DNA: first-person hands gently placing a glowing lotus paper lantern onto the mirror-dark river surface as hundreds of floating flower lanterns drift softly toward the moonlit horizon, clean bottom 25% framing, vertical 9:16, ZERO text.",
        },
        {
            "theme_id": "hue_19c_citadel_dawn",
            "title_vi": "POV Điện ảnh AI: Xuyên không kinh thành Huế thế kỷ 19 sương sớm",
            "hook_top": "GÓC NHÌN POV KHÔNG THỂ RỜI MẮT",
            "hook_bottom": "KINH THÀNH HUẾ THẾ KỶ 19 SƯƠNG SỚM",
            "caption": "Bình minh mờ sương bước qua cổng Ngọ Môn thế kỷ 19 góc nhìn POV — tập sau về (1) Sài Gòn 1960 hay (2) Hội An thế kỷ 17?",
            "poll_cta": "Tập sau bạn muốn xuyên không về (1) Sài Gòn thập niên 1960 hay (2) Hội An thế kỷ 17?",
            "dna_lock": (
                "WORLD & POV CINEMA DNA LOCK (Nano Banana 3.0): Vertical 9:16 photorealistic 35mm cinema POV framing, "
                "ZERO text banners or watermarks, authentic 19th-century Hue Imperial Citadel at misty rose-gold dawn, ancient weathered stone walls, "
                "vermilion lacquered pillars, glazed imperial roof tiles, strictly locked first-person perspective (deep emerald silk sleeve holding a folded parchment scroll) across all 4 scenes."
            ),
            "kf1": "[Nano Banana 3.0 — DNA Reference + Scene 1 Opening Hook] Photorealistic 9:16 first-person POV 35mm cinema frame: walking across a mist-draped stone moat bridge toward grand vermilion wooden gates of 19th-century Hue Imperial Citadel as first rose-gold sunrise rays pierce the morning fog, emerald silk sleeve holding a parchment scroll at bottom-left, ZERO text.",
            "kf2": "[Nano Banana 3.0 — Scene 2 Escalation] Same 19th-century Hue misty dawn palette and emerald sleeve DNA from Scene 1: passing beneath soaring carved vermilion wooden colonnades into a vast tranquil lotus pond courtyard where morning incense drifts gently through golden sunbeams, vertical 9:16, ZERO text.",
            "kf3": "[Nano Banana 3.0 — Scene 3 Cinematic Peak] Same locked Hue dawn palette and POV DNA: ascending wide carved dragon-balustrade stone steps revealing the shimmering golden-glazed roofs of the Grand Palace glowing magnificently above drifting valley mist, jaw-dropping awe reveal, vertical 9:16, ZERO text.",
            "kf4": "[Nano Banana 3.0 — Scene 4 Warm Finale] Same locked Hue dawn palette and POV DNA: standing calmly on the upper stone terrace looking across lotus lakes and misty Perfume River under rising warm sunlight as white cranes glide softly across the horizon, clean bottom 25% framing, vertical 9:16, ZERO text.",
        },
        {
            "theme_id": "thanglong_1010_lanterns",
            "title_vi": "POV Điện ảnh AI: Xuyên không về đêm hội đèn lồng Thăng Long 1010",
            "hook_top": "GÓC NHÌN POV KHÔNG THỂ RỜI MẮT",
            "hook_bottom": "XUYÊN KHÔNG ĐÊM LỄ HỘI ĐÈN LỒNG THĂNG LONG",
            "caption": "Tỉnh dậy giữa đêm hội đèn lồng Thăng Long 1010 góc nhìn POV siêu thật — tập sau về (1) Sài Gòn 1960 hay (2) Hội An thế kỷ 17?",
            "poll_cta": "Tập sau bạn muốn xuyên không về (1) Sài Gòn thập niên 1960 hay (2) Hội An thế kỷ 17?",
            "dna_lock": (
                "WORLD & POV CINEMA DNA LOCK (Nano Banana 3.0): Vertical 9:16 photorealistic 35mm cinema POV framing, "
                "ZERO text banners or watermarks, authentic 11th-century Thang Long ancient Vietnamese citadel wooden streets glowing with warm handmade silk lanterns "
                "on wet rain-slicked cobblestones, misty moonlight, strictly locked single first-person explorer perspective (traditional embroidered sleeve & hand-held brass lantern) across all 4 scenes."
            ),
            "kf1": "[Nano Banana 3.0 — DNA Reference + Scene 1 Opening Hook] Photorealistic 9:16 vertical first-person POV cinematic shot: waking up in a misty ancient Vietnamese imperial lane at twilight, wooden gates opening to hundreds of floating warm amber lanterns reflected in rain puddles, embroidered sleeve holding a small brass lantern at bottom-left, ZERO text.",
            "kf2": "[Nano Banana 3.0 — Scene 2 Escalation] Same locked 11th-century Thang Long rain-slicked street, lantern palette, and embroidered sleeve + brass lantern DNA from Scene 1: walking past bustling night-market stalls with handcrafted clay pottery, steaming broth rising into cool night air, and passing royal guards with glowing torches, vertical 9:16, ZERO text.",
            "kf3": "[Nano Banana 3.0 — Scene 3 Cinematic Peak] Same locked Thang Long golden-amber lantern palette and POV DNA: stepping onto a stone bridge overlooking the dark river as a massive illuminated golden dragon lantern boat glides silently through river mist under starry skies, jaw-dropping awe reveal, vertical 9:16, ZERO text.",
            "kf4": "[Nano Banana 3.0 — Scene 4 Warm Finale] Same locked Thang Long world DNA: first-person POV hands gently releasing a glowing golden paper sky lantern from the bridge as it rises into a sea of hundreds of golden lights over ancient curved citadel roofs, clean bottom 25% framing, vertical 9:16, ZERO text.",
        },
    ]
    return pool[_stable_pick_index(source_url or clean_title, len(pool))]


def _build_flow_kit_and_content(
    cand: SelectedSlotCandidate,
) -> tuple[str, str, str, str, str, list[ScriptBeatSpec], list[str], FlowProductionKit]:
    """Generate dynamic, anti-repeat Google Flow Ultra (Nano Banana 3.0 + Omni 1.2 Flash 10s / Veo 3.1 - Lite 8s) kit."""
    it = cand.scored.item
    clean_title = _clean_source_title(it.title)
    views_label = _format_views(it.views)
    arch = cand.scored.archetype
    hashtags = _clean_niche_hashtags(arch)

    if arch in ("miniature_asmr_timelapse", "impossible_asmr_visual"):
        theme = _select_timelapse_theme(clean_title, it.url)
        title_vi = theme["title_vi"]
        hook_top = theme["hook_top"]
        hook_bottom = theme["hook_bottom"]
        poll_cta = theme["poll_cta"]
        caption = theme["caption"]
        dna_lock = f"DIORAMA / ARCHITECTURE DNA LOCK (Nano Banana 3.0 — {theme['theme_id']}): {theme['anchors']}"
        scenes = [
            FlowScenePrompt(
                scene_index=1,
                duration_sec=10,
                keyframe_model=FLOW_IMAGE_MODEL,
                video_model=FLOW_VIDEO_PRIMARY_MODEL,
                fallback_video_model=FLOW_VIDEO_FALLBACK_MODEL,
                keyframe_prompt=(
                    f"[Nano Banana 3.0 — KEYFRAME C (Final Dream State FIRST) + KEYFRAME A1 (Before Ruin) & A2 (Cleared Base)] "
                    f"STEP 1 (KF C): {theme['kf_c']} {dna_lock} || "
                    f"STEP 4 (KF A2 from B1): {theme['kf_a2']} || "
                    f"STEP 5 (KF A1 from A2): {theme['kf_a1']}"
                ),
                video_prompt=f"Start Frame = Keyframe A1 -> End Frame = Keyframe A2. {theme['v1']}",
                camera_and_anchors=theme["anchors"],
                audio_cue="Pure tactile cleanup & site-prep ASMR only, NO BGM, NO voice.",
                chain_instruction="Tạo ngược 5 Keyframe bằng Nano Banana 3 (C -> B2 -> B1 -> A2 -> A1, mỗi ảnh gắn ảnh trước làm tham chiếu khóa 100% góc máy) -> Video 1 nối A1 -> A2 bằng Start/End Frame.",
            ),
            FlowScenePrompt(
                scene_index=2,
                duration_sec=10,
                keyframe_model=FLOW_IMAGE_MODEL,
                video_model=FLOW_VIDEO_PRIMARY_MODEL,
                fallback_video_model=FLOW_VIDEO_FALLBACK_MODEL,
                keyframe_prompt=f"[Nano Banana 3.0 — KEYFRAME B1 (Structural Frame — attach KF B2/C as reference)] {theme['kf_b1']}",
                video_prompt=f"Start Frame = Keyframe A2 -> End Frame = Keyframe B1. {theme['v2']}",
                camera_and_anchors="Exact same locked 45° tripod & 3 anchors as Keyframe C; zero zoom or pan drift.",
                audio_cue="Pure tactile masonry/framing ASMR only, NO BGM, NO voice.",
                chain_instruction="Video 2 gắn Start Frame = Keyframe A2, End Frame = Keyframe B1 trên Omni 1.2 Flash (720p, 10s).",
            ),
            FlowScenePrompt(
                scene_index=3,
                duration_sec=10,
                keyframe_model=FLOW_IMAGE_MODEL,
                video_model=FLOW_VIDEO_PRIMARY_MODEL,
                fallback_video_model=FLOW_VIDEO_FALLBACK_MODEL,
                keyframe_prompt=f"[Nano Banana 3.0 — KEYFRAME B2 (Finished Shell — attach KF C as reference)] {theme['kf_b2']}",
                video_prompt=f"Start Frame = Keyframe B1 -> End Frame = Keyframe B2. {theme['v3']}",
                camera_and_anchors="Exact same locked 45° tripod & palette match with Keyframe C.",
                audio_cue="Pure crisp plastering/roofing/finishing ASMR only, NO BGM, NO voice.",
                chain_instruction="Video 3 gắn Start Frame = Keyframe B1, End Frame = Keyframe B2 trên Omni 1.2 Flash (720p, 10s).",
            ),
            FlowScenePrompt(
                scene_index=4,
                duration_sec=10,
                keyframe_model=FLOW_IMAGE_MODEL,
                video_model=FLOW_VIDEO_PRIMARY_MODEL,
                fallback_video_model=FLOW_VIDEO_FALLBACK_MODEL,
                keyframe_prompt=f"[Nano Banana 3.0 — KEYFRAME C (Final Dream Sanctuary — reuse exact KF C generated first)] {theme['kf_c']}",
                video_prompt=f"Start Frame = Keyframe B2 -> End Frame = Keyframe C. {theme['v4']}",
                camera_and_anchors="Exact same locked 45° tripod; golden twilight payoff at 00:07-00:10.",
                audio_cue="Pure soothing finishing, water/lantern ASMR only, NO BGM, NO voice.",
                chain_instruction="Video 4 gắn Start Frame = Keyframe B2, End Frame = Keyframe C gốc -> tải đủ 5 ảnh + 4 video 720p, chạy stage-flow --stitch.",
            ),
        ]
        flow_kit = FlowProductionKit(
            image_model=FLOW_IMAGE_MODEL,
            video_primary_model=FLOW_VIDEO_PRIMARY_MODEL,
            video_fallback_model=FLOW_VIDEO_FALLBACK_MODEL,
            forbidden_models=["Omni 1.1 Flash", "Nano Banana 2.1"],
            aspect_ratio="9:16",
            target_duration_sec=39,
            workflow_style=f"Reverse-Keyframe 5-Frame Lock (C -> B2 -> B1 -> A2 -> A1) + 4 Start/End Videos [{theme['theme_id']}]",
            dna_lock_sheet=dna_lock,
            cleanup_rule=".agents/rules/google-flow-download-cleanup.md (tải đủ keyframe + video 720p, ffprobe pass, xóa đúng phiên trên Flow)",
            scenes=scenes,
            post_process_note=(
                "Sau khi tải 5 ảnh keyframe + 4 clip 720p về máy, chạy `python -m znegop_trend_bot.cli stage-flow <slot_dir> "
                "--frames ... --clips ... --trim-overlap 0.3 --stitch` để xác minh ffprobe, ghép 1080x1920 H.264 -14 LUFS và xuất QA sheet."
            ),
        )
        beats = [
            ScriptBeatSpec(
                index=1,
                label="Cảnh 1 (0-10s)",
                card_style="flow_scene",
                banner_top=hook_top,
                banner_bottom=hook_bottom,
                card_title="Dọn sạch hiện trạng & Khóa góc máy 45°",
                narration="Dọn sạch hiện trạng ban đầu trong khung hình tĩnh 45 độ, âm thanh ASMR sắc nét.",
                sfx_cue="asmr_sweep_stone",
            ),
            ScriptBeatSpec(
                index=2,
                label="Cảnh 2 (10-20s)",
                card_style="flow_scene",
                card_title="Dựng móng & Kết cấu chính từng nhịp 1 giây",
                narration="Thi công kết cấu móng và khung chính siêu khít theo nhịp ASMR đều tay.",
                sfx_cue="asmr_brick_mortar",
            ),
            ScriptBeatSpec(
                index=3,
                label="Cảnh 3 (20-30s)",
                card_style="flow_scene",
                card_title="Hoàn thiện vỏ tường, mái & chi tiết khóa màu",
                narration="Hoàn thiện bề mặt và mái đồng nhất 100% màu sắc với khung hình đích.",
                sfx_cue="asmr_plaster_wood",
            ),
            ScriptBeatSpec(
                index=4,
                label="Cảnh 4 (30-40s)",
                card_style="flow_scene",
                card_title="Tiểu cảnh, ánh đèn hoàng hôn & Chốt Poll",
                narration="Hoàn thiện cảnh quan, ánh sáng hoàng hôn ấm áp và giữ 2 giây sạch cuối clip.",
                sfx_cue="asmr_water_switch",
            ),
        ]
    else:
        # ai_daily_life_family or pov_history_cinema_ai (100% original Vietnamese cinematic adaptation, zero copyrighted IP)
        is_pov = arch == "pov_history_cinema_ai"
        if is_pov:
            pov = _select_pov_cinema_theme(it.url, clean_title)
            title_vi = pov["title_vi"]
            hook_top = pov["hook_top"]
            hook_bottom = pov["hook_bottom"]
            poll_cta = pov["poll_cta"]
            caption = pov["caption"]
            dna_lock = pov["dna_lock"]
            scene_1_kf = f"{pov['kf1']} {dna_lock}"
            scene_2_kf = pov["kf2"]
            scene_3_kf = pov["kf3"]
            scene_4_kf = pov["kf4"]
        else:
            is_pet = any(k in clean_title.lower() for k in ("cat", "kitten", "dog", "puppy", "pet", "paws", "mèo", "chó"))
            if is_pet:
                title_vi = f"Micro-Story AI Cảm động ({views_label} view): Món quà nhỏ dưới mưa của mèo con"
                hook_top = "KHOẢNH KHẮC AI CHẠM TIM NGƯỜI XEM"
                hook_bottom = "MÓN QUÀ NHỎ DƯỚI MƯA CỦA MÈO CON"
                poll_cta = "Xem xong bạn chấm cái kết này (1) 10 điểm quá ấm lòng hay (2) Làm tiếp Phần 2?"
                caption = "Chú mèo con đội mưa mang quà nhỏ về cho mẹ cực ấm lòng — bạn chấm (1) 10 điểm hay (2) Làm tiếp Phần 2?"
                dna_lock = (
                    "PET & WORLD DNA LOCK (Nano Banana 3.0): Vertical 9:16 hyper-photorealistic 35mm cinema framing, "
                    "ZERO text banners or watermarks, consistent tiny fluffy orange tabby kitten with one damp ear and a gentle mother ginger cat "
                    "in a cozy warm-lit rainy Vietnamese neighborhood alley, locked fur texture & lighting across all 4 scenes."
                )
                scene_1_kf = (
                    f"[Nano Banana 3.0 — DNA Reference + Scene 1 Opening Hook] Photorealistic 9:16 vertical cinematic frame: "
                    f"tiny fluffy orange tabby kitten sheltering beneath a glowing doorway overhang in gentle evening rain, big glistening expressive eyes clutching a tiny yellow marigold flower in its mouth, warm doorway rim light. {dna_lock}"
                )
                scene_2_kf = (
                    "[Nano Banana 3.0 — Scene 2 Escalation] Exact same locked tiny orange tabby kitten and rainy evening Vietnamese alley DNA from Scene 1: "
                    "kitten carefully stepping across rain puddles carrying the bright yellow flower past warm lit porches, tiny wet paws splashing softly, vertical 9:16, ZERO text."
                )
                scene_3_kf = (
                    "[Nano Banana 3.0 — Scene 3 Heartwarming Peak] Exact same locked tiny orange tabby kitten and gentle mother ginger cat DNA: "
                    "kitten arrives under a warm wooden porch shelter and gently sets the yellow marigold flower in front of tired mother cat, mother cat eyes widening softly in warm golden light, vertical 9:16, ZERO text."
                )
                scene_4_kf = (
                    "[Nano Banana 3.0 — Scene 4 Warm Resolution] Exact same locked mother cat and orange kitten DNA: "
                    "mother cat curling warmly around the tiny kitten beside the glowing yellow flower as soft rain falls peacefully outside the dry cozy porch, clean bottom 25% framing, vertical 9:16, ZERO text."
                )
            else:
                title_vi = "Micro-Story AI Đời thường Việt hóa: Mâm cơm tối bất ngờ của hai bố con"
                hook_top = "TÌNH HUỐNG AI ĐỜI THẬT QUÁ CẢM ĐỘNG"
                hook_bottom = "MÂM CƠM TỐI BẤT NGỜ DƯỚI MÁI HIÊN"
                poll_cta = "Xem xong bạn chấm cái kết này (1) 10 điểm quá ấm lòng hay (2) Làm tiếp Phần 2 bất ngờ hơn?"
                caption = "Khoảnh khắc mâm cơm tối của hai bố con chạm tim người xem — bạn chấm (1) 10 điểm hay (2) Hóng Phần 2?"
                dna_lock = (
                    "FAMILY & WORLD DNA LOCK (Nano Banana 3.0): Vertical 9:16 photorealistic Vietnamese cinema framing, "
                    "ZERO text banners or watermarks, natural warm tungsten kitchen/porch lighting, single consistent Vietnamese father (late 30s, simple dark polo) "
                    "and cheerful 6-year-old child (yellow t-shirt) locked via Nano Banana 3.0 reference sheet across all 4 scenes."
                )
                scene_1_kf = (
                    f"[Nano Banana 3.0 — DNA Reference + Scene 1 Opening Hook] Photorealistic 9:16 vertical cinematic frame "
                    f"set in a cozy authentic Vietnamese home kitchen at dusk: tired father returning through warm glowing doorway noticing tiny crooked bowls neatly lined up on the wooden dinner table, shallow depth of field. {dna_lock}"
                )
                scene_2_kf = (
                    "[Nano Banana 3.0 — Scene 2 Escalation] Same locked Vietnamese father & 6-year-old child DNA from Scene 1: "
                    "child proudly stepping out wearing an oversized kitchen apron holding a steaming bowl of egg soup with careful focused eyes, warm golden lighting, vertical 9:16, ZERO text."
                )
                scene_3_kf = (
                    "[Nano Banana 3.0 — Scene 3 Twist / Emotional Peak] Exact same locked father & child DNA: "
                    "father taking first spoonful, pausing in surprise before breaking into a deeply touched warm smile as child beams proudly beside the table, golden rim light, vertical 9:16, ZERO text."
                )
                scene_4_kf = (
                    "[Nano Banana 3.0 — Scene 4 Warm Resolution] Exact same locked family & kitchen DNA: "
                    "father hugging child warmly at the glowing wooden dinner table as evening breeze gently sways doorway curtains, clean bottom 25% framing, vertical 9:16, ZERO text."
                )
        scenes = [
            FlowScenePrompt(
                scene_index=1,
                duration_sec=10,
                keyframe_model=FLOW_IMAGE_MODEL,
                video_model=FLOW_VIDEO_PRIMARY_MODEL,
                fallback_video_model=FLOW_VIDEO_FALLBACK_MODEL,
                keyframe_prompt=scene_1_kf,
                video_prompt=(
                    "00:00-00:02: Instant emotional/visual hook — camera pushes gently in on immediate wonder/tension; "
                    "00:02-00:09: Smooth realistic micro-expressions and natural cinematic movement, zero morphing; "
                    "00:09-00:10: Clean cut point on focal beat. Natural ambient SFX + authentic crisp sound, NO distracting overlay text."
                ),
                camera_and_anchors="Handheld subtle 35mm cinema lens, locked world & subject DNA from Nano Banana 3.0.",
                audio_cue="Ambient rain/street footsteps, crisp natural foley, emotional subtle silence beat.",
                chain_instruction="Tạo bộ ảnh khóa DNA bằng Nano Banana 3 trước -> dùng ảnh Scene 1 làm Start Frame duy nhất (để trống End Frame) cho Omni 1.2 Flash (720p, 10s).",
            ),
            FlowScenePrompt(
                scene_index=2,
                duration_sec=10,
                keyframe_model=FLOW_IMAGE_MODEL,
                video_model=FLOW_VIDEO_PRIMARY_MODEL,
                fallback_video_model=FLOW_VIDEO_FALLBACK_MODEL,
                keyframe_prompt=scene_2_kf,
                video_prompt=(
                    "Continue smoothly from Scene 1 visual world. Escalating action beat with clear physical interaction "
                    "(hand reaching, doorway opening, or dynamic crowd/atmosphere shift) creating Pattern Interrupt before 45% mark. Natural audio."
                ),
                camera_and_anchors="Medium close-up 50mm lens, consistent lighting temperature & DNA lock.",
                audio_cue="Wood creak, footsteps, warm street murmur / natural reaction sound.",
                chain_instruction="Gắn KF1 làm ảnh tham chiếu tạo KF2 bằng Nano Banana 3 -> dùng KF2 làm Start Frame duy nhất cho Omni 1.2 Flash 10s.",
            ),
            FlowScenePrompt(
                scene_index=3,
                duration_sec=10,
                keyframe_model=FLOW_IMAGE_MODEL,
                video_model=FLOW_VIDEO_PRIMARY_MODEL,
                fallback_video_model=FLOW_VIDEO_FALLBACK_MODEL,
                keyframe_prompt=scene_3_kf,
                video_prompt=(
                    "00:00-00:01: Brief 0.4s tense quiet beat; 00:01-00:08: Heartwarming or jaw-dropping reveal payoff with crisp realistic atmosphere; "
                    "00:08-00:10: Hold hero shot cleanly inside TikTok Safe Zone (subject centered y=30-65%)."
                ),
                camera_and_anchors="Slow dolly-in shot, hero focal point centered in upper-middle Safe Zone.",
                audio_cue="0.4s quiet beat -> warm cinematic ambient swell, gentle river/drum resonance.",
                chain_instruction="Gắn KF1 làm tham chiếu tạo KF3 bằng Nano Banana 3 -> dùng KF3 làm Start Frame duy nhất cho Omni 1.2 Flash 10s.",
            ),
            FlowScenePrompt(
                scene_index=4,
                duration_sec=8,
                keyframe_model=FLOW_IMAGE_MODEL,
                video_model=FLOW_VIDEO_FALLBACK_MODEL,
                fallback_video_model=FLOW_VIDEO_PRIMARY_MODEL,
                keyframe_prompt=scene_4_kf,
                video_prompt=(
                    "Gentle cinematic pull-back revealing full glowing warm scene; "
                    "steady final 2 seconds clean for TikTok end-screen viewing. Natural ambient sound."
                ),
                camera_and_anchors="Smooth slow pull-back 35mm, clean bottom 25% & right 18% Safe Zone.",
                audio_cue="Soft warm ambient resolve, natural soundscape.",
                chain_instruction="Gắn KF3 làm tham chiếu tạo KF4 -> gen Veo 3.1 - Lite 8s (hoặc Omni 1.2 Flash 10s) -> chạy `stage-flow --trim-overlap 0.0 --stitch`.",
            ),
        ]
        flow_kit = FlowProductionKit(
            image_model=FLOW_IMAGE_MODEL,
            video_primary_model=FLOW_VIDEO_PRIMARY_MODEL,
            video_fallback_model=FLOW_VIDEO_FALLBACK_MODEL,
            forbidden_models=["Omni 1.1 Flash", "Nano Banana 2.1"],
            aspect_ratio="9:16",
            target_duration_sec=38,
            workflow_style="Nano Banana 3.0 Character/World DNA Lock + 4-Scene Start-Frame Omni 1.2 Flash / Veo 3.1 - Lite",
            dna_lock_sheet=dna_lock,
            cleanup_rule=".agents/rules/google-flow-download-cleanup.md (tải đủ keyframe + video 720p, ffprobe pass, xóa đúng phiên trên Flow)",
            scenes=scenes,
            post_process_note=(
                "Sau khi tải 4 ảnh keyframe + 4 clip 720p về máy, chạy `python -m znegop_trend_bot.cli stage-flow <slot_dir> "
                "--frames ... --clips ... --trim-overlap 0.0 --stitch` để xác minh ffprobe, nối đa cảnh -14 LUFS chuẩn 1080x1920 H.264."
            ),
        )
        beats = [
            ScriptBeatSpec(
                index=1,
                label="Cảnh 1 (0-10s)",
                card_style="flow_scene",
                banner_top=hook_top,
                banner_bottom=hook_bottom,
                card_title="Mở cảnh cuốn hút ngay 2 giây đầu",
                narration="Mở thẳng khung hình điện ảnh đầy cảm xúc, khóa DNA bối cảnh bằng Nano Banana 3.",
                sfx_cue="ambient_hook",
            ),
            ScriptBeatSpec(
                index=2,
                label="Cảnh 2 (10-20s)",
                card_style="flow_scene",
                card_title="Leo thang tình huống & Pattern Interrupt",
                narration="Đẩy nhịp chuyển cảnh và chiều sâu không gian trước mốc 45% thời lượng.",
                sfx_cue="tension_shift",
            ),
            ScriptBeatSpec(
                index=3,
                label="Cảnh 3 (20-30s)",
                card_style="flow_scene",
                card_title="Cao trào bất ngờ & Đảo ngược kỳ vọng",
                narration="Chèn 0.4 giây tĩnh lặng rồi bung khoảnh khắc cao trào giữa vùng an toàn.",
                sfx_cue="emotional_payoff",
            ),
            ScriptBeatSpec(
                index=4,
                label="Cảnh 4 (30-38s)",
                card_style="flow_scene",
                card_title="Khép màn & Gợi mở Phần 2",
                narration="Lùi máy nhẹ khép khung hình ấm áp, giữ 2 giây cuối sạch dẫn sang Poll bình luận.",
                sfx_cue="warm_outro",
            ),
        ]

    return title_vi, hook_top, hook_bottom, caption, poll_cta, beats, hashtags, flow_kit


def build_episode_plan(
    cand: SelectedSlotCandidate,
    *,
    run_date: str,
    date_output_dir: Path,
) -> ZnegopEpisodePlan:
    """Create full ZnegopEpisodePlan + write script.md, brief.json or flow_prompts.md, and rubric.json."""
    it = cand.scored.item
    bp = build_upgrade_blueprint(cand.scored, verification=cand.verification)
    sched_hhmm = SLOT_SCHEDULE_TIMES[cand.slot]
    sched_iso = f"{run_date}T{sched_hhmm}:00"
    base_slug = slugify_vi(it.title, max_len=36)
    slot_slug = f"{cand.slot}_{base_slug}"
    ep_dir = date_output_dir / slot_slug
    ep_dir.mkdir(parents=True, exist_ok=True)

    upgrade_axes = [
        UpgradeAxisSpec(
            axis=ax.axis,
            original_gap=ax.original_gap,
            better_version_plan=ax.better_version_plan,
        )
        for ax in bp.upgrade_matrix_5_axes
    ]

    brief_path_str = ""
    flow_prompts_path_str = ""
    flow_kit: FlowProductionKit | None = None
    voice_profile = f"{DEFAULT_TTS_VOICE} ({DEFAULT_TTS_RATE})"

    if cand.engine_track == "local_remotion":
        (
            title_vi,
            hook_top,
            hook_bottom,
            caption,
            poll_cta,
            beats,
            hashtags,
            keyword,
        ) = _build_local_content(cand)

        brief = CustomVideoBrief(
            slug=slot_slug,
            topic=title_vi,
            niche=cand.scored.archetype_label,
            channel_name=ZNEGOP_DISPLAY_NAME,
            source_label=f"znegop-radar/{it.source}",
            source_url=it.url,
            funnel="TOFU",
            template="B" if cand.scored.archetype == "faceless_explainer_3d_2d" else "E",
            hook_top_pill=hook_top,
            hook_bottom_pill=hook_bottom,
            beats=[
                CustomBeatInput(
                    label=b.label,
                    card_style=b.card_style,  # type: ignore[arg-type]
                    banner_top=b.banner_top,
                    banner_bottom=b.banner_bottom,
                    show_banner=True,
                    card_title=b.card_title,
                    card_subtitle=b.card_subtitle,
                    callout_badge=b.callout_badge,
                    bullets=b.bullets,
                    highlight_index=0,
                    red_flash=b.red_flash,
                    narration=b.narration,
                    sfx_cue=b.sfx_cue,
                )
                for b in beats
            ],
            youtube_title=title_vi[:95],
            youtube_description=f"{caption}\n\n" + " ".join(f"#{t}" for t in hashtags),
            tiktok_caption=caption,
            hashtags=hashtags,
            keyword_comment_prompt=keyword,
            tts_provider=DEFAULT_TTS_PROVIDER,
            voice=DEFAULT_TTS_VOICE,
            rate=DEFAULT_TTS_RATE,
            renderer="auto",
            visual_theme="classic",
            is_ai_generated=True,
            target_channels=[ZNEGOP_CHANNEL_KEY],
        )
        # Cross-verify with custom_video_bot auditor right away
        built_script = build_video_script_from_brief(brief)
        custom_audit = audit_custom_script_rubric(built_script)
        brief_path = ep_dir / "brief.json"
        brief_path.write_text(brief.model_dump_json(indent=2), encoding="utf-8")
        brief_path_str = str(brief_path)
        initial_status = "PLANNED"
        extra_meta = {
            "selection_reason": cand.selection_reason,
            "custom_video_bot_rubric_score": custom_audit.total_score,
            "custom_video_bot_rubric_passed": custom_audit.passed,
        }
    else:
        (
            title_vi,
            hook_top,
            hook_bottom,
            caption,
            poll_cta,
            beats,
            hashtags,
            flow_kit,
        ) = _build_flow_kit_and_content(cand)
        voice_profile = "Native ASMR / Flow Audio (-14 LUFS)"
        (ep_dir / "flow_raw").mkdir(parents=True, exist_ok=True)
        flow_prompts_path = ep_dir / "flow_prompts.md"
        flow_prompts_path.write_text(
            render_flow_prompts_markdown(title_vi, cand, flow_kit, poll_cta, caption, hashtags, ep_dir),
            encoding="utf-8",
        )
        flow_prompts_path_str = str(flow_prompts_path)
        initial_status = "PENDING_FLOW_GEN"
        extra_meta = {
            "selection_reason": cand.selection_reason,
            "flow_raw_dir": str(ep_dir / "flow_raw"),
        }

    ep = ZnegopEpisodePlan(
        slot=cand.slot,
        scheduled_time=sched_hhmm,
        scheduled_at_iso=sched_iso,
        slug=slot_slug,
        engine_track=cand.engine_track,
        status=initial_status,  # type: ignore[arg-type]
        source_item_id=it.item_id,
        source_title=it.title,
        source_url=it.url,
        source_platform=it.source,
        source_author=it.author_handle or it.author_name,
        source_archetype=cand.scored.archetype,
        source_archetype_label=cand.scored.archetype_label,
        radar_score=cand.scored.score.total_score,
        vn_saturation_level=bp.vn_saturation_level,
        title_vi=title_vi,
        hook_top_pill=hook_top,
        hook_bottom_pill=hook_bottom,
        tiktok_caption=caption,
        hashtags=hashtags,
        comment_poll_cta=poll_cta,
        voice_profile=voice_profile,
        upgrade_matrix_5_axes=upgrade_axes,
        script_beats=beats,
        flow_kit=flow_kit,
        output_dir=str(ep_dir),
        brief_json_path=brief_path_str,
        flow_prompts_md_path=flow_prompts_path_str,
        extra=extra_meta,
    )

    rubric = audit_znegop_episode(ep)
    ep.rubric = rubric
    if not rubric.passed:
        ep.status = "QA_FAILED"

    (ep_dir / "rubric.json").write_text(
        json.dumps(rubric.model_dump(mode="json"), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (ep_dir / "script.md").write_text(render_episode_script_markdown(ep), encoding="utf-8")
    ep.save_json(ep_dir / "episode_plan.json")
    return ep


def render_flow_prompts_markdown(
    title_vi: str,
    cand: SelectedSlotCandidate,
    kit: FlowProductionKit,
    poll_cta: str,
    caption: str,
    hashtags: list[str],
    ep_dir: Path,
) -> str:
    lines = [
        f"# Google Flow Ultra Production Kit — {title_vi}",
        "",
        f"> **Kênh đích khóa cứng:** `@znegop.studio` (`tiktok_3`) · **Khung giờ dự kiến:** `{SLOT_SCHEDULE_TIMES[cand.slot]}`",
        f"> **Model Ảnh / Keyframe:** **`{kit.image_model}`**",
        f"> **Model Video Chính:** **`{kit.video_primary_model}`** (`720p`, `10s`) · **Dự phòng:** **`{kit.video_fallback_model}`** (`8s`)",
        f"> **Model Bị Cấm Tuyệt Đối:** `{', '.join(kit.forbidden_models)}`",
        f"> **Quy chuẩn Tải & Dọn Sạch Flow:** `{kit.cleanup_rule}`",
        f"> **Nguồn cảm hứng Radar:** [{cand.scored.item.title}]({cand.scored.item.url}) (`{cand.scored.score.total_score:.1f}/100`)",
        "",
        "## 1. DNA Lock Sheet (`Nano Banana 3.0`)",
        "",
        f"```text\n{kit.dna_lock_sheet}\n```",
        "",
        f"## 2. Chuỗi {len(kit.scenes)} Cảnh Nối Xích (`{kit.aspect_ratio}`)",
        "",
    ]
    for sc in kit.scenes:
        lines.extend(
            [
                f"### Cảnh {sc.scene_index} (`{sc.duration_sec}s` · Ảnh: `{sc.keyframe_model}` · Video: `{sc.video_model}` / `{sc.fallback_video_model}`)",
                f"- **Khóa góc máy & Mỏ neo:** {sc.camera_and_anchors}",
                f"- **Hướng dẫn nối khung hình:** {sc.chain_instruction}",
                f"- **Âm thanh:** {sc.audio_cue}",
                "",
                "**Prompt Ảnh Keyframe (`Nano Banana 3.0`):**",
                f"```text\n{sc.keyframe_prompt}\n```",
                "",
                f"**Prompt Video (`{sc.video_model}` / `{sc.fallback_video_model}`):**",
                f"```text\n{sc.video_prompt}\n```",
                "",
            ]
        )
    lines.extend(
        [
            "## 3. Hậu kỳ & Nạp vào Hàng đợi Đăng `@znegop.studio`",
            "",
            f"1. Tải đầy đủ ảnh keyframe + video `720p` gốc về: `{ep_dir / 'flow_raw'}` (`scene_01.mp4`, `scene_02.mp4`, ...).",
            "2. Xác minh toàn vẹn tệp (`> 0 bytes` / `ffprobe` pass) rồi xóa sạch đúng các ảnh & video của phiên này khỏi thư viện Google Flow.",
            f"3. {kit.post_process_note}",
            "",
            "## 4. Gói Đăng TikTok (`@znegop.studio` / `tiktok_3`)",
            "",
            f"- **Caption:** {caption}",
            f"- **Poll Bình luận Ghim:** {poll_cta}",
            f"- **Hashtags:** {' '.join('#' + h for h in hashtags)}",
            "",
        ]
    )
    return "\n".join(lines)


def render_episode_script_markdown(ep: ZnegopEpisodePlan) -> str:
    rubric_line = (
        f"**{ep.rubric.total_score}/100** (`{'PASS' if ep.rubric.passed else 'FAIL'}`)"
        if ep.rubric
        else "Chưa chấm"
    )
    lines = [
        f"# Kịch bản `@znegop.studio` — Slot `{ep.slot.upper()}` (`{ep.scheduled_time}`): {ep.title_vi}",
        "",
        f"> **Slug:** `{ep.slug}` · **Engine:** `{ep.engine_track}` · **Trạng thái:** `{ep.status}` · **Rubric:** {rubric_line}",
        f"> **Lịch hẹn Zernio (`tiktok_3`):** `{ep.scheduled_at_iso}` (`Asia/Ho_Chi_Minh`)",
        f"> **Nguồn Radar:** [{ep.source_title}]({ep.source_url}) (`{ep.source_platform}` · `{ep.radar_score:.1f}/100`)",
        f"> **Hook 0–3s:** `{ep.hook_top_pill}` / `{ep.hook_bottom_pill}`",
        "",
        "## 1. Ma trận Nâng cấp 5 Trục (*Beat-the-Original*)",
        "",
        "| Trục | Lỗ hổng bản gốc | Phương án nâng cấp |",
        "|---|---|---|",
    ]
    for ax in ep.upgrade_matrix_5_axes:
        lines.append(f"| **{ax.axis}** | {ax.original_gap} | {ax.better_version_plan} |")

    lines.extend(["", "## 2. Kịch bản Chi tiết theo Nhịp", ""])
    for b in ep.script_beats:
        lines.append(f"### {b.index}. {b.label} — {b.card_title} (`{b.card_style}`)")
        if b.bullets:
            for bl in b.bullets:
                lines.append(f"- {bl}")
        lines.append(f"- **Lời dẫn / Hành động:** {b.narration}")
        if b.sfx_cue:
            lines.append(f"- **SFX / Âm thanh:** `{b.sfx_cue}`")
        lines.append("")

    lines.extend(
        [
            "## 3. Metadata TikTok (`@znegop.studio` / `tiktok_3`)",
            "",
            f"- **Caption:** {ep.tiktok_caption}",
            f"- **Poll Bình luận:** {ep.comment_poll_cta}",
            f"- **Hashtags (`{len(ep.hashtags)}`):** {' '.join('#' + h for h in ep.hashtags)}",
            f"- **Giọng / Âm thanh:** `{ep.voice_profile}`",
            "",
        ]
    )
    return "\n".join(lines)


def render_daily_plan_markdown(plan: DailyZnegopPlan) -> str:
    lines = [
        f"# Kế hoạch 2 Video Hằng ngày cho `@znegop.studio` (`tiktok_3`) — {plan.run_date}",
        "",
        f"> **Thời điểm lập:** `{plan.generated_at}` · **Chế độ:** `{plan.mode}` · **Báo cáo Radar nguồn:** `{plan.radar_source_path}`",
        f"> **Kênh đích khóa cứng:** `{plan.channel_handle}` (`{plan.channel_key}`) · **Trần ngày:** `{plan.daily_limit}` video (`09:00` & `20:00`)",
        f"> **Model Ảnh Google Flow:** **`{FLOW_IMAGE_MODEL}`** · **Video:** **`{FLOW_VIDEO_PRIMARY_MODEL}`** (`10s`) / **`{FLOW_VIDEO_FALLBACK_MODEL}`** (`8s`)",
        "",
        "## Tổng quan 2 Slot Hôm nay",
        "",
        "| Slot | Giờ hẹn | Engine | Điểm Radar | Rubric | Trạng thái | Tiêu đề Việt hóa |",
        "|---|---|---|---|---:|---|---|",
    ]
    for ep in plan.episodes:
        r_score = f"{ep.rubric.total_score}/100" if ep.rubric else "-"
        lines.append(
            f"| `{ep.slot}` | `{ep.scheduled_time}` | `{ep.engine_track}` | `{ep.radar_score:.1f}` | **{r_score}** | `{ep.status}` | {ep.title_vi} |"
        )
    lines.append("")
    for ep in plan.episodes:
        lines.extend(
            [
                f"### Slot `{ep.slot.upper()}` (`{ep.scheduled_time}`) — {ep.title_vi}",
                f"- **Thư mục:** `{ep.output_dir}`",
                f"- **Nguồn gốc:** [{ep.source_title}]({ep.source_url}) (`{ep.source_archetype}`)",
                f"- **Caption:** {ep.tiktok_caption}",
                f"- **Hashtags:** {' '.join('#' + h for h in ep.hashtags)}",
            ]
        )
        if ep.brief_json_path:
            lines.append(f"- **Brief cục bộ:** `{ep.brief_json_path}`")
        if ep.flow_prompts_md_path:
            lines.append(f"- **Flow Prompt Kit (`Nano Banana 3.0`):** `{ep.flow_prompts_md_path}`")
        if ep.video_path:
            lines.append(f"- **Video MP4:** `{ep.video_path}`")
        if ep.manifest_path:
            lines.append(f"- **Manifest Zernio (`tiktok_3`):** `{ep.manifest_path}`")
        lines.append("")
    return "\n".join(lines)
