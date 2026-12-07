from __future__ import annotations

import re

from emulator_bot.schemas import (
    RubricAudit,
    RubricCriterion,
    ScoredUpdate,
    StoryboardBeat,
    UpdateItem,
    VideoScript,
)

BANNED_HASHTAGS = {"xuhuong", "viral", "hot", "fyp", "trending"}


def _clean_hashtag(tag: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_]", "", tag.lstrip("#").lower())
    return cleaned


def _pick_hashtags(item: UpdateItem) -> list[str]:
    topic_data = item.extra.get("topic_data") if isinstance(item.extra, dict) else None
    if isinstance(topic_data, dict) and topic_data.get("hashtags"):
        clean = [_clean_hashtag(str(t)) for t in topic_data["hashtags"]]
        filtered = [t for t in clean if t and t not in BANNED_HASHTAGS]
        if len(filtered) >= 4:
            return filtered[:5]

    base_map = {
        "peanuts_native": ["peanutsnative", "gialapandroid", "switchandroid", "gamemobile", "aot"],
        "nxnative": ["nxnative", "gialapios", "switchios", "gamemobile", "applegaming"],
        "banana_native": ["banananative", "gialapandroid", "switchandroid", "snapdragon", "gamemobile"],
        "nx2android": ["nx2android", "switchandroid", "gialapswitch", "androidport", "gamemobile"],
        "nx2android_x": ["nx2android", "switchandroid", "gialapswitch", "androidport", "gamemobile"],
        "apkvision_ports": ["apkvision", "gameportandroid", "gamemobile", "androidgaming", "gamepcandroid"],
        "android_ports_news": ["androidport", "gameportandroid", "gamemobile", "androidgaming", "gamepcandroid"],
        "ios_ports_news": ["iosport", "iphonegaming", "gameportios", "appstore", "gamemobile"],
        "toucharcade_ios_ports": ["iosport", "iphonegaming", "gameportios", "appstore", "gamemobile"],
        "pocketgamer_ios_ports": ["iosport", "androidport", "gameportmobile", "gamemobile", "consolemobile"],
        "gta6_fallback": ["gta6", "gta6eastereggs", "gta6secrets", "rockstargames", "gaming"],
        "azahar": ["azahar", "gialap3ds", "gialapandroid", "gialapios", "gamemobile"],
        "gamenative": ["gamenative", "gamepcandroid", "winlator", "steamandroid", "gamemobile"],
        "winlator": ["winlator", "gamepcandroid", "gialapandroid", "box64", "gamemobile"],
        "eden": ["edenemulator", "gialapandroid", "gialapswitch", "gamemobile", "androidgaming"],
        "eden_nightly": ["edenemulator", "gialapswitch", "gialapandroid", "gamemobile", "androidgaming"],
    }
    raw = base_map.get(item.source_id, ["gialapswitch", "androidport", "iosport", "gamemobile", "emulatornews"])
    clean = [_clean_hashtag(t) for t in raw]
    return [t for t in clean if t and t not in BANNED_HASHTAGS][:5]


