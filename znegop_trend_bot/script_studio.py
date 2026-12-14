from __future__ import annotations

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
        caption = f"Bóc tách nhanh {clean_title[:42]} theo góc nhìn thực chiến — bạn chọn (1) hay (2)?"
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
        caption = f"Bóc tách bí mật sau hiện tượng {clean_title[:38]} — bạn chọn (1) hay (2)?"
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
        caption = f"Bóc tách giả thuyết {clean_title[:40]} đang đạt {views_label} view — bạn chọn (1) hay (2)?"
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


def _build_flow_kit_and_content(
    cand: SelectedSlotCandidate,
) -> tuple[str, str, str, str, str, list[ScriptBeatSpec], list[str], FlowProductionKit]:
    """Generate Google Flow Ultra (Nano Banana 3.0 + Omni 1.2 Flash 10s / Veo 3.1 - Lite 8s) kit."""
    it = cand.scored.item
    clean_title = _clean_source_title(it.title)
    views_label = _format_views(it.views)
    arch = cand.scored.archetype
    hashtags = _clean_niche_hashtags(arch)

    if arch in ("miniature_asmr_timelapse", "impossible_asmr_visual"):
        title_vi = f"Cải tạo & Xây dựng AI Timelapse siêu mượt (lấy cảm hứng {views_label} view): {clean_title[:36]}"
        hook_top = "TỪ PHẾ TÍCH → KHÔNG GIAN MƠ ƯỚC"
        hook_bottom = "TIMELAPSE AI ASMR SIÊU MƯỢT (NANO BANANA 3.0)"
        poll_cta = "Tập sau bạn muốn mình cải tạo (1) Nhà gỗ bên suối hay (2) Căn hộ gác mái giữa rừng thông?"
        caption = "Biến phế tích thành không gian mơ ước chỉ trong 45s ASMR — bạn chọn (1) hay (2) cho tập sau?"
        dna_lock = (
            "DIORAMA / ARCHITECTURE DNA LOCK (Nano Banana 3.0): Fixed 45-degree locked tripod camera, "
            "vertical 9:16 framing, 3 immutable physical anchors (left moss boulder / concrete pillar, "
            "right bamboo grove / window frame, warm golden-hour sunlight at 35-degree angle), "
            "strictly locked natural lime-white & warm cedar palette (fixes original 'Wrong wall color' complaint), "
            "photorealistic tactile micro-textures, ZERO on-screen text or watermarks."
        )
        scenes = [
            FlowScenePrompt(
                scene_index=1,
                duration_sec=10,
                keyframe_model=FLOW_IMAGE_MODEL,
                video_model=FLOW_VIDEO_PRIMARY_MODEL,
                fallback_video_model=FLOW_VIDEO_FALLBACK_MODEL,
                keyframe_prompt=(
                    f"[Nano Banana 3.0 — KEYFRAME C (Final Dream State FIRST for Reverse-Keyframe Lock)] "
                    f"Ultra-photorealistic 9:16 vertical architectural photograph inspired by '{clean_title}' "
                    f"reimagined as a tranquil Vietnamese highland timber-and-stone sanctuary beside a clear stream. "
                    f"Warm lime-white plaster walls, handcrafted dark teak roof beams, glowing warm interior lantern light, "
                    f"crystal clear water reflections, lush green ferns. {dna_lock}"
                ),
                video_prompt=(
                    "00:00-00:02: Dramatic hyper-clean reveal of overgrown abandoned ruin shell in exact locked 45-degree tripod frame; "
                    "00:02-00:09: Fast smooth timelapse cleanup — moss swept away, rotted planks lifted cleanly by subtle hands/tools, "
                    "foundation swept spotless with crisp brushing and stone scraping ASMR; "
                    "00:09-00:10: Clean pause on cleared stone foundation, zero hands in frame. Pure natural ASMR audio only, NO music."
                ),
                camera_and_anchors="Locked tripod 45°, anchors: left stone boulder + stream edge + background pine silhouette.",
                audio_cue="Crisp sweeping bristles, dry wood snaps, subtle stream water trickle. NO BGM.",
                chain_instruction="Tạo Keyframe C (đẹp nhất) trước bằng Nano Banana 3.0 -> dùng C làm tham chiếu tạo ngược B (đang xây) và A (đổ nát) -> nối A -> B1 bằng Start/End Frame.",
            ),
            FlowScenePrompt(
                scene_index=2,
                duration_sec=10,
                keyframe_model=FLOW_IMAGE_MODEL,
                video_model=FLOW_VIDEO_PRIMARY_MODEL,
                fallback_video_model=FLOW_VIDEO_FALLBACK_MODEL,
                keyframe_prompt=(
                    f"[Nano Banana 3.0 — KEYFRAME B1 (Structural Frame)] Exact same locked 45-degree camera and anchors as Keyframe C. "
                    f"Fresh grey mortar poured into neat stone foundation, precision-cut miniature timber columns rising cleanly, "
                    f"same warm afternoon daylight, zero color shift on walls."
                ),
                video_prompt=(
                    "Start from saved last frame of Scene 1 -> End on Keyframe B1. "
                    "Smooth rhythmic brick-by-brick masonry and fresh wet concrete pouring in crisp 1-second micro-beats. "
                    "Each brick clicks neatly into mortar line; tools exit frame cleanly at 00:09-00:10. Pure tactile ASMR, NO BGM."
                ),
                camera_and_anchors="Same locked 45° tripod; zero zoom or pan drift.",
                audio_cue="Wet mortar trowel scrape, sharp brick tap-tap-tap, soft gravel settle. NO BGM.",
                chain_instruction="Lưu khung hình cuối Cảnh 1 -> đặt làm Start Frame Cảnh 2, Keyframe B1 làm End Frame.",
            ),
            FlowScenePrompt(
                scene_index=3,
                duration_sec=10,
                keyframe_model=FLOW_IMAGE_MODEL,
                video_model=FLOW_VIDEO_PRIMARY_MODEL,
                fallback_video_model=FLOW_VIDEO_FALLBACK_MODEL,
                keyframe_prompt=(
                    f"[Nano Banana 3.0 — KEYFRAME B2 (Walls, Roof & Glass)] Exact same locked 45-degree camera and anchors as Keyframe C. "
                    f"Walls smoothly plastered in locked warm lime-white color (matching Keyframe C 100%), dark teak roof slats installed, "
                    f"clear panoramic glass window panels gleaming."
                ),
                video_prompt=(
                    "Start from saved last frame of Scene 2 -> End on Keyframe B2. "
                    "Smooth lime-white wall plastering glide, crisp timber roof beams locking into place, glass windows sliding cleanly. "
                    "No warping, no wall-color shift, clean hand withdrawal at 00:09-00:10. Pure crisp ASMR, NO BGM."
                ),
                camera_and_anchors="Same locked 45° tripod + locked lime-white wall color match with Keyframe C.",
                audio_cue="Plaster blade smooth glide, crisp wooden click-lock, subtle glass thud. NO BGM.",
                chain_instruction="Lưu khung hình cuối Cảnh 2 -> Start Frame Cảnh 3, Keyframe B2 làm End Frame.",
            ),
            FlowScenePrompt(
                scene_index=4,
                duration_sec=10,
                keyframe_model=FLOW_IMAGE_MODEL,
                video_model=FLOW_VIDEO_PRIMARY_MODEL,
                fallback_video_model=FLOW_VIDEO_FALLBACK_MODEL,
                keyframe_prompt=(
                    f"[Nano Banana 3.0 — KEYFRAME C (Final Warm Cozy Sanctuary)] Reuse exact Keyframe C generated in Step 1: "
                    f"completed dream house, warm lantern glow turning on at twilight, crystal-clear koi pond/stream flowing beside wooden deck, "
                    f"lush moss garden, cozy and clearly superior to mid-construction stage."
                ),
                video_prompt=(
                    "Start from saved last frame of Scene 3 -> End on exact Keyframe C. "
                    "Final miniature furniture, stone pathway tiles, and lush moss placement; gentle water fills the crystal pond; "
                    "at 00:07 warm amber indoor lights switch on as golden dusk falls, gentle mist rises over water; hold clean hero frame 00:08-00:10. Pure soothing ASMR, NO BGM."
                ),
                camera_and_anchors="Same locked 45° tripod; golden dusk glow payoff at 00:07-00:10.",
                audio_cue="Pebble placement clicks, pouring clear water splash, soft light switch click, gentle twilight stream. NO BGM.",
                chain_instruction="Lưu khung hình cuối Cảnh 3 -> Start Frame Cảnh 4, Keyframe C gốc làm End Frame để khóa tuyệt đối độ nét & màu tường.",
            ),
        ]
        flow_kit = FlowProductionKit(
            image_model=FLOW_IMAGE_MODEL,
            video_primary_model=FLOW_VIDEO_PRIMARY_MODEL,
            video_fallback_model=FLOW_VIDEO_FALLBACK_MODEL,
            forbidden_models=["Omni 1.1 Flash", "Nano Banana 2.1"],
            aspect_ratio="9:16",
            target_duration_sec=39,
            workflow_style="House X5 Reverse-Keyframe (C -> B2 -> B1 -> A) + Start/End Frame Chaining",
            dna_lock_sheet=dna_lock,
            cleanup_rule=".agents/rules/google-flow-download-cleanup.md (tải đủ keyframe + video 720p, ffprobe pass, xóa đúng phiên trên Flow)",
            scenes=scenes,
            post_process_note=(
                "Sau khi tải 4 clip 720p về thư mục flow_raw/, chạy `python -m znegop_trend_bot.cli ingest-flow <slot_dir> "
                "--trim-overlap 0.3` để cắt chồng lặp 0.3s, giữ nguyên âm thanh ASMR thuần (-14 LUFS) và xuất 1080x1920 H.264."
            ),
        )
        beats = [
            ScriptBeatSpec(
                index=1,
                label="Cảnh 1 (0-10s)",
                card_style="flow_scene",
                banner_top=hook_top,
                banner_bottom=hook_bottom,
                card_title="Dọn sạch phế tích & Khóa góc máy 45°",
                narration="Cảnh 1 ASMR thuần không thoại: lướt 0.4s ánh sáng trước sau rồi dọn sạch rêu mốc phế tích trong khung hình tĩnh.",
                sfx_cue="asmr_sweep_stone",
            ),
            ScriptBeatSpec(
                index=2,
                label="Cảnh 2 (10-20s)",
                card_style="flow_scene",
                card_title="Đổ móng & Xếp từng viên gạch siêu khít",
                narration="Cảnh 2 ASMR thuần: đổ vữa, xếp từng viên gạch mini theo nhịp 1 giây rõ tiếng gõ gạch cực đã tai.",
                sfx_cue="asmr_brick_mortar",
            ),
            ScriptBeatSpec(
                index=3,
                label="Cảnh 3 (20-30s)",
                card_style="flow_scene",
                card_title="Trát tường khóa màu chuẩn & Lợp mái gỗ",
                narration="Cảnh 3 ASMR thuần: trát tường màu trắng kem đồng nhất tuyệt đối với Keyframe C, lợp mái gỗ và lắp kính.",
                sfx_cue="asmr_plaster_wood",
            ),
            ScriptBeatSpec(
                index=4,
                label="Cảnh 4 (30-40s)",
                card_style="flow_scene",
                card_title="Đổ nước hồ, bật đèn hoàng hôn & Chốt Poll",
                narration="Cảnh 4 ASMR thuần: đặt tiểu cảnh, đổ nước trong vắt, bật đèn vàng ấm hoàng hôn giữ khung hình sạch 2 giây cuối.",
                sfx_cue="asmr_water_switch",
            ),
        ]
    else:
        # ai_daily_life_family or pov_history_cinema_ai (100% original Vietnamese cinematic adaptation, zero copyrighted IP)
        is_pov = arch == "pov_history_cinema_ai"
        if is_pov:
            title_vi = "POV Điện ảnh AI: Xuyên không về đêm hội đèn lồng Thăng Long 1010"
            hook_top = "GÓC NHÌN POV KHÔNG THỂ RỜI MẮT"
            hook_bottom = "XUYÊN KHÔNG ĐÊM LỄ HỘI ĐÈN LỒNG THĂNG LONG"
            poll_cta = "Tập sau bạn muốn xuyên không về (1) Thăng Long năm 1010 hay (2) Sài Gòn thập niên 1960?"
            caption = "Cảm giác tỉnh dậy giữa đêm hội đèn lồng Thăng Long cổ bằng góc nhìn POV siêu thật — tập sau bạn chọn (1) hay (2)?"
            dna_lock = (
                "WORLD & POV CINEMA DNA LOCK (Nano Banana 3.0): Vertical 9:16 photorealistic 35mm cinema POV framing, "
                "ZERO text banners or watermarks baked in video, authentic 11th-century Thang Long ancient Vietnamese citadel "
                "wooden streets glowing with warm handmade silk lanterns on wet rain-slicked cobblestones, misty moonlight, "
                "strictly locked single first-person explorer perspective (traditional embroidered sleeve & hand-held brass lantern) "
                "consistent across all 4 scenes."
            )
            scene_1_kf = (
                f"[Nano Banana 3.0 — DNA Reference + Scene 1 Opening Hook] Photorealistic 9:16 vertical first-person POV cinematic shot: "
                f"waking up in a misty ancient Vietnamese imperial lane at twilight, wooden gates opening to hundreds of floating warm amber lanterns "
                f"reflected in rain puddles, crisp dramatic chiaroscuro depth of field. {dna_lock}"
            )
            scene_2_kf = (
                "[Nano Banana 3.0 — Scene 2 Escalation] Exact same locked POV lighting, rain-slicked stone street and lantern palette from Scene 1. "
                "Walking past bustling night-market stalls with handcrafted clay pottery, steaming noodle broth rising into cool night air, and passing royal guards with glowing torches, vertical 9:16."
            )
            scene_3_kf = (
                "[Nano Banana 3.0 — Scene 3 Twist / Cinematic Peak] Exact same locked world & golden-amber lantern palette. "
                "Stepping onto a stone bridge overlooking the river as a massive illuminated golden dragon lantern boat glides silently through river mist under starry skies, jaw-dropping awe reveal, vertical 9:16."
            )
            scene_4_kf = (
                "[Nano Banana 3.0 — Scene 4 Warm Resolution / Cliffhanger] Exact same locked world DNA. "
                "Releasing a glowing sky lantern from the bridge as it rises into a sea of golden lights over the ancient citadel roofs, mysterious silhouette of an ancient bronze bell tower ahead inviting Part 2, clean 9:16."
            )
        else:
            title_vi = f"Micro-Story AI Đời thường Việt hóa ({views_label} view): {clean_title[:36]}"
            hook_top = "TÌNH HUỐNG AI ĐỜI THẬT QUÁ CẢM ĐỘNG"
            hook_bottom = "DỰNG BẰNG NANO BANANA 3.0 + OMNI 1.2 FLASH"
            poll_cta = "Xem xong bạn chấm cái kết này (1) 10 điểm quá ấm lòng hay (2) Muốn có Phần 2 bất ngờ hơn?"
            caption = "Một khoảnh khắc nhỏ nhưng chạm tim người xem — bạn chọn (1) hay (2) cho tập tiếp theo?"
            dna_lock = (
                "WORLD & CHARACTER DNA LOCK (Nano Banana 3.0): Vertical 9:16 photorealistic cinematic framing, "
                "ZERO text banners or watermarks baked in video, natural Vietnamese lighting & skin/fur micro-details, "
                "single consistent protagonist appearance & wardrobe locked via Nano Banana 3.0 reference sheet across all 4 scenes."
            )
            scene_1_kf = (
                f"[Nano Banana 3.0 — DNA Reference + Scene 1 Opening Hook] Photorealistic 9:16 vertical cinematic frame "
                f"set in a vivid authentic Vietnamese neighborhood at rainy dusk: warm glowing doorway contrast, "
                f"expressive protagonist eyes with immediate emotional hook, shallow depth of field. {dna_lock}"
            )
            scene_2_kf = (
                "[Nano Banana 3.0 — Scene 2 Escalation] Same locked protagonist & wardrobe DNA from Scene 1. "
                "Action escalates into an unexpected heartfelt obstacle/discovery with strong light-and-shadow contrast, vertical 9:16."
            )
            scene_3_kf = (
                "[Nano Banana 3.0 — Scene 3 Twist / Emotional Peak] Exact same locked protagonist & environment DNA. "
                "Warm golden rim light breaking through, dramatic touching reveal that flips expectation, vertical 9:16."
            )
            scene_4_kf = (
                "[Nano Banana 3.0 — Scene 4 Warm Resolution / Cliffhanger] Exact same locked protagonist DNA. "
                "Cozy satisfying resolution or open cliffhanger glance toward camera inviting Part 2, clean 9:16."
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
                chain_instruction="Tạo bộ ảnh khóa DNA bằng Nano Banana 3.0 trước -> dùng ảnh Scene 1 làm Start Frame cho Omni 1.2 Flash (720p, 10s).",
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
                chain_instruction="Nạp ảnh DNA Nano Banana 3.0 + khung hình tham chiếu Scene 2 -> gen Omni 1.2 Flash 10s (dự phòng Veo 3.1 - Lite 8s).",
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
                chain_instruction="Gen bằng Omni 1.2 Flash 10s; tải toàn bộ ảnh Nano Banana 3.0 & video 720p về flow_raw/ rồi xóa sạch phiên trên Flow.",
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
                chain_instruction="Gen Veo 3.1 - Lite 8s (hoặc Omni 1.2 Flash 10s) -> chạy `ingest-flow` ghép audio-safe `-14 LUFS`.",
            ),
        ]
        flow_kit = FlowProductionKit(
            image_model=FLOW_IMAGE_MODEL,
            video_primary_model=FLOW_VIDEO_PRIMARY_MODEL,
            video_fallback_model=FLOW_VIDEO_FALLBACK_MODEL,
            forbidden_models=["Omni 1.1 Flash", "Nano Banana 2.1"],
            aspect_ratio="9:16",
            target_duration_sec=38,
            workflow_style="Nano Banana 3.0 Character/World DNA Lock + Multi-Scene Omni 1.2 Flash / Veo 3.1 - Lite",
            dna_lock_sheet=dna_lock,
            cleanup_rule=".agents/rules/google-flow-download-cleanup.md (tải đủ keyframe + video 720p, ffprobe pass, xóa đúng phiên trên Flow)",
            scenes=scenes,
            post_process_note=(
                "Sau khi tải 4 clip 720p về flow_raw/, chạy `python -m znegop_trend_bot.cli ingest-flow <slot_dir> "
                "--trim-overlap 0.0` để nối đa cảnh giữ nguyên âm thanh gốc (-14 LUFS) chuẩn 1080x1920 H.264."
            ),
        )
        beats = [
            ScriptBeatSpec(
                index=1,
                label="Cảnh 1 (0-10s)",
                card_style="flow_scene",
                banner_top=hook_top,
                banner_bottom=hook_bottom,
                card_title="Mở cảnh xung đột / tò mò ngay 2 giây đầu",
                narration="Cảnh 1 vào thẳng tình huống tạo cảm xúc ngay từ frame đầu tiên, khóa mặt và bối cảnh bằng Nano Banana 3.0.",
                sfx_cue="ambient_hook",
            ),
            ScriptBeatSpec(
                index=2,
                label="Cảnh 2 (10-20s)",
                card_style="flow_scene",
                card_title="Leo thang tình huống & Pattern Interrupt",
                narration="Cảnh 2 đẩy mâu thuẫn hoặc bước ngoặt thị giác trước mốc 45% thời lượng, giữ nguyên DNA nhân vật.",
                sfx_cue="tension_shift",
            ),
            ScriptBeatSpec(
                index=3,
                label="Cảnh 3 (20-30s)",
                card_style="flow_scene",
                card_title="Cao trào bất ngờ & Đảo ngược kỳ vọng",
                narration="Cảnh 3 chèn 0.4 giây tĩnh lặng rồi bung cú ngoặt cảm xúc rõ nét, đặt chủ thể trong Safe Zone giữa khung.",
                sfx_cue="emotional_payoff",
            ),
            ScriptBeatSpec(
                index=4,
                label="Cảnh 4 (30-38s)",
                card_style="flow_scene",
                card_title="Khép màn & Gợi mở Phần 2",
                narration="Cảnh 4 lùi máy nhẹ khép khung hình đẹp, giữ 2 giây cuối sạch để dẫn người xem xuống Poll bình luận.",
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
