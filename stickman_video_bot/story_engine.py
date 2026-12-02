from __future__ import annotations

from datetime import datetime
import re
from typing import Any

from .config import CODE_ENGINE_STYLES, VOICE_PROFILES
from .schemas import CharacterProfile, StickmanProject, StickmanShot


def slugify(text: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "_", text.strip().lower()).strip("_")
    return cleaned[:48] or "stickman_episode"


def _character_for_style(style_id: str) -> CharacterProfile:
    preset = CODE_ENGINE_STYLES[style_id]
    if style_id == "S1_IFVERSE_NOIR":
        return CharacterProfile(
            name="Kai",
            hoodie_color=preset.default_hoodie,
            glow_eyes=True,
            white_gloves=False,
            accessory="hoodie",
            expression_default="focused",
        )
    if style_id == "S4_SURVIVAL_CLOCK":
        return CharacterProfile(
            name="Zero",
            hoodie_color=None,
            glow_eyes=False,
            white_gloves=True,
            accessory="none",
            expression_default="worried",
        )
    if style_id == "S5_PREHISTORIC_CAVE":
        return CharacterProfile(
            name="Grug",
            hoodie_color=None,
            glow_eyes=False,
            white_gloves=False,
            accessory="caveman_club",
            expression_default="shocked",
        )
    return CharacterProfile(
        name="Nova",
        hoodie_color=preset.default_hoodie,
        glow_eyes=(style_id == "S3_RETRO_TV"),
        white_gloves=False,
        accessory="hoodie" if preset.default_hoodie else "none",
        expression_default="focused",
    )


def _model_a_style_block(style_id: str, character: CharacterProfile) -> tuple[str, str]:
    if style_id == "S1_IFVERSE_NOIR":
        char_block = (
            f"Minimalist jet-black 2D stickman protagonist ({character.name}) with crisp glowing white oval eyes, "
            "wearing an oversized matte orange hoodie, clean bold ink silhouette, zero facial clutter."
        )
        style_block = (
            "Amber Noir & midnight cinematic 2D stickman animation style (inspired by Ifverse), deep dark navy-charcoal "
            "backdrops, dramatic rim lighting in golden yellow and warm amber, subtle floating dust particles, 24fps crisp motion."
        )
    elif style_id == "S2_MINIMAL_WHITEBOARD":
        char_block = (
            f"Hand-drawn black-ink minimalist stick figure ({character.name}) with simple white circle head and expressive "
            "minimal dot eyes, consistent medium-weight ink line."
        )
        style_block = (
            "Clean warm off-white paper canvas (#FAF8F4), hand-drawn ink illustration with red crayon accents (#EC4338), "
            "smooth whiteboard motion graphics, zero photorealism."
        )
    elif style_id == "S3_RETRO_TV":
        char_block = (
            f"Glowing light-cyan minimalist stick figure ({character.name}) with subtle halo outline and crisp dark circle head."
        )
        style_block = (
            "Retro CRT television dark screen (#08101A), subtle scanlines, glowing cyan and amber vector diagrams, "
            "analog broadcast glow, deliberate minimalist camera moves."
        )
    elif style_id == "S4_SURVIVAL_CLOCK":
        char_block = (
            f"White-headed black stick figure ({character.name}) with compact rounded white cartoon gloves, unclothed "
            "clean black stick limbs, high-contrast silhouette."
        )
        style_block = (
            "Stark sunset-crimson and deep shadow 2D survival thriller animation, gritty urban rooftop lighting, "
            "glowing red digital HUD accents, restrained cel shadows, tense framing."
        )
    else:
        char_block = (
            f"Rough charcoal-ink prehistoric caveman stickman ({character.name}) holding a wooden club, exaggerated "
            "wide-eyed comic expressions."
        )
        style_block = (
            "Warm ochre cave-wall parchment texture (#DBBF94), rough brush ink lines, dry-brush shading, "
            "deadpan prehistoric dark comedy animation."
        )
    return char_block, style_block


def _attach_model_a_prompts(project: StickmanProject) -> None:
    char_block, style_block = _model_a_style_block(project.style_id, project.character)
    for shot in project.shots:
        if shot.model_a_prompt.strip():
            continue
        shot.model_a_prompt = (
            f"[1. CHARACTER LOCK] {char_block}\n"
            f"[2. STYLE LOCK] {style_block}\n"
            f"[3. ENVIRONMENT & PROP] Scene focuses on prop '{shot.prop}' ({shot.prop_label or shot.headline}) "
            f"matching mood '{shot.emotion}', ratio {project.ratio}, no burnt-in gibberish text.\n"
            f"[4. TIMED ACTION & CAMERA] Duration ~{shot.duration_hint:.1f}s. Protagonist performs pose '{shot.pose}' "
            f"with camera movement '{shot.camera_motion}'. Narrative beat: {shot.narration}"
        )