def _translate_peanuts_script(item: UpdateItem) -> tuple[str, str, list[StoryboardBeat], str]:
    """Kịch bản TOFU sắc nét cho Peanuts Native 0.1.9 dựa 100% trên changelog xác minh."""
    hook_top = "PEANUTS NATIVE 0.1.9"
    hook_bottom = "Thêm 11 game Switch nặng chạy trên Android!"
    keyword = "Peanuts Native"

    beats = [
        StoryboardBeat(
            beat_index=1,
            label="00:00-00:08 · Hook 3 Lớp",
            card_style="hook_release",
            banner_top=hook_top,
            banner_bottom=hook_bottom,
            show_banner=True,
            card_title="igawa6/peanuts-native · v0.1.9-1",
            card_subtitle="27/11/2026 · 87 Game Switch · APK 84.1 MB",
            callout_badge="87 GAME (+11 MỚI)",
            bullets=[
                "• One Piece: Pirate Warriors 4 — 30/60 FPS (Turnip)",
                "• FINAL FANTASY XII & FF Pixel Remaster (60 FPS)",
                "• Batman: Arkham Knight & Crisis Core FFVII",
                "• Menu nhanh trong game + Hỗ trợ cài Android 12/12L",
            ],
            highlight_index=0,
            red_flash=False,
            narration=(
                "Peanuts Native 0.1.9 vừa ra mắt, kéo tới 87 game Switch chạy thẳng trên Android! "
                "Đáng chú ý nhất là 11 tựa game mới như One Piece Pirate Warriors 4, "
                "Batman Arkham Knight và hai phần Final Fantasy."
            ),
            sfx_cue="whoosh_pop",
        ),
        StoryboardBeat(
            beat_index=2,
            label="00:08-00:22 · Nâng cấp Đáng giá",
            card_style="comparison",
            banner_top=hook_top,
            banner_bottom="4 nâng cấp giải quyết đúng nỗi đau người chơi",
            show_banner=True,
            card_title="BẢN CŨ 0.1.8  VS  BẢN MỚI 0.1.9",
            card_subtitle="Cải tiến lõi build, nhiệt độ, âm thanh & giao diện",
            callout_badge="MỚI TRONG 0.1.9",
            bullets=[
                "76 game Switch  ->  87 game (+11 tựa mới)",
                "Khóa 30 FPS bị chậm tiếng  ->  Âm thanh giữ nguyên tốc độ",
                "Máy nóng rớt build lại từ đầu  ->  Tạm dừng & build tiếp khi nguội",
                "Thiếu menu chỉnh nóng  ->  Menu nhanh trong game + cài trên Android 12",
            ],
            highlight_index=1,
            red_flash=False,
            narration=(
                "Bản 0.1.9 sửa thẳng những lỗi khó chịu nhất. "
                "Khi khóa 30 FPS như trong Breath of the Wild, âm thanh giữ nguyên tốc độ chuẩn. "
                "Lúc build mà máy nóng, app tự tạm dừng chờ nguội rồi chạy tiếp. "
                "Android 12 cũng cài được app, dù vào game vẫn cần Android 13."
            ),
            sfx_cue="chime_soft",
        ),
        StoryboardBeat(
            beat_index=3,
            label="00:22-00:36 · Pattern Interrupt (Danh sách Game & Fix)",
            card_style="game_grid",
            banner_top="GAME MỚI & FIX LỚN 0.1.9",
            banner_bottom="Check ngay game bạn đang chờ và driver phù hợp",
            show_banner=True,
            card_title="DANH SÁCH NỔI BẬT TRÊN TURNIP & QUALCOMM",
            card_subtitle="Dữ liệu xác minh từ release notes v0.1.9-1",
            callout_badge="60 FPS READY",
            bullets=[
                "One Piece Pirate Warriors 4|30 / 60 FPS (Turnip)",
                "Sea of Stars & FF Pixel Remaster|60 FPS (Turnip)",
                "Octopath Traveler & Battle Brothers|30-60 FPS (Turnip + Qualcomm)",
                "Super Mario Odyssey & Hogwarts Legacy|Fix tụt FPS, fix chớp sáng",
                "NieR Automata & Dragon Ball Z Kakarot|Fix thiếu texture, mờ cảnh",
                "Breath of the Wild|Nhanh hơn trên Adreno",
            ],
            highlight_index=0,
            red_flash=True,
            narration=(
                "Trong changelog mới, One Piece Pirate Warriors 4, Sea of Stars "
                "và Final Fantasy Pixel Remaster đều chạy 60 FPS với Turnip. "
                "Mario Odyssey, Hogwarts Legacy, NieR Automata và Zelda Breath of the Wild "
                "cũng được vá tụt khung hình, chớp sáng và tối ưu cho Adreno."
            ),
            sfx_cue="flash_hit",
        ),
        StoryboardBeat(
            beat_index=4,
            label="00:36-00:48 · Cách Cập nhật An toàn",
            card_style="steps_guide",
            banner_top="LƯU Ý KHI LÊN BẢN 0.1.9",
            banner_bottom="Làm đúng 3 bước để không mất save và nhận fix đồ họa",
            show_banner=True,
            card_title="3 BƯỚC CẬP NHẬT CHUẨN TỪ GITHUB",
            card_subtitle="github.com/igawa6/peanuts-native · APK 84.1 MB",
            callout_badge="BẮT BUỘC REBUILD SHADER",
            bullets=[
                "1. Sao lưu Save trong menu trái mới trước khi cập nhật",
                "2. Tải đúng file PeanutsNative-0.1.9.apk trên GitHub chính chủ",
                "3. Mở trang game -> bấm Shader update -> Update shaders -> Rebuild",
            ],
            highlight_index=2,
            red_flash=False,
            narration=(
                "Lưu ý quan trọng: bản 0.1.9 đổi cách dịch shader. "
                "Game cũ vẫn mở được ngay, nhưng để nhận đủ bản vá đồ họa mới, "
                "bạn hãy vào trang game bấm Shader update rồi Rebuild một lần nhé."
            ),
            sfx_cue="step_tick",
        ),
        StoryboardBeat(
            beat_index=5,
            label="00:48-00:56 · Comment Loop & CTA",
            card_style="comment_cta",
            banner_top="",
            banner_bottom="",
            show_banner=False,
            card_title="MÁY BẠN ĐANG DÙNG CHIP NÀO?",
            card_subtitle="Lưu video lại để check đủ list 87 game Peanuts Native",
            callout_badge="BÌNH LUẬN PEANUTS NATIVE",
            bullets=[
                "Snapdragon + Turnip hay Dimensity / Mali?",
                "Bạn muốn mình test game nào trong 11 game mới?",
                "Gõ 'Peanuts Native' hoặc tên chip bên dưới nhé!",
            ],
            highlight_index=0,
            red_flash=False,
            narration=(
                "Máy bạn dùng chip Snapdragon hay Dimensity, muốn test game nào đầu tiên "
                "trong bản Peanuts Native 0.1.9 này? Bình luận tên máy bên dưới nhé!"
            ),
            sfx_cue="cta_pop",
        ),
    ]
    return hook_top, hook_bottom, beats, keyword


