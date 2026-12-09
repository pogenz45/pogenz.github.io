from __future__ import annotations

from cinematic_3d_story_bot.schemas import (
    CameraPath3D,
    ChapterOutline,
    Character2DPlacement,
    Scene3D,
    StoryProject,
)


def build_eiffel_1925_pilot(ratio: str = "16:9", language: str = "vi") -> StoryProject:
    """
    Pilot Episode (Chapter 1 Complete Mini-Arc ~65-75s, 16:9 1080p) + Full 8-Chapter 14-Minute
    Master Blueprint: 'Kẻ Lừa Đảo Bán Đứt Tháp Eiffel Hai Lần (Paris, 1925 — Victor Lustig)'.
    100% historically grounded; showcases all 3 Three.js 3D World Kits + Ricks-Style 2D Rig.
    """
    outline_14min = [
        ChapterOutline(
            chapter_number=1,
            time_range="00:00 – 01:15",
            title="Cold Open — Thương vụ điên rồ nhất Paris năm 1925",
            world_kits=["street_paris_1925", "table_map_paris_1925", "interior_crillon_1925"],
            narrative_goal="Mở thẳng bằng nghịch lý có thật (bán Tháp Eiffel 2 lần), xác nhận lời hứa Thumbnail và giới thiệu Victor Lustig.",
            open_loop_or_twist="Gieo Open Loop #1: Vì sao một thương nhân giàu có lại tin chính phủ Pháp bán tháo biểu tượng quốc gia?",
        ),
        ChapterOutline(
            chapter_number=2,
            time_range="01:15 – 03:10",
            title="Tháp Eiffel 1925 — Biểu tượng từng bị người Paris ghét bỏ",
            world_kits=["street_paris_1925", "table_map_paris_1925"],
            narrative_goal="Giải thích bối cảnh lịch sử có thật: xây tạm 20 năm cho Triển lãm 1889, rỉ sét nặng sau Thế chiến I, báo chí tranh cãi phá dỡ.",
            open_loop_or_twist="Đưa bằng chứng bài báo thật tạo nền logic không thể phản bác.",
        ),
        ChapterOutline(
            chapter_number=3,
            time_range="03:10 – 05:15",
            title="Chân dung 'Bá tước' Victor Lustig & 10 điều răn của kẻ lừa đảo",
            world_kits=["interior_crillon_1925", "street_paris_1925"],
            narrative_goal="Xây dựng nhân vật phản diện thông minh: nói 5 thứ tiếng, từng lừa cả Al Capone, chuẩn bị giấy tờ Bộ Bưu chính giả tinh vi.",
            open_loop_or_twist="Gieo Open Loop #2: Màn chuẩn bị khách sạn Hôtel de Crillon sang nhất Paris để tắt hoàn toàn cảnh giác.",
        ),
        ChapterOutline(
            chapter_number=4,
            time_range="05:15 – 07:30",
            title="Bàn cờ 5 ông trùm phế liệu tại Hôtel de Crillon",
            world_kits=["table_map_paris_1925", "interior_crillon_1925"],
            narrative_goal="Diễn giải trên Bản đồ 3D Paris cách Lustig mời 5 đại gia phế liệu đi xe limousine khảo sát Tháp Eiffel và dùng tâm lý khan hiếm.",
            open_loop_or_twist="Lọc ra duy nhất 1 con mồi hoàn hảo: André Poisson.",
        ),
        ChapterOutline(
            chapter_number=5,
            time_range="07:30 – 09:40",
            title="Cú lật giữa phim — Sự nghi ngờ của người vợ & Cơn nguy kịch",
            world_kits=["interior_crillon_1925"],
            narrative_goal="Vợ Poisson đặt câu hỏi chí mạng: 'Sao vụ đấu thầu quốc gia lại bí mật quá mức?'. Lustig đứng trước nguy cơ vào tù.",
            open_loop_or_twist="Mid-Video Twist: Thay vì giải thích thêm, Lustig quyết định làm điều ngược lại 180 độ.",
        ),
        ChapterOutline(
            chapter_number=6,
            time_range="09:40 – 11:30",
            title="Chiêu tâm lý thiên tài — Đòi tiền hối lộ để chứng minh mình là quan chức thật",
            world_kits=["interior_crillon_1925"],
            narrative_goal="Lustig than lương công chức thấp và gợi ý tiền lót tay riêng. Trong tâm trí Poisson, quan chức tham nhũng = 100% quan chức thật.",
            open_loop_or_twist="Payoff Open Loop #1: Vali 70.000 Franc đổi tay + nạn nhân im bặt vì xấu hổ.",
        ),
        ChapterOutline(
            chapter_number=7,
            time_range="11:30 – 13:15",
            title="Chuyến tàu trốn sang Viên & Lần quay lại bán Tháp Eiffel thứ hai",
            world_kits=["table_map_paris_1925", "street_paris_1925"],
            narrative_goal="Sau 1 tháng không thấy báo chí đăng tin bị lừa, Lustig táo tợn quay lại Paris lập y nguyên kịch bản bán Tháp Eiffel lần 2.",
            open_loop_or_twist="Cú đảo chiều cuối: Nạn nhân thứ 2 chạy thẳng tới cảnh sát — cuộc truy đuổi xuyên Đại Tây Dương bắt đầu.",
        ),
        ChapterOutline(
            chapter_number=8,
            time_range="13:15 – 14:30",
            title="Di sản tâm lý & Cầu nối sang vụ Lustig đối đầu trùm mafia Al Capone",
            world_kits=["street_paris_1925"],
            narrative_goal="Quay lại phố đêm Paris 1925, rút ra 3 bài học nhận diện thao túng tâm lý và mở thẳng cầu nối End-Screen sang tập 'Lustig vs Al Capone'.",
            open_loop_or_twist="End-Screen Bridge: 'Bạn nghĩ kẻ dám bán Tháp Eiffel 2 lần đã dùng cách gì để lấy 50.000 đô của trùm mafia Al Capone rồi vẫn sống sót?'",
        ),
    ]

    victor_base = dict(
        char_id="victor_lustig",
        name="Victor Lustig",
        coat_color="#1D3557",
        vest_color="#D9A441",
        tie_color="#B91C1C",
        hat="top_hat",
        mustache=True,
        glasses=False,
    )
    poisson_base = dict(
        char_id="andre_poisson",
        name="André Poisson",
        coat_color="#5B2333",
        vest_color="#9CA3AF",
        tie_color="#1F2937",
        hat="bowler",
        mustache=False,
        glasses=True,
    )

    scenes = [
        Scene3D(
            scene_id="s01_paris_night_hook",
            chapter_label="Hồi 1 · Nghịch lý mở màn",
            pill_badge="PARIS · THÁNG 5 / 1925",
            world_kit="street_paris_1925",
            time_of_day="night",
            weather="snow",
            camera=CameraPath3D(
                start_pos=[-1.6, 2.5, 9.6],
                end_pos=[0.8, 2.6, 8.6],
                start_look=[-0.3, 2.2, -1.0],
                end_look=[0.5, 2.4, -2.0],
                fov=42.0,
                bg_blur_px=2.2,
            ),
            characters=[
                Character2DPlacement(
                    **victor_base,
                    screen_x=0.50,
                    screen_y=0.83,
                    scale=1.08,
                    facing="right",
                    expression="smug",
                    gesture="hold_prop",
                    speaking=True,
                    prop="newspaper",
                    prop_title="LE MATIN",
                    prop_subtitle="BÁN THÁP EIFFEL?",
                    enter_from="none",
                )
            ],
            hero_callout="BÁN THÁP EIFFEL · 2 LẦN",
            hero_callout_accent="#FACC15",
            narration=(
                "Tháng năm năm một nghìn chín trăm hai mươi lăm, giữa lòng Paris tráng lệ, "
                "một người đàn ông đã bán đứt Tháp Eiffel lấy tiền mặt, rồi ít tháng sau quay lại bán thêm lần thứ hai."
            ),
            sfx_cue="paper",
            silence_before_sec=0.0,
            pause_after_sec=0.35,
        ),
        Scene3D(
            scene_id="s02_paris_day_pretext",
            chapter_label="Hồi 2 · Cái cớ có thật",
            pill_badge="1 · CHI TIẾT CÓ THẬT TRÊN BÁO",
            world_kit="street_paris_1925",
            time_of_day="day",
            weather="none",
            camera=CameraPath3D(
                start_pos=[1.4, 2.6, 9.2],
                end_pos=[-0.8, 2.7, 8.5],
                start_look=[0.8, 2.3, -2.0],
                end_look=[0.2, 2.5, -3.0],
                fov=42.0,
                bg_blur_px=2.0,
            ),
            characters=[
                Character2DPlacement(
                    **victor_base,
                    screen_x=0.38,
                    screen_y=0.83,
                    scale=1.05,
                    facing="right",
                    expression="determined",
                    gesture="point_up",
                    speaking=True,
                    prop="decree",
                    prop_title="BỘ BƯU CHÍNH",
                    prop_subtitle="PHÁ DỠ?",
                    enter_from="left",
                )
            ],
            hero_callout="7.300 TẤN SẮT RỈ SÉT",
            hero_callout_accent="#38BDF8",
            narration=(
                "Chuyện tưởng như bịa đặt, nhưng kẻ chủ mưu tên Victor Lustig lại bám vào một sự thật trên báo chí: "
                "Tháp Eiffel lúc đó đang rỉ sét nặng và chi phí bảo trì đắt đến mức chính phủ Pháp bị chỉ trích dữ dội."
            ),
            sfx_cue="whoosh",
            silence_before_sec=0.0,
            pause_after_sec=0.35,
        ),
        Scene3D(
            scene_id="s03_paris_3d_map",
            chapter_label="Hồi 3 · Bàn cờ 5 ông trùm",
            pill_badge="2 · BẢN ĐỒ THƯƠNG VỤ TỐI MẬT",
            world_kit="table_map_paris_1925",
            time_of_day="warm_indoor",
            weather="none",
            camera=CameraPath3D(
                start_pos=[-2.2, 7.6, 8.4],
                end_pos=[1.8, 6.8, 7.2],
                start_look=[-0.4, 0.3, 0.2],
                end_look=[0.2, 0.4, -0.4],
                fov=38.0,
                bg_blur_px=0.0,
            ),
            characters=[],
            hero_callout="5 ÔNG TRÙM PHẾ LIỆU",
            hero_callout_accent="#FACC15",
            narration=(
                "Lustig lập tức in giấy mời giả của Bộ Bưu chính, triệu tập năm ông trùm phế liệu giàu nhất Paris "
                "về khách sạn siêu sang Hôtel de Crillon, rao bán bảy nghìn ba trăm tấn sắt của ngọn tháp theo diện đấu thầu tối mật."
            ),
            sfx_cue="whoosh",
            silence_before_sec=0.0,
            pause_after_sec=0.35,
        ),
        Scene3D(
            scene_id="s04_crillon_target",
            chapter_label="Hồi 3 · Con mồi & Nghi ngờ",
            pill_badge="3 · PHÒNG MẬT HÔTEL DE CRILLON",
            world_kit="interior_crillon_1925",
            time_of_day="warm_indoor",
            weather="dust",
            camera=CameraPath3D(
                start_pos=[-0.8, 2.5, 6.4],
                end_pos=[0.7, 2.5, 5.8],
                start_look=[0.0, 2.3, -1.6],
                end_look=[0.1, 2.3, -1.6],
                fov=42.0,
                bg_blur_px=2.2,
            ),
            characters=[
                Character2DPlacement(
                    **victor_base,
                    screen_x=0.32,
                    screen_y=0.84,
                    scale=1.04,
                    facing="right",
                    expression="smug",
                    gesture="open_hands",
                    speaking=True,
                    prop="none",
                    enter_from="left",
                ),
                Character2DPlacement(
                    **poisson_base,
                    screen_x=0.68,
                    screen_y=0.84,
                    scale=1.02,
                    facing="left",
                    expression="worried",
                    gesture="thinking",
                    speaking=False,
                    prop="none",
                    enter_from="right",
                ),
            ],
            hero_callout="ANDRÉ POISSON",
            hero_callout_accent="#F472B6",
            narration=(
                "Trong năm người, Lustig nhắm trúng André Poisson, một thương nhân tỉnh lẻ đang khao khát bước chân vào giới thượng lưu Paris. "
                "Nhưng đúng phút chót, vợ của Poisson lại nghi ngờ thương vụ này quá bí mật."
            ),
            sfx_cue="knock",
            silence_before_sec=0.0,
            pause_after_sec=0.35,
        ),
        Scene3D(
            scene_id="s05_bribe_twist",
            chapter_label="Hồi 4 · Cú lật tâm lý",
            pill_badge="4 · CÚ LẬT TÂM LÝ THIÊN TÀI",
            world_kit="interior_crillon_1925",
            time_of_day="warm_indoor",
            weather="dust",
            camera=CameraPath3D(
                start_pos=[0.6, 2.5, 5.7],
                end_pos=[-0.4, 2.4, 4.9],
                start_look=[0.0, 2.3, -1.6],
                end_look=[0.2, 2.3, -1.6],
                fov=40.0,
                bg_blur_px=2.4,
            ),
            characters=[
                Character2DPlacement(
                    **victor_base,
                    screen_x=0.34,
                    screen_y=0.84,
                    scale=1.08,
                    facing="right",
                    expression="smug",
                    gesture="hold_prop",
                    speaking=True,
                    prop="briefcase",
                    prop_title="70.000 F",
                    enter_from="none",
                ),
                Character2DPlacement(
                    **poisson_base,
                    screen_x=0.68,
                    screen_y=0.84,
                    scale=1.02,
                    facing="left",
                    expression="shocked",
                    gesture="shock_raise",
                    speaking=False,
                    prop="none",
                    enter_from="none",
                ),
            ],
            hero_callout="ĐÒI HỐI LỘ = QUAN CHỨC THẬT!",
            hero_callout_accent="#EF4444",
            narration=(
                "Ngay lúc sắp bại lộ, Lustig tung đòn tâm lý điên rồ nhất: hắn hạ giọng đòi thêm tiền hối lộ riêng. "
                "Nghịch lý thay, chính chi tiết tham nhũng đó lại khiến Poisson tin sái cổ rằng đây đúng là một quan chức chính phủ thật!"
            ),
            sfx_cue="payoff_boom",
            silence_before_sec=0.42,
            pause_after_sec=0.35,
        ),
        Scene3D(
            scene_id="s06_second_sale_cliffhanger",
            chapter_label="Hồi 5 · Kết vòng tròn & Tập đầy đủ",
            pill_badge="KẾT CHƯƠNG 1 · BÁN LẦN HAI",
            world_kit="street_paris_1925",
            time_of_day="night",
            weather="snow",
            camera=CameraPath3D(
                start_pos=[0.8, 2.5, 8.6],
                end_pos=[-1.2, 2.8, 10.2],
                start_look=[0.3, 2.2, -1.5],
                end_look=[0.0, 2.6, -3.0],
                fov=43.0,
                bg_blur_px=2.2,
            ),
            characters=[
                Character2DPlacement(
                    **victor_base,
                    screen_x=0.42,
                    screen_y=0.83,
                    scale=1.08,
                    facing="right",
                    expression="smug",
                    gesture="open_hands",
                    speaking=True,
                    prop="stamp",
                    prop_title="BÁN LẦN 2!",
                    enter_from="none",
                )
            ],
            hero_callout="LẦN 2 CÓ THOÁT KHÔNG?",
            hero_callout_accent="#FACC15",
            narration=(
                "Poisson giao ngay bảy mươi nghìn franc rồi im bặt vì quá xấu hổ không dám báo cảnh sát. "
                "Còn Lustig bỏ trốn sang Áo, rồi vài tháng sau quay lại Paris bán Tháp Eiffel thêm một lần nữa. "
                "Theo bạn, ở lần thứ hai hắn có thoát được không? Bình luận đoán thử trước khi xem trọn bộ mười bốn phút nhé!"
            ),
            sfx_cue="stamp",
            silence_before_sec=0.0,
            pause_after_sec=0.55,
        ),
    ]

    return StoryProject(
        slug="victor_lustig_ban_thap_eiffel_1925",
        title="Kẻ Lừa Đảo Bán Đứt Tháp Eiffel… Hai Lần (Paris, 1925) | Hoạt Hình 3D Lịch Sử",
        series_title="HỒ SƠ LỊCH SỬ KỲ LẠ",
        episode_badge="TẬP PILOT · CHƯƠNG 1",
        language=language,  # type: ignore[arg-type]
        ratio=ratio,  # type: ignore[arg-type]
        fps=30,
        thumbnail_kicker="PARIS · 1925",
        thumbnail_headline="BÁN THÁP EIFFEL",
        thumbnail_subline="VÀ QUAY LẠI BÁN LẦN HAI",
        youtube_description=(
            "Câu chuyện có thật năm 1925 tại Paris: làm sao Victor Lustig lừa bán 7.300 tấn sắt của Tháp Eiffel "
            "cho ông trùm phế liệu André Poisson bằng đúng một chiêu tâm lý nghịch lý, rồi táo tợn quay lại bán lần thứ hai.\n\n"
            "#lichsukyla #victorlustig #thapeiffel #kechuyenlichsu #tamlyhoc"
        ),
        hashtags=["lichsukyla", "victorlustig", "thapeiffel", "kechuyenlichsu", "tamlyhoc"],
        full_8_chapter_outline=outline_14min,
        scenes=scenes,
    )


PILOT_BUILDERS = {
    "eiffel_1925": build_eiffel_1925_pilot,
}