def _generate_title_variants(topic: str, archetype: str, lang: str, series_tag: str) -> list[str]:
    clean_topic = topic.strip().rstrip(".!?")
    if lang == "en":
        if archetype == "what_if":
            return [
                f"What If {clean_topic}?",
                f"The Terrifying Truth If {clean_topic}",
                f"What Actually Happens When {clean_topic} ({series_tag})",
                f"Why You Would Regret It If {clean_topic}",
                f"{clean_topic}: How Far Could a Human Go?",
            ]
        return [
            f"The Real Reason {clean_topic} Changes Everything",
            f"What Happens If You Ignore {clean_topic}?",
            f"Don't Miss This About {clean_topic}",
            f"{clean_topic} Explained With a Stick Figure",
            f"Things Nobody Tells You About {clean_topic}",
        ]
    if archetype == "what_if":
        return [
            f"Điều gì xảy ra nếu {clean_topic}?",
            f"Sự thật rợn người nếu {clean_topic}",
            f"Nếu {clean_topic} — 3 cấp độ bạn chưa từng nghĩ tới ({series_tag})",
            f"Tại sao bạn sẽ hối hận nếu {clean_topic}?",
            f"Giả định cực hạn: {clean_topic} sẽ thay đổi cuộc đời bạn ra sao?",
        ]
    return [
        f"Sự thật ít ai nói về {clean_topic}",
        f"Điều gì xảy ra khi bạn hiểu đúng {clean_topic}?",
        f"Đừng bỏ qua quy luật này của {clean_topic}",
        f"Giải thích {clean_topic} siêu dễ hiểu bằng hoạt hình người que",
        f"3 cấp độ của {clean_topic} khiến 90% người mới bất ngờ",
    ]