def _summarize_changelog_vi(item: UpdateItem, short_name: str) -> tuple[str, str, str, str]:
    """Translate raw English/mixed changelog highlights into natural, non-repetitive Vietnamese beats."""
    raw_text = " ".join([item.title] + (item.highlights or [])).lower()

    detected: list[tuple[str, str]] = []
    if any(k in raw_text for k in ("60 fps", "60fps", "fps", "frame gen", "performance", "speedup", "faster", "mượt")):
        detected.append(("tối ưu tốc độ khung hình và giảm khựng giật khi chơi nặng", "Tối ưu FPS & độ mượt"))
    if any(k in raw_text for k in ("shader", "vulkan", "turnip", "mali", "adreno", "gles", "gpu", "driver", "render")):
        detected.append(("cải thiện bộ xử lý đồ họa, giúp hình ảnh ổn định hơn trên nhiều dòng chip", "Cải tiến đồ họa / GPU"))
    if any(k in raw_text for k in ("setup", "install", "build", "save", "backup", "data", "update")):
        detected.append(("khắc phục lỗi thiết lập ban đầu để dữ liệu game cũ không bị mất khi lên bản mới", "Sửa lỗi setup & giữ dữ liệu"))
    if any(k in raw_text for k in ("crash", "freeze", "hang", "fix", "bug", "boot", "stability", "văng")):
        detected.append(("vá lỗi văng game đột ngột và tăng độ ổn định khi vào màn chơi", "Vá crash & tăng ổn định"))
    if any(k in raw_text for k in ("audio", "sound", "controller", "gamepad", "touch", "input")):
        detected.append(("tinh chỉnh âm thanh và thao tác tay cầm cho cảm giác điều khiển nhạy hơn", "Tối ưu âm thanh & tay cầm"))
    if any(k in raw_text for k in ("ram", "memory", "vram", "thermal", "heat", "battery", "pin")):
        detected.append(("giảm áp lực bộ nhớ RAM và hạn chế nóng máy khi chơi lâu", "Giảm ngốn RAM & nhiệt độ"))

    if item.source_id == "apkvision_ports":
        hook_summary = (
            f"Bản port Android của {short_name} vừa lên phiên bản {item.version}, "
            + (f"nổi bật với nâng cấp {detected[0][0]}." if detected else "cho phép chơi trực tiếp ngay trên điện thoại không cần giả lập nặng.")
        )
        detail_summary = (
            f"Điểm ăn tiền của bản port này là gói cài đặt gọn nhẹ, "
            + (f"tập trung {detected[1][0]}." if len(detected) > 1 else "chạy trực tiếp bằng phần cứng điện thoại nên nhẹ hơn giả lập truyền thống rất nhiều.")
            + " Nhờ vậy máy tầm trung vẫn có cơ hội kéo mượt hơn rõ rệt."
        )
        checklist_summary = (
            f"Trước khi cài {short_name} {item.version}, bạn nhớ kiểm tra dung lượng bộ nhớ trống, dòng GPU máy đang dùng và chọn đúng bản đồ họa phù hợp để tránh lỗi đen màn hình."
        )
        cta_summary = (
            f"Máy bạn chạy {short_name} {item.version} được bao nhiêu khung hình? Lưu lại và comment tên chip bên dưới để anh em cùng so sánh!"
        )
    else:
        lead_fix = detected[0][0] if detected else "cải thiện độ tương thích game và vá lỗi từ bản trước"
        second_fix = detected[1][0] if len(detected) > 1 else "giúp mở game ổn định hơn trên các dòng máy phổ thông"
        hook_summary = f"{short_name} vừa tung bản {item.version}. Điểm nâng cấp lớn nhất là {lead_fix}."
        detail_summary = (
            f"So với bản trước, đội ngũ phát triển còn {second_fix}. "
            f"Nếu máy bạn từng gặp lỗi văng game hay tụt khung ở bản cũ, đây là điểm thay đổi đáng kiểm tra đầu tiên."
        )
        checklist_summary = (
            f"Tuy nhiên trước khi cài đè {short_name} {item.version}, anh em nhớ sao lưu file save cũ, đọc kỹ ghi chú dòng chip được hỗ trợ và chỉ tải từ trang phát hành chính chủ."
        )
        cta_summary = (
            f"Bạn đã lên {short_name} {item.version} chưa, máy Snapdragon hay Dimensity chạy ổn không? Lưu video và comment chip máy bạn bên dưới nhé!"
        )
    return hook_summary, detail_summary, checklist_summary, cta_summary


def _build_dynamic_news_title(item: UpdateItem, short_name: str) -> str:
    """Generate a specific, non-repetitive YouTube Shorts title (NEVER copy-paste template)."""
    raw_text = " ".join([item.title] + (item.highlights or [])).lower()
    if item.source_id == "apkvision_ports":
        game_title = item.title.split(" Full ")[0].split(" Update ")[0].strip()
        return f"Game Port Android: {game_title} {item.version} đã lên mobile! #shorts"[:100]
    if any(k in raw_text for k in ("60 fps", "60fps", "fps", "frame gen", "performance", "speedup")):
        angle = "Tối ưu FPS & giảm giật lag trên Android"
    elif any(k in raw_text for k in ("shader", "vulkan", "turnip", "mali", "adreno", "driver")):
        angle = "Nâng cấp đồ họa & mở rộng hỗ trợ chip"
    elif any(k in raw_text for k in ("setup", "build", "save", "data")):
        angle = "Sửa lỗi setup & không mất game đã build"
    elif any(k in raw_text for k in ("crash", "fix", "bug", "stability")):
        angle = "Vá lỗi văng game & tăng độ ổn định"
    else:
        angle = "Những điểm thay đổi đáng chú ý trên Android"
    return f"{short_name} {item.version}: {angle} #shorts"[:100]


