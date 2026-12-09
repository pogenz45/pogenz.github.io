from __future__ import annotations

from cinematic_3d_story_bot.pilot_eiffel_1925 import build_eiffel_1925_pilot
from cinematic_3d_story_bot.schemas import (
    CameraPath3D,
    Character2DPlacement,
    Scene3D,
    StoryProject,
)


def build_eiffel_1925_full_10min(ratio: str = "16:9", language: str = "vi") -> StoryProject:
    """
    Full 8-Chapter (~11 minute, 31 scenes incl. 14s YouTube End Screen, ~2,550 Vietnamese words)
    YouTube Documentary Story v2:
    'Kẻ Lừa Đảo Bán Đứt Tháp Eiffel… Hai Lần (Paris, 1925 — Victor Lustig)'.
    Uses all 7 Three.js 3D World Kits (incl. Chicago 1920s), Chapter Title Cards,
    5 Animated Infographics, Mid-Scene Close-Up Beat Cuts, Foreground Desks,
    Multi-Mood Documentary BGM + Ambience/Foley, Punctuated Subtitles + SRT, & 3 High-CTR A/B Thumbnails.
    """
    base = build_eiffel_1925_pilot(ratio=ratio, language=language)

    victor = dict(
        char_id="victor_lustig",
        name="Victor Lustig",
        coat_color="#1D3557",
        vest_color="#D9A441",
        tie_color="#B91C1C",
        hat="top_hat",
        mustache=True,
        glasses=False,
    )
    poisson = dict(
        char_id="andre_poisson",
        name="André Poisson",
        coat_color="#5B2333",
        vest_color="#9CA3AF",
        tie_color="#1F2937",
        hat="bowler",
        mustache=False,
        glasses=True,
    )
    wife_poisson = dict(
        char_id="madame_poisson",
        name="Vợ André Poisson",
        coat_color="#881337",
        vest_color="#FDE68A",
        tie_color="#991B1B",
        hair_color="#3B2314",
        hat="lady_hat",
        mustache=False,
        glasses=False,
        is_female=True,
    )
    tycoon = dict(
        char_id="paris_tycoon",
        name="Ông Trùm Phế Liệu",
        coat_color="#3F3F46",
        vest_color="#A16207",
        tie_color="#1E3A8A",
        hat="beret",
        mustache=True,
        glasses=False,
    )
    inspector = dict(
        char_id="french_inspector",
        name="Thanh Tra Paris",
        coat_color="#1E3A8A",
        vest_color="#CBD5E1",
        tie_color="#0F172A",
        hat="kepi",
        mustache=True,
        glasses=False,
    )
    capone = dict(
        char_id="al_capone",
        name="Al Capone",
        coat_color="#334155",
        vest_color="#E2E8F0",
        tie_color="#991B1B",
        hat="fedora",
        mustache=False,
        glasses=False,
    )

    scenes: list[Scene3D] = [
        # ======================== CHƯƠNG 1: COLD OPEN ========================
        Scene3D(
            chapter_index=1,
            scene_id="c01_s01_paris_paradox",
            chapter_label="Chương 1 · Thương vụ điên rồ nhất Paris 1925",
            pill_badge="CHƯƠNG 1 · PARIS THÁNG 5 / 1925",
            world_kit="street_paris_1925",
            time_of_day="night",
            weather="snow",
            mood="mystery",
            ambience="paris_night",
            world_extra={"street_sign": "PARIS · THÁNG 5 / 1925", "eiffel_glow_boost": True},
            camera=CameraPath3D(
                start_pos=[-1.8, 2.5, 9.8],
                end_pos=[0.9, 2.6, 8.6],
                start_look=[-0.3, 2.3, -1.5],
                end_look=[0.5, 2.5, -2.5],
                fov=42.0,
                bg_blur_px=2.1,
            ),
            camera_beat_cuts=[
                {"at_progress": 0.0, "zoom_2d": 1.0},
                {"at_progress": 0.56, "zoom_2d": 1.32, "focus_x": 0.50, "focus_y": 0.58},
            ],
            characters=[
                Character2DPlacement(
                    **victor,
                    screen_x=0.50,
                    walk_from_x=0.22,
                    screen_y=0.83,
                    scale=1.08,
                    facing="right",
                    expression="smug",
                    gesture="hold_prop",
                    speaking=True,
                    prop="newspaper",
                    prop_title="LE MATIN",
                    prop_subtitle="BÁN THÁP EIFFEL?",
                )
            ],
            hero_callout="BÁN THÁP EIFFEL · 2 LẦN",
            hero_callout_accent="#FACC15",
            narration=(
                "Tháng năm năm một nghìn chín trăm hai mươi lăm, giữa lòng Paris hoa lệ, có một vụ giao dịch điên rồ tới mức "
                "nếu viết thành tiểu thuyết cũng chẳng ai tin nổi. Một người đàn ông mặc vest chỉnh tề, đội mũ cao lịch lãm, "
                "đã ngang nhiên bán đứt biểu tượng nổi tiếng nhất nước Pháp là Tháp Eiffel lấy một vali tiền mặt. "
                "Và điều khủng khiếp hơn cả là chỉ vài tháng sau, hắn quay lại đúng thành phố này để bán ngọn tháp thêm một lần thứ hai."
            ),
            sfx_cue="paper",
        ),
        Scene3D(
            chapter_index=1,
            scene_id="c01_s02_question_promise",
            chapter_label="Chương 1 · Thương vụ điên rồ nhất Paris 1925",
            pill_badge="CHƯƠNG 1 · CÂU HỎI TƯỞNG CHỪNG VÔ LÝ",
            world_kit="eiffel_plaza_1925",
            time_of_day="dusk",
            weather="none",
            mood="mystery",
            ambience="paris_night",
            world_extra={"plaque_text": "7.300 TẤN SẮT · THÁP EIFFEL", "show_limo": True},
            camera=CameraPath3D(
                start_pos=[-1.5, 2.8, 10.5],
                end_pos=[1.4, 3.1, 9.2],
                start_look=[0.0, 3.0, -3.5],
                end_look=[0.2, 3.3, -4.5],
                fov=43.0,
                bg_blur_px=1.8,
            ),
            camera_beat_cuts=[
                {"at_progress": 0.0, "zoom_2d": 1.0},
                {
                    "at_progress": 0.45,
                    "zoom_2d": 1.34,
                    "focus_x": 0.66,
                    "focus_y": 0.58,
                    "char_overrides": {"andre_poisson": {"expression": "determined", "gesture": "open_hands"}},
                },
                {"at_progress": 0.78, "zoom_2d": 1.0},
            ],
            characters=[
                Character2DPlacement(
                    **victor,
                    screen_x=0.35,
                    screen_y=0.83,
                    scale=1.04,
                    facing="right",
                    expression="smug",
                    gesture="point_up",
                    speaking=True,
                    prop="none",
                ),
                Character2DPlacement(
                    **poisson,
                    screen_x=0.67,
                    screen_y=0.83,
                    scale=1.02,
                    facing="left",
                    expression="shocked",
                    gesture="thinking",
                    speaking=False,
                    prop="none",
                ),
            ],
            hero_callout="LÀM SAO LỪA ĐƯỢC TỶ PHÚ?",
            hero_callout_accent="#38BDF8",
            narration=(
                "Nghe qua, chắc hẳn bạn sẽ bật cười và nghĩ rằng người mua hẳn phải cực kỳ ngây thơ. Nhưng thực tế hoàn toàn ngược lại. "
                "Nạn nhân là một doanh nhân sành sỏi trong ngành sắt thép, có cả một mạng lưới cố vấn lẫn một người vợ cực kỳ tinh tường. "
                "Vậy làm thế nào một kẻ tay trắng lại có thể thuyết phục giới tài phiệt tin rằng chính phủ Pháp đang bán tháo bảy nghìn ba trăm tấn sắt của Tháp Eiffel?"
            ),
            sfx_cue="whoosh",
        ),
        Scene3D(
            chapter_index=1,
            scene_id="c01_s03_open_loop_bribe",
            chapter_label="Chương 1 · Thương vụ điên rồ nhất Paris 1925",
            pill_badge="CHƯƠNG 1 · BÍ MẬT PHÚT CHÓT",
            world_kit="interior_crillon_1925",
            time_of_day="warm_indoor",
            weather="dust",
            mood="mystery",
            ambience="indoor_room",
            foreground_desk=True,
            world_extra={"show_money_tag": False, "show_briefcase": True, "painting_mode": "crillon_crest"},
            camera=CameraPath3D(
                start_pos=[0.0, 2.5, 6.2],
                end_pos=[0.0, 2.4, 5.2],
                start_look=[0.0, 2.3, -1.6],
                end_look=[0.0, 2.3, -1.6],
                fov=42.0,
                bg_blur_px=2.2,
            ),
            characters=[
                Character2DPlacement(
                    **victor,
                    screen_x=0.50,
                    screen_y=0.84,
                    scale=1.08,
                    facing="right",
                    expression="smug",
                    gesture="hold_prop",
                    speaking=True,
                    prop="briefcase",
                    prop_title="TỐI MẬT",
                )
            ],
            hero_callout="CÚ LẬT TÂM LÝ KINH ĐIỂN",
            hero_callout_accent="#EF4444",
            narration=(
                "Câu trả lời không nằm ở giấy tờ giả tinh vi, mà nằm ở một cú lật tâm lý điên rồ ở đúng giây phút kẻ lừa đảo sắp bị tống vào tù. "
                "Hãy cùng quay ngược kim đồng hồ về mùa xuân năm một nghìn chín trăm hai mươi lăm, bước vào bàn cờ đấu trí kinh điển nhất lịch sử ngành lừa đảo thế giới, "
                "để thấy vì sao càng thông minh, con người đôi khi lại càng dễ sập bẫy."
            ),
            sfx_cue="payoff_boom",
            silence_before_sec=0.35,
            transition_out="fade",
        ),

        # ======================== CHƯƠNG 2: THÁP EIFFEL 1925 TỪNG BỊ GHÉT ========================
        Scene3D(
            chapter_index=2,
            scene_id="c02_s01_temporary_tower",
            chapter_label="Chương 2 · Biểu tượng từng bị người Paris ghét bỏ",
            pill_badge="CHƯƠNG 2 · CÔNG TRÌNH XÂY TẠM 1889",
            chapter_intro_sec=2.0,
            chapter_intro_title="Biểu Tượng Từng Bị Ghét Bỏ",
            chapter_intro_subtitle="Vì sao cả Paris tin rằng Tháp Eiffel sắp bị tháo dỡ?",
            world_kit="eiffel_plaza_1925",
            time_of_day="day",
            weather="none",
            mood="story",
            ambience="paris_day",
            world_extra={"plaque_text": "TRIỂN LÃM THẾ GIỚI · 1889", "hide_plaque": True, "show_limo": False},
            infographic={
                "kind": "timeline",
                "title": "GIẤY PHÉP TỒN TẠI CỦA THÁP EIFFEL",
                "nodes": [
                    {"year": "1889", "label": "Xây cổng tạm", "sub": "Triển lãm Thế giới", "accent": "#38BDF8"},
                    {"year": "1909", "label": "Hết hạn 20 năm", "sub": "Suýt bị tháo dỡ", "accent": "#F59E0B"},
                    {"year": "1925", "label": "Rỉ sét nặng", "sub": "Báo chí tranh cãi", "accent": "#EF4444"},
                ],
            },
            camera=CameraPath3D(
                start_pos=[1.6, 2.9, 10.6],
                end_pos=[-1.0, 3.0, 9.4],
                start_look=[0.0, 3.2, -4.0],
                end_look=[0.0, 3.4, -4.5],
                fov=42.0,
                bg_blur_px=1.6,
            ),
            characters=[
                Character2DPlacement(
                    **tycoon,
                    screen_x=0.28,
                    screen_y=0.83,
                    scale=1.04,
                    facing="right",
                    expression="suspicious",
                    gesture="point_up",
                    speaking=False,
                    prop="none",
                )
            ],
            hero_callout="HẠN DÙNG: CHỈ 20 NĂM!",
            hero_callout_accent="#FACC15",
            narration=(
                "Để hiểu vì sao cú lừa này trót lọt, bạn phải tạm quên đi hình ảnh Tháp Eiffel lộng lẫy ngày nay. "
                "Năm một nghìn tám trăm tám mươi chín, Gustave Eiffel chỉ xây ngọn tháp này làm cổng chào tạm thời cho Triển lãm Thế giới tại Paris. "
                "Theo đúng hợp đồng ban đầu với chính quyền thành phố, Tháp Eiffel chỉ có giấy phép tồn tại đúng hai mươi năm, nghĩa là đáng lẽ nó đã phải bị tháo dỡ từ năm một nghìn chín trăm lẻ chín."
            ),
            sfx_cue="whoosh",
        ),
        Scene3D(
            chapter_index=2,
            scene_id="c02_s02_paris_hated_it",
            chapter_label="Chương 2 · Biểu tượng từng bị người Paris ghét bỏ",
            pill_badge="CHƯƠNG 2 · BỘ XƯƠNG SẮT KHỔNG LỒ",
            world_kit="street_paris_1925",
            time_of_day="day",
            weather="none",
            mood="story",
            ambience="paris_day",
            world_extra={"street_sign": "PARIS · 1889 – 1925"},
            camera=CameraPath3D(
                start_pos=[-1.4, 2.6, 9.4],
                end_pos=[1.2, 2.6, 8.6],
                start_look=[0.2, 2.4, -2.5],
                end_look=[0.6, 2.5, -3.0],
                fov=42.0,
                bg_blur_px=2.0,
            ),
            camera_beat_cuts=[
                {"at_progress": 0.0, "zoom_2d": 1.0},
                {"at_progress": 0.52, "zoom_2d": 1.28, "focus_x": 0.36, "focus_y": 0.58},
            ],
            characters=[
                Character2DPlacement(
                    **wife_poisson,
                    screen_x=0.36,
                    screen_y=0.83,
                    scale=1.02,
                    facing="right",
                    expression="suspicious",
                    gesture="hold_prop",
                    speaking=False,
                    prop="newspaper",
                    prop_title="PARIS 1925",
                    prop_subtitle="GÁNH NẶNG NGÂN SÁCH",
                ),
                Character2DPlacement(
                    **tycoon,
                    screen_x=0.66,
                    screen_y=0.83,
                    scale=1.02,
                    facing="left",
                    expression="worried",
                    gesture="thinking",
                    speaking=False,
                    prop="none",
                ),
            ],
            hero_callout="300 NGHỆ SĨ ĐÒI PHÁ BỎ",
            hero_callout_accent="#F472B6",
            narration=(
                "Suốt nhiều thập kỷ đầu tiên, giới trí thức và nghệ sĩ Paris căm ghét ngọn tháp này ra mặt. "
                "Hơn ba trăm nhà văn, họa sĩ lừng danh từng ký đơn kiến nghị gọi nó là một cột sắt đen ngòm xấu xí, phá nát đường chân trời cổ kính của thủ đô. "
                "Tháp Eiffel chỉ thoát án tử vào phút chót nhờ việc người ta phát hiện đỉnh tháp cao ba trăm mét cực kỳ lý tưởng để gắn ăng ten vô tuyến điện phục vụ quân đội."
            ),
            sfx_cue="paper",
        ),
        Scene3D(
            chapter_index=2,
            scene_id="c02_s03_rust_and_newspaper",
            chapter_label="Chương 2 · Biểu tượng từng bị người Paris ghét bỏ",
            pill_badge="CHƯƠNG 2 · BÀI BÁO ĐỊNH MỆNH",
            world_kit="street_paris_1925",
            time_of_day="day",
            weather="none",
            mood="story",
            ambience="paris_day",
            world_extra={"street_sign": "PARIS · MÙA XUÂN 1925"},
            camera=CameraPath3D(
                start_pos=[1.2, 2.6, 8.8],
                end_pos=[-0.8, 2.6, 8.2],
                start_look=[0.5, 2.4, -2.0],
                end_look=[0.1, 2.4, -2.5],
                fov=41.0,
                bg_blur_px=2.1,
            ),
            camera_beat_cuts=[
                {"at_progress": 0.0, "zoom_2d": 1.0},
                {
                    "at_progress": 0.62,
                    "zoom_2d": 1.38,
                    "focus_x": 0.48,
                    "focus_y": 0.57,
                    "char_overrides": {"victor_lustig": {"expression": "smug"}},
                },
            ],
            characters=[
                Character2DPlacement(
                    **victor,
                    screen_x=0.48,
                    walk_from_x=0.72,
                    screen_y=0.83,
                    scale=1.08,
                    facing="left",
                    expression="determined",
                    gesture="hold_prop",
                    speaking=True,
                    prop="newspaper",
                    prop_title="LE MATIN",
                    prop_subtitle="PHÁ DỠ THÁP EIFFEL?",
                )
            ],
            hero_callout="SỰ THẬT = MỒI NHỬ HOÀN HẢO",
            hero_callout_accent="#38BDF8",
            narration=(
                "Đến năm một nghìn chín trăm hai mươi lăm, sau hậu quả nặng nề của Thế chiến thứ nhất, ngân sách nước Pháp cạn kiệt. "
                "Bảy nghìn ba trăm tấn sắt của Tháp Eiffel bắt đầu rỉ sét nghiêm trọng, cần tới hàng chục tấn sơn mỗi bảy năm để duy trì. "
                "Một tờ báo buổi sáng tại Paris đã đăng một bài xã luận nửa đùa nửa thật hỏi rằng: liệu đã đến lúc thành phố nên tháo dỡ ngọn tháp tốn kém này hay chưa? "
                "Đối với người dân bình thường, đó chỉ là một mẩu tin phiếm bên ly cà phê. Nhưng với Victor Lustig, đó là tấm vé số độc đắc."
            ),
            sfx_cue="paper",
        ),
        Scene3D(
            chapter_index=2,
            scene_id="c02_s04_paris_map_scale",
            chapter_label="Chương 2 · Biểu tượng từng bị người Paris ghét bỏ",
            pill_badge="CHƯƠNG 2 · 7.300 TẤN SẮT THÉP",
            world_kit="table_map_paris_1925",
            time_of_day="warm_indoor",
            weather="none",
            mood="story",
            ambience="indoor_room",
            camera=CameraPath3D(
                start_pos=[-3.3, 6.8, 7.6],
                end_pos=[-1.8, 5.8, 6.4],
                start_look=[-2.6, 0.7, 1.3],
                end_look=[-2.7, 1.1, 1.4],
                fov=37.0,
                bg_blur_px=0.0,
            ),
            characters=[],
            hero_callout="7.300 TẤN = MỎ VÀNG PHẾ LIỆU",
            hero_callout_accent="#FACC15",
            narration=(
                "Hãy hình dung con số bảy nghìn ba trăm tấn sắt tinh luyện vào thời điểm châu Âu đang tái thiết sau chiến tranh. "
                "Với bất kỳ ông trùm thu mua phế liệu nào ở Paris, sở hữu hợp đồng tháo dỡ Tháp Eiffel đồng nghĩa với việc một bước trở thành huyền thoại giàu sang nhất nước Pháp. "
                "Và kẻ hiểu rõ lòng tham đó hơn ai hết chính là người đàn ông sắp bước ra ánh sáng."
            ),
            sfx_cue="coins",
        ),

        # ======================== CHƯƠNG 3: CHÂN DUNG BÁ TƯỚC VICTOR LUSTIG ========================
        Scene3D(
            chapter_index=3,
            scene_id="c03_s01_meet_victor",
            chapter_label="Chương 3 · Chân dung 'Bá tước' Victor Lustig",
            pill_badge="CHƯƠNG 3 · BÁ TƯỚC 47 BÍ DANH",
            chapter_intro_sec=2.0,
            chapter_intro_title="Chân Dung 'Bá Tước' Victor Lustig",
            chapter_intro_subtitle="Nói 5 thứ tiếng, 47 bí danh giả và cẩm nang lừa đảo khét tiếng",
            world_kit="street_paris_1925",
            time_of_day="night",
            weather="snow",
            mood="story",
            ambience="paris_night",
            world_extra={"street_sign": "PARIS · 1925"},
            camera=CameraPath3D(
                start_pos=[-1.4, 2.5, 9.2],
                end_pos=[0.6, 2.5, 8.4],
                start_look=[0.0, 2.2, -1.5],
                end_look=[0.4, 2.3, -2.0],
                fov=42.0,
                bg_blur_px=2.2,
            ),
            characters=[
                Character2DPlacement(
                    **victor,
                    screen_x=0.50,
                    walk_from_x=0.28,
                    screen_y=0.83,
                    scale=1.10,
                    facing="right",
                    expression="smug",
                    gesture="open_hands",
                    speaking=True,
                    prop="none",
                )
            ],
            hero_callout="THÔNG THẠO 5 THỨ TIẾNG",
            hero_callout_accent="#FACC15",
            narration=(
                "Victor Lustig sinh ra tại vùng Bohemia, thuộc Cộng hòa Séc ngày nay, trong một gia đình trung lưu khá giả. "
                "Khác với những tên trộm vặt đầu đường xó chợ, Lustig có học thức cực cao, nói trôi chảy năm thứ tiếng từ Pháp, Đức, Anh, Ý cho tới tiếng Séc. "
                "Hắn tự phong cho mình danh hiệu Bá tước, luôn xuất hiện trong những bộ đồ may đo đắt tiền và có phong thái điềm đạm đến mức giới quý tộc thật cũng phải nể nang."
            ),
            sfx_cue="whoosh",
        ),
        Scene3D(
            chapter_index=3,
            scene_id="c03_s02_money_box_scam",
            chapter_label="Chương 3 · Chân dung 'Bá tước' Victor Lustig",
            pill_badge="CHƯƠNG 3 · CHIẾC HỘP IN TIỀN GIẢ",
            world_kit="interior_crillon_1925",
            time_of_day="warm_indoor",
            weather="dust",
            mood="story",
            ambience="indoor_room",
            foreground_desk=True,
            world_extra={"show_money_tag": False, "painting_mode": "money_box_1920"},
            infographic={
                "kind": "stat_card",
                "title": "CHIÊU HỘP IN TIỀN RUMANI",
                "accent": "#38BDF8",
                "steps": [
                    {"text": "1. Cho $100 thật vào hộp gỗ chạm khắc", "accent": "#86EFAC"},
                    {"text": "2. Chờ 6 giờ → nhả ra 2 tờ $100 giấu sẵn", "accent": "#FACC15"},
                    {"text": "3. Bán chiếc hộp giá hàng chục nghìn USD!", "accent": "#F87171"},
                ],
            },
            camera=CameraPath3D(
                start_pos=[-0.9, 2.5, 6.4],
                end_pos=[0.6, 2.5, 5.7],
                start_look=[0.0, 2.3, -1.6],
                end_look=[0.1, 2.3, -1.6],
                fov=42.0,
                bg_blur_px=2.2,
            ),
            characters=[
                Character2DPlacement(
                    **victor,
                    screen_x=0.30,
                    screen_y=0.84,
                    scale=1.06,
                    facing="right",
                    expression="smug",
                    gesture="hold_prop",
                    speaking=True,
                    prop="cash_stack",
                    prop_title="100 USD",
                )
            ],
            hero_callout="LỪA CẢ CẢNH SÁT TRƯỞNG MỸ",
            hero_callout_accent="#38BDF8",
            narration=(
                "Trước khi đặt chân tới Paris, Lustig đã nổi danh khắp các chuyến tàu vượt Đại Tây Dương nhờ trò bán hộp in tiền Rumani. "
                "Hắn chế tạo một chiếc hộp gỗ gụ chạm khắc cầu kỳ, giấu sẵn hai tờ tiền thật bên trong, rồi thuyết phục các đại gia rằng chiếc máy kỳ diệu này mất sáu tiếng để nhân đôi một tờ một trăm đô la. "
                "Sau khi nạn nhân mang chiếc hộp trị giá hàng chục nghìn đô về nhà và nhận ra bên trong chỉ toàn giấy trắng, Lustig đã kịp biến mất sang thành phố khác."
            ),
            sfx_cue="coins",
        ),
        Scene3D(
            chapter_index=3,
            scene_id="c03_s02b_ten_commandments",
            chapter_label="Chương 3 · Chân dung 'Bá tước' Victor Lustig",
            pill_badge="CHƯƠNG 3 · 10 ĐIỀU RĂN CỦA KẺ LỪA ĐẢO",
            world_kit="street_paris_1925",
            time_of_day="day",
            weather="none",
            mood="story",
            ambience="paris_day",
            world_extra={"street_sign": "CẨM NANG TÂM LÝ · LUSTIG"},
            infographic={
                "kind": "checklist",
                "title": "10 ĐIỀU RĂN CỦA LUSTIG",
                "items": [
                    "Kiên nhẫn lắng nghe con mồi nói",
                    "Không bao giờ vội vã hay khoe khoang",
                    "Tránh tranh cãi chính trị & tôn giáo",
                ],
            },
            camera=CameraPath3D(
                start_pos=[-1.2, 2.6, 9.2],
                end_pos=[0.8, 2.6, 8.5],
                start_look=[0.0, 2.4, -2.0],
                end_look=[0.4, 2.4, -2.5],
                fov=42.0,
                bg_blur_px=2.0,
            ),
            characters=[
                Character2DPlacement(
                    **victor,
                    screen_x=0.30,
                    walk_from_x=0.14,
                    screen_y=0.83,
                    scale=1.08,
                    facing="right",
                    expression="determined",
                    gesture="hold_prop",
                    speaking=True,
                    prop="decree",
                    prop_title="10 ĐIỀU RĂN",
                    prop_subtitle="LUSTIG",
                )
            ],
            hero_callout="IM LẶNG ĐỂ CON MỒI TỰ NÓI",
            hero_callout_accent="#38BDF8",
            narration=(
                "Không chỉ hành nghề theo bản năng, Victor Lustig thậm chí còn đúc kết thành một bộ cẩm nang khét tiếng gọi là Mười Điều Răn của Kẻ Lừa Đảo. "
                "Nguyên tắc tối thượng của hắn là: hãy kiên nhẫn lắng nghe, tuyệt đối không bao giờ tỏ ra vội vã hay khoe khoang, và đừng bao giờ tranh cãi về chính trị hay tôn giáo. "
                "Bởi khi bạn chỉ mỉm cười lắng nghe, con mồi sẽ tự nguyện tiết lộ hết điểm yếu, nỗi bất an lẫn tham vọng lớn nhất trong lòng họ."
            ),
            sfx_cue="paper",
        ),
        Scene3D(
            chapter_index=3,
            scene_id="c03_s03_forged_documents",
            chapter_label="Chương 3 · Chân dung 'Bá tước' Victor Lustig",
            pill_badge="CHƯƠNG 3 · KẾ HOẠCH HOÀN HẢO",
            world_kit="interior_crillon_1925",
            time_of_day="warm_indoor",
            weather="dust",
            mood="story",
            ambience="indoor_room",
            foreground_desk=True,
            world_extra={"show_money_tag": False, "painting_mode": "eiffel_blueprint"},
            camera=CameraPath3D(
                start_pos=[0.8, 2.5, 5.8],
                end_pos=[-0.6, 2.4, 5.1],
                start_look=[0.0, 2.3, -1.6],
                end_look=[0.0, 2.3, -1.6],
                fov=40.0,
                bg_blur_px=2.0,
            ),
            characters=[
                Character2DPlacement(
                    **victor,
                    screen_x=0.50,
                    screen_y=0.84,
                    scale=1.08,
                    facing="right",
                    expression="determined",
                    gesture="hold_prop",
                    speaking=True,
                    prop="decree",
                    prop_title="BỘ BƯU CHÍNH",
                    prop_subtitle="TỐI MẬT",
                )
            ],
            hero_callout="PHÓ TỔNG GIÁM ĐỐC GIẢ",
            hero_callout_accent="#FACC15",
            narration=(
                "Lần này tại Paris, Lustig nâng tầm cuộc chơi lên quy mô quốc gia. "
                "Hắn thuê một thợ in chuyên nghiệp làm giả con dấu, tiêu đề thư và danh thiếp chính thức của Bộ Bưu chính và Điện báo Pháp, cơ quan thực sự đang quản lý Tháp Eiffel thời bấy giờ. "
                "Trên tấm danh thiếp in nổi sang trọng, Victor Lustig mang chức danh: Phó Tổng Giám Đốc phụ trách thanh lý tài sản đặc biệt."
            ),
            sfx_cue="stamp",
        ),
        Scene3D(
            chapter_index=3,
            scene_id="c03_s04_hotel_crillon_stage",
            chapter_label="Chương 3 · Chân dung 'Bá tước' Victor Lustig",
            pill_badge="CHƯƠNG 3 · SÂN KHẤU TRIỆU ĐÔ",
            world_kit="table_map_paris_1925",
            time_of_day="warm_indoor",
            weather="none",
            mood="story",
            ambience="indoor_room",
            camera=CameraPath3D(
                start_pos=[2.6, 5.6, 5.2],
                end_pos=[0.5, 4.6, 4.0],
                start_look=[0.45, 0.7, -0.95],
                end_look=[0.45, 0.9, -0.95],
                fov=36.0,
                bg_blur_px=0.0,
            ),
            characters=[],
            hero_callout="HÔTEL DE CRILLON · PARIS",
            hero_callout_accent="#38BDF8",
            narration=(
                "Nhưng bước đi cao tay nhất không phải tờ giấy giả, mà là địa điểm gặp mặt. "
                "Lustig không tiếc tiền thuê trọn một căn phòng hạng sang nhất tại Hôtel de Crillon trên quảng trường Concorde, nơi các nhà ngoại giao và bộ trưởng Pháp thường xuyên lui tới. "
                "Hắn hiểu một quy luật tâm lý bất biến: khi bối cảnh xung quanh đủ uy quyền, bộ não con người sẽ tự động tắt còi báo động."
            ),
            sfx_cue="whoosh",
        ),

        # ======================== CHƯƠNG 4: BÀN CỜ 5 ÔNG TRÙM PHẾ LIỆU ========================
        Scene3D(
            chapter_index=4,
            scene_id="c04_s01_five_tycoons_map",
            chapter_label="Chương 4 · Bàn cờ 5 ông trùm phế liệu",
            pill_badge="CHƯƠNG 4 · 5 LÁ THƯ TỐI MẬT",
            chapter_intro_sec=2.0,
            chapter_intro_title="Bàn Cờ 5 Ông Trùm Phế Liệu",
            chapter_intro_subtitle="Cách Lustig sàng lọc duy nhất 1 con mồi hoàn hảo",
            world_kit="table_map_paris_1925",
            time_of_day="warm_indoor",
            weather="none",
            mood="story",
            ambience="indoor_room",
            camera=CameraPath3D(
                start_pos=[-2.2, 7.6, 8.4],
                end_pos=[1.8, 6.8, 7.2],
                start_look=[-0.4, 0.3, 0.2],
                end_look=[0.2, 0.4, -0.4],
                fov=38.0,
                bg_blur_px=0.0,
            ),
            characters=[],
            hero_callout="5 ĐẠI GIA PHẾ LIỆU PARIS",
            hero_callout_accent="#FACC15",
            narration=(
                "Từ căn phòng sang trọng đó, Lustig gửi năm lá thư đóng dấu mật tới năm ông trùm kinh doanh phế liệu lớn nhất Paris. "
                "Trong thư, hắn giải thích rằng vì áp lực dư luận quá lớn, chính phủ buộc phải giữ kín tuyệt đối kế hoạch tháo dỡ Tháp Eiffel cho đến khi hợp đồng được ký kết xong xuôi. "
                "Chỉ cần nghe cụm từ bí mật quốc gia và lợi nhuận hàng triệu franc, cả năm người lập tức bỏ hết công việc để có mặt đúng giờ."
            ),
            sfx_cue="paper",
        ),
        Scene3D(
            chapter_index=4,
            scene_id="c04_s02_limo_tour_eiffel",
            chapter_label="Chương 4 · Bàn cờ 5 ông trùm phế liệu",
            pill_badge="CHƯƠNG 4 · KHẢO SÁT CHÂN THÁP",
            world_kit="eiffel_plaza_1925",
            time_of_day="day",
            weather="none",
            mood="story",
            ambience="paris_day",
            world_extra={"plaque_text": "7.300 TẤN SẮT · THÁP EIFFEL", "show_limo": True},
            camera=CameraPath3D(
                start_pos=[-2.0, 2.8, 10.2],
                end_pos=[1.5, 3.0, 9.0],
                start_look=[0.0, 3.0, -3.5],
                end_look=[0.3, 3.2, -4.5],
                fov=42.0,
                bg_blur_px=1.6,
            ),
            camera_beat_cuts=[
                {"at_progress": 0.0, "zoom_2d": 1.0},
                {"at_progress": 0.50, "zoom_2d": 1.32, "focus_x": 0.56, "focus_y": 0.58},
                {"at_progress": 0.80, "zoom_2d": 1.0},
            ],
            characters=[
                Character2DPlacement(
                    **victor,
                    screen_x=0.30,
                    walk_from_x=0.14,
                    screen_y=0.83,
                    scale=1.04,
                    facing="right",
                    expression="determined",
                    gesture="point_up",
                    speaking=True,
                    prop="none",
                ),
                Character2DPlacement(
                    **poisson,
                    screen_x=0.56,
                    screen_y=0.83,
                    scale=1.00,
                    facing="left",
                    expression="neutral",
                    gesture="thinking",
                    speaking=False,
                    prop="magnifying_glass",
                ),
                Character2DPlacement(
                    **tycoon,
                    screen_x=0.76,
                    screen_y=0.83,
                    scale=1.00,
                    facing="left",
                    expression="smug",
                    gesture="idle",
                    speaking=False,
                    prop="none",
                ),
            ],
            hero_callout="THUÊ LIMOUSINE ĐI THỰC ĐỊA",
            hero_callout_accent="#38BDF8",
            narration=(
                "Sau buổi thuyết trình ngắn đầy thuyết phục, Lustig thuê hẳn một chiếc xe limousine sang trọng chở cả năm vị khách tới tận chân Tháp Eiffel để khảo sát thực tế. "
                "Đứng ngay dưới những vòm sắt khổng lồ cao ngất trời, hắn chỉ tay lên các mối nối đinh tán cũ kỹ, thao thao bất tuyệt về các con số kỹ thuật. "
                "Nhưng thực ra, cả buổi tham quan đó không phải để họ kiểm tra cái tháp, mà là để Lustig âm thầm kiểm tra tâm lý từng con mồi."
            ),
            sfx_cue="whoosh",
        ),
        Scene3D(
            chapter_index=4,
            scene_id="c04_s03_spotting_poisson",
            chapter_label="Chương 4 · Bàn cờ 5 ông trùm phế liệu",
            pill_badge="CHƯƠNG 4 · ĐỌC VỊ CON MỒI SỐ 1",
            world_kit="interior_crillon_1925",
            time_of_day="warm_indoor",
            weather="dust",
            mood="story",
            ambience="indoor_room",
            foreground_desk=True,
            world_extra={"show_money_tag": False, "painting_mode": "crillon_crest"},
            infographic={
                "kind": "elimination_grid",
                "items": [
                    {"name": "ĐẠI GIA #1", "status": "Quá thận trọng", "winner": False},
                    {"name": "ĐẠI GIA #2", "status": "Ít nói, dè chừng", "winner": False},
                    {"name": "ANDRÉ POISSON", "status": "MỤC TIÊU #1 ★", "winner": True},
                    {"name": "ĐẠI GIA #4", "status": "Hoài nghi cao", "winner": False},
                    {"name": "ĐẠI GIA #5", "status": "Rút lui sớm", "winner": False},
                ],
            },
            camera=CameraPath3D(
                start_pos=[-0.8, 2.5, 6.4],
                end_pos=[0.6, 2.5, 5.6],
                start_look=[0.0, 2.3, -1.6],
                end_look=[0.2, 2.3, -1.6],
                fov=41.0,
                bg_blur_px=2.2,
            ),
            characters=[
                Character2DPlacement(
                    **victor,
                    screen_x=0.33,
                    screen_y=0.84,
                    scale=1.05,
                    facing="right",
                    expression="smug",
                    gesture="open_hands",
                    speaking=True,
                    prop="none",
                ),
                Character2DPlacement(
                    **poisson,
                    screen_x=0.67,
                    screen_y=0.84,
                    scale=1.03,
                    facing="left",
                    expression="determined",
                    gesture="hold_prop",
                    speaking=False,
                    prop="cash_stack",
                    prop_title="GIÀU CÓ",
                ),
            ],
            hero_callout="ANDRÉ POISSON · KHAO KHÁT ĐỊA VỊ",
            hero_callout_accent="#F472B6",
            narration=(
                "Trong năm người, bốn đại gia bản địa Paris tỏ ra khá thận trọng và ít nói. Duy chỉ có một người liên tục đặt câu hỏi sôi nổi, ánh mắt sáng rực lên đầy tham vọng: đó là André Poisson. "
                "Poisson vốn là doanh nhân giàu có từ tỉnh lẻ mới chuyển lên Paris. Dù rất nhiều tiền, ông ta luôn cảm thấy mình bị giới thượng lưu thủ đô coi thường. "
                "Với Poisson, thắng được hợp đồng tháo dỡ Tháp Eiffel chính là tấm vé vàng để cả nước Pháp phải ngước nhìn."
            ),
            sfx_cue="coins",
        ),
        Scene3D(
            chapter_index=4,
            scene_id="c04_s04_private_invitation",
            chapter_label="Chương 4 · Bàn cờ 5 ông trùm phế liệu",
            pill_badge="CHƯƠNG 4 · TÁCH RIÊNG CON MỒI",
            world_kit="interior_crillon_1925",
            time_of_day="warm_indoor",
            weather="dust",
            mood="story",
            ambience="indoor_room",
            foreground_desk=True,
            world_extra={"show_money_tag": False, "painting_mode": "eiffel_blueprint"},
            camera=CameraPath3D(
                start_pos=[0.6, 2.5, 5.8],
                end_pos=[-0.5, 2.4, 5.2],
                start_look=[0.0, 2.3, -1.6],
                end_look=[0.0, 2.3, -1.6],
                fov=40.0,
                bg_blur_px=2.2,
            ),
            camera_beat_cuts=[
                {"at_progress": 0.0, "zoom_2d": 1.0},
                {"at_progress": 0.42, "zoom_2d": 1.34, "focus_x": 0.35, "focus_y": 0.58},
                {
                    "at_progress": 0.72,
                    "zoom_2d": 1.34,
                    "focus_x": 0.66,
                    "focus_y": 0.58,
                    "char_overrides": {"andre_poisson": {"expression": "smug", "gesture": "open_hands"}},
                },
            ],
            characters=[
                Character2DPlacement(
                    **victor,
                    screen_x=0.35,
                    screen_y=0.84,
                    scale=1.06,
                    facing="right",
                    expression="smug",
                    gesture="hold_prop",
                    speaking=True,
                    prop="decree",
                    prop_title="THẮNG THẦU",
                    prop_subtitle="POISSON",
                ),
                Character2DPlacement(
                    **poisson,
                    screen_x=0.66,
                    screen_y=0.84,
                    scale=1.02,
                    facing="left",
                    expression="neutral",
                    gesture="idle",
                    speaking=False,
                    prop="none",
                ),
            ],
            hero_callout="BẠN ĐÃ TRÚNG THẦU!",
            hero_callout_accent="#FACC15",
            narration=(
                "Chỉ vài ngày sau khi thu nhận hồ sơ đấu thầu giả, Lustig hẹn gặp riêng André Poisson và long trọng thông báo ông ta là người trúng thầu. "
                "Mọi thứ tưởng chừng đã nằm gọn trong túi kẻ lừa đảo. Thế nhưng ngay trước giờ ký hợp đồng giao tiền, một nhân vật bất ngờ xuất hiện và suýt nữa phá tan toàn bộ kế hoạch."
            ),
            sfx_cue="knock",
            transition_out="fade",
        ),

        # ======================== CHƯƠNG 5: SỰ NGHI NGỜ CỦA NGƯỜI VỢ & CƠN NGUY KỊCH ========================
        Scene3D(
            chapter_index=5,
            scene_id="c05_s01_wife_suspicion",
            chapter_label="Chương 5 · Cú lật giữa phim & Sự nghi ngờ của người vợ",
            pill_badge="CHƯƠNG 5 · CÒI BÁO ĐỘNG TỪ NGƯỜI VỢ",
            chapter_intro_sec=2.0,
            chapter_intro_title="Còi Báo Động Phút Chót",
            chapter_intro_subtitle="Người vợ nhìn thấu kẽ hở suýt khiến Lustig vào tù",
            world_kit="street_paris_1925",
            time_of_day="night",
            weather="snow",
            mood="tension",
            ambience="paris_night",
            world_extra={"street_sign": "PARIS · ĐÊM TRƯỚC NGÀY KÝ"},
            camera=CameraPath3D(
                start_pos=[-1.0, 2.5, 9.0],
                end_pos=[0.8, 2.5, 8.4],
                start_look=[0.0, 2.2, -1.5],
                end_look=[0.3, 2.3, -2.0],
                fov=42.0,
                bg_blur_px=2.2,
            ),
            camera_beat_cuts=[
                {"at_progress": 0.0, "zoom_2d": 1.0},
                {"at_progress": 0.44, "zoom_2d": 1.36, "focus_x": 0.36, "focus_y": 0.56},
                {"at_progress": 0.74, "zoom_2d": 1.36, "focus_x": 0.64, "focus_y": 0.56},
            ],
            characters=[
                Character2DPlacement(
                    **wife_poisson,
                    screen_x=0.36,
                    walk_from_x=0.18,
                    screen_y=0.83,
                    scale=1.04,
                    facing="right",
                    expression="suspicious",
                    gesture="point_up",
                    speaking=True,
                    prop="none",
                ),
                Character2DPlacement(
                    **poisson,
                    screen_x=0.64,
                    screen_y=0.83,
                    scale=1.02,
                    facing="left",
                    expression="worried",
                    gesture="thinking",
                    speaking=False,
                    prop="none",
                ),
            ],
            hero_callout="SAO LẠI QUÁ BÍ MẬT?",
            hero_callout_accent="#EF4444",
            narration=(
                "Đêm trước ngày giao tiền, André Poisson hào hứng kể lại thương vụ thế kỷ cho vợ mình nghe. "
                "Nhưng khác với người chồng đang bị danh vọng làm mờ mắt, bà Poisson lập tức nhìn thấy hàng loạt điểm phi lý. "
                "Tại sao một quan chức cấp cao của chính phủ lại không làm việc ở trụ sở Bộ, mà cứ hẹn gặp kín trong khách sạn? "
                "Tại sao mọi thứ lại gấp gáp và cấm tuyệt đối không được tiết lộ với bất kỳ ai?"
            ),
            sfx_cue="whoosh",
        ),
        Scene3D(
            chapter_index=5,
            scene_id="c05_s02_tense_meeting",
            chapter_label="Chương 5 · Cú lật giữa phim & Sự nghi ngờ của người vợ",
            pill_badge="CHƯƠNG 5 · GIÂY PHÚT CĂNG THẲNG",
            world_kit="interior_crillon_1925",
            time_of_day="warm_indoor",
            weather="dust",
            mood="tension",
            ambience="tension_heartbeat",
            foreground_desk=True,
            world_extra={"show_money_tag": False, "painting_mode": "crillon_crest"},
            camera=CameraPath3D(
                start_pos=[-0.5, 2.5, 6.0],
                end_pos=[0.4, 2.5, 5.4],
                start_look=[0.0, 2.3, -1.6],
                end_look=[0.1, 2.3, -1.6],
                fov=41.0,
                bg_blur_px=2.2,
            ),
            camera_beat_cuts=[
                {"at_progress": 0.0, "zoom_2d": 1.0},
                {"at_progress": 0.36, "zoom_2d": 1.38, "focus_x": 0.67, "focus_y": 0.56},
                {"at_progress": 0.70, "zoom_2d": 1.38, "focus_x": 0.33, "focus_y": 0.56},
            ],
            characters=[
                Character2DPlacement(
                    **victor,
                    screen_x=0.33,
                    screen_y=0.84,
                    scale=1.05,
                    facing="right",
                    expression="worried",
                    gesture="thinking",
                    speaking=False,
                    prop="none",
                ),
                Character2DPlacement(
                    **poisson,
                    screen_x=0.67,
                    screen_y=0.84,
                    scale=1.03,
                    facing="left",
                    expression="suspicious",
                    gesture="hold_prop",
                    speaking=True,
                    prop="briefcase",
                    prop_title="GIỮ LẠI?",
                ),
            ],
            hero_callout="POISSON BẮT ĐẦU DO DỰ!",
            hero_callout_accent="#F59E0B",
            narration=(
                "Hôm sau, khi bước vào phòng khách sạn Hôtel de Crillon, thái độ của André Poisson đã thay đổi hoàn toàn. "
                "Ông ta ôm chặt chiếc cặp tiền trước ngực, ánh mắt dò xét từng cử chỉ của Lustig và bắt đầu hỏi vặn về các thủ tục pháp lý. "
                "Một kẻ lừa đảo thông thường lúc này sẽ cuống cuồng thanh minh, trưng ra thêm giấy tờ giả hoặc tìm cách bỏ chạy."
            ),
            sfx_cue="knock",
        ),
        Scene3D(
            chapter_index=5,
            scene_id="c05_s03_genius_realization",
            chapter_label="Chương 5 · Cú lật giữa phim & Sự nghi ngờ của người vợ",
            pill_badge="CHƯƠNG 5 · QUYẾT ĐỊNH NGƯỢC 180 ĐỘ",
            world_kit="interior_crillon_1925",
            time_of_day="warm_indoor",
            weather="dust",
            mood="tension",
            ambience="tension_heartbeat",
            foreground_desk=True,
            world_extra={"show_money_tag": False, "painting_mode": "crillon_crest"},
            camera=CameraPath3D(
                start_pos=[0.4, 2.5, 5.4],
                end_pos=[-0.3, 2.4, 4.7],
                start_look=[-0.4, 2.3, -1.6],
                end_look=[-0.2, 2.3, -1.6],
                fov=39.0,
                bg_blur_px=2.5,
            ),
            camera_beat_cuts=[
                {"at_progress": 0.0, "zoom_2d": 1.12, "focus_x": 0.50, "focus_y": 0.56},
                {
                    "at_progress": 0.52,
                    "zoom_2d": 1.44,
                    "focus_x": 0.50,
                    "focus_y": 0.52,
                    "char_overrides": {"victor_lustig": {"expression": "smug", "gesture": "point_up"}},
                },
            ],
            characters=[
                Character2DPlacement(
                    **victor,
                    screen_x=0.50,
                    screen_y=0.84,
                    scale=1.12,
                    facing="right",
                    expression="determined",
                    gesture="thinking",
                    speaking=True,
                    prop="none",
                )
            ],
            hero_callout="CÀNG THANH MINH CÀNG LỘ!",
            hero_callout_accent="#EF4444",
            narration=(
                "Nhưng Victor Lustig không hề nao núng. Trong vài giây im lặng nghẹt thở, hắn nhận ra một chân lý tâm lý cực kỳ sâu sắc: "
                "nếu hắn càng cố tỏ ra trong sạch, liêm khiết và đúng quy trình, Poisson sẽ càng nghi ngờ đây là một vở kịch dựng sẵn. "
                "Bởi vì trong thâm tâm của giới kinh doanh Paris năm một nghìn chín trăm hai mươi lăm, hình ảnh một quan chức nhà nước hoàn hảo quá mức mới chính là thứ đáng ngờ nhất!"
            ),
            sfx_cue="whoosh",
        ),

        # ======================== CHƯƠNG 6: CHIÊU ĐÒI HỐI LỘ THIÊN TÀI ========================
        Scene3D(
            chapter_index=6,
            scene_id="c06_s01_the_bribe_twist",
            chapter_label="Chương 6 · Chiêu tâm lý thiên tài — Đòi tiền hối lộ",
            pill_badge="CHƯƠNG 6 · CÚ LẬT TÂM LÝ THIÊN TÀI",
            chapter_intro_sec=1.9,
            chapter_intro_title="Đòi Tiền Hối Lộ Để Chứng Minh Mình Thật",
            chapter_intro_subtitle="Cú đánh tâm lý đảo ngược 180 độ tại phòng VIP Hôtel de Crillon",
            world_kit="interior_crillon_1925",
            time_of_day="warm_indoor",
            weather="dust",
            mood="climax",
            ambience="tension_heartbeat",
            foreground_desk=True,
            world_extra={"show_money_tag": False, "painting_mode": "eiffel_blueprint"},
            camera=CameraPath3D(
                start_pos=[-0.4, 2.4, 5.6],
                end_pos=[0.3, 2.4, 4.8],
                start_look=[0.0, 2.3, -1.6],
                end_look=[0.1, 2.3, -1.6],
                fov=39.0,
                bg_blur_px=2.5,
            ),
            camera_beat_cuts=[
                {"at_progress": 0.0, "zoom_2d": 1.0},
                {"at_progress": 0.34, "zoom_2d": 1.38, "focus_x": 0.34, "focus_y": 0.56},
                {"at_progress": 0.66, "zoom_2d": 1.40, "focus_x": 0.67, "focus_y": 0.55},
            ],
            characters=[
                Character2DPlacement(
                    **victor,
                    screen_x=0.34,
                    screen_y=0.84,
                    scale=1.08,
                    facing="right",
                    expression="smug",
                    gesture="hold_prop",
                    speaking=True,
                    prop="cash_stack",
                    prop_title="LÓT TAY?",
                ),
                Character2DPlacement(
                    **poisson,
                    screen_x=0.67,
                    screen_y=0.84,
                    scale=1.02,
                    facing="left",
                    expression="shocked",
                    gesture="shock_raise",
                    speaking=False,
                    prop="none",
                ),
            ],
            hero_callout="ĐÒI HỐI LỘ = QUAN CHỨC THẬT!",
            hero_callout_accent="#EF4444",
            narration=(
                "Lustig bỗng nhiên thở dài não nề, hạ giọng thì thầm kể khổ rằng lương công chức của hắn quá bèo bọt so với gánh nặng trách nhiệm, "
                "và thẳng thắn đòi André Poisson chi thêm một khoản tiền hối lộ riêng để đổi lấy việc chắc chắn ký hợp đồng. "
                "Một cú đánh tâm lý nghịch lý nhưng chí mạng: ngay khoảnh khắc Lustig tỏ ra tham lam và hư hỏng, toàn bộ sự nghi ngờ trong đầu Poisson lập tức tan biến!"
            ),
            sfx_cue="payoff_boom",
            silence_before_sec=0.42,
        ),
        Scene3D(
            chapter_index=6,
            scene_id="c06_s02_why_it_worked",
            chapter_label="Chương 6 · Chiêu tâm lý thiên tài — Đòi tiền hối lộ",
            pill_badge="CHƯƠNG 6 · VÌ SAO POISSON TIN SÁI CỔ?",
            world_kit="interior_crillon_1925",
            time_of_day="warm_indoor",
            weather="dust",
            mood="climax",
            ambience="indoor_room",
            foreground_desk=True,
            world_extra={"show_money_tag": True, "money_tag_text": "70.000 FRANC · TIỀN MẶT", "painting_mode": "eiffel_blueprint"},
            camera=CameraPath3D(
                start_pos=[0.4, 2.5, 5.6],
                end_pos=[-0.4, 2.5, 5.2],
                start_look=[0.1, 2.3, -1.6],
                end_look=[-0.1, 2.3, -1.6],
                fov=41.0,
                bg_blur_px=2.2,
            ),
            camera_beat_cuts=[
                {"at_progress": 0.0, "zoom_2d": 1.0},
                {"at_progress": 0.46, "zoom_2d": 1.34, "focus_x": 0.62, "focus_y": 0.57},
            ],
            characters=[
                Character2DPlacement(
                    **poisson,
                    screen_x=0.62,
                    screen_y=0.84,
                    scale=1.05,
                    facing="left",
                    expression="smug",
                    gesture="hold_prop",
                    speaking=False,
                    prop="briefcase",
                    prop_title="70.000 F",
                ),
                Character2DPlacement(
                    **victor,
                    screen_x=0.35,
                    screen_y=0.84,
                    scale=1.06,
                    facing="right",
                    expression="smug",
                    gesture="hold_prop",
                    speaking=True,
                    prop="decree",
                    prop_title="ĐÃ KÝ",
                    prop_subtitle="HỢP ĐỒNG GIẢ",
                ),
            ],
            hero_callout="HIỆU ỨNG THIÊN KIẾN XÁC NHẬN",
            hero_callout_accent="#FACC15",
            narration=(
                "Trong suy nghĩ của Poisson, mọi mảnh ghép cuối cùng đã khớp hoàn hảo. "
                "À, hóa ra lý do thương vụ này bí mật là vì ông quan chức này muốn ăn chia tiền lót tay dưới gầm bàn! "
                "Các nhà tâm lý học gọi đây là thiên kiến xác nhận: con người sẵn sàng tin vào một lời nói dối khổng lồ, miễn là lời nói dối đó khớp với định kiến có sẵn trong đầu họ."
            ),
            sfx_cue="coins",
        ),
        Scene3D(
            chapter_index=6,
            scene_id="c06_s03_handover_money",
            chapter_label="Chương 6 · Chiêu tâm lý thiên tài — Đòi tiền hối lộ",
            pill_badge="CHƯƠNG 6 · VALI 70.000 FRANC ĐỔI CHỦ",
            world_kit="interior_crillon_1925",
            time_of_day="warm_indoor",
            weather="dust",
            mood="climax",
            ambience="indoor_room",
            foreground_desk=True,
            world_extra={"show_money_tag": True, "money_tag_text": "70.000 FRANC · ĐÃ GIAO", "painting_mode": "eiffel_blueprint"},
            camera=CameraPath3D(
                start_pos=[-0.5, 2.4, 5.2],
                end_pos=[0.6, 2.5, 5.8],
                start_look=[0.0, 2.3, -1.6],
                end_look=[0.0, 2.3, -1.6],
                fov=41.0,
                bg_blur_px=2.1,
            ),
            characters=[
                Character2DPlacement(
                    **victor,
                    screen_x=0.50,
                    screen_y=0.84,
                    scale=1.10,
                    facing="right",
                    expression="smug",
                    gesture="hold_prop",
                    speaking=True,
                    prop="briefcase",
                    prop_title="70.000 F",
                )
            ],
            hero_callout="TIỀN CỌC + TIỀN HỐI LỘ!",
            hero_callout_accent="#22C55E",
            narration=(
                "Không còn một chút do dự, André Poisson rút thẳng tiền mặt trả cho Victor Lustig cả khoản tiền đặt cọc hợp đồng lẫn khoản tiền hối lộ riêng, "
                "tổng cộng lên tới khoảng bảy mươi nghìn franc, một gia tài khổng lồ vào năm một nghìn chín trăm hai mươi lăm. "
                "Lustig lịch sự bắt tay chúc mừng tân chủ nhân của Tháp Eiffel, cầm chiếc vali tiền nặng trĩu, bước thẳng ra cửa rồi biến mất vào màn đêm Paris."
            ),
            sfx_cue="coins",
            transition_out="whip_left",
        ),

        # ======================== CHƯƠNG 7: TRỐN SANG VIÊN & BÁN LẦN HAI ========================
        Scene3D(
            chapter_index=7,
            scene_id="c07_s01_orient_express_escape",
            chapter_label="Chương 7 · Chuyến tàu sang Viên & Lần bán thứ hai",
            pill_badge="CHƯƠNG 7 · CHUYẾN TÀU ĐÊM PARIS ➔ VIÊN",
            chapter_intro_sec=2.0,
            chapter_intro_title="Chuyến Tàu Đêm & Lần Bán Thứ Hai",
            chapter_intro_subtitle="Sự im lặng vì xấu hổ khiến kẻ gian táo tợn quay lại Paris",
            world_kit="train_europe_1925",
            time_of_day="night",
            weather="none",
            mood="chase",
            ambience="train_ride",
            world_extra={"route_text": "ORIENT EXPRESS · PARIS ➔ VIÊN", "reverse_direction": False},
            camera=CameraPath3D(
                start_pos=[-1.8, 3.0, 10.6],
                end_pos=[2.0, 3.2, 9.6],
                start_look=[0.0, 2.2, -0.5],
                end_look=[0.4, 2.3, -0.5],
                fov=42.0,
                bg_blur_px=1.5,
            ),
            characters=[
                Character2DPlacement(
                    **victor,
                    screen_x=0.28,
                    screen_y=0.85,
                    scale=1.02,
                    facing="right",
                    expression="smug",
                    gesture="hold_prop",
                    speaking=True,
                    prop="newspaper",
                    prop_title="TIN PARIS",
                    prop_subtitle="IM ẮNG LẠ THƯỜNG",
                )
            ],
            hero_callout="1 THÁNG KHÔNG 1 DÒNG BÁO!",
            hero_callout_accent="#FACC15",
            narration=(
                "Ngay trong đêm đó, Victor Lustig cùng đồng bọn nhảy lên chuyến tàu tốc hành chạy thẳng sang thủ đô Viên của nước Áo. "
                "Mỗi buổi sáng tại Viên, hắn đều mua trọn chồng báo Pháp để hồi hộp theo dõi xem cảnh sát Paris đã phát lệnh truy nã mình hay chưa. "
                "Một tuần trôi qua, hai tuần, rồi cả một tháng ròng: tuyệt nhiên không hề có một dòng tin tức nào nhắc tới vụ bán Tháp Eiffel!"
            ),
            sfx_cue="train_whistle",
        ),
        Scene3D(
            chapter_index=7,
            scene_id="c07_s02_poisson_silence",
            chapter_label="Chương 7 · Chuyến tàu sang Viên & Lần bán thứ hai",
            pill_badge="CHƯƠNG 7 · SỰ IM LẶNG VÌ XẤU HỔ",
            world_kit="street_paris_1925",
            time_of_day="day",
            weather="none",
            mood="tension",
            ambience="paris_day",
            world_extra={"street_sign": "PARIS · 1 THÁNG SAU"},
            camera=CameraPath3D(
                start_pos=[-1.0, 2.6, 9.0],
                end_pos=[0.8, 2.6, 8.6],
                start_look=[0.0, 2.4, -2.5],
                end_look=[0.2, 2.4, -2.5],
                fov=42.0,
                bg_blur_px=2.0,
            ),
            camera_beat_cuts=[
                {"at_progress": 0.0, "zoom_2d": 1.0},
                {"at_progress": 0.45, "zoom_2d": 1.34, "focus_x": 0.42, "focus_y": 0.56},
            ],
            characters=[
                Character2DPlacement(
                    **poisson,
                    screen_x=0.42,
                    screen_y=0.83,
                    scale=1.05,
                    facing="right",
                    expression="worried",
                    gesture="shock_raise",
                    speaking=True,
                    prop="none",
                ),
                Character2DPlacement(
                    **wife_poisson,
                    screen_x=0.66,
                    screen_y=0.83,
                    scale=1.03,
                    facing="left",
                    expression="suspicious",
                    gesture="open_hands",
                    speaking=False,
                    prop="none",
                ),
            ],
            hero_callout="QUÁ XẤU HỔ KHÔNG DÁM BÁO!",
            hero_callout_accent="#F472B6",
            narration=(
                "Hóa ra, khi André Poisson phát hiện mình bị lừa trắng tay, nỗi sợ lớn nhất của ông ta không phải là mất tiền, mà là mất mặt. "
                "Nếu đi báo cảnh sát, cả giới kinh doanh Paris sẽ biết ông ta đã hối lộ quan chức giả để mua lại Tháp Eiffel. "
                "Ông ta sẽ trở thành trò cười cho toàn nước Pháp suốt phần đời còn lại. Vì thế, Poisson cắn răng nuốt hận giữ im lặng tuyệt đối."
            ),
            sfx_cue="whoosh",
        ),
        Scene3D(
            chapter_index=7,
            scene_id="c07_s02b_vienna_luxury_return",
            chapter_label="Chương 7 · Chuyến tàu sang Viên & Lần bán thứ hai",
            pill_badge="CHƯƠNG 7 · 6 THÁNG XA HOA & LÒNG THAM",
            world_kit="train_europe_1925",
            time_of_day="night",
            weather="none",
            mood="chase",
            ambience="train_ride",
            world_extra={"route_text": "QUAY LẠI PARIS · VIÊN ➔ PARIS", "reverse_direction": True},
            camera=CameraPath3D(
                start_pos=[2.0, 3.2, 9.6],
                end_pos=[-1.6, 3.0, 10.4],
                start_look=[0.3, 2.2, -0.5],
                end_look=[-0.2, 2.2, -0.5],
                fov=42.0,
                bg_blur_px=1.5,
            ),
            characters=[
                Character2DPlacement(
                    **victor,
                    screen_x=0.68,
                    screen_y=0.85,
                    scale=1.04,
                    facing="left",
                    expression="smug",
                    gesture="hold_prop",
                    speaking=True,
                    prop="cash_stack",
                    prop_title="CẠN TÚI!",
                )
            ],
            hero_callout="LÒNG THAM LÀ BẪY CHẾT NGƯỜI",
            hero_callout_accent="#FACC15",
            narration=(
                "Tại Viên, với bảy mươi nghìn franc trong tay, Victor Lustig sống như một ông hoàng thật sự: tiệc tùng thâu đêm, đặt cược ở các sòng bài sang trọng và chi tiêu không tiếc tay. "
                "Nhưng tiền dễ kiếm thì cũng rất dễ bay hơi. Chỉ sau nửa năm ăn chơi trác táng, chiếc vali tiền nặng trĩu năm nào đã cạn sạch đáy. "
                "Nhìn tấm vé tàu quay ngược về nước Pháp, Lustig bật cười nghĩ rằng nếu đã bán trót lọt một lần mà chẳng ai dám hé răng, thì chẳng có lý do gì không diễn lại thêm một cú nữa."
            ),
            sfx_cue="train_whistle",
        ),
        Scene3D(
            chapter_index=7,
            scene_id="c07_s03_second_sale_attempt",
            chapter_label="Chương 7 · Chuyến tàu sang Viên & Lần bán thứ hai",
            pill_badge="CHƯƠNG 7 · TÁO TỢN QUAY LẠI BÁN LẦN HAI",
            world_kit="street_paris_1925",
            time_of_day="night",
            weather="snow",
            mood="chase",
            ambience="paris_night",
            world_extra={"street_sign": "PARIS · 6 THÁNG SAU"},
            camera=CameraPath3D(
                start_pos=[1.2, 2.5, 9.2],
                end_pos=[-1.0, 2.6, 8.5],
                start_look=[0.4, 2.3, -2.0],
                end_look=[0.0, 2.4, -2.5],
                fov=42.0,
                bg_blur_px=2.2,
            ),
            characters=[
                Character2DPlacement(
                    **victor,
                    screen_x=0.42,
                    walk_from_x=0.68,
                    screen_y=0.83,
                    scale=1.08,
                    facing="right",
                    expression="smug",
                    gesture="open_hands",
                    speaking=True,
                    prop="stamp",
                    prop_title="BÁN LẦN 2!",
                )
            ],
            hero_callout="KỊCH BẢN Y HỆT · 6 THÁNG SAU",
            hero_callout_accent="#EF4444",
            narration=(
                "Nhận ra nạn nhân đầu tiên không dám tố cáo, lòng tham và sự kiêu ngạo của Victor Lustig bùng lên tột độ. "
                "Sáu tháng sau, khi đã tiêu hết sạch số tiền cũ, hắn ngang nhiên quay trở lại Paris, thuê lại phòng sang ở Hôtel de Crillon, "
                "gửi lại xấp thư mời giả cho năm ông trùm phế liệu mới và diễn y nguyên kịch bản bán Tháp Eiffel lần thứ hai!"
            ),
            sfx_cue="stamp",
            transition_out="iris",
        ),
        Scene3D(
            chapter_index=7,
            scene_id="c07_s04_police_ambush",
            chapter_label="Chương 7 · Chuyến tàu sang Viên & Lần bán thứ hai",
            pill_badge="CHƯƠNG 7 · PHẢN ĐÒN TỪ CẢNH SÁT PARIS",
            world_kit="police_office_paris_1925",
            time_of_day="warm_indoor",
            weather="none",
            mood="chase",
            ambience="indoor_room",
            foreground_desk=True,
            foreground_desk_theme="police",
            world_extra={"office_sign": "SỞ CẢNH SÁT PARIS", "board_mode": "paris_wanted"},
            transition_in="iris",
            camera=CameraPath3D(
                start_pos=[-0.8, 2.7, 6.6],
                end_pos=[0.7, 2.6, 5.5],
                start_look=[0.0, 2.8, -4.0],
                end_look=[0.0, 3.0, -4.5],
                fov=42.0,
                bg_blur_px=1.6,
            ),
            camera_beat_cuts=[
                {"at_progress": 0.0, "zoom_2d": 1.0},
                {"at_progress": 0.48, "zoom_2d": 1.36, "focus_x": 0.36, "focus_y": 0.56},
            ],
            characters=[
                Character2DPlacement(
                    **inspector,
                    screen_x=0.36,
                    walk_from_x=0.18,
                    screen_y=0.84,
                    scale=1.08,
                    facing="right",
                    expression="determined",
                    gesture="hold_prop",
                    speaking=True,
                    prop="wanted_poster",
                    prop_title="TRUY NÃ",
                    prop_subtitle="VICTOR LUSTIG",
                ),
                Character2DPlacement(
                    **tycoon,
                    screen_x=0.68,
                    screen_y=0.84,
                    scale=1.02,
                    facing="left",
                    expression="shocked",
                    gesture="point_up",
                    speaking=False,
                    prop="none",
                ),
            ],
            hero_callout="LỆNH TRUY NÃ TOÀN CHÂU ÂU!",
            hero_callout_accent="#EF4444",
            narration=(
                "Nhưng phép màu không lặp lại hai lần. Con mồi thứ hai lần này tỉnh táo hơn nhiều: trước khi rút tiền đặt cọc, ông ta đã âm thầm xác minh thẳng với Sở Cảnh sát Paris. "
                "Lệnh truy nã khẩn cấp lập tức được ban bố. Lustig chỉ kịp đánh hơi thấy nguy hiểm trước giờ hẹn vài tiếng, "
                "vội vàng bỏ lại toàn bộ hành lý, nhảy lên tàu thủy vượt Đại Tây Dương trốn sang Mỹ."
            ),
            sfx_cue="payoff_boom",
            silence_before_sec=0.40,
        ),

        # ======================== CHƯƠNG 8: DI SẢN TÂM LÝ & CẦU NỐI AL CAPONE ========================
        Scene3D(
            chapter_index=8,
            scene_id="c08_s01_three_psychology_lessons",
            chapter_label="Chương 8 · 3 Bài học tâm lý & Cầu nối Al Capone",
            pill_badge="CHƯƠNG 8 · 3 CƠ CHẾ THAO TÚNG KINH ĐIỂN",
            chapter_intro_sec=2.0,
            chapter_intro_title="3 Đòn Bẩy Tâm Lý & Cái Kết",
            chapter_intro_subtitle="Bài học nhận diện thao túng tâm lý còn nguyên giá trị sau 100 năm",
            world_kit="table_map_paris_1925",
            time_of_day="warm_indoor",
            weather="none",
            mood="resolution",
            ambience="indoor_room",
            world_extra={"hide_labels": True},
            infographic={
                "kind": "three_pillars",
                "blur_bg": True,
                "pillars": [
                    {
                        "title": "UY QUYỀN GIẢ",
                        "accent": "#FACC15",
                        "lines": ["Mượn khách sạn 5 sao,", "danh thiếp Bộ Bưu chính", "để tắt còi báo động lý trí"],
                        "tag": "ĐÒN BẨY #1 · BỐI CẢNH",
                    },
                    {
                        "title": "BÍ MẬT & KHAN HIẾM",
                        "accent": "#38BDF8",
                        "lines": ["Cấm tiết lộ ra ngoài,", "tạo áp lực chốt nhanh", "không cho kiểm chứng"],
                        "tag": "ĐÒN BẨY #2 · GẤP GÁP",
                    },
                    {
                        "title": "LÁ CHẮN XẤU HỔ",
                        "accent": "#F472B6",
                        "lines": ["Lợi dụng sĩ diện nạn nhân", "khiến họ tự im lặng", "không dám báo cảnh sát"],
                        "tag": "ĐÒN BẨY #3 · IM LẶNG",
                    },
                ],
            },
            camera=CameraPath3D(
                start_pos=[1.8, 7.2, 7.6],
                end_pos=[-1.6, 6.8, 8.0],
                start_look=[0.0, 0.4, 0.0],
                end_look=[-0.2, 0.5, 0.2],
                fov=38.0,
                bg_blur_px=1.2,
            ),
            characters=[],
            hero_callout="UY QUYỀN · KHAN HIẾM · XẤU HỔ",
            hero_callout_accent="#FACC15",
            narration=(
                "Tròn một thế kỷ đã trôi qua, nhưng thương vụ bán Tháp Eiffel vẫn được giảng dạy trong các giáo trình tâm lý học hành vi nhờ ba đòn bẩy kinh điển vẫn xuất hiện mỗi ngày quanh ta: "
                "thứ nhất là mượn vỏ bọc uy quyền để tắt lý trí; thứ hai là tạo áp lực bí mật và khan hiếm để ép ra quyết định vội vàng; "
                "và thứ ba là lợi dụng chính sự xấu hổ của nạn nhân làm lá chắn để kẻ gian thoát tội."
            ),
            sfx_cue="whoosh",
        ),
        Scene3D(
            chapter_index=8,
            scene_id="c08_s02_end_alcatraz",
            chapter_label="Chương 8 · 3 Bài học tâm lý & Cầu nối Al Capone",
            pill_badge="CHƯƠNG 8 · KẾT CỤC TẠI NHÀ TÙ ALCATRAZ",
            world_kit="police_office_paris_1925",
            time_of_day="warm_indoor",
            weather="none",
            mood="resolution",
            ambience="indoor_room",
            foreground_desk=True,
            foreground_desk_theme="police",
            world_extra={"office_sign": "SỞ MẬT VỤ HOA KỲ · ALCATRAZ", "board_mode": "alcatraz_file"},
            camera=CameraPath3D(
                start_pos=[0.6, 2.7, 6.2],
                end_pos=[-0.5, 2.7, 5.8],
                start_look=[0.0, 2.8, -4.0],
                end_look=[0.0, 2.9, -4.2],
                fov=41.0,
                bg_blur_px=1.8,
            ),
            characters=[
                Character2DPlacement(
                    **inspector,
                    screen_x=0.38,
                    screen_y=0.84,
                    scale=1.06,
                    facing="right",
                    expression="determined",
                    gesture="hold_prop",
                    speaking=True,
                    prop="stamp",
                    prop_title="ALCATRAZ 1935",
                )
            ],
            hero_callout="47 LẦN ĐỔI TÊN · 20 NĂM TÙ",
            hero_callout_accent="#38BDF8",
            narration=(
                "Còn về phần Victor Lustig, dù trốn sang Mỹ với hàng chục bí danh khác nhau, cuối cùng hắn cũng bị Sở Mật vụ Hoa Kỳ bắt giữ vào năm một nghìn chín trăm ba mươi lăm vì tội in tiền giả "
                "và bị giam tại nhà tù khét tiếng Alcatraz cho đến cuối đời. "
                "Một dấu chấm hết nghiệt ngã cho kẻ từng tự tin rằng mình có thể qua mặt cả thế giới."
            ),
            sfx_cue="stamp",
            transition_out="whip_right",
        ),
        Scene3D(
            chapter_index=8,
            scene_id="c08_s03_al_capone_bridge",
            chapter_label="Chương 8 · 3 Bài học tâm lý & Cầu nối Al Capone",
            pill_badge="TẬP TIẾP THEO · CHICAGO 1926 · AL CAPONE",
            world_kit="chicago_1920s_night",
            time_of_day="night",
            weather="none",
            mood="mystery",
            ambience="chicago_night",
            world_extra={"marquee_text": "CHICAGO · 1926 · LEXINGTON CLUB"},
            transition_in="whip_right",
            camera=CameraPath3D(
                start_pos=[0.8, 2.6, 9.2],
                end_pos=[-1.2, 2.9, 10.6],
                start_look=[0.2, 2.3, -1.5],
                end_look=[0.0, 2.7, -3.5],
                fov=43.0,
                bg_blur_px=2.0,
            ),
            camera_beat_cuts=[
                {"at_progress": 0.0, "zoom_2d": 1.0},
                {"at_progress": 0.42, "zoom_2d": 1.36, "focus_x": 0.68, "focus_y": 0.56},
                {"at_progress": 0.72, "zoom_2d": 1.0},
            ],
            characters=[
                Character2DPlacement(
                    **victor,
                    screen_x=0.34,
                    screen_y=0.83,
                    scale=1.06,
                    facing="right",
                    expression="smug",
                    gesture="open_hands",
                    speaking=True,
                    prop="none",
                ),
                Character2DPlacement(
                    **capone,
                    screen_x=0.68,
                    walk_from_x=0.88,
                    screen_y=0.83,
                    scale=1.08,
                    facing="left",
                    expression="determined",
                    gesture="hold_prop",
                    speaking=False,
                    prop="cash_stack",
                    prop_title="50.000 $",
                ),
            ],
            hero_callout="DÁM LỪA TRÙM MAFIA AL CAPONE?",
            hero_callout_accent="#EF4444",
            narration=(
                "Nhưng trước khi vào tù tại Mỹ, Victor Lustig còn làm một phi vụ thậm chí còn liều lĩnh hơn cả việc bán Tháp Eiffel: "
                "hắn tìm thẳng tới sào huyệt của ông trùm mafia tàn bạo nhất Chicago là Al Capone, thuyết phục tên trùm giao ra năm mươi nghìn đô la tiền mặt… và vẫn bình an bước ra với phần thưởng hậu hĩnh. "
                "Lustig đã dùng chiêu gì để không bị thủ tiêu? Bình luận đoán thử bên dưới, và bấm xem ngay tập tiếp theo để giải mã cuộc đấu trí điên rồ đó!"
            ),
            sfx_cue="payoff_boom",
            silence_before_sec=0.35,
            pause_after_sec=0.5,
        ),
        # Dedicated 14-second YouTube End Screen (clean safe zones for 2 video cards + Subscribe button!)
        Scene3D(
            chapter_index=8,
            scene_id="c08_s04_end_screen",
            chapter_label="Chương 8 · 3 Bài học tâm lý & Cầu nối Al Capone",
            pill_badge="",
            world_kit="chicago_1920s_night",
            time_of_day="night",
            weather="none",
            mood="resolution",
            ambience="chicago_night",
            world_extra={"hide_signs": True},
            infographic={
                "kind": "end_screen",
                "blur_bg": True,
                "kicker": "TẬP TIẾP THEO TRONG SERIES HỒ SƠ LỊCH SỬ 3D",
                "title": "VICTOR LUSTIG VS TRÙM MAFIA AL CAPONE",
                "left_slot": "XEM NGAY TẬP TIẾP THEO",
                "right_slot": "DANH SÁCH PHÁT LỊCH SỬ KỲ LẠ",
                "cta": "Bình luận đoán thử: Lustig đã dùng chiêu gì để lấy $50.000 của Al Capone mà vẫn sống sót?",
            },
            camera=CameraPath3D(
                start_pos=[-1.0, 2.8, 10.6],
                end_pos=[1.0, 3.0, 11.4],
                start_look=[0.0, 2.7, -3.5],
                end_look=[0.0, 2.8, -4.0],
                fov=43.0,
                bg_blur_px=3.5,
            ),
            characters=[],
            hero_callout="",
            narration="",
            sfx_cue="none",
            silence_before_sec=0.0,
            pause_after_sec=14.0,
            transition_in="fade",
            transition_out="fade",
        ),
    ]

    return StoryProject(
        slug="victor_lustig_ban_thap_eiffel_full_10min",
        title="Kẻ Lừa Đảo Bán Đứt Tháp Eiffel… Hai Lần (Bản Đầy Đủ 8 Chương) | Lịch Sử Kỳ Lạ 3D",
        series_title="HỒ SƠ LỊCH SỬ KỲ LẠ",
        episode_badge="BẢN ĐẦY ĐỦ · 8 CHƯƠNG",
        language=language,  # type: ignore[arg-type]
        ratio=ratio,  # type: ignore[arg-type]
        fps=30,
        thumbnail_kicker="PARIS · 1925",
        thumbnail_headline="BÁN THÁP EIFFEL",
        thumbnail_subline="VÀ QUAY LẠI BÁN LẦN HAI",
        thumbnail_variants=[
            {
                "id": "A",
                "filename": "thumb_A_ban_thap_eiffel.png",
                "scene_index": 0,
                "kicker": "PARIS · 1925",
                "headline": "BÁN THÁP EIFFEL",
                "subline": "VÀ QUAY LẠI BÁN LẦN HAI",
                "ribbon": "7.300 TẤN SẮT · CÓ THẬT 100%",
                "ribbonBg": "#DC2626",
                "heroGlow": "rgba(250, 204, 21, 0.40)",
                "expression": "smug",
            },
            {
                "id": "B",
                "filename": "thumb_B_doi_hoi_lo.png",
                "scene_index": 19,
                "kicker": "CÚ LẬT TÂM LÝ · 1925",
                "headline": "ĐÒI TIỀN HỐI LỘ",
                "subline": "ĐỂ CHỨNG MINH MÌNH THẬT",
                "ribbon": "VALI 70.000 FRANC · HÔTEL CRILLON",
                "ribbonBg": "#B91C1C",
                "heroGlow": "rgba(239, 68, 68, 0.34)",
                "expression": "smug",
            },
            {
                "id": "C",
                "filename": "thumb_C_truy_na_paris.png",
                "scene_index": 26,
                "kicker": "HỒ SƠ TRUY NÃ PARIS",
                "headline": "47 BÍ DANH GIẢ",
                "subline": "LỪA CẢ PARIS LẪN AL CAPONE",
                "ribbon": "BẢN ĐẦY ĐỦ 8 CHƯƠNG · LỊCH SỬ THẬT",
                "ribbonBg": "#1D4ED8",
                "heroGlow": "rgba(56, 189, 248, 0.36)",
                "expression": "smug",
                "hero_char_override": {
                    **victor,
                    "prop": "wanted_poster",
                    "prop_title": "TRUY NÃ",
                    "prop_subtitle": "47 BÍ DANH",
                },
            },
        ],
        youtube_description=(
            "Bản đầy đủ 8 chương câu chuyện lịch sử có thật năm 1925 tại Paris: làm sao 'Bá tước' Victor Lustig "
            "lừa bán 7.300 tấn sắt của Tháp Eiffel cho ông trùm phế liệu André Poisson bằng đúng một cú lật tâm lý ngược đời, "
            "táo tợn quay lại bán lần thứ hai, và mở màn cho cuộc đấu trí với trùm mafia Al Capone tại Chicago.\n\n"
            "#lichsukyla #victorlustig #thapeiffel #kechuyenlichsu #tamlyhoc"
        ),
        hashtags=["lichsukyla", "victorlustig", "thapeiffel", "kechuyenlichsu", "tamlyhoc"],
        full_8_chapter_outline=base.full_8_chapter_outline,
        scenes=scenes,
    )