def build_project_from_topic(
    topic: str,
    *,
    slug: str | None = None,
    style_id: str = "S1_IFVERSE_NOIR",
    archetype: str = "what_if",
    ratio: str = "9:16",
    language: str = "vi",
    series_tag: str = "PART 1",
    thumbnail_headline: str | None = None,
) -> StickmanProject:
    """Build a complete, high-retention StickmanProject storyboard from a topic/premise."""
    if style_id not in CODE_ENGINE_STYLES:
        raise ValueError(f"Unknown style_id '{style_id}'. Available: {list(CODE_ENGINE_STYLES)}")
    if language not in VOICE_PROFILES:
        raise ValueError(f"Unsupported language '{language}'. Use 'vi' or 'en'.")

    voice_cfg = VOICE_PROFILES[language]
    character = _character_for_style(style_id)
    clean_topic = topic.strip()
    proj_slug = slug or slugify(clean_topic)

    if language == "en":
        if archetype == "survival_clock":
            shots = [
                StickmanShot(
                    shot_id=1,
                    role="hook",
                    headline="42Y 08:21:13",
                    sub_badge=series_tag,
                    narration=f"Imagine waking up and seeing a glowing red countdown floating above everyone's head: {clean_topic}.",
                    caption="A glowing countdown\nabove every head.",
                    pose="shocked",
                    prop="countdown_clock",
                    prop_label="42Y 08:21:13",
                    camera_motion="push_in",
                    sfx="impact_boom",
                    emotion="shocked",
                    duration_hint=5.0,
                ),
                StickmanShot(
                    shot_id=2,
                    role="setup",
                    headline="DAY ONE",
                    sub_badge="NORMAL LIFE",
                    narration="At first, everyone panics, quits bad jobs, and tries to live every single hour like it matters.",
                    caption="Everyone changes\novernight.",
                    pose="running",
                    prop="speed_meter",
                    prop_label="PANIC 100%",
                    camera_motion="pan_right",
                    sfx="whoosh",
                    emotion="worried",
                    duration_hint=5.2,
                ),
                StickmanShot(
                    shot_id=3,
                    role="escalation",
                    headline="THE GLITCH",
                    sub_badge="ANOMALY",
                    narration="Then you walk past a quiet stranger in the subway, and his timer drops from forty years to ten seconds.",
                    caption="40 years drops\nto 10 seconds.",
                    pose="pointing",
                    prop="countdown_clock",
                    prop_label="00Y 00:00:10",
                    camera_motion="shake",
                    sfx="countdown_tick",
                    emotion="shocked",
                    duration_hint=5.5,
                ),
                StickmanShot(
                    shot_id=4,
                    role="climax",
                    headline="THE SAVE",
                    sub_badge="DECISION",
                    narration="You grab his shoulder and pull him back just before a falling steel beam slams into the concrete.",
                    caption="One pull\nbreaks the clock.",
                    pose="dodging_bullet",
                    prop="lightning",
                    prop_label="IMPACT",
                    camera_motion="shake",
                    sfx="bullet_zip",
                    emotion="intense",
                    duration_hint=5.0,
                ),
                StickmanShot(
                    shot_id=5,
                    role="twist",
                    headline="NEW TIMER",
                    sub_badge="PLOT TWIST",
                    narration="His timer jumps back up to thirty years — but when you look in the glass reflection, yours just dropped to five minutes.",
                    caption="His jumped to 30Y.\nYours dropped to 5m.",
                    pose="shocked",
                    prop="countdown_clock",
                    prop_label="00Y 00:05:00",
                    camera_motion="push_in",
                    sfx="riser",
                    emotion="shocked",
                    duration_hint=5.8,
                ),
                StickmanShot(
                    shot_id=6,
                    role="cliffhanger",
                    headline="PART 2?",
                    sub_badge="FINAL CHOICE",
                    narration="If saving one stranger stole thirty years from your clock, would you still pull him back? Comment your choice below.",
                    caption="Would you save him?\nComment for Part 2.",
                    pose="standing_cliff",
                    prop="cliffhanger_card",
                    prop_label="PART 2",
                    camera_motion="pull_out",
                    sfx="impact_boom",
                    emotion="intense",
                    duration_hint=5.5,
                ),
            ]
            thumb_head = thumbnail_headline or "00:05:00 LEFT."
            thumb_sub = "DON'T SAVE HIM"
        elif archetype == "explainer":
            shots = [
                StickmanShot(
                    shot_id=1,
                    role="hook",
                    headline="THE 4% RULE",
                    sub_badge="VISUAL EXPLAINER",
                    narration=f"Most people work harder every day and stay stuck — until they understand {clean_topic}.",
                    caption="Why working harder\nkeeps you stuck.",
                    pose="thinking",
                    prop="lightbulb",
                    prop_label="INSIGHT",
                    camera_motion="push_in",
                    sfx="pop",
                    emotion="focused",
                    duration_hint=4.8,
                ),
                StickmanShot(
                    shot_id=2,
                    role="setup",
                    headline="THE TRAP",
                    sub_badge="96% EFFORT",
                    narration="Ninety-six percent of random actions produce almost zero leverage because they never compound.",
                    caption="96% of actions\nnever compound.",
                    pose="working_laptop",
                    prop="bar_chart",
                    prop_label="LOW LEVERAGE",
                    camera_motion="static",
                    sfx="whoosh",
                    emotion="worried",
                    duration_hint=5.0,
                ),
                StickmanShot(
                    shot_id=3,
                    role="escalation",
                    headline="THE SHIFT",
                    sub_badge="NEW MECHANIC",
                    narration="The moment you isolate one high-signal pattern and test variations rapidly, the curve bends upward.",
                    caption="Isolate 1 pattern.\nTest fast.",
                    pose="pointing",
                    prop="brain_iq",
                    prop_label="SYSTEM",
                    camera_motion="push_in",
                    sfx="ding",
                    emotion="focused",
                    duration_hint=5.2,
                ),
                StickmanShot(
                    shot_id=4,
                    role="climax",
                    headline="COMPOUNDING",
                    sub_badge="BREAKOUT",
                    narration="Suddenly just four percent of your best experiments generate more than two-thirds of your total results.",
                    caption="4% of attempts\ndrive 66% of results.",
                    pose="aura_powerup",
                    prop="aura_rings",
                    prop_label="10X OUTPUT",
                    camera_motion="push_in",
                    sfx="aura_hum",
                    emotion="intense",
                    duration_hint=5.2,
                ),
                StickmanShot(
                    shot_id=5,
                    role="cliffhanger",
                    headline="YOUR MOVE",
                    sub_badge="SAVE THIS",
                    narration="Save this mental model before you start your next project, and comment which bottleneck hits you hardest.",
                    caption="Save this rule.\nComment your bottleneck.",
                    pose="celebrating",
                    prop="cliffhanger_card",
                    prop_label="SAVE + FOLLOW",
                    camera_motion="pull_out",
                    sfx="ding",
                    emotion="smug",
                    duration_hint=5.0,
                ),
            ]
            thumb_head = thumbnail_headline or "THE 4% RULE."
            thumb_sub = "EXPLAINED"
        else:
            # Default English "What If" (@IfverseTales style)
            shots = [
                StickmanShot(
                    shot_id=1,
                    role="hook",
                    headline="TOO SLOW.",
                    sub_badge=series_tag,
                    narration=f"What if {clean_topic}? At second one, the entire world suddenly feels frozen in slow motion.",
                    caption=f"What if\n{clean_topic[:26]}?",
                    pose="dodging_bullet",
                    prop="bullet_time",
                    prop_label="10X SPEED",
                    camera_motion="shake",
                    sfx="bullet_zip",
                    emotion="intense",
                    duration_hint=5.2,
                ),
                StickmanShot(
                    shot_id=2,
                    role="setup",
                    headline="LEVEL 1: NORMAL",
                    sub_badge="250 MS -> 25 MS",
                    narration="An average human needs two hundred fifty milliseconds just to blink and react. Now your brain fires in twenty-five.",
                    caption="Human: 250ms.\nYou: 25ms.",
                    pose="idle_confident",
                    prop="speed_meter",
                    prop_label="25 MS",
                    camera_motion="push_in",
                    sfx="whoosh",
                    emotion="focused",
                    duration_hint=5.8,
                ),
                StickmanShot(
                    shot_id=3,
                    role="escalation",
                    headline="LEVEL 2: UNTOUCHABLE",
                    sub_badge="SUPERHUMAN",
                    narration="Falling glass hangs in mid-air like a photograph. You read punches before shoulders even twitch, and every sport becomes effortless.",
                    caption="Falling glass freezes\nin mid-air.",
                    pose="aura_powerup",
                    prop="aura_rings",
                    prop_label="UNTOUCHABLE",
                    camera_motion="push_in",
                    sfx="aura_hum",
                    emotion="smug",
                    duration_hint=6.2,
                ),
                StickmanShot(
                    shot_id=4,
                    role="climax",
                    headline="LEVEL 3: THE CATCH",
                    sub_badge="HIDDEN COST",
                    narration="Until you realize your muscles still obey normal physics — your mind sees danger ten times earlier, trapped inside a slow body.",
                    caption="Fast brain.\nSlow human body.",
                    pose="running",
                    prop="lightning",
                    prop_label="OVERLOAD",
                    camera_motion="shake",
                    sfx="impact_boom",
                    emotion="worried",
                    duration_hint=6.0,
                ),
                StickmanShot(
                    shot_id=5,
                    role="twist",
                    headline="ETERNAL BOREDOM",
                    sub_badge="PLOT TWIST",
                    narration="Worse yet, a single normal conversation now stretches like ten painful minutes of stretched syllables and endless silence.",
                    caption="One minute feels\nlike ten.",
                    pose="shocked",
                    prop="countdown_clock",
                    prop_label="00:01 -> 00:10",
                    camera_motion="pull_out",
                    sfx="riser",
                    emotion="shocked",
                    duration_hint=5.8,
                ),
                StickmanShot(
                    shot_id=6,
                    role="cliffhanger",
                    headline="PART 2?",
                    sub_badge="YOUR CHOICE",
                    narration="Would you still press the button for ten-x reaction speed, or keep normal time? Comment 1 for Yes or 2 for No.",
                    caption="1: Take the power\n2: Stay normal",
                    pose="standing_cliff",
                    prop="cliffhanger_card",
                    prop_label="PART 2?",
                    camera_motion="push_in",
                    sfx="impact_boom",
                    emotion="focused",
                    duration_hint=5.5,
                ),
            ]
            thumb_head = thumbnail_headline or "TOO SLOW."
            thumb_sub = "WHAT IF 10X?"
    else:
        # Vietnamese templates locked to vi-VN-NamMinhNeural (+14%)
        if archetype == "survival_clock":
            shots = [
                StickmanShot(
                    shot_id=1,
                    role="hook",
                    headline="42Y 08:21:13",
                    sub_badge=series_tag,
                    narration=f"Điều gì xảy ra nếu sáng mai thức dậy, bạn thấy một đồng hồ đỏ đếm ngược tuổi thọ lơ lửng trên đầu mọi người — {clean_topic}?",
                    caption="Đồng hồ đếm ngược\ntrên đầu mọi người.",
                    pose="shocked",
                    prop="countdown_clock",
                    prop_label="42Y 08:21:13",
                    camera_motion="push_in",
                    sfx="impact_boom",
                    emotion="shocked",
                    duration_hint=5.5,
                ),
                StickmanShot(
                    shot_id=2,
                    role="setup",
                    headline="NGÀY ĐẦU TIÊN",
                    sub_badge="HỖN LOẠN",
                    narration="Ban đầu cả thành phố hoảng loạn. Người thì bỏ việc ngay lập tức, kẻ thì chạy đua từng phút để sống cho đáng.",
                    caption="Cả thành phố\nđảo lộn sau 1 đêm.",
                    pose="running",
                    prop="speed_meter",
                    prop_label="HOẢNG LOẠN",
                    camera_motion="pan_right",
                    sfx="whoosh",
                    emotion="worried",
                    duration_hint=5.2,
                ),
                StickmanShot(
                    shot_id=3,
                    role="escalation",
                    headline="CÚ SỐC 10 GIÂY",
                    sub_badge="BIẾN CỐ",
                    narration="Cho tới lúc bạn đi ngang một người lạ ở ga tàu, đồng hồ trên đầu anh ta bất ngờ tụt từ bốn mươi năm xuống còn đúng mười giây.",
                    caption="Từ 40 năm tụt xuống\nđúng 10 giây!",
                    pose="pointing",
                    prop="countdown_clock",
                    prop_label="00Y 00:00:10",
                    camera_motion="shake",
                    sfx="countdown_tick",
                    emotion="shocked",
                    duration_hint=5.8,
                ),
                StickmanShot(
                    shot_id=4,
                    role="climax",
                    headline="PHÁ LUẬT",
                    sub_badge="QUYẾT ĐỊNH",
                    narration="Bạn lao tới kéo giật anh ta lùi lại ngay tích tắc trước khi thanh thép rơi sầm xuống đúng chỗ vừa đứng.",
                    caption="Một cú kéo\nphá vỡ đồng hồ.",
                    pose="dodging_bullet",
                    prop="lightning",
                    prop_label="THOÁT CHẾT",
                    camera_motion="shake",
                    sfx="bullet_zip",
                    emotion="intense",
                    duration_hint=5.2,
                ),
                StickmanShot(
                    shot_id=5,
                    role="twist",
                    headline="CÁI GIÁ PHẢI TRẢ",
                    sub_badge="PLOT TWIST",
                    narration="Đồng hồ anh ta bật ngược lên ba mươi năm. Nhưng khi bạn nhìn vào gương kính, đồng hồ của chính bạn chỉ còn năm phút!",
                    caption="Anh ta tăng 30 năm.\nBạn còn 5 phút!",
                    pose="shocked",
                    prop="countdown_clock",
                    prop_label="00Y 00:05:00",
                    camera_motion="push_in",
                    sfx="riser",
                    emotion="shocked",
                    duration_hint=5.8,
                ),
                StickmanShot(
                    shot_id=6,
                    role="cliffhanger",
                    headline="PHẦN 2?",
                    sub_badge="BẠN CHỌN GÌ?",
                    narration="Nếu cứu người lạ khiến bạn mất ba mươi năm tuổi thọ, bạn vẫn cứu hay đứng yên? Comment số 1 hoặc 2 để xem Phần 2 nhé!",
                    caption="1: Vẫn cứu ngay\n2: Đứng yên nhìn",
                    pose="standing_cliff",
                    prop="cliffhanger_card",
                    prop_label="COMMENT 1 HAY 2",
                    camera_motion="pull_out",
                    sfx="impact_boom",
                    emotion="intense",
                    duration_hint=5.5,
                ),
            ]
            thumb_head = thumbnail_headline or "CÒN 5 PHÚT!"
            thumb_sub = "ĐỪNG CỨU HỌ"
        elif archetype == "explainer":
            shots = [
                StickmanShot(
                    shot_id=1,
                    role="hook",
                    headline="LUẬT 4%",
                    sub_badge="GIẢI MÃ NHANH",
                    narration=f"Vì sao nhiều người cày cuốc mỗi ngày vẫn kẹt tại chỗ, trong khi số ít hiểu {clean_topic} lại bật lên gấp mười lần?",
                    caption="Vì sao cày nhiều\nvẫn kẹt tại chỗ?",
                    pose="thinking",
                    prop="lightbulb",
                    prop_label="LUẬT 4%",
                    camera_motion="push_in",
                    sfx="pop",
                    emotion="focused",
                    duration_hint=5.2,
                ),
                StickmanShot(
                    shot_id=2,
                    role="setup",
                    headline="CÁI BẪY 96%",
                    sub_badge="LÃNG PHÍ SỨC",
                    narration="Chín mươi sáu phần trăm hành động làm theo cảm tính không tạo ra lãi kép, nên càng làm nhiều càng mau kiệt sức.",
                    caption="96% hành động\nkhông tạo lãi kép.",
                    pose="working_laptop",
                    prop="bar_chart",
                    prop_label="96% LÃNG PHÍ",
                    camera_motion="static",
                    sfx="whoosh",
                    emotion="worried",
                    duration_hint=5.2,
                ),
                StickmanShot(
                    shot_id=3,
                    role="escalation",
                    headline="ĐÒN BẨY ĐÚNG",
                    sub_badge="THỬ NGHIỆM NHANH",
                    narration="Khi bạn tách đúng một công thức cốt lõi rồi thử nghiệm liên tục theo dữ liệu thật, đường cong kết quả lập tức bẻ lên.",
                    caption="Tách 1 công thức.\nThử liên tục.",
                    pose="pointing",
                    prop="brain_iq",
                    prop_label="HỆ THỐNG",
                    camera_motion="push_in",
                    sfx="ding",
                    emotion="focused",
                    duration_hint=5.2,
                ),
                StickmanShot(
                    shot_id=4,
                    role="climax",
                    headline="BÙNG NỔ 10X",
                    sub_badge="HIỆU ỨNG PARETO",
                    narration="Chỉ bốn phần trăm thử nghiệm thắng lớn nhất sẽ gánh tới hai phần ba toàn bộ thành quả của cả hành trình.",
                    caption="4% thử nghiệm thắng\ngánh 66% kết quả!",
                    pose="aura_powerup",
                    prop="aura_rings",
                    prop_label="PARETO 4%",
                    camera_motion="push_in",
                    sfx="aura_hum",
                    emotion="intense",
                    duration_hint=5.2,
                ),
                StickmanShot(
                    shot_id=5,
                    role="cliffhanger",
                    headline="LƯU LẠI NGAY",
                    sub_badge="BƯỚC TIẾP THEO",
                    narration="Lưu ngay quy luật bốn phần trăm này lại để áp dụng, và comment chủ đề bạn muốn mình giải mã bằng người que ở tập sau nhé!",
                    caption="Lưu lại ngay!\nComment chủ đề tập sau.",
                    pose="celebrating",
                    prop="cliffhanger_card",
                    prop_label="LƯU + FOLLOW",
                    camera_motion="pull_out",
                    sfx="ding",
                    emotion="smug",
                    duration_hint=5.2,
                ),
            ]
            thumb_head = thumbnail_headline or "LUẬT 4%!"
            thumb_sub = "GIẢI MÃ 1 PHÚT"
        elif archetype == "prehistoric_satire":
            shots = [
                StickmanShot(
                    shot_id=1,
                    role="hook",
                    headline="VIỆC ĐẦU TIÊN?",
                    sub_badge="TIỀN SỬ HÀI ĐEN",
                    narration=f"Bạn có bao giờ tự hỏi công việc đầu tiên của loài người xuất hiện như thế nào không — {clean_topic}?",
                    caption="Công việc đầu tiên\ncủa loài người?",
                    pose="shocked",
                    prop="lightbulb",
                    prop_label="10,000 TCN",
                    camera_motion="push_in",
                    sfx="pop",
                    emotion="shocked",
                    duration_hint=4.8,
                ),
                StickmanShot(
                    shot_id=2,
                    role="setup",
                    headline="GÃ LƯỜI SĂN BẮN",
                    sub_badge="SỰ THẬT",
                    narration="Mười ngàn năm trước, cả bộ lạc phải chạy bán sống bán chết đuổi theo voi ma mút. Riêng một gã yếu nhất hang lại ngồi cạnh đống lửa.",
                    caption="Cả bộ lạc đi săn.\n1 gã ngồi canh lửa.",
                    pose="running",
                    prop="speed_meter",
                    prop_label="CHẠY SĂN",
                    camera_motion="pan_right",
                    sfx="whoosh",
                    emotion="worried",
                    duration_hint=5.5,
                ),
                StickmanShot(
                    shot_id=3,
                    role="escalation",
                    headline="PHÁT MINH ĐỔI CHÁC",
                    sub_badge="KPI ĐẦU TIÊN",
                    narration="Gã bảo: cứ chia cho tôi một miếng thịt, tôi giữ lửa khỏi tắt cả đêm. Thế là hợp đồng thuê ngoài đầu tiên ra đời!",
                    caption="Chia 1 miếng thịt.\nTôi canh lửa cả đêm!",
                    pose="pointing",
                    prop="aura_rings",
                    prop_label="OUTSOURCE",
                    camera_motion="push_in",
                    sfx="ding",
                    emotion="smug",
                    duration_hint=5.5,
                ),
                StickmanShot(
                    shot_id=4,
                    role="twist",
                    headline="SẾP ĐẦU TIÊN",
                    sub_badge="PLOT TWIST",
                    narration="Tuần sau, gã thuê thêm ba người khác canh lửa giúp, còn mình đứng ghi bảng tiến độ trên vách đá. Sếp đầu tiên chính thức xuất hiện!",
                    caption="Thuê 3 người canh.\nMình đứng vẽ vách đá!",
                    pose="celebrating",
                    prop="bar_chart",
                    prop_label="KPI VÁCH ĐÁ",
                    camera_motion="shake",
                    sfx="impact_boom",
                    emotion="smug",
                    duration_hint=5.8,
                ),
                StickmanShot(
                    shot_id=5,
                    role="cliffhanger",
                    headline="BẠN LÀ AI?",
                    sub_badge="CHỌN PHE",
                    narration="Nếu sống ở thời hang động, bạn là người đi săn hay gã ngồi vẽ bảng vách đá? Comment số 1 hoặc 2 cho vui nha!",
                    caption="1: Thợ săn chính\n2: Gã vẽ vách đá",
                    pose="idle_confident",
                    prop="cliffhanger_card",
                    prop_label="COMMENT 1 HAY 2",
                    camera_motion="pull_out",
                    sfx="pop",
                    emotion="focused",
                    duration_hint=5.0,
                ),
            ]
            thumb_head = thumbnail_headline or "SẾP ĐẦU TIÊN."
            thumb_sub = "10,000 TCN"
        else:
            # Default Vietnamese "What If" (@IfverseTales style)
            shots = [
                StickmanShot(
                    shot_id=1,
                    role="hook",
                    headline="QUÁ CHẬM.",
                    sub_badge=series_tag,
                    narration=f"Điều gì xảy ra nếu {clean_topic}? Ngay giây đầu tiên, cả thế giới quanh bạn đột ngột đứng im như quay chậm!",
                    caption="Cả thế giới bỗng\nđứng im quay chậm!",
                    pose="dodging_bullet",
                    prop="bullet_time",
                    prop_label="PHẢN XẠ 10X",
                    camera_motion="shake",
                    sfx="bullet_zip",
                    emotion="intense",
                    duration_hint=5.4,
                ),
                StickmanShot(
                    shot_id=2,
                    role="setup",
                    headline="CẤP 1: 25 MILIGIÂY",
                    sub_badge="SO SÁNH THỰC TẾ",
                    narration="Người bình thường mất hai trăm năm mươi mili giây mới kịp phản ứng. Còn não bạn bây giờ xử lý gọn trong đúng hai mươi lăm mili giây.",
                    caption="Người thường: 250ms.\nBạn: chỉ 25ms!",
                    pose="idle_confident",
                    prop="speed_meter",
                    prop_label="25 MS",
                    camera_motion="push_in",
                    sfx="whoosh",
                    emotion="focused",
                    duration_hint=5.8,
                ),
                StickmanShot(
                    shot_id=3,
                    role="escalation",
                    headline="CẤP 2: BẤT KHẢ XÂM PHẠM",
                    sub_badge="SIÊU PHÀM",
                    narration="Ly nước rơi lơ lửng giữa không trung như ảnh chụp. Bạn đọc trước từng cú ra đòn trước khi đối thủ kịp nhấc vai, môn thể thao nào cũng thành trò dễ.",
                    caption="Ly rơi đứng im.\nĐọc trước mọi đòn!",
                    pose="aura_powerup",
                    prop="aura_rings",
                    prop_label="BẤT BẠI",
                    camera_motion="push_in",
                    sfx="aura_hum",
                    emotion="smug",
                    duration_hint=6.4,
                ),
                StickmanShot(
                    shot_id=4,
                    role="climax",
                    headline="CẤP 3: CÚ LỪA VẬT LÝ",
                    sub_badge="CÁI GIÁ THẬT",
                    narration="Nhưng có một sự thật phũ phàng: não bạn nhanh gấp mười lần, còn cơ bắp vẫn tuân theo vật lý người thường — bạn thấy nguy hiểm trước nhưng tay chân chưa kịp né.",
                    caption="Não nhanh 10 lần.\nCơ thể vẫn chậm!",
                    pose="running",
                    prop="lightning",
                    prop_label="QUÁ TẢI",
                    camera_motion="shake",
                    sfx="impact_boom",
                    emotion="worried",
                    duration_hint=6.4,
                ),
                StickmanShot(
                    shot_id=5,
                    role="twist",
                    headline="ÁM ẢNH THỜI GIAN",
                    sub_badge="PLOT TWIST",
                    narration="Đáng sợ hơn, một phút trò chuyện bình thường với bạn bè bây giờ kéo dài lê thê như mười phút tĩnh lặng không lối thoát.",
                    caption="1 phút nói chuyện\ndài như 10 phút!",
                    pose="shocked",
                    prop="countdown_clock",
                    prop_label="01:00 -> 10:00",
                    camera_motion="pull_out",
                    sfx="riser",
                    emotion="shocked",
                    duration_hint=5.8,
                ),
                StickmanShot(
                    shot_id=6,
                    role="cliffhanger",
                    headline="PHẦN 2?",
                    sub_badge="BẠN CHỌN GÌ?",
                    narration="Nếu được bấm nút nhận phản xạ gấp mười lần nhưng phải chịu cảm giác thời gian chậm lại, bạn có bấm không? Bình luận số 1 hoặc 2 để mình làm Phần 2 nha!",
                    caption="1: Bấm nút ngay\n2: Giữ thời gian thường",
                    pose="standing_cliff",
                    prop="cliffhanger_card",
                    prop_label="COMMENT 1 HAY 2",
                    camera_motion="push_in",
                    sfx="impact_boom",
                    emotion="focused",
                    duration_hint=6.0,
                ),
            ]
            thumb_head = thumbnail_headline or "QUÁ CHẬM."
            thumb_sub = "PHẢN XẠ 10X?"

    title_variants = _generate_title_variants(clean_topic, archetype, language, series_tag)
    hashtags = (
        ["#whatif", "#stickman", "#stickmananimation", "#storytime", "#shorts"]
        if language == "en"
        else ["#hoathinhnguoique", "#stickman", "#dieugixayraneu", "#khampha", "#kechuyen"]
    )
    description = (
        f"{title_variants[0]}\n\n"
        f"Premise: {clean_topic}. Comment 1 or 2 below if you want Part 2!\n"
        + " ".join(hashtags)
        if language == "en"
        else f"{title_variants[0]}\n\n"
        f"Giả định hôm nay: {clean_topic}. Bạn chọn số 1 hay số 2? Comment bên dưới để mình làm Phần 2 nhé!\n"
        + " ".join(hashtags)
    )
    pinned_comment = (
        "Would you take this power? Comment 1 (YES) or 2 (NO) — top voted idea becomes Part 2!"
        if language == "en"
        else "Nếu là bạn, bạn chọn số 1 hay số 2? Comment ngay — ý tưởng nhiều like nhất mình dựng thành Phần 2!"
    )

    project = StickmanProject(
        slug=proj_slug,
        title=title_variants[0],
        premise=clean_topic,
        story_archetype=archetype,
        style_id=style_id,
        ratio=ratio,
        language=language,
        voice=voice_cfg["voice"],
        rate=voice_cfg["rate"],
        fps=30,
        series_tag=series_tag,
        character=character,
        shots=shots,
        thumbnail_headline=thumb_head,
        thumbnail_subline=thumb_sub,
        title_variants=title_variants,
        hashtags=hashtags,
        description=description,
        pinned_comment=pinned_comment,
        created_at=datetime.now().strftime("%Y-%m-%d %H:%M"),
    )
    _attach_model_a_prompts(project)
    return project