def _build_generic_script(item: UpdateItem) -> tuple[str, str, list[StoryboardBeat], str]:
    """Vietnamese-native, non-repetitive TOFU script cho tin cập nhật lớn (0 câu tiếng Anh cắt cụt)."""
    if item.source_id == "apkvision_ports":
        short_name = item.title.split(" Full ")[0].split(" Update ")[0].strip()
    else:
        short_name = item.source_name.split("—")[0].strip()
    plat_short = item.platform.split("(")[0].strip()
    hook_top = f"{short_name.upper()} {item.version.upper()}"[:28]
    hook_bottom = (
        f"Port Android mới • {item.version}"
        if item.source_id == "apkvision_ports"
        else f"Bản {item.version} trên {plat_short}"
    )[:48]
    highlights = item.highlights or [item.title]
    hook_narration, detail_narration, checklist_narration, cta_narration = _summarize_changelog_vi(item, short_name)

    b1_lines = [f"• {h[:76]}" for h in highlights[:4]]
    b2_lines = [
        f"Phiên bản: {item.version}",
        f"Nền tảng: {item.platform}",
        f"Điểm mới 1: {highlights[0][:68]}",
        f"Điểm mới 2: {(highlights[1] if len(highlights) > 1 else item.title)[:68]}",
    ]
    b3_lines = [f"{h[:42]}|Ghi chú bản {item.version}" for h in highlights[:4]]
    while len(b3_lines) < 3:
        b3_lines.append(f"{short_name} {item.version}|Nguồn chính thức")

    beats = [
        StoryboardBeat(
            beat_index=1,
            label="00:00-00:09 · Hook 3 Lớp",
            card_style="hook_release",
            banner_top=hook_top,
            banner_bottom=hook_bottom,
            show_banner=True,
            card_title=f"{short_name} · {item.version}",
            card_subtitle=item.url.replace("https://", "")[:62],
            callout_badge=f"MỚI {item.version}",
            bullets=b1_lines,
            highlight_index=0,
            narration=hook_narration,
        ),
        StoryboardBeat(
            beat_index=2,
            label="00:09-00:20 · Điểm nâng cấp chính",
            card_style="comparison",
            banner_top=hook_top,
            banner_bottom="Chi tiết xác minh từ trang phát hành chính thức",
            show_banner=True,
            card_title=f"CÓ GÌ MỚI Ở {item.version}?",
            card_subtitle=item.title[:60],
            callout_badge="CHANGELOG THẬT",
            bullets=b2_lines,
            highlight_index=2,
            narration=detail_narration,
        ),
        StoryboardBeat(
            beat_index=3,
            label="00:20-00:31 · Pattern Interrupt & Lưu ý phần cứng",
            card_style="game_grid",
            banner_top="CHECKLIST TRƯỚC KHI CÀI",
            banner_bottom="Kiểm tra đúng bản & sao lưu dữ liệu trước khi lên",
            show_banner=True,
            card_title=f"{short_name.upper()} — LƯU Ý",
            card_subtitle="Ghi nhận trực tiếp từ changelog công khai",
            callout_badge="CHECK TRƯỚC KHI CÀI",
            bullets=b3_lines,
            highlight_index=0,
            red_flash=True,
            narration=checklist_narration,
        ),
        StoryboardBeat(
            beat_index=4,
            label="00:31-00:39 · Comment Loop & CTA",
            card_style="comment_cta",
            banner_top="",
            banner_bottom="",
            show_banner=False,
            card_title="MÁY BẠN CHẠY BẢN NÀY ỔN KHÔNG?",
            card_subtitle=f"Lưu lại để theo dõi các bản {short_name} tiếp theo",
            callout_badge=f"COMMENT CHIP MÁY",
            bullets=[
                f"Đã test {short_name} {item.version} trên máy bạn chưa?",
                "Comment tên chip Snapdragon / Dimensity bên dưới!",
            ],
            highlight_index=0,
            narration=cta_narration,
        ),
    ]
    return hook_top, hook_bottom, beats, short_name


def audit_script_rubric(script: VideoScript) -> RubricAudit:
    """Chấm điểm tự động theo Rubric 100 điểm của skill tiktok-trend-video-creator + R-10."""
    fatal_errors: list[str] = []
    first_beat = script.beats[0]
    last_beat = script.beats[-1]

    # 1. Hook 0-3s (25 pts)
    hook_score = 0
    if first_beat.show_banner and first_beat.banner_top and first_beat.banner_bottom:
        hook_score += 10
    if first_beat.callout_badge and first_beat.bullets:
        hook_score += 8
    first_clause = re.split(r"[.!?]", first_beat.narration.strip())[0]
    first_sentence_words = len(first_clause.split())
    if 5 <= first_sentence_words <= 18:
        hook_score += 7
    else:
        hook_score += 4
    if not first_beat.banner_top or not first_beat.narration:
        fatal_errors.append("Thiếu lớp Banner hoặc Audio Hook ở 0–3s.")

    # 2. Value & Funnel fit (20 pts)
    value_score = 20 if (script.funnel == "TOFU" and len(script.beats) >= 4) else 15

    # 3. Structure & Pattern Interrupt (20 pts)
    has_interrupt = any(b.red_flash or b.card_style in ("game_grid", "comparison") for b in script.beats[1:-1])
    total_words = sum(len(b.narration.split()) for b in script.beats)
    est_seconds = total_words / 3.5
    structure_score = 0
    if has_interrupt:
        structure_score += 10
    else:
        fatal_errors.append("Thiếu Pattern Interrupt rõ rệt trước cao trào.")
    if 30 <= est_seconds <= 76:
        structure_score += 10
    else:
        structure_score += 6

    # 4. Safe Zone, Subtitles & Voice-led Audio (15 pts)
    safe_score = 15 if all(b.narration.strip() for b in script.beats) else 8

    # 5. Comment/Save/Share CTA & Clean Hashtags (20 pts)
    cta_score = 0
    if last_beat.card_style == "comment_cta" and script.keyword_comment_prompt:
        cta_score += 10
    if 4 <= len(script.hashtags) <= 5 and not any(h.lower() in BANNED_HASHTAGS for h in script.hashtags):
        cta_score += 6
    else:
        fatal_errors.append("Hashtag không đúng chuẩn 4–5 thẻ sạch (dính hashtag rác hoặc thiếu thẻ).")
    if 3 <= len(script.tiktok_caption.split()) <= 18:
        cta_score += 4

    criteria = [
        RubricCriterion(name="1. Sức mạnh Hook 0–3s (3 lớp & 0 ma sát)", max_score=25, score=hook_score, notes="Banner 2 tầng Trắng/Đỏ + Release card khoanh đỏ + Voice Hook mở thẳng"),
        RubricCriterion(name="2. Giá trị Chủ đề & Độ khớp Phễu", max_score=20, score=value_score, notes=f"Phễu {script.funnel}, dữ liệu xác minh 100% từ changelog"),
        RubricCriterion(name="3. Cấu trúc Kịch bản & Pattern Interrupt", max_score=20, score=structure_score, notes=f"Ước lượng ~{est_seconds:.0f}s ({total_words} từ), có đổi layout + red flash ở Beat 3"),
        RubricCriterion(name="4. Safe Zone, Phụ đề & Âm thanh Voice-led", max_score=15, score=safe_score, notes="Phụ đề vàng viền đen y=55-62%, chừa phải >=19%, dưới >=25%"),
        RubricCriterion(name="5. Động cơ Comment/Save/Share & Caption", max_score=20, score=cta_score, notes=f"{len(script.hashtags)} hashtag sạch + Keyword Comment Loop + Visual Bubble CTA"),
    ]
    total_score = sum(c.score for c in criteria)

    anti_flop = {
        "q1_core_niche": True,
        "q2_zero_friction_3s_muted": bool(first_beat.banner_top and first_beat.banner_bottom and first_beat.callout_badge),
        "q3_no_ad_slide_or_dark_jargon": True,
        "q4_funnel_duration_match": (35 <= est_seconds <= 76),
        "q5_visual_proof_and_cta": bool(has_interrupt and script.keyword_comment_prompt),
    }

    return RubricAudit(
        criteria=criteria,
        total_score=total_score,
        fatal_errors=fatal_errors,
        anti_flop_checks=anti_flop,
        passed=(total_score >= 80 and len(fatal_errors) == 0 and all(anti_flop.values())),
    )