def export_model_a_prompt_pack(project: StickmanProject) -> str:
    """Export standalone 4-block frozen prompts for Google Flow / Kling / Veo (Engine A)."""
    char_block, style_block = _model_a_style_block(project.style_id, project.character)
    lines: list[str] = [
        f"# Model Engine A — Director Prompt Pack (`{project.slug}`)",
        "",
        f"> **Tiêu đề:** {project.title}  ",
        f"> **Phong cách:** `{project.style_id}` ({CODE_ENGINE_STYLES[project.style_id].kaomei_equivalent}) · **Tỷ lệ:** `{project.ratio}` · **Ngôn ngữ:** `{project.language}`  ",
        "> **Hướng dẫn dùng:** Dán trực tiếp từng cảnh vào **Google Flow / Kling / Veo** (giữ nguyên khối Character Lock & Style Lock để không bị lệch nhân vật), sau đó ghép với file âm thanh `master_audio.m4a` đã trộn sẵn 3 lớp từ `stickman_video_bot`.",
        "",
        "## Khối Khóa Nhân Vật & Phong Cách Dùng Chung (Frozen Contract)",
        f"- **Character Lock:** {char_block}",
        f"- **Style Lock:** {style_block}",
        "",
        "## Danh sách Prompt Từng Cảnh (Shot-by-Shot)",
        "",
    ]
    for shot in project.shots:
        lines.append(f"### Shot {shot.shot_id:02d} — `{shot.role.upper()}` ({shot.headline} · ~{shot.duration_hint:.1f}s)")
        lines.append(f"- **Lời thoại (VO):** *\"{shot.narration}\"*")
        lines.append(f"- **SFX gợi ý:** `{shot.sfx}` · **Pose:** `{shot.pose}` · **Camera:** `{shot.camera_motion}`")
        lines.append("```text")
        lines.append(shot.model_a_prompt)
        lines.append("```")
        lines.append("")
    return "\n".join(lines).strip() + "\n"


def export_publishing_kit(project: StickmanProject) -> str:
    """Export Thumbnail & Publishing Kit (5 YouTube title variants, description, hashtags, pinned comment)."""
    lines: list[str] = [
        f"# Thumbnail & Publishing Kit — `{project.slug}`",
        "",
        f"- **Phong cách:** `{project.style_id}` · **Tỷ lệ:** `{project.ratio}` · **Giọng đọc:** `{project.voice}` (`{project.rate}`)",
        f"- **Thumbnail Headline (2–3 từ Trắng/Vàng):** `{project.thumbnail_headline}` · Subline: `{project.thumbnail_subline}`",
        "",
        "## 5 Biến thể Tiêu đề YouTube / TikTok (Đa Góc Tâm Lý)",
    ]
    for idx, t in enumerate(project.title_variants, start=1):
        lines.append(f"{idx}. {t}")
    lines.extend(
        [
            "",
            "## Mô tả & Hashtags Sạch (Sẵn sàng copy đăng)",
            "```text",
            project.description,
            "```",
            "",
            "## Bình luận Ghim Kéo Tương tác & Phần 2",
            "```text",
            project.pinned_comment,
            "```",
            "",
        ]
    )
    return "\n".join(lines).strip() + "\n"