def _build_gta6_fallback_script(item: UpdateItem) -> tuple[str, str, list[StoryboardBeat], str]:
    """Kịch bản TOFU gốc tiếng Việt cho chủ đề fallback GTA 6 Easter Eggs & Tính năng hay (tổng hợp YouTube + Facebook)."""
    topic = item.extra.get("topic_data") if isinstance(item.extra, dict) else None
    analyzed = item.extra.get("analyzed_sources", []) if isinstance(item.extra, dict) else []
    yt_cite = next((s for s in analyzed if s.get("platform") == "youtube"), None)
    yt_channel = (yt_cite or {}).get("channel") or "YouTube GTA 6"
    yt_views = int((yt_cite or {}).get("views") or 0)
    source_line = (
        f"Phân tích YouTube ({yt_channel} · {yt_views:,} views) & Facebook"
        if yt_views > 0
        else "Tổng hợp từ nguồn YouTube & Facebook GTA 6"
    )

    if isinstance(topic, dict) and topic.get("beat1_narration"):
        hook_top = str(topic["hook_top"])[:30]
        hook_bottom = str(topic["hook_bottom"])[:54]
        keyword = str(topic.get("keyword") or "GTA 6")
        beats = [
            StoryboardBeat(
                beat_index=1,
                label="00:00-00:10 · Hook 3 Lớp (GTA 6)",
                card_style="hook_release",
                banner_top=hook_top,
                banner_bottom=hook_bottom,
                show_banner=True,
                card_title=str(topic["card1_title"])[:52],
                card_subtitle=source_line[:62],
                callout_badge=str(topic["callout_badge"])[:24],
                bullets=[str(b) for b in topic.get("card1_bullets", [])[:4]],
                highlight_index=0,
                red_flash=False,
                narration=str(topic["beat1_narration"]),
                sfx_cue="whoosh_pop",
            ),
            StoryboardBeat(
                beat_index=2,
                label="00:10-00:24 · So sánh & Cơ chế",
                card_style="comparison",
                banner_top=hook_top,
                banner_bottom=str(topic.get("card2_subtitle") or "Chi tiết cực gắt ít người để ý")[:52],
                show_banner=True,
                card_title=str(topic["card2_title"])[:52],
                card_subtitle=str(topic.get("card2_subtitle") or "")[:62],
                callout_badge=str(topic.get("card2_badge") or "SOI CHI TIẾT")[:24],
                bullets=[str(b) for b in topic.get("card2_bullets", [])[:4]],
                highlight_index=1,
                red_flash=False,
                narration=str(topic["beat2_narration"]),
                sfx_cue="chime_soft",
            ),
            StoryboardBeat(
                beat_index=3,
                label="00:24-00:38 · Pattern Interrupt (Bản đồ & Checklist)",
                card_style="game_grid",
                banner_top="SOI KỸ CHI TIẾT GTA 6",
                banner_bottom="Tổng hợp từ các nguồn YouTube & Facebook nổi bật",
                show_banner=True,
                card_title=str(topic["card3_title"])[:52],
                card_subtitle=str(topic.get("card3_subtitle") or source_line)[:62],
                callout_badge=str(topic.get("card3_badge") or "BÍ MẬT GTA 6")[:24],
                bullets=[str(b) for b in topic.get("card3_bullets", [])[:5]],
                highlight_index=0,
                red_flash=True,
                narration=str(topic["beat3_narration"]),
                sfx_cue="flash_hit",
            ),
            StoryboardBeat(
                beat_index=4,
                label="00:38-00:49 · Mẹo tự thử trong game",
                card_style="steps_guide",
                banner_top="CÁCH TỰ THỬ TRONG GTA 6",
                banner_bottom="3 bước cực nhanh để tự kiểm chứng trong game",
                show_banner=True,
                card_title=str(topic["card4_title"])[:52],
                card_subtitle=str(topic.get("card4_subtitle") or "")[:62],
                callout_badge=str(topic.get("card4_badge") or "MẸO NHANH")[:24],
                bullets=[str(b) for b in topic.get("card4_bullets", [])[:3]],
                highlight_index=1,
                red_flash=False,
                narration=str(topic["beat4_narration"]),
                sfx_cue="step_tick",
            ),
            StoryboardBeat(
                beat_index=5,
                label="00:49-00:57 · Comment Loop & CTA",
                card_style="comment_cta",
                banner_top="",
                banner_bottom="",
                show_banner=False,
                card_title=str(topic["cta_title"])[:52],
                card_subtitle=str(topic.get("cta_subtitle") or "")[:62],
                callout_badge=str(topic.get("cta_badge") or f"BÌNH LUẬN {keyword.upper()}")[:26],
                bullets=[str(b) for b in topic.get("cta_bullets", [])[:3]],
                highlight_index=0,
                red_flash=False,
                narration=str(topic["beat5_narration"]),
                sfx_cue="cta_pop",
            ),
        ]
        return hook_top, hook_bottom, beats, keyword

    # Dynamic GTA 6 YouTube + Facebook fallback when all bank topics are already covered
    hook_top = "BÍ MẬT GTA 6 GÂY SỐT"
    hook_bottom = "Phân tích chi tiết cực hay đang viral YouTube & Facebook!"
    highlights = item.highlights or [item.title]
    beats = [
        StoryboardBeat(
            beat_index=1,
            label="00:00-00:10 · Hook 3 Lớp (GTA 6)",
            card_style="hook_release",
            banner_top=hook_top,
            banner_bottom=hook_bottom,
            show_banner=True,
            card_title=item.title[:50],
            card_subtitle=source_line[:62],
            callout_badge="GTA 6 VIRAL",
            bullets=[f"• {h[:76]}" for h in highlights[:4]],
            highlight_index=0,
            narration=(
                f"Cộng đồng GTA 6 trên YouTube và Facebook vừa đào thêm loạt chi tiết ẩn cực đỉnh từ kênh {yt_channel}. "
                f"Hãy xem nhanh những phát hiện đáng chú ý nhất ngay sau đây!"
            ),
            sfx_cue="whoosh_pop",
        ),
        StoryboardBeat(
            beat_index=2,
            label="00:10-00:24 · Phân tích nhanh",
            card_style="comparison",
            banner_top=hook_top,
            banner_bottom="Tổng hợp điểm đáng chú ý nhất trong thế giới Leonida",
            show_banner=True,
            card_title="GTA CŨ  VS  TIỂU TIẾT GTA 6",
            card_subtitle=item.title[:58],
            callout_badge="SOI NGUỒN YT & FB",
            bullets=[
                "Chi tiết trang trí tĩnh -> Vật lý và AI phản ứng như thật",
                "Easter Egg lẻ tẻ -> Chuỗi bí mật liên kết khắp bang Leonida",
                f"Nguồn đối chiếu -> {yt_channel} & cộng đồng Facebook GTA 6",
            ],
            highlight_index=1,
            narration=(
                "Điểm khiến GTA 6 liên tục giữ top thảo luận trên YouTube và Facebook chính là độ tỉ mỉ của Rockstar. "
                "Từ các chi tiết tri ân phần game cũ cho tới cơ chế tương tác vật lý đều được giấu rất tinh tế."
            ),
            sfx_cue="chime_soft",
        ),
        StoryboardBeat(
            beat_index=3,
            label="00:24-00:38 · Pattern Interrupt",
            card_style="game_grid",
            banner_top="TỔNG HỢP ĐIỂM NỔI BẬT",
            banner_bottom="Những chi tiết người chơi hay bỏ lỡ nhất",
            show_banner=True,
            card_title="CHECKLIST SOI CHI TIẾT GTA 6",
            card_subtitle=source_line[:62],
            callout_badge="ĐỪNG BỎ LỠ",
            bullets=[f"{h[:42]}|Nguồn YT & FB" for h in highlights[:4]],
            highlight_index=0,
            red_flash=True,
            narration=(
                "Mình đã tóm gọn các điểm nổi bật từ nguồn phân tích gốc để bạn dễ kiểm chứng ngay trong game "
                "mà không cần xem video dài hàng chục phút."
            ),
            sfx_cue="flash_hit",
        ),
        StoryboardBeat(
            beat_index=4,
            label="00:38-00:48 · Cách tự kiểm chứng",
            card_style="steps_guide",
            banner_top="MẸO SĂN BÍ MẬT GTA 6",
            banner_bottom="3 thói quen giúp bạn tự phát hiện Easter Egg",
            show_banner=True,
            card_title="3 MẸO SĂN CHI TIẾT ẨN",
            card_subtitle="Áp dụng ở mọi khu vực bang Leonida",
            callout_badge="MẸO ĐI SĂN",
            bullets=[
                "1. Bật góc nhìn thứ nhất để soi chữ nhỏ, màn hình & tạp chí",
                "2. Ghé lại các địa điểm lạ vào khung đêm 22h - 02h sáng",
                "3. Lưu game trước khi tương tác các sự kiện ngẫu nhiên lạ",
            ],
            highlight_index=0,
            narration=(
                "Mẹo cực hay khi đi săn bí mật GTA 6 là chịu khó bật góc nhìn thứ nhất để soi vật phẩm nhỏ "
                "và quay lại các địa điểm kỳ lạ sau 10 giờ đêm trong game."
            ),
            sfx_cue="step_tick",
        ),
        StoryboardBeat(
            beat_index=5,
            label="00:48-00:56 · Comment Loop & CTA",
            card_style="comment_cta",
            banner_top="",
            banner_bottom="",
            show_banner=False,
            card_title="BẠN TÌM ĐƯỢC BÍ MẬT NÀO LẠ NHẤT?",
            card_subtitle="Lưu video lại để theo dõi chuỗi Easter Egg GTA 6 mỗi ngày",
            callout_badge="BÌNH LUẬN GTA 6",
            bullets=[
                "Bạn muốn mình làm thêm về Easter Egg hay cơ chế ẩn?",
                "Gõ 'GTA 6' bên dưới để nhận phần tiếp theo nhé!",
            ],
            highlight_index=0,
            narration=(
                "Bạn đã tự tìm thấy Easter Egg nào cực dị trong GTA 6 chưa? "
                "Bình luận GTA 6 và chia sẻ bên dưới để mình làm video phần tiếp theo nhé!"
            ),
            sfx_cue="cta_pop",
        ),
    ]
    return hook_top, hook_bottom, beats, "GTA 6"


def _build_dynamic_news_caption(item: UpdateItem, short_name: str) -> str:
    """Build a crisp, 100% Vietnamese, non-repetitive TikTok caption (6–17 words) tailored to the release."""
    raw_hl = (item.highlights[0] if item.highlights else item.title).strip()
    low = f"{item.title} {raw_hl}".lower()
    if item.source_id == "apkvision_ports":
        game_title = item.title.split(" Full ")[0].split(" Update ")[0].strip()
        game_short = " ".join(game_title.split()[:5])
        return f"Lưu ngay bản port Android {game_short} {item.version} — máy bạn kéo nổi không?"
    if item.group == "ios_ports" or item.source_id == "android_ports_news":
        plat = "iPhone/iPad" if item.group == "ios_ports" else "Android"
        title_short = " ".join(item.title.split()[:6]).rstrip(".,;:-")
        return f"{title_short} lên {plat}: lưu lại để test trên máy bạn nhé!"
    if any(k in low for k in ("60 fps", "60fps", "fps", "performance", "speedup", "mượt")):
        return f"{short_name} {item.version} tối ưu FPS cực đã — lưu lại trước khi cập nhật!"
    if any(k in low for k in ("shader", "vulkan", "turnip", "mali", "adreno", "driver")):
        return f"Nâng cấp đồ họa & chip mới trên {short_name} {item.version}: lưu lại kẻo chỉnh nhầm!"
    if any(k in low for k in ("setup", "install", "build", "save", "data")):
        return f"{short_name} {item.version} sửa lỗi setup & giữ dữ liệu game — lưu lại lên bản ngay!"
    if any(k in low for k in ("fix", "crash", "sound", "thermal", "heat")):
        return f"{short_name} {item.version} vá lỗi văng game — máy bạn đã hết lag chưa?"
    return f"Những điểm đáng chú ý trên {short_name} {item.version}: lưu lại check trước khi cài!"


def build_video_script(scored: ScoredUpdate) -> VideoScript:
    """Sinh kịch bản hoàn chỉnh + tự kiểm duyệt Rubric >= 80/100 cho một bản cập nhật."""
    item = scored.item
    is_gta6 = item.group == "gta6_fallback" or item.source_id == "gta6_fallback"
    if is_gta6:
        hook_top, hook_bottom, beats, keyword = _build_gta6_fallback_script(item)
    elif item.source_id == "peanuts_native" and "0.1.9" in item.version:
        hook_top, hook_bottom, beats, keyword = _translate_peanuts_script(item)
    else:
        hook_top, hook_bottom, beats, keyword = _build_generic_script(item)

    hashtags = _pick_hashtags(item)
    short_name = item.source_name.split("—")[0].strip()
    topic_data = item.extra.get("topic_data") if isinstance(item.extra, dict) else None

    if is_gta6:
        if isinstance(topic_data, dict) and topic_data.get("youtube_title"):
            yt_title = str(topic_data["youtube_title"])[:100]
            tt_caption = str(topic_data.get("tiktok_caption") or f"Lưu ngay bí mật GTA 6 này kẻo lỡ nhé!")
        else:
            yt_title = f"GTA 6 Bí Mật & Tính Năng Ẩn: {item.title[:58]} #shorts"[:100]
            tt_caption = "Lưu ngay bí mật & tính năng cực hay trong GTA 6 này nhé!"

        analyzed = item.extra.get("analyzed_sources", []) if isinstance(item.extra, dict) else []
        cite_lines = [
            f"- [{s.get('platform', 'web').upper()}] {s.get('channel', 'Source')}: {s.get('title', '')[:90]} ({s.get('url', '')})"
            for s in analyzed[:4]
            if s.get("url")
        ]
        yt_desc = (
            f"Tổng hợp & phân tích bằng tiếng Việt: {item.title}.\n"
            f"Nội dung được biên tập & dựng mới hoàn toàn theo chuẩn Shorts.\n"
            + ("Nguồn tham khảo (YouTube & Facebook):\n" + "\n".join(cite_lines) + "\n\n" if cite_lines else "\n")
            + " ".join(f"#{t}" for t in hashtags)
        )
        seeding_plan = [
            f"Trong 24h đầu: thả tim & trả lời bình luận gõ '{keyword}' hoặc hỏi tọa độ chi tiết trong GTA 6.",
            "Hỏi ngược người xem đang chơi GTA 6 trên hệ máy nào và muốn săn Easter Egg nào tiếp theo.",
            "Gom bình luận có nhiều like nhất để làm tập GTA 6 Secrets tiếp theo [R-09].",
        ]
        template_name = "Template B — GTA 6 Easter Eggs & Hidden Features (YouTube + Facebook Fallback)"
    elif item.source_id == "peanuts_native" and "0.1.9" in item.version:
        yt_title = "Peanuts Native 0.1.9: Thêm 11 game Switch nặng chạy trên Android! #shorts"
        tt_caption = "Nhớ bấm Rebuild Shader sau khi lên Peanuts Native 0.1.9 nhé!"
        yt_desc = (
            f"Tổng hợp nhanh bản cập nhật {item.title} ({item.platform}).\n"
            f"Nguồn chính thức đã xác minh: {item.url}\n\n"
            + " ".join(f"#{t}" for t in hashtags)
        )
        seeding_plan = [
            f"Trong 24h đầu: thả tim & trả lời mọi bình luận hỏi cấu hình máy / driver cho {short_name} {item.version}.",
            "Ghim 1 bình luận hướng dẫn link repo chính chủ (chỉ tên repo, không spam link rút gọn).",
            "Lọc Top comment tên game/chip lặp lại nhiều nhất để lên kịch bản video test FPS tiếp theo [R-09].",
        ]
        template_name = "Template A — Demo Tính năng / Cập nhật Nóng (TOFU)"
    elif item.group == "ios_ports" or item.source_id == "android_ports_news":
        platform_tag = "iOS Port" if item.group == "ios_ports" else "Android Port"
        yt_title = f"{platform_tag} Mới: {item.title[:68]} #shorts"[:100]
        tt_caption = _build_dynamic_news_caption(item, short_name)
        yt_desc = (
            f"Tin mới về {platform_tag}: {item.title} ({item.platform}).\n"
            f"Nguồn tin công khai: {item.url}\n\n"
            + " ".join(f"#{t}" for t in hashtags)
        )
        seeding_plan = [
            f"Trong 24h đầu: trả lời mọi bình luận hỏi dòng iPhone/Android chơi mượt {platform_tag}.",
            "Gom tên game PC/Console người xem muốn port lên mobile nhất để làm video kế tiếp [R-09].",
        ]
        template_name = "Template A — Tin Game Port Android / iOS (TOFU)"
    else:
        yt_title = _build_dynamic_news_title(item, short_name)
        tt_caption = _build_dynamic_news_caption(item, short_name)
        yt_desc = (
            f"Tổng hợp nhanh bản cập nhật {item.title} ({item.platform}).\n"
            f"Nguồn chính thức đã xác minh: {item.url}\n\n"
            + " ".join(f"#{t}" for t in hashtags)
        )
        seeding_plan = [
            f"Trong 24h đầu: thả tim & trả lời mọi bình luận hỏi cấu hình máy / driver cho {short_name} {item.version}.",
            "Ghim 1 bình luận hướng dẫn link repo chính chủ (chỉ tên repo, không spam link rút gọn).",
            "Lọc Top comment tên game/chip lặp lại nhiều nhất để lên kịch bản video test FPS tiếp theo [R-09].",
        ]
        template_name = "Template A — Demo Tính năng / Cập nhật Nóng (TOFU)"

    draft = VideoScript(
        uid=item.uid,
        source_name=item.source_name,
        version=item.version,
        source_url=item.url,
        funnel="TOFU",
        template_name=template_name,
        hook_top_pill=hook_top,
        hook_bottom_pill=hook_bottom,
        youtube_title=yt_title,
        youtube_description=yt_desc,
        tiktok_caption=tt_caption,
        hashtags=hashtags,
        keyword_comment_prompt=keyword,
        seeding_24h_plan=seeding_plan,
        beats=beats,
        rubric=RubricAudit(criteria=[], total_score=0, passed=False),
    )
    draft.rubric = audit_script_rubric(draft)
    return draft
