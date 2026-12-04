"""Generate and strictly audit the 50-episode Mit Family script bank (Ep02-Ep51).

Standalone staging generator for Bot_ai_daily_life_studio.
Output: D:/Project/AI_video_tiktok/output/mit_family_videos/staging_batch_50/
"""
from __future__ import annotations

import json
from pathlib import Path
import re
from typing import Any

STAGING_DIR = Path(r"D:\Project\AI_video_tiktok\output\mit_family_videos\staging_batch_50")

# Exact locked DNA matching the 4 reference images in Flow & family_cast_dna/
DNA = {
    "mit": (
        "Bé Mít (3-year-old Vietnamese toddler girl matching reference photo 02_be_mit_dna.jpg: "
        "chubby rosy cheeks, big bright expressive dark eyes, neat dark hair with tiny cream bow clip on right side, "
        "wearing cream floral ruffle-collar blouse and beige corduroy pinafore dress, NO glasses)"
    ),
    "trung": (
        "Ba Trung (32-year-old handsome Vietnamese father matching reference photo 03_ba_trung_dna.jpg: "
        "neat short dark side-part hair, clean-shaven warm gentle face, NO glasses, "
        "wearing beige knit long-sleeve polo shirt and cream trousers)"
    ),
    "linh": (
        "Mẹ Linh (28-year-old pretty Vietnamese mother matching reference photo 01_me_linh_dna.jpg: "
        "long dark wavy hair, warm radiant smile, wearing pastel yellow floral lace short-sleeve top and white pleated skirt)"
    ),
    "bap": (
        "Bé Bắp (cute chubby Vietnamese baby boy matching reference photo 04_be_bap_dna.jpg: "
        "round rosy cheeks, soft cream-peach bunny-ear knit beanie and bunny romper, held safely or sitting safely on cushioned mat)"
    ),
    "setting": (
        "Bright warm modern Vietnamese apartment living room matching the reference photos: "
        "soft cream plaster walls (#F5EDE2), sheer white curtains with soft natural daylight, beige sofa with checkered cushion, "
        "warm wooden coffee table and bookshelf, candid static 35mm smartphone-on-tripod vertical 9:16 framing, "
        "natural shallow depth of field, photorealistic lifelike motion, ZERO text, ZERO subtitles, ZERO watermarks, ZERO banners."
    ),
}

BANNED_SAFETY_TERMS = [
    "trèo", "tủ cao", "bếp ga", "nồi nóng", "dao", "cây kéo", "dao kéo", "ổ điện", "nước sôi", "ban công cao",
    "climb", "stove", "knife", "scissors", "outlet", "boiling",
]

BANNED_HASHTAGS = {
    "#viral", "#virals", "#viralvideos", "#xuhuong", "#fyp", "#foryou", "#foryoupage", "#trending",
}

EXISTING_TOPICS = [
    "bóc cam khăn giấy đỏ",
    "ai được ba bế",
    "trận chiến ru em bắp",
    "tác phẩm của mít",
    "em bắp hắt hơi thần chưởng",
    "chiếc tất màu cam mất tích",
]

# 50 completely unique episodes (Ep02..Ep51) rotating D1 (13), D2 (13), D3 (12), D4 (12)
# Every single episode:
# - Has Bé Mít visible face-on at 0.0s
# - Has a bright contrasting color-anchor prop at 0.0s
# - Fits cleanly in 1 static camera shot (8-10s)
# - Has 2-3 short, crystal-clear Vietnamese dialogue lines (<= 8 words/line)
# - 100% toddler-safe, zero burnt-in text, teasing non-spoiler caption (3-7 words)
RAW_EPISODES: list[dict[str, Any]] = [
    # ==================== BATCH 1 (Ep02 - Ep11) ====================
    {
        "ep": 2,
        "slug": "sao_con_khong_co_sao",
        "blueprint": "D2",
        "title": "Ủa sao con không có?",
        "caption": "Ủa sao con không có ta 🥺",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright gold star sticker on Mẹ Linh's cheek + sheet of gold stars in Ba Trung's hand",
        "hook_0_3s": "At 0.0s on the living room rug, Ba Trung has just stuck a shiny bright gold star sticker onto Mẹ Linh's cheek while smiling; Bé Mít sits right next to them wide-eyed touching her own bare cheeks.",
        "dialogue": [
            {"speaker": "Bé Mít", "voice": "cute 3-year-old Vietnamese girl voice", "line": "Ủa sao má con không có sao?"},
            {"speaker": "Ba Trung", "voice": "warm amused Vietnamese father voice", "line": "Mẹ ngoan nên Ba thưởng trước nha!"},
            {"speaker": "Bé Mít", "voice": "pouting adorable Vietnamese toddler voice", "line": "Con ngoan gấp đôi, dán hai cái!"},
        ],
        "action_arc": (
            "0-3s: Bé Mít stares at the shiny gold star on Mẹ Linh's cheek, touches both her own cheeks confused and asks her first line. "
            "3-6.5s: Ba Trung grins playfully holding the gold sticker sheet and replies warmly while Mẹ Linh giggles softly. "
            "6.5-10s: Bé Mít puffs her cheeks, holds up two tiny fingers leaning her face close to Ba Trung for her punchline; Ba Trung laughs and sticks two gold stars on both of her cheeks."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot inside the warm cream living room. Foreground on the textured rug: Ba Trung sitting left holding a sheet of shiny gold star stickers, "
            "Mẹ Linh sitting slightly behind center-right smiling proudly with one bright gold star sticker on her cheek, "
            "and Bé Mít right in foreground center-right looking wide-eyed at Mẹ Linh's cheek while touching her own chubby cheek with both tiny hands."
        ),
    },
    {
        "ep": 3,
        "slug": "ba_chon_le_di_trung_oi",
        "blueprint": "D3",
        "title": "Trung ơi xử dùm em!",
        "caption": "Ba chọn lẹ đi ba ơi 😂",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright red throw pillow tugged between Mẹ Linh and Bé Mít + TV remote",
        "hook_0_3s": "At 0.0s on the beige sofa, Mẹ Linh and Bé Mít are playfully tugging opposite corners of a bright crimson red TV cushion/remote while both call out to Ba Trung standing in the doorway.",
        "dialogue": [
            {"speaker": "Mẹ Linh", "voice": "playful pleading Vietnamese mother voice", "line": "Trung ơi, Mít giành tivi của em!"},
            {"speaker": "Bé Mít", "voice": "dramatic cute Vietnamese toddler voice", "line": "Ba chọn con hay chọn Mẹ?"},
            {"speaker": "Ba Trung", "voice": "deadpan panicked Vietnamese father voice", "line": "Thôi Ba đi đổ rác nha!"},
        ],
        "action_arc": (
            "0-3.5s: Mẹ Linh and Bé Mít sit on the beige sofa playfully tugging opposite ends of a bright red pillow and black TV remote; Mẹ Linh calls out to Ba Trung. "
            "3.5-6.5s: Both freeze and snap their heads toward Ba Trung with fierce dramatic stares as Bé Mít demands who he chooses. "
            "6.5-10s: Ba Trung gulps nervously in the doorway, says his escape line, and smoothly turns 180 degrees walking straight back out while Mẹ Linh and Bé Mít burst out laughing."
        ),
        "keyframe_scene": (
            "Static medium-wide 9:16 shot of the bright cream living room. Foreground on the beige sofa: Mẹ Linh (left) and Bé Mít (center) "
            "playfully tugging opposite sides of a vivid red cushion and black TV remote while turning toward the right side where Ba Trung stands frozen mid-step near the wooden doorway looking shocked."
        ),
    },
    {
        "ep": 4,
        "slug": "tuong_ba_chup_hinh",
        "blueprint": "D1",
        "title": "Tưởng Ba chụp hình",
        "caption": "Hiểu ý ba ghê luôn á 🤣",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright blue kids bicycle toy + shiny red plastic wrench held by Bé Mít",
        "hook_0_3s": "At 0.0s on the living room rug, Ba Trung kneels tightening a bright blue toddler tricycle wheel and holds up two fingers in a V gesture asking for the red wrench, while Bé Mít thinks it's a peace-sign photo pose!",
        "dialogue": [
            {"speaker": "Ba Trung", "voice": "focused warm Vietnamese father voice", "line": "Mít ơi, đưa Ba cây cờ-lê đỏ!"},
            {"speaker": "Bé Mít", "voice": "cheerful giggling Vietnamese toddler voice", "line": "Hi hi, chụp hình đẹp nè Ba!"},
            {"speaker": "Mẹ Linh", "voice": "laughing Vietnamese mother voice from sofa", "line": "Trời ơi, hai cha con tấu hài!"},
        ],
        "action_arc": (
            "0-3s: Kneeling beside a bright blue toddler tricycle on the rug, Ba Trung holds up two fingers toward Bé Mít asking for the bright red toy wrench she holds. "
            "3-6.5s: Bé Mít ignores the wrench, beams joyfully, tilts her head and flashes a big V peace sign right in front of Ba Trung's face saying her line. "
            "6.5-10s: Ba Trung blinks bewildered looking at her peace sign, then opens his palm; Mẹ Linh sitting on the beige sofa behind bursts out laughing clapping her hands."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot of the sunlit cream living room. Foreground on the rug: Ba Trung kneeling left next to a bright blue toddler tricycle holding up two fingers; "
            "Bé Mít standing center-right holding a bright red toy wrench in one hand while flashing a joyful V peace sign with the other; "
            "Mẹ Linh sitting on the beige sofa in the background already cracking up."
        ),
    },
    {
        "ep": 5,
        "slug": "doi_mieng_dau_tay_to",
        "blueprint": "D4",
        "title": "Lém lỉnh đổi dâu tây",
        "caption": "Lém lỉnh hết phần thiên hạ 🍓",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Plate of huge glossy bright red strawberries on the wooden coffee table",
        "hook_0_3s": "At 0.0s at the low wooden table with two small bowls of bright red strawberries, Mẹ Linh briefly looks aside pouring water while Bé Mít sneakily swaps Mẹ's biggest red strawberry into her own bowl.",
        "dialogue": [
            {"speaker": "Mẹ Linh", "voice": "playfully suspicious Vietnamese mother voice", "line": "Ủa, trái dâu bự của Mẹ đâu?"},
            {"speaker": "Bé Mít", "voice": "innocent cheeky Vietnamese toddler voice", "line": "Nó tự nhảy qua chén con á!"},
        ],
        "action_arc": (
            "0-3.5s: At the low wooden table with vivid red strawberries in white bowls, Bé Mít mischievously swaps the biggest strawberry into her bowl just as Mẹ Linh turns back and notices. "
            "3.5-6.5s: Mẹ Linh leans in with playful mock shock asking where her big strawberry went; Ba Trung seated on the sofa behind hides a grin behind his hand. "
            "6.5-10s: Bé Mít puts both index fingers together shyly (👉👈), tilts her head blinking innocently delivering her cheeky excuse; Mẹ Linh and Ba Trung crack up laughing."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot of the cream living room. Foreground at the low wooden table: white bowls filled with vivid glossy red strawberries; "
            "Bé Mít sitting center-left mid-sneaky swap holding a giant bright red strawberry with sparkling mischievous eyes; "
            "Mẹ Linh sitting right turning her head back in playful surprise; Ba Trung sitting on the beige sofa behind trying not to laugh."
        ),
    },
    {
        "ep": 6,
        "slug": "thu_tuc_di_lam_thieu_nguoi",
        "blueprint": "D2",
        "title": "Thủ tục đi làm thiếu Mít",
        "caption": "Thiếu một người rồi ba ơi 😤",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright yellow toddler backpack + Ba Trung's navy leather briefcase near the front door",
        "hook_0_3s": "At 0.0s by the warm wooden apartment entryway, Ba Trung holds his navy briefcase and waves goodbye giving Mẹ Linh a warm shoulder hug while Bé Mít wearing a bright yellow mini backpack crosses her arms blocking the front door.",
        "dialogue": [
            {"speaker": "Bé Mít", "voice": "bossy cute Vietnamese toddler voice", "line": "Đứng lại! Chưa ôm con mà đi?"},
            {"speaker": "Ba Trung", "voice": "sheepish loving Vietnamese father voice", "line": "Ba xin lỗi cục vàng của Ba!"},
            {"speaker": "Mẹ Linh", "voice": "warm amused Vietnamese mother voice", "line": "Quên công chúa là tới công chuyện!"},
        ],
        "action_arc": (
            "0-3.5s: Near the bright cream apartment door, Ba Trung turns to leave after giving Mẹ Linh a warm goodbye hug, but Bé Mít in a vivid yellow backpack plants herself right in front of the door with arms spread wide demanding her goodbye hug. "
            "3.5-6.5s: Ba Trung freezes smiling guiltily, kneels down apologizing warmly and gives Bé Mít a big cheerful hug and high-five. "
            "6.5-10s: Bé Mít beams happily giving Ba Trung a bright thumbs-up and waving bye while Mẹ Linh laughs warmly behind them."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot inside the bright warm cream apartment entryway. Foreground right: Bé Mít wearing a bright yellow mini backpack standing with both arms stretched wide blocking the wooden front door, pouting adorably. "
            "Center-left: Ba Trung holding a navy briefcase turning in surprised amusement; Mẹ Linh standing beside him smiling brightly."
        ),
    },
    {
        "ep": 7,
        "slug": "keo_mut_hong_khi_om_do",
        "blueprint": "D1",
        "title": "Cứu trợ kẹo mút hồng",
        "caption": "Đang nhờ mở cửa mà trời ơi 🍭",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Giant bright pink swirl lollipop + laundry basket of pastel clothes",
        "hook_0_3s": "At 0.0s in the living room hallway, Ba Trung carries a big folded laundry basket high in his arms and extends two fingers gesturing to open the door, while Bé Mít happily sticks a bright pink lollipop right into his hand!",
        "dialogue": [
            {"speaker": "Ba Trung", "voice": "muffled playful Vietnamese father voice", "line": "Mít ơi, giúp Ba cái tay nào!"},
            {"speaker": "Bé Mít", "voice": "proud sweet Vietnamese toddler voice", "line": "Nè Ba, ăn kẹo cho có sức!"},
            {"speaker": "Mẹ Linh", "voice": "bursting laughter Vietnamese mother voice", "line": "Con gái thương Ba ghê chưa kìa!"},
        ],
        "action_arc": (
            "0-3.5s: Ba Trung balances a large laundry basket of pastel clothes, reaching two fingers sideways asking Bé Mít for help opening the room door. "
            "3.5-6.5s: Bé Mít beams proudly and places a bright pink swirl lollipop squarely between Ba Trung's outstretched fingers telling him to eat it for strength. "
            "6.5-10s: Ba Trung peeks around the laundry pile blinking at the pink lollipop in disbelief as Mẹ Linh steps into the background hallway doubled over laughing."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot of the sunlit cream apartment hallway opening into the living room. Left: Ba Trung holding a tall basket of folded pastel laundry peeking sideways with one hand reaching out. "
            "Center-right: Bé Mít beaming proudly placing a bright pink swirl lollipop into Ba Trung's fingers. Background: Mẹ Linh standing near the sofa smiling and starting to laugh."
        ),
    },
    {
        "ep": 8,
        "slug": "mieng_ga_ran_cuoi_cung",
        "blueprint": "D3",
        "title": "Miếng gà rán cuối cùng",
        "caption": "Ai thắng trận này đây ta 🍗",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Single golden crispy fried chicken drumstick on a bright turquoise ceramic plate",
        "hook_0_3s": "At 0.0s at the bright wooden dining table, a turquoise plate holds just ONE golden crispy chicken drumstick; Mẹ Linh's chopsticks and Bé Mít's small child fork clamp onto it simultaneously in a comic standoff!",
        "dialogue": [
            {"speaker": "Bé Mít", "voice": "determined cute Vietnamese toddler voice", "line": "Miếng này của con, Ba xử đi!"},
            {"speaker": "Mẹ Linh", "voice": "playfully firm Vietnamese mother voice", "line": "Anh Trung, nhường vợ hay nhường con?"},
            {"speaker": "Ba Trung", "voice": "cheeky triumphant Vietnamese father voice", "line": "Để Ba ăn giùm cho công bằng!"},
        ],
        "action_arc": (
            "0-3.5s: On the bright table, Mẹ Linh's chopsticks and Bé Mít's small plastic toddler fork both grip the last golden fried chicken piece on a turquoise plate; Bé Mít appeals to Ba Trung. "
            "3.5-6.5s: Mẹ Linh looks intensely at Ba Trung sitting between them asking who he sides with. "
            "6.5-10s: Ba Trung smoothly reaches in with his own chopsticks, snatches the drumstick into his own mouth with a huge grin, while both Mẹ Linh and Bé Mít gasp wide-eyed then laugh!"
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot at the warm wooden dining table in the cream apartment. Center table: a vivid turquoise plate with one golden crispy fried chicken piece gripped simultaneously by Mẹ Linh's chopsticks (left) and Bé Mít's toddler fork (right). "
            "Ba Trung sits center-back between them looking wide-eyed at both intense faces."
        ),
    },
    {
        "ep": 9,
        "slug": "giau_dep_ba_di_da_banh",
        "blueprint": "D4",
        "title": "Kế giấu dép của chị đại",
        "caption": "Tối nay khỏi đi đá banh nha 👟",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright neon-orange sports sneaker hidden behind Bé Mít's back",
        "hook_0_3s": "At 0.0s in the sunlit living room, Ba Trung stands confused wearing only ONE bright orange sneaker looking around the floor while Bé Mít stands right beside him holding the matching bright orange sneaker visibly behind her back!",
        "dialogue": [
            {"speaker": "Ba Trung", "voice": "puzzled amused Vietnamese father voice", "line": "Mít ơi, thấy chiếc giày Ba đâu không?"},
            {"speaker": "Bé Mít", "voice": "innocent giggling Vietnamese toddler voice", "line": "Con hông biết, Ba ở nhà chơi đi!"},
        ],
        "action_arc": (
            "0-3.5s: Ba Trung lifts one foot wearing only one vivid neon-orange sneaker, scratching his head asking Bé Mít where the other shoe is; the camera clearly shows Bé Mít hiding the bright orange shoe behind her back. "
            "3.5-7s: Bé Mít shakes her head fast with huge innocent eyes delivering her cheeky line while Mẹ Linh on the sofa behind silently gives Bé Mít a thumbs-up hiding her laugh. "
            "7-10s: Bé Mít accidentally shifts revealing the bright orange sneaker toe; Ba Trung catches her smiling wide and claps his hands laughing warmly."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot in the warm cream living room. Left: Ba Trung wearing one bright orange sneaker and one sock looking puzzled around the rug. "
            "Center-right: Bé Mít standing with hands tightly behind her back where the matching bright neon-orange sneaker peeks out clearly, grinning innocently. "
            "Background sofa: Mẹ Linh smiling mischievously giving a subtle thumbs-up."
        ),
    },
    {
        "ep": 10,
        "slug": "hon_em_bap_quen_chi_mit",
        "blueprint": "D2",
        "title": "Thương em Bắp quên chị Mít",
        "caption": "Chị đại đang nhìn chằm chằm kìa 👀",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh", "bap"],
        "prop_color_anchor": "Bright mint-green baby rattle held by Ba Trung + Bé Bắp's peach bunny beanie",
        "hook_0_3s": "At 0.0s on the beige living room sofa, Mẹ Linh cradles smiling baby Bé Bắp while Ba Trung shakes a bright mint-green rattle cheering for Bé Bắp, and Bé Mít stands right in front with hands on hips staring intensely!",
        "dialogue": [
            {"speaker": "Bé Mít", "voice": "jealous adorable Vietnamese toddler voice", "line": "Ba Mẹ quên chị Mít rồi hả?"},
            {"speaker": "Mẹ Linh", "voice": "tender amused Vietnamese mother voice", "line": "Đâu có, chị Mít là số một mà!"},
            {"speaker": "Bé Mít", "voice": "melting happy Vietnamese toddler voice", "line": "Vậy ôm chị Mít trước đi!"},
        ],
        "action_arc": (
            "0-3.5s: On the sofa, Mẹ Linh holds baby Bé Bắp securely while Ba Trung playfully shakes a bright mint-green rattle cheering for Bé Bắp; Bé Mít stands in foreground hands on hips pouting and asks her first line. "
            "3.5-6.5s: Mẹ Linh looks up warmly reassuring her while Ba Trung grins opening his arm for Bé Mít. "
            "6.5-10s: Bé Mít instantly smiles, runs into Ba Trung's warm side hug saying her last line, and waves sweetly at smiling baby Bé Bắp."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot of the bright cream living room sofa. Center-back on sofa: Mẹ Linh safely cradling smiling baby Bé Bắp in his peach bunny beanie, with Ba Trung leaning close holding a bright mint-green rattle. "
            "Foreground left-center: Bé Mít standing with hands on hips pouting adorably directly toward them."
        ),
    },
    {
        "ep": 11,
        "slug": "dat_ma_len_tay_ba_cho_khan",
        "blueprint": "D1",
        "title": "Đòi khăn mà nhận má bánh bao",
        "caption": "Đưa cái khăn mà lạ lắm luôn 🥰",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright sky-blue cotton face towel held by Bé Mít + small spray bottle for plants",
        "hook_0_3s": "At 0.0s beside an indoor potted plant in the sunlit living room, Ba Trung has wet hands after misting leaves and extends an open palm asking Bé Mít for the bright sky-blue towel, and Bé Mít sweetly rests her chubby cheek right into his palm!",
        "dialogue": [
            {"speaker": "Ba Trung", "voice": "gentle surprised Vietnamese father voice", "line": "Mít ơi, cho Ba xin cái khăn xanh!"},
            {"speaker": "Bé Mít", "voice": "sweet melting Vietnamese toddler voice", "line": "Nè, má con mềm hơn khăn nè!"},
            {"speaker": "Mẹ Linh", "voice": "delighted laughing Vietnamese mother voice", "line": "Tan chảy luôn rồi Ba Trung ơi!"},
        ],
        "action_arc": (
            "0-3.5s: Beside a leafy potted plant in the sunlit cream room, Ba Trung holds out his open palm asking for the bright sky-blue towel draped over Bé Mít's arm. "
            "3.5-6.5s: Instead of handing the towel, Bé Mít closes her eyes happily and snuggles her rosy chubby cheek directly onto Ba Trung's open palm saying her sweet line. "
            "6.5-10s: Ba Trung freezes completely melted into a giant tender grin while Mẹ Linh on the sofa behind clasps her hands laughing warmly."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot in the bright cream living room near a potted green plant. Left: Ba Trung kneeling with a green misting bottle nearby, extending his open palm. "
            "Center: Bé Mít with a bright sky-blue towel over her left arm sweetly leaning her chubby rosy cheek right into Ba Trung's open hand with happy closed eyes. "
            "Background: Mẹ Linh on the beige sofa beaming warmly."
        ),
    },

    # ==================== BATCH 2 (Ep12 - Ep21) ====================
    {
        "ep": 12,
        "slug": "giay_khai_sinh_hay_ket_hon",
        "blueprint": "D3",
        "title": "Tối nay ăn phở hay bún bò?",
        "caption": "Câu hỏi khó nhất trong nhà 😅",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh", "bap"],
        "prop_color_anchor": "Bright pink menu card held by Bé Mít vs bright green menu card held by Mẹ Linh",
        "hook_0_3s": "At 0.0s on the living room sofa, Mẹ Linh holds up a bright green menu flyer and Bé Mít holds up a bright pink menu flyer right in front of Ba Trung's face forcing him to pick dinner!",
        "dialogue": [
            {"speaker": "Mẹ Linh", "voice": "playful teasing Vietnamese mother voice", "line": "Tối nay ăn bún bò hay gà rán?"},
            {"speaker": "Bé Mít", "voice": "hopeful cute Vietnamese toddler voice", "line": "Ba thương con thì chọn gà rán!"},
            {"speaker": "Ba Trung", "voice": "clever joking Vietnamese father voice", "line": "Hỏi em Bắp đi, em Bắp quyết!"},
        ],
        "action_arc": (
            "0-3.5s: Seated on the sofa, Mẹ Linh waves a bright green card and Bé Mít waves a bright pink card beside Ba Trung's face asking him to choose dinner. "
            "3.5-6.5s: Bé Mít puts on giant puppy eyes clutching Ba Trung's sleeve making her cute plea. "
            "6.5-10s: Ba Trung playfully turns to baby Bé Bắp sitting safely on Mẹ Linh's lap, shifts the vote to Bé Bắp, and everyone breaks into bright laughter."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot on the beige sofa in the warm cream living room. Left: Mẹ Linh holding a bright green flyer with baby Bé Bắp sitting safely on her lap. "
            "Center: Ba Trung caught in the middle looking torn and amused. Right: Bé Mít holding up a bright pink flyer giving huge puppy-dog eyes to Ba Trung."
        ),
    },
    {
        "ep": 13,
        "slug": "vay_dep_nhat_nha",
        "blueprint": "D4",
        "title": "Ai mặc đẹp nhất nhà?",
        "caption": "Chị Mít không chịu thua đâu nha 👗",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright coral ribbon bow held up by Mẹ Linh + Bé Mít twirling her pinafore skirt",
        "hook_0_3s": "At 0.0s in the sunlit living room, Ba Trung compliments Mẹ Linh holding a bright coral ribbon hairband, and Bé Mít immediately jumps right in front of Mẹ Linh twirling her dress dramatically!",
        "dialogue": [
            {"speaker": "Ba Trung", "voice": "sweet complimentary Vietnamese father voice", "line": "Hôm nay Mẹ Linh mặc đẹp quá trời!"},
            {"speaker": "Bé Mít", "voice": "sassy adorable Vietnamese toddler voice", "line": "Xê ra, con xoay váy đẹp hơn nè!"},
            {"speaker": "Mẹ Linh", "voice": "playful laughing Vietnamese mother voice", "line": "Thôi thua luôn công chúa nhỏ!"},
        ],
        "action_arc": (
            "0-3.5s: Ba Trung smiles praising Mẹ Linh who adjusts a bright coral ribbon; Bé Mít steps boldly into center foreground holding out the hem of her corduroy dress. "
            "3.5-6.5s: Bé Mít spins a cute full twirl, poses with one hand on hip declaring she looks prettier. "
            "6.5-10s: Mẹ Linh bursts out laughing crouching down to hug Bé Mít warmly as Ba Trung claps cheering for both."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot in the bright cream living room. Foreground center: Bé Mít playfully holding out the sides of her beige pinafore skirt mid-twirl with a confident cheeky smile. "
            "Slightly behind left: Ba Trung smiling admiringly; behind right: Mẹ Linh holding a bright coral ribbon looking playfully stunned."
        ),
    },
    {
        "ep": 14,
        "slug": "tra_sua_cua_ba_bi_uong_ke",
        "blueprint": "D4",
        "title": "Ly trà sữa vơi một nửa",
        "caption": "Ủa sao còn có nửa ly vậy ta 🧋",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Tall clear cup of milk tea with bright yellow lid & thick orange straw on the wooden table",
        "hook_0_3s": "At 0.0s at the wooden coffee table, Ba Trung picks up his tall cup of milk tea with bright yellow lid now half-empty while Bé Mít sits right beside it with a tiny milk-foam smudge near her smile trying to look totally innocent.",
        "dialogue": [
            {"speaker": "Ba Trung", "voice": "mock shocked Vietnamese father voice", "line": "Ủa, ai uống hết nửa ly của Ba?"},
            {"speaker": "Bé Mít", "voice": "cheeky innocent Vietnamese toddler voice", "line": "Con chỉ uống thử coi có ngọt không!"},
            {"speaker": "Mẹ Linh", "voice": "giggling Vietnamese mother voice", "line": "Uống thử hết nửa ly luôn đó hả?"},
        ],
        "action_arc": (
            "0-3.5s: Ba Trung lifts the half-empty milk tea cup with bright yellow lid and orange straw looking playfully shocked at Bé Mít sitting next to it. "
            "3.5-6.5s: Bé Mít wipes her mouth subtly, puts two index fingers together (👉👈) and gives her innocent taste-test excuse. "
            "6.5-10s: Mẹ Linh on the sofa behind cracks up calling her out as Bé Mít giggles covering her mouth."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot in the sunlit cream living room. Foreground at the low wooden table: Ba Trung holding up a half-full clear milk tea cup with bright yellow lid and thick orange straw looking mock-shocked. "
            "Right beside him: Bé Mít sitting innocently hiding a cheeky smile; Mẹ Linh sitting on the beige sofa behind laughing."
        ),
    },
    {
        "ep": 15,
        "slug": "hai_chi_em_doc_sach_cho_em",
        "blueprint": "D4",
        "title": "Chị Mít kể chuyện ru em Bắp",
        "caption": "Kể chuyện kiểu chị đại nhà Mít 📖",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "linh", "bap"],
        "prop_color_anchor": "Bright yellow-and-red picture storybook held upside-down by Bé Mít",
        "hook_0_3s": "At 0.0s on the soft cushioned living room rug, Bé Mít holds a colorful bright red-and-yellow storybook UPSIDE DOWN solemnly reading to baby Bé Bắp safely held in Mẹ Linh's lap!",
        "dialogue": [
            {"speaker": "Bé Mít", "voice": "serious cute Vietnamese toddler voice", "line": "Em Bắp nghe chị kể chuyện thỏ nè!"},
            {"speaker": "Mẹ Linh", "voice": "stifling laughter Vietnamese mother voice", "line": "Mít ơi, sách cầm ngược rồi con ơi!"},
            {"speaker": "Bé Mít", "voice": "quick-witted funny Vietnamese toddler voice", "line": "Con cho bạn thỏ tập thể dục á!"},
        ],
        "action_arc": (
            "0-3.5s: Sitting on the cozy rug, Bé Mít holds a bright red-and-yellow animal picture book upside down pointing dramatically at the pages for baby Bé Bắp sitting in Mẹ Linh's lap. "
            "3.5-6.5s: Mẹ Linh leans down smiling gently pointing out that the book is upside down while Bé Bắp giggles kicking his feet. "
            "6.5-10s: Bé Mít doesn't miss a beat, delivers her hilarious comeback proudly, making Mẹ Linh burst out laughing."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot on the cozy living room rug. Foreground left: Bé Mít sitting cross-legged seriously holding a vivid red-and-yellow children's picture book upside down while pointing at the bunny illustration. "
            "Right: Mẹ Linh sitting on the rug safely cradling smiling baby Bé Bắp in his bunny beanie, covering her mouth amused."
        ),
    },
    {
        "ep": 16,
        "slug": "goi_ba_mua_kem_dau",
        "blueprint": "D2",
        "title": "Thương lượng mua kem dâu",
        "caption": "Trả giá kiểu này ai chịu nổi 🍦",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Cute pink toy wallet & bright strawberry-pink toy coin held out by Bé Mít",
        "hook_0_3s": "At 0.0s on the living room sofa, Bé Mít stands in front of Ba Trung solemnly handing him a bright pink plastic toy coin from her tiny pink purse trying to buy strawberry ice cream!",
        "dialogue": [
            {"speaker": "Bé Mít", "voice": "businesslike cute Vietnamese toddler voice", "line": "Nè Ba, con trả tiền mua kem dâu!"},
            {"speaker": "Ba Trung", "voice": "amused warm Vietnamese father voice", "line": "Ủa, đồng xu nhựa mà mua được hả?"},
            {"speaker": "Bé Mít", "voice": "sweet persuasive Vietnamese toddler voice", "line": "Thêm hai cái ôm nữa chịu hông?"},
        ],
        "action_arc": (
            "0-3.5s: Bé Mít opens a bright pink toddler purse and seriously places a big pink toy coin into Ba Trung's hand asking for strawberry ice cream. "
            "3.5-6.5s: Ba Trung holds up the plastic coin raising an eyebrow playfully; Mẹ Linh watches from the other end of the sofa amused. "
            "6.5-10s: Bé Mít tilts her head sweetly offering two big hugs as extra payment; Ba Trung melts immediately nodding yes while Mẹ Linh laughs."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot in the cream living room. Foreground center: Bé Mít holding a bright pink toddler coin purse placing a shiny pink plastic toy coin into Ba Trung's hand. "
            "Left on sofa: Ba Trung smiling warmly inspecting the toy coin; right on sofa: Mẹ Linh watching with an amused smile."
        ),
    },
    {
        "ep": 17,
        "slug": "xin_bong_bay_do_hieu_nham_om",
        "blueprint": "D1",
        "title": "Xin quả bóng lại được cái ôm",
        "caption": "Nhờ lấy đồ mà ngọt xỉu luôn 🎈",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright red inflated balloon resting right beside Bé Mít",
        "hook_0_3s": "At 0.0s on the living room rug, Ba Trung sits wrapping a gift box and opens both arms wide signaling 'bring me that big red balloon', and Bé Mít drops the balloon and runs straight into a giant hug!",
        "dialogue": [
            {"speaker": "Ba Trung", "voice": "warm playful Vietnamese father voice", "line": "Mít ơi, đưa Ba trái bóng đỏ kia!"},
            {"speaker": "Bé Mít", "voice": "joyful giggling Vietnamese toddler voice", "line": "Hí hí, ôm Ba một cái nè!"},
            {"speaker": "Mẹ Linh", "voice": "warm laughing Vietnamese mother voice", "line": "Thôi khỏi gói quà luôn nha Ba!"},
        ],
        "action_arc": (
            "0-3.5s: Kneeling beside a wrapped gift box, Ba Trung opens both arms wide gesturing toward the bright red balloon next to Bé Mít while asking for it. "
            "3.5-6.5s: Bé Mít lights up thinking he wants a hug, leaves the bright red balloon bouncing on the rug, and dives straight into Ba Trung's arms giggling. "
            "6.5-10s: Ba Trung laughs wholeheartedly hugging her tight while Mẹ Linh on the sofa behind cracks up laughing."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot in the sunlit cream living room. Left on the rug: Ba Trung kneeling beside a gift box with both arms wide open smiling. "
            "Center: Bé Mít running joyfully straight toward Ba Trung's open arms while a vivid bright red balloon sits bouncing right behind her on the rug. "
            "Background sofa: Mẹ Linh laughing warmly."
        ),
    },
    {
        "ep": 18,
        "slug": "ba_vo_tay_goi_me_bi_chan",
        "blueprint": "D2",
        "title": "Ba nắm tay Mẹ không nắm tay Mít",
        "caption": "Ủa tay con để đâu ba ơi 🥺",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright red heart-shaped silicone bracelet on Bé Mít's wrist",
        "hook_0_3s": "At 0.0s on the beige sofa, Ba Trung and Mẹ Linh sit cozy holding hands smiling; Bé Mít squeezes right between their joined hands lifting her tiny hand wearing a bright red heart bracelet!",
        "dialogue": [
            {"speaker": "Bé Mít", "voice": "cute dramatic Vietnamese toddler voice", "line": "Ủa, sao Ba nắm tay Mẹ hoài vậy?"},
            {"speaker": "Ba Trung", "voice": "teasing affectionate Vietnamese father voice", "line": "Tại Mẹ là vợ yêu của Ba mà!"},
            {"speaker": "Bé Mít", "voice": "adorable pouting Vietnamese toddler voice", "line": "Còn con là bình rượu mơ đó nha!"},
        ],
        "action_arc": (
            "0-3.5s: Ba Trung and Mẹ Linh sit holding hands on the beige sofa; Bé Mít pops up right in front of their joined hands displaying her bright red heart bracelet and asks her first line. "
            "3.5-6.5s: Ba Trung grins teasingly while Mẹ Linh laughs affectionately. "
            "6.5-10s: Bé Mít wiggles right between them placing her small hand on top of theirs declaring she's his 'bình rượu mơ'; both parents laugh and wrap her in a warm happy family hug."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot of the beige sofa in the warm cream living room. Left and right on sofa: Ba Trung and Mẹ Linh holding hands smiling warmly. "
            "Foreground center: Bé Mít squeezing between their hands looking up with wide cute pouting eyes, lifting her little hand wearing a bright red heart bracelet."
        ),
    },
    {
        "ep": 19,
        "slug": "hai_me_con_gian_nhau_ai_dung",
        "blueprint": "D3",
        "title": "Mít không chịu đi ngủ trưa",
        "caption": "Câu này trả lời sai là ngủ sofa 😬",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright pastel-blue fluffy blanket + bright yellow plush duck held by Bé Mít",
        "hook_0_3s": "At 0.0s on the living room rug, Mẹ Linh holds a bright blue nap blanket trying to get Bé Mít to nap, while Bé Mít hugs a bright yellow plush duck tightly calling Ba Trung as judge!",
        "dialogue": [
            {"speaker": "Mẹ Linh", "voice": "playfully stern Vietnamese mother voice", "line": "Mít ngủ trưa ngay, anh Trung nói đi!"},
            {"speaker": "Bé Mít", "voice": "pleading cute Vietnamese toddler voice", "line": "Ba ơi cho con chơi thêm năm phút!"},
            {"speaker": "Ba Trung", "voice": "whispering funny Vietnamese father voice", "line": "Thôi Ba giả bộ ngủ trước đây!"},
        ],
        "action_arc": (
            "0-3.5s: Mẹ Linh holds out a bright sky-blue nap blanket pointing to the clock while Bé Mít clutches a vivid yellow plush duck firmly refusing naptime. "
            "3.5-6.5s: Both stare straight at Ba Trung sitting on the sofa edge waiting for his verdict. "
            "6.5-10s: Ba Trung immediately flops sideways onto the sofa cushion closing his eyes pretending to snore so he doesn't have to pick sides; Mẹ Linh and Bé Mít burst out laughing!"
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot in the cream living room. Left: Mẹ Linh standing with a bright sky-blue fluffy blanket looking sternly toward Ba Trung. "
            "Right foreground: Bé Mít hugging a bright yellow plush duck tightly looking pleadingly at Ba Trung. "
            "Center on beige sofa: Ba Trung frozen sweating humorously between their glares."
        ),
    },
    {
        "ep": 20,
        "slug": "tap_the_duc_cung_ba_hieu_nham",
        "blueprint": "D1",
        "title": "Tập thể dục hay chơi ú òa?",
        "caption": "Huấn luyện viên nhí khó đỡ quá 🤣",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright coral-pink yoga mat on the living room floor + bright green water bottle",
        "hook_0_3s": "At 0.0s on a bright coral-pink yoga mat in the living room, Ba Trung tries doing push-ups and reaches one hand out asking for his bright green water bottle, while Bé Mít thinks it's a clapping game and high-fives him loudly!",
        "dialogue": [
            {"speaker": "Ba Trung", "voice": "breathless laughing Vietnamese father voice", "line": "Mít ơi, đẩy chai nước xanh lại đây!"},
            {"speaker": "Bé Mít", "voice": "excited cheerful Vietnamese toddler voice", "line": "Dê! Vỗ tay khen Ba giỏi nè!"},
            {"speaker": "Mẹ Linh", "voice": "cracking up Vietnamese mother voice", "line": "Khát nước mà con bắt vỗ tay hoài!"},
        ],
        "action_arc": (
            "0-3.5s: Ba Trung pauses on a bright coral-pink yoga mat reaching one hand toward Bé Mít who sits right beside his bright green water bottle. "
            "3.5-6.5s: Bé Mít grins broadly and slaps his outstretched hand with an enthusiastic double high-five cheering him on instead of passing the bottle. "
            "6.5-10s: Ba Trung collapses smiling onto the mat laughing as Mẹ Linh on the sofa behind giggles pointing at them."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot in the sunlit cream living room. Foreground on a bright coral-pink yoga mat: Ba Trung propped on one arm reaching his right hand toward Bé Mít. "
            "Right beside him: Bé Mít sitting next to a bright green water bottle beaming as she high-fives Ba Trung's hand. "
            "Background sofa: Mẹ Linh laughing happily."
        ),
    },
    {
        "ep": 21,
        "slug": "ke_hoach_xin_tien_ba_cua_hai_me_con",
        "blueprint": "D4",
        "title": "Liên minh xin đi trà sữa",
        "caption": "Hai mẹ con bắt tay nhau là Ba thua 💸",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright red heart sunglasses worn by both Mẹ Linh and Bé Mít",
        "hook_0_3s": "At 0.0s in the living room, Mẹ Linh and Bé Mít stand side-by-side wearing matching bright red heart-shaped novelty sunglasses smiling cheerfully toward Ba Trung sitting on the sofa!",
        "dialogue": [
            {"speaker": "Bé Mít", "voice": "cheerful cute Vietnamese toddler voice", "line": "Ba ơi, dẫn hai mẹ con đi chơi!"},
            {"speaker": "Mẹ Linh", "voice": "playful happy Vietnamese mother voice", "line": "Chốt kèo đi uống trà sữa nha anh!"},
            {"speaker": "Ba Trung", "voice": "laughing cheerful Vietnamese father voice", "line": "Được luôn! Cả nhà đi liền nè!"},
        ],
        "action_arc": (
            "0-3.5s: Mẹ Linh kneels warmly beside Bé Mít—both wearing matching bright red heart novelty sunglasses—waving happily at Ba Trung as Bé Mít invites him out for weekend fun. "
            "3.5-6.5s: Mẹ Linh beams enthusiastically suggesting a family milk-tea outing together. "
            "6.5-10s: Ba Trung laughs happily giving a big cheerful thumbs-up ready to go, and Bé Mít cheers clapping her hands with Mẹ Linh."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot in the cream living room. Foreground center-right: Mẹ Linh kneeling next to Bé Mít, both wearing matching bright red heart-shaped sunglasses striking cute synchronized poses. "
            "Left on the beige sofa: Ba Trung raising both hands in amused surrender."
        ),
    },

    # ==================== BATCH 3 (Ep22 - Ep31) ====================
    {
        "ep": 22,
        "slug": "banh_kem_dau_tren_mui_ba",
        "blueprint": "D2",
        "title": "Chấm kem lên mũi Mẹ quên Mít",
        "caption": "Đừng có quên mũi của chị Mít nha 🎂",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "White whipped cream dab on Mẹ Linh's nose + small pastel strawberry cupcake with red berry",
        "hook_0_3s": "At 0.0s at the wooden table with a strawberry cupcake, Ba Trung playfully dabs white cream onto Mẹ Linh's nose making her laugh, while Bé Mít immediately leans her own nose right forward blinking expectantly!",
        "dialogue": [
            {"speaker": "Bé Mít", "voice": "earnest cute Vietnamese toddler voice", "line": "Ủa Ba, mũi con cũng trống nè!"},
            {"speaker": "Ba Trung", "voice": "laughing affectionate Vietnamese father voice", "line": "Đòi chấm kem luôn hả công chúa?"},
            {"speaker": "Bé Mít", "voice": "giggling joyful Vietnamese toddler voice", "line": "Chấm cục bự hơn của Mẹ nha!"},
        ],
        "action_arc": (
            "0-3.5s: On the wooden table sits a bright strawberry cupcake; Mẹ Linh laughs with a cute white cream dab on her nose while Bé Mít leans forward pointing at her own bare nose asking her first line. "
            "3.5-6.5s: Ba Trung laughs warmly dipping one clean fingertip into a tiny bit of cream. "
            "6.5-10s: Bé Mít grins requesting a bigger dab than Mẹ's; Ba Trung gently taps a cute dot of cream on Bé Mít's nose and she giggles cross-eyed looking at it!"
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot at the warm wooden table in the cream living room. Center table: a small strawberry cupcake topped with white whipped cream and a bright red strawberry. "
            "Left: Ba Trung smiling playfully; right: Mẹ Linh giggling with a cute white dot of cream on her nose; "
            "foreground center: Bé Mít leaning forward pointing at her own nose with eager wide eyes."
        ),
    },
    {
        "ep": 23,
        "slug": "hai_chi_em_tranh_goi_om_tho",
        "blueprint": "D3",
        "title": "Con thỏ bông của ai?",
        "caption": "Một con thỏ mà hai người giành 🐰",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Cute plush bunny wearing a bright red ribbon scarf tugged playfully on the sofa",
        "hook_0_3s": "At 0.0s on the living room sofa, Mẹ Linh and Bé Mít playfully hold opposite ears of a plush bunny with a bright red scarf asking Ba Trung who the bunny belongs to!",
        "dialogue": [
            {"speaker": "Bé Mít", "voice": "dramatic adorable Vietnamese toddler voice", "line": "Ba ơi, thỏ bông này của con mà!"},
            {"speaker": "Mẹ Linh", "voice": "teasing playful Vietnamese mother voice", "line": "Hồi xưa anh Trung tặng em trước nha!"},
            {"speaker": "Ba Trung", "voice": "diplomatic funny Vietnamese father voice", "line": "Mai Ba mua thêm hai con nữa!"},
        ],
        "action_arc": (
            "0-3.5s: Mẹ Linh and Bé Mít sit on the beige sofa playfully holding opposite sides of a cream plush bunny wearing a bright red scarf; Bé Mít protests to Ba Trung. "
            "3.5-6.5s: Mẹ Linh raises her eyebrows teasingly reminding Ba Trung he gifted it to her first. "
            "6.5-10s: Ba Trung sighs dramatically offering to buy two more tomorrow; Bé Mít cheers happily hugging both Mẹ Linh and the bunny."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot on the beige living room sofa. Foreground center: a cute plush bunny with a bright red ribbon scarf held playfully on the left by Mẹ Linh and on the right by Bé Mít. "
            "Standing just behind the sofa: Ba Trung raising both palms looking humorously trapped."
        ),
    },
    {
        "ep": 24,
        "slug": "dua_kinh_mat_hieu_nham_deo_cho_ba",
        "blueprint": "D1",
        "title": "Đưa lược mà chải luôn cho Ba",
        "caption": "Thợ làm tóc ba tuổi tận tâm ghê 🪮",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright turquoise hairbrush held by Bé Mít",
        "hook_0_3s": "At 0.0s on the living room rug, Ba Trung sits bending his head slightly pointing to his hair asking Bé Mít to pass the bright turquoise hairbrush, and Bé Mít stands firmly beside him on the rug taking over to style his hair herself!",
        "dialogue": [
            {"speaker": "Ba Trung", "voice": "warm polite Vietnamese father voice", "line": "Mít đưa Ba cái lược xanh chút nha!"},
            {"speaker": "Bé Mít", "voice": "focused proud Vietnamese toddler voice", "line": "Ngồi yên, thợ Mít chải đẹp cho!"},
            {"speaker": "Mẹ Linh", "voice": "giggling amused Vietnamese mother voice", "line": "Chải xong tóc dựng đứng luôn kìa!"},
        ],
        "action_arc": (
            "0-3.5s: Ba Trung sits on the low rug leaning forward pointing at his hair asking Bé Mít for the bright turquoise brush. "
            "3.5-6.5s: Bé Mít stays standing firmly on the rug, takes charge solemnly brushing Ba Trung's neat hair straight up into a funny messy tuft while giving her stylist command. "
            "6.5-10s: Ba Trung peeks up wide-eyed touching his funny spiky hair while Mẹ Linh on the sofa behind bursts out laughing."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot in the cream living room. Foreground on the rug: Ba Trung sitting low leaning forward smiling; "
            "Bé Mít standing firmly on the rug right next to him holding a vivid turquoise hairbrush enthusiastically brushing Ba Trung's hair upward. "
            "Background sofa: Mẹ Linh covering her mouth laughing."
        ),
    },
    {
        "ep": 25,
        "slug": "che_mat_ba_khong_cho_xem_dien_thoai",
        "blueprint": "D2",
        "title": "Tịch thu điện thoại của Ba",
        "caption": "Bắt quả tang ba bấm điện thoại nha 📱",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Smartphone in bright bright-yellow phone case held by Ba Trung",
        "hook_0_3s": "At 0.0s on the beige sofa, Ba Trung looks down at his smartphone in a bright yellow case; Bé Mít gently covers the phone screen with both chubby hands staring straight into his eyes!",
        "dialogue": [
            {"speaker": "Bé Mít", "voice": "cute scolding Vietnamese toddler voice", "line": "Ba coi điện thoại hoài, nghỉ chơi luôn!"},
            {"speaker": "Ba Trung", "voice": "guilty smiling Vietnamese father voice", "line": "Ba cất liền nè, chơi gì nói đi!"},
            {"speaker": "Mẹ Linh", "voice": "cheering laughing Vietnamese mother voice", "line": "Hay lắm Mít, tịch thu luôn đi con!"},
        ],
        "action_arc": (
            "0-3.5s: Seated on the beige sofa, Ba Trung checks his bright yellow-cased smartphone; Bé Mít places both little hands right over the screen pouting adorably with her scolding line. "
            "3.5-6.5s: Ba Trung grins guiltily, immediately flips the phone face-down on the coffee table surrendering completely. "
            "6.5-10s: Mẹ Linh walking in from the background cheers Bé Mít on while Bé Mít proudly hugs Ba Trung's neck giggling."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot of the sunlit cream living room sofa. Center: Ba Trung holding a smartphone in a vivid yellow case looking up surprised. "
            "Foreground right: Bé Mít leaning right in front of him gently covering the phone screen with both little hands and giving an adorable pouting scold. "
            "Background left: Mẹ Linh smiling approvingly."
        ),
    },
    {
        "ep": 26,
        "slug": "xep_dep_goi_ba_thuong",
        "blueprint": "D4",
        "title": "Xếp dép xong đòi lương ngay",
        "caption": "Lương nhân viên nhí cao quá trời 🩴",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Pair of bright coral house slippers neatly lined up + bright purple sticker book",
        "hook_0_3s": "At 0.0s by the warm wooden apartment entryway, Bé Mít finishes neatly lining up Ba Trung's bright coral house slippers, then immediately stands up holding out an open palm expecting payment!",
        "dialogue": [
            {"speaker": "Bé Mít", "voice": "proud businesslike Vietnamese toddler voice", "line": "Con xếp dép xong rồi, trả lương đi!"},
            {"speaker": "Ba Trung", "voice": "surprised laughing Vietnamese father voice", "line": "Ủa, lương hôm nay tính bằng gì?"},
            {"speaker": "Bé Mít", "voice": "cheeky sweet Vietnamese toddler voice", "line": "Một hộp sữa dâu với cõng một vòng!"},
        ],
        "action_arc": (
            "0-3.5s: Bé Mít pats two neatly aligned bright coral slippers on the entryway mat, stands tall and extends her tiny open palm to Ba Trung demanding her salary. "
            "3.5-6.5s: Ba Trung laughs warmly crouching down asking what her fee is today; Mẹ Linh watches amused from the living room behind. "
            "6.5-10s: Bé Mít holds up one finger smiling brightly naming strawberry milk and a piggyback ride; Ba Trung laughs lifting her safely onto his arm."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot in the sunlit cream apartment entryway. Foreground floor: a neatly paired set of bright coral house slippers. "
            "Center: Bé Mít standing proudly with one tiny palm held open toward Ba Trung; left: Ba Trung crouching amused; background: Mẹ Linh laughing softly."
        ),
    },
    {
        "ep": 27,
        "slug": "ba_uong_thuoc_ho_mit_lam_bac_si",
        "blueprint": "D1",
        "title": "Bác sĩ Mít khám bệnh cho Ba",
        "caption": "Bác sĩ này kê đơn lạ lắm nha 🩺",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright pink toy stethoscope around Bé Mít's neck",
        "hook_0_3s": "At 0.0s on the living room sofa, Ba Trung coughs lightly and holds up one finger saying 'just a tiny cough', while Doctor Bé Mít wearing a bright pink toy stethoscope presses it onto his forehead instead of his chest!",
        "dialogue": [
            {"speaker": "Bé Mít", "voice": "serious cute doctor Vietnamese toddler voice", "line": "Ngồi im, bác sĩ Mít khám đầu cho!"},
            {"speaker": "Ba Trung", "voice": "amused chuckling Vietnamese father voice", "line": "Ủa bác sĩ ơi, Ba bị ho mà?"},
            {"speaker": "Bé Mít", "voice": "confident funny Vietnamese toddler voice", "line": "Bệnh này uống trà sữa mới hết!"},
        ],
        "action_arc": (
            "0-3.5s: Wearing a vivid bright pink toy stethoscope, Bé Mít earnestly presses the stethoscope disc right onto Ba Trung's forehead while he sits on the sofa. "
            "3.5-6.5s: Ba Trung grins playfully pointing out he just has a tiny cough; Mẹ Linh sitting nearby holds back laughter. "
            "6.5-10s: Bé Mít nods solemnly delivering her hilarious 'milk tea' prescription; Ba Trung and Mẹ Linh burst out laughing."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot on the beige sofa in the warm cream living room. Left: Ba Trung sitting obediently smiling amused. "
            "Center: Bé Mít wearing a bright pink toy stethoscope solemnly pressing the stethoscope piece onto Ba Trung's forehead. "
            "Right background: Mẹ Linh laughing happily watching them."
        ),
    },
    {
        "ep": 28,
        "slug": "ai_nau_an_ngon_hon",
        "blueprint": "D3",
        "title": "Mẹ nấu hay bà ngoại nấu ngon hơn?",
        "caption": "Cái bẫy ngọt ngào của hai mẹ con 🍲",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright orange ceramic soup bowl on the wooden dining table + wooden spoon",
        "hook_0_3s": "At 0.0s at the dining table beside a bright orange ceramic soup bowl, Mẹ Linh leans in smiling dangerously while Bé Mít holds her tiny spoon staring excitedly at Ba Trung!",
        "dialogue": [
            {"speaker": "Bé Mít", "voice": "innocent troublemaker Vietnamese toddler voice", "line": "Ba ơi, Mẹ nấu hay quán ngon hơn?"},
            {"speaker": "Mẹ Linh", "voice": "sweetly warning Vietnamese mother voice", "line": "Anh suy nghĩ kỹ trước khi nói nha!"},
            {"speaker": "Ba Trung", "voice": "fast panicky loyal Vietnamese father voice", "line": "Mẹ Linh nấu ngon nhất vũ trụ!"},
        ],
        "action_arc": (
            "0-3.5s: At the sunlit wooden dining table with a bright orange soup bowl, Bé Mít innocently drops the ultimate trap question looking up at Ba Trung. "
            "3.5-6.5s: Mẹ Linh rests her chin on her hand smiling sweetly yet intensely straight at Ba Trung giving her warning. "
            "6.5-10s: Ba Trung sits bolt upright answering instantly with dramatic enthusiasm, making both Mẹ Linh and Bé Mít crack up laughing!"
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot at the wooden dining table in the cream apartment. Foreground table: a bright orange ceramic bowl of home-cooked soup. "
            "Right: Bé Mít holding a small spoon grinning mischievously; left: Mẹ Linh leaning on her chin smiling intensely at Ba Trung sitting center looking comically alert."
        ),
    },
    {
        "ep": 29,
        "slug": "khong_cho_ba_hon_me_truoc",
        "blueprint": "D2",
        "title": "Cảnh sát giữ khoảng cách Ba Mẹ",
        "caption": "Có mặt chị Mít là khỏi tình cảm nha 🤣",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright red toy whistle/stop-sign paddle held by Bé Mít",
        "hook_0_3s": "At 0.0s on the beige sofa, Ba Trung makes a cute hand-heart gesture toward Mẹ Linh while Bé Mít pops up right between them holding up a bright red cardboard stop paddle!",
        "dialogue": [
            {"speaker": "Bé Mít", "voice": "funny bossy Vietnamese toddler voice", "line": "Dừng lại! Bắn tim Mẹ phải xin phép!"},
            {"speaker": "Ba Trung", "voice": "laughing teasing Vietnamese father voice", "line": "Chị Mít cho Ba bắn tim Mẹ nha?"},
            {"speaker": "Bé Mít", "voice": "proud generous Vietnamese toddler voice", "line": "Bắn tim con hai cái trước mới cho!"},
        ],
        "action_arc": (
            "0-3.5s: Ba Trung makes a big playful hand-heart toward Mẹ Linh on the sofa, when Bé Mít pops up right between them raising a bright red toy hand-paddle stopping him. "
            "3.5-6.5s: Mẹ Linh laughs covering her mouth while Ba Trung politely asks Bé Mít for permission. "
            "6.5-10s: Bé Mít puffs her chest proudly negotiating two finger-hearts for herself first; Ba Trung happily sends double finger-hearts to Bé Mít making everyone laugh!"
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot on the beige sofa in the warm cream living room. Left: Ba Trung making a playful hand-heart toward Mẹ Linh looking comically stopped; right: Mẹ Linh giggling. "
            "Center right between them: Bé Mít popping up holding a bright red toy stop paddle with a determined cute expression."
        ),
    },
    {
        "ep": 30,
        "slug": "nhat_rau_giup_me_an_vung_ca_rot",
        "blueprint": "D4",
        "title": "Phụ Mẹ nhặt rau mà kỳ lắm",
        "caption": "Phụ mẹ kiểu này hao quá trời 🥕",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Woven bamboo basket of bright green vegetables and crisp bright orange baby carrots",
        "hook_0_3s": "At 0.0s on the sunlit living room rug, Mẹ Linh picks fresh bright green vegetables in a woven bamboo tray while Bé Mít sits beside her loudly crunching a bright orange baby carrot straight from the basket!",
        "dialogue": [
            {"speaker": "Mẹ Linh", "voice": "amused warm Vietnamese mother voice", "line": "Ủa, phụ nhặt rau hay ăn vụng vậy?"},
            {"speaker": "Bé Mít", "voice": "munching cute Vietnamese toddler voice", "line": "Con kiểm tra coi cà rốt giòn không!"},
            {"speaker": "Ba Trung", "voice": "chuckling Vietnamese father voice", "line": "Kiểm tra kiểu này hết nồi canh rồi!"},
        ],
        "action_arc": (
            "0-3.5s: On the bright rug, Mẹ Linh sits beside a bamboo basket of vivid green greens and orange baby carrots; Bé Mít happily crunches a bright orange carrot stick trying to look helpful. "
            "3.5-6.5s: Mẹ Linh catches her smiling teasingly; Bé Mít blinks innocently holding up the half-eaten carrot explaining she's 'quality testing'. "
            "6.5-10s: Ba Trung walks into the background smiling teasingly while Bé Mít offers him a carrot piece with a cheeky giggle."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot in the sunlit cream living room. Foreground on the rug: a woven Vietnamese bamboo basket filled with bright green leafy vegetables and bright orange baby carrots. "
            "Right: Mẹ Linh smiling amused looking at Bé Mít; center-left: Bé Mít holding a bright orange baby carrot mid-crunch with puffed cheeks. "
            "Background: Ba Trung watching smiling."
        ),
    },
    {
        "ep": 31,
        "slug": "ru_ba_ngu_ma_hat_to_qua",
        "blueprint": "D1",
        "title": "Chị Mít hát ru Ba đi ngủ",
        "caption": "Hát ru kiểu này Ba tỉnh luôn 🎤",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright pink toy microphone held close to Ba Trung's ear",
        "hook_0_3s": "At 0.0s on the beige sofa, Ba Trung rests with eyes closed making a quiet 'shhh' finger gesture, while Bé Mít stands right beside him proudly holding a bright pink toy microphone singing enthusiastically!",
        "dialogue": [
            {"speaker": "Ba Trung", "voice": "sleepy gentle Vietnamese father voice", "line": "Nói nhỏ cho Ba ngủ chút nha Mít!"},
            {"speaker": "Bé Mít", "voice": "loud enthusiastic cute Vietnamese toddler voice", "line": "À ơi! Ba Trung ngủ ngoan đi nha!"},
            {"speaker": "Mẹ Linh", "voice": "bursting laughter Vietnamese mother voice", "line": "Hát kiểu này hàng xóm cũng tỉnh luôn!"},
        ],
        "action_arc": (
            "0-3.5s: Ba Trung leans back on the sofa eyes shut softly asking for quiet; Bé Mít holds a bright pink toy microphone seriously nodding like she understood. "
            "3.5-6.5s: Bé Mít leans close with the bright pink microphone and loudly belts out her enthusiastic 'lullaby' patting Ba Trung's shoulder. "
            "6.5-10s: Ba Trung's eyes snap wide open in comic shock as Mẹ Linh steps in from the background laughing uncontrollably."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot on the beige sofa in the cream living room. Left: Ba Trung resting his head on a checkered pillow with eyes closed gently holding one finger to his lips. "
            "Center foreground: Bé Mít standing right next to him holding a bright pink toy microphone singing earnestly. "
            "Background right: Mẹ Linh doubled over laughing."
        ),
    },

    # ==================== BATCH 4 (Ep32 - Ep41) ====================
    {
        "ep": 32,
        "slug": "cho_em_bap_muon_do_choi",
        "blueprint": "D4",
        "title": "Chị đại hào phóng với em Bắp",
        "caption": "Tưởng chia sẻ ai dè đổi kèo 😂",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "linh", "bap"],
        "prop_color_anchor": "Big shiny bright red toy car vs tiny green rubber block held by Bé Mít",
        "hook_0_3s": "At 0.0s on the soft cushioned living room rug, Mẹ Linh holds baby Bé Bắp who grabs a big shiny bright red toy car, while Bé Mít smoothly slides a tiny green soft block into Bé Bắp's hand to trade!",
        "dialogue": [
            {"speaker": "Bé Mít", "voice": "sweet persuasive Vietnamese toddler voice", "line": "Em Bắp cầm cục xanh xịn hơn nè!"},
            {"speaker": "Mẹ Linh", "voice": "laughing catching-on Vietnamese mother voice", "line": "Ủa, đổi cục nhỏ lấy xe bự hả?"},
            {"speaker": "Bé Mít", "voice": "cheeky grinning Vietnamese toddler voice", "line": "Xe bự nặng tay em lắm Mẹ ơi!"},
        ],
        "action_arc": (
            "0-3.5s: On the cushioned rug, Bé Mít sweetly hands baby Bé Bắp a tiny soft green block while gently taking back the big bright red toy car. "
            "3.5-6.5s: Mẹ Linh cradling Bé Bắp notices the smooth trade and laughs teasingly asking Bé Mít about it. "
            "6.5-10s: Bé Mít grins innocently saying the big car is too heavy for baby hands, making Mẹ Linh laugh while Bé Bắp happily shakes the green block."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot on the sunlit living room rug. Right: Mẹ Linh sitting comfortably cradling smiling baby Bé Bắp in his peach bunny beanie. "
            "Left foreground: Bé Mít sweetly handing a tiny green soft block to Bé Bắp while hugging a large shiny bright red toy car close to herself with an innocent grin."
        ),
    },
    {
        "ep": 33,
        "slug": "ba_cat_tao_cho_me_mieng_to",
        "blueprint": "D2",
        "title": "So đo miếng táo của Mẹ",
        "caption": "Cân đo chính xác từng mi-li-mét luôn 🍎",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright red apple slices on a white plate — one giant slice vs one smaller slice",
        "hook_0_3s": "At 0.0s at the wooden coffee table, Ba Trung hands Mẹ Linh a big juicy red apple slice and gives Bé Mít a slightly smaller red slice; Bé Mít immediately holds her slice side-by-side next to Mẹ's measuring carefully!",
        "dialogue": [
            {"speaker": "Bé Mít", "voice": "indignant cute Vietnamese toddler voice", "line": "Khoan! Miếng của Mẹ bự hơn con!"},
            {"speaker": "Ba Trung", "voice": "amused chuckling Vietnamese father voice", "line": "Miệng Mẹ bự hơn nên ăn miếng bự!"},
            {"speaker": "Bé Mít", "voice": "hilarious adorable Vietnamese toddler voice", "line": "Aaa! Miệng con cũng bự nè Ba!"},
        ],
        "action_arc": (
            "0-3.5s: Bé Mít holds her bright red apple slice right next to Mẹ Linh's slightly bigger slice squinting like an inspector and protesting to Ba Trung. "
            "3.5-6.5s: Ba Trung grins explaining Mẹ has a bigger mouth while Mẹ Linh giggles. "
            "6.5-10s: Bé Mít opens her mouth as wide as she possibly can shouting 'Aaa!' proving she deserves the big slice; Mẹ Linh laughs swapping slices with her!"
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot at the low wooden coffee table in the cream living room. Center: white plate with fresh bright red apple slices. "
            "Foreground center: Bé Mít holding up a small red apple slice right next to Mẹ Linh's bigger slice (right) with wide accusing eyes. "
            "Left: Ba Trung laughing warmly."
        ),
    },
    {
        "ep": 34,
        "slug": "keo_tay_ba_di_mua_do_choi_hay_vay_me",
        "blueprint": "D3",
        "title": "Đi siêu thị rẽ trái hay rẽ phải?",
        "caption": "Hai bên kéo hai hướng, Ba đi đâu? 🛒",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright yellow canvas tote bag on Mẹ Linh's shoulder + bright pink mini purse on Bé Mít",
        "hook_0_3s": "At 0.0s by the warm apartment entryway ready to head out, Mẹ Linh pulls Ba Trung's left arm toward the left while Bé Mít pulls Ba Trung's right arm toward the right!",
        "dialogue": [
            {"speaker": "Mẹ Linh", "voice": "playful excited Vietnamese mother voice", "line": "Ghé shop váy trước nha anh Trung!"},
            {"speaker": "Bé Mít", "voice": "determined cute Vietnamese toddler voice", "line": "Không! Ghé tiệm đồ chơi trước đi Ba!"},
            {"speaker": "Ba Trung", "voice": "dramatic comic Vietnamese father voice", "line": "Thôi Ba ở nhà giữ ví an toàn!"},
        ],
        "action_arc": (
            "0-3.5s: Dressed to head out near the bright entryway, Mẹ Linh (carrying a bright yellow tote) tugs Ba Trung's left arm while Bé Mít (wearing a bright pink mini bag) tugs his right arm. "
            "3.5-6.5s: Both pull cheerfully insisting on their favorite store first while Ba Trung sways left and right humorously. "
            "6.5-10s: Ba Trung jokes about staying home to guard his wallet, then laughs lifting Bé Mít on one hip and holding Mẹ Linh's hand."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot in the warm cream apartment entryway. Center: Ba Trung looking humorously tugged in two directions. "
            "Left: Mẹ Linh with a bright yellow canvas tote bag playfully pulling Ba Trung's left arm. "
            "Right: Bé Mít wearing a bright pink crossbody mini purse pulling Ba Trung's right arm."
        ),
    },
    {
        "ep": 35,
        "slug": "ba_ra_hieu_im_lang_be_bap_ngu",
        "blueprint": "D1",
        "title": "Ba suỵt nhỏ mà Mít bắt chước theo",
        "caption": "Học theo nhanh quá mà sai mục đích 🤫",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh", "bap"],
        "prop_color_anchor": "Bright teal plush dinosaur held by Bé Mít + baby Bé Bắp peacefully resting on Mẹ's shoulder",
        "hook_0_3s": "At 0.0s in the living room, Mẹ Linh gently rocks drowsy baby Bé Bắp in the background while Ba Trung puts one finger to his lips gesturing 'shhh' to Bé Mít—and Bé Mít thinks it's a shouting whisper game!",
        "dialogue": [
            {"speaker": "Ba Trung", "voice": "soft whispering Vietnamese father voice", "line": "Suỵt! Nói nhỏ thôi em Bắp sắp ngủ!"},
            {"speaker": "Bé Mít", "voice": "loud dramatic stage-whisper Vietnamese toddler voice", "line": "SUỴT! EM BẮP NGỦ NGOAN NHA!"},
            {"speaker": "Mẹ Linh", "voice": "laughing playful Vietnamese mother voice", "line": "Giọng thì thầm cỡ loa phường luôn Mít!"},
        ],
        "action_arc": (
            "0-3.5s: Ba Trung crouches gently putting one finger to his lips whispering softly while pointing toward Mẹ Linh rocking baby Bé Bắp in the background. "
            "3.5-6.5s: Bé Mít clutching a bright teal plush dinosaur nods solemnly, puts her chubby finger to her lips, and loudly stage-whispers 'SUỴT!' at full toddler volume. "
            "6.5-10s: Ba Trung covers his forehead laughing silently while Mẹ Linh laughs softly as Bé Bắp just blinks curiously."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot in the sunlit cream living room. Foreground left: Ba Trung crouching softly with one index finger on his lips. "
            "Foreground center-right: Bé Mít holding a bright teal plush dinosaur enthusiastically copying the 'shhh' finger to her lips with big wide mouth. "
            "Background: Mẹ Linh gently cradling baby Bé Bắp smiling amused."
        ),
    },
    {
        "ep": 36,
        "slug": "tu_chup_anh_gia_dinh_mit_chiem_spotlight",
        "blueprint": "D4",
        "title": "Chụp ảnh gia đình mà chị Mít chiếm khung",
        "caption": "Camera của riêng chị Mít rồi 📸",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright yellow kids toy camera / bright red hair bow frame",
        "hook_0_3s": "At 0.0s in the living room, Ba Trung and Mẹ Linh pose neatly smiling on the beige sofa for a self-timer photo, while Bé Mít sprints right up close to the camera lens beaming hugely blocking them!",
        "dialogue": [
            {"speaker": "Ba Trung", "voice": "laughing calling Vietnamese father voice", "line": "Mít ơi lùi lại mới thấy Ba Mẹ!"},
            {"speaker": "Bé Mít", "voice": "giggling cheeky Vietnamese toddler voice", "line": "Thấy mặt con xinh là đủ rồi!"},
            {"speaker": "Mẹ Linh", "voice": "cracking up Vietnamese mother voice", "line": "Chụp mười tấm toàn mặt chị Mít!"},
        ],
        "action_arc": (
            "0-3.5s: Ba Trung and Mẹ Linh sit neatly posed on the beige sofa smiling for a photo while Bé Mít leans right up into the foreground holding a bright yellow toy camera making huge cute peace signs. "
            "3.5-6.5s: Ba Trung calls out laughing for her to step back so they fit in the frame; Bé Mít giggles saying her pretty face is enough. "
            "6.5-10s: Mẹ Linh and Ba Trung give up laughing and lean forward peeking playfully behind Bé Mít's shoulders."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot in the sunlit cream living room. Close foreground center: Bé Mít beaming hugely holding a bright yellow toy camera and posing right in front of the lens. "
            "Background on beige sofa: Ba Trung and Mẹ Linh trying to peek around Bé Mít laughing."
        ),
    },
    {
        "ep": 37,
        "slug": "tang_hoa_cho_me_mit_doi_mot_bong",
        "blueprint": "D2",
        "title": "Ba tặng hoa cho Mẹ thiếu Mít",
        "caption": "Tặng một bó mà phải chia đôi đó 🌷",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bouquet of bright pink-and-red tulips wrapped in crisp white paper",
        "hook_0_3s": "At 0.0s in the bright living room, Ba Trung hands Mẹ Linh a gorgeous bouquet of bright pink-and-red tulips; Bé Mít tugs Ba Trung's sleeve looking up wide-eyed asking where her flower is!",
        "dialogue": [
            {"speaker": "Bé Mít", "voice": "soft pouting Vietnamese toddler voice", "line": "Ba ơi, bông hoa của con đâu rồi?"},
            {"speaker": "Ba Trung", "voice": "warm smiling Vietnamese father voice", "line": "Con là bông hoa đẹp nhất nhà mà!"},
            {"speaker": "Bé Mít", "voice": "clever adorable Vietnamese toddler voice", "line": "Thôi, con thích bông màu hồng kia cơ!"},
        ],
        "action_arc": (
            "0-3.5s: Ba Trung presents a bright pink-and-red tulip bouquet to a delighted Mẹ Linh; Bé Mít tugs Ba's sleeve looking up with adorable pouty eyes asking for her flower. "
            "3.5-6.5s: Ba Trung bends down charmingly telling her she is the prettiest flower in the house. "
            "6.5-10s: Bé Mít isn't fooled by sweet talk, points directly at the brightest pink tulip; Mẹ Linh laughs gently pulling one bright pink tulip out and handing it to Bé Mít!"
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot in the sunlit cream living room. Left: Ba Trung handing a vibrant bouquet of bright pink-and-red tulips to Mẹ Linh (right) who smiles brightly. "
            "Foreground center: Bé Mít tugging Ba Trung's beige sleeve while pointing hopefully up at the bright pink tulips."
        ),
    },
    {
        "ep": 38,
        "slug": "xin_bat_nhac_hieu_nham_nhay",
        "blueprint": "D1",
        "title": "Nhờ lấy điều khiển lại nhảy múa",
        "caption": "Đang nhờ lấy đồ mà thành sân khấu 💃",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright red portable Bluetooth speaker on the wooden coffee table",
        "hook_0_3s": "At 0.0s on the living room rug, Ba Trung snaps his fingers rhythmically pointing at a bright red mini Bluetooth speaker asking Bé Mít to pass it—and Bé Mít immediately starts wiggling and dancing happily!",
        "dialogue": [
            {"speaker": "Ba Trung", "voice": "amused cheerful Vietnamese father voice", "line": "Mít lấy dùm Ba cái loa đỏ nha!"},
            {"speaker": "Bé Mít", "voice": "joyful dancing Vietnamese toddler voice", "line": "Tùng tùng! Ba nhảy chung với con nè!"},
            {"speaker": "Mẹ Linh", "voice": "clapping laughing Vietnamese mother voice", "line": "Chưa bật nhạc mà đã quẩy rồi!"},
        ],
        "action_arc": (
            "0-3.5s: Ba Trung snaps his fingers toward the bright red mini speaker on the low table asking Bé Mít to hand it over. "
            "3.5-6.5s: Thinking Ba Trung is making a beat, Bé Mít puts her hands up swaying her shoulders and dancing joyfully on the rug. "
            "6.5-10s: Ba Trung laughs giving up on the speaker and dances right along with her while Mẹ Linh claps from the sofa."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot in the sunlit cream living room. Foreground on the low wooden table: a bright red portable Bluetooth speaker. "
            "Left on rug: Ba Trung snapping his fingers looking playfully surprised; center-right: Bé Mít wiggling happily mid-dance with arms raised. "
            "Background sofa: Mẹ Linh clapping and laughing."
        ),
    },
    {
        "ep": 39,
        "slug": "hai_me_con_hoi_ai_giong_ba_hon",
        "blueprint": "D3",
        "title": "Mít giống Ba hay giống Mẹ?",
        "caption": "Tranh công đẻ con giữa phòng khách 😂",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright yellow framed family baby photo held up on the sofa",
        "hook_0_3s": "At 0.0s on the beige sofa, Mẹ Linh and Ba Trung lean their cheeks next to Bé Mít's face holding a bright yellow photo frame debating who Bé Mít looks like more!",
        "dialogue": [
            {"speaker": "Mẹ Linh", "voice": "proud playful Vietnamese mother voice", "line": "Mắt to xinh vậy là giống Mẹ chắc!"},
            {"speaker": "Ba Trung", "voice": "teasing proud Vietnamese father voice", "line": "Cái má phúng phính giống Ba y đúc!"},
            {"speaker": "Bé Mít", "voice": "wise funny Vietnamese toddler voice", "line": "Ai mua kem thì con giống người đó!"},
        ],
        "action_arc": (
            "0-3.5s: Sitting three-in-a-row on the sofa with a bright yellow photo frame, Mẹ Linh leans cheek-to-cheek claiming Bé Mít's big eyes. "
            "3.5-6.5s: Ba Trung leans in from the other side proudly claiming her chubby rosy cheeks. "
            "6.5-10s: Bé Mít folds her tiny arms smugly declaring she looks like whoever buys her ice cream; both parents burst out laughing!"
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot on the beige living room sofa. Center: Bé Mít sitting smugly between Mẹ Linh (left, holding a bright yellow photo frame) "
            "and Ba Trung (right), both parents leaning their cheeks affectionately close to Bé Mít's smiling face."
        ),
    },
    {
        "ep": 40,
        "slug": "gia_bo_ngu_de_khoi_don_do_choi",
        "blueprint": "D4",
        "title": "Chiêu giả ngủ trốn dọn đồ chơi",
        "caption": "Diễn viên nhí xứng đáng giải Oscar 😴",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Colorful pile of bright red, yellow, and blue wooden blocks scattered on the rug",
        "hook_0_3s": "At 0.0s on the living room rug surrounded by colorful wooden blocks, Bé Mít lies dramatically flat with eyes squeezed shut pretending to snore the instant Mẹ Linh holds out the toy bin—yet peeks one eye open!",
        "dialogue": [
            {"speaker": "Mẹ Linh", "voice": "amused deadpan Vietnamese mother voice", "line": "Ủa, kêu dọn đồ chơi là ngủ liền?"},
            {"speaker": "Ba Trung", "voice": "sneaky clever Vietnamese father voice", "line": "Tiếc quá, định mở hộp bánh flan ăn!"},
            {"speaker": "Bé Mít", "voice": "instant energetic Vietnamese toddler voice", "line": "Con dậy rồi! Để con dọn liền nè!"},
        ],
        "action_arc": (
            "0-3.5s: Surrounded by bright red, blue, and yellow toy blocks on the rug, Bé Mít dramatically pretends to sleep with one eye peeking sneakily as Mẹ Linh holds the storage basket. "
            "3.5-6.5s: Ba Trung standing beside Mẹ Linh casually mentions opening caramel pudding (bánh flan) in a teasing tone. "
            "6.5-10s: Bé Mít springs upright at lightning speed scooping colorful blocks into the bin shouting her punchline; both parents crack up!"
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot in the cream living room. Foreground rug covered with bright red, blue, and yellow wooden blocks: "
            "Bé Mít lying comically stiff on a soft cushion pretending to sleep while peeking one eye slightly open. "
            "Behind her: Mẹ Linh holding a woven toy bin and Ba Trung grinning mischievously."
        ),
    },
    {
        "ep": 41,
        "slug": "tang_banh_cho_ba_can_mot_mieng_truoc",
        "blueprint": "D4",
        "title": "Bánh tặng Ba mà thiếu một góc",
        "caption": "Thương ba lắm nên ăn thử trước 🍪",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright red heart-shaped butter cookie with one big bite visibly missing",
        "hook_0_3s": "At 0.0s in the living room, Bé Mít sweetly holds out a bright red heart-shaped iced cookie to Ba Trung—except one huge bite is clearly missing from the cookie and tiny crumbs dot her chin!",
        "dialogue": [
            {"speaker": "Bé Mít", "voice": "sweet proud Vietnamese toddler voice", "line": "Con để dành bánh trái tim cho Ba!"},
            {"speaker": "Ba Trung", "voice": "laughing tender Vietnamese father voice", "line": "Ủa, sao trái tim mất một góc rồi?"},
            {"speaker": "Bé Mít", "voice": "shy giggling Vietnamese toddler voice", "line": "Tại nó thơm quá con lỡ cắn thử!"},
        ],
        "action_arc": (
            "0-3.5s: Bé Mít beams holding up a bright red heart-shaped cookie with a giant crescent bite missing out of it to Ba Trung seated on the sofa. "
            "3.5-6.5s: Ba Trung takes it laughing tenderly pointing at the missing bite while Mẹ Linh giggles beside him. "
            "6.5-10s: Bé Mít puts her fingers together shyly (👉👈) confessing it smelled too good; Ba Trung happily eats the cookie smiling warmly."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot in the sunlit cream living room. Foreground center: Bé Mít proudly holding up a bright red heart-shaped cookie with an obvious big bite missing out of one side. "
            "Left on beige sofa: Ba Trung looking warmly amused; right: Mẹ Linh laughing softly."
        ),
    },

    # ==================== BATCH 5 (Ep42 - Ep51) ====================
    {
        "ep": 42,
        "slug": "xin_day_sac_hieu_nham_keo_co",
        "blueprint": "D1",
        "title": "Xin sợi ruy-băng lại chơi kéo co",
        "caption": "Ba nhờ xíu mà thành hội thao luôn 🎀",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Long bright crimson satin gift ribbon stretched between Ba Trung and Bé Mít",
        "hook_0_3s": "At 0.0s on the living room rug, Ba Trung wraps a present holding one end of a bright red satin ribbon asking Bé Mít to let go—and Bé Mít digs her heels in pulling back thinking it's tug-of-war!",
        "dialogue": [
            {"speaker": "Ba Trung", "voice": "laughing surprised Vietnamese father voice", "line": "Thả sợi dây đỏ cho Ba buộc quà!"},
            {"speaker": "Bé Mít", "voice": "giggling competitive Vietnamese toddler voice", "line": "Cố lên! Con sắp thắng Ba rồi nè!"},
            {"speaker": "Mẹ Linh", "voice": "cracking up Vietnamese mother voice", "line": "Rồi tới tối chưa buộc xong hộp quà!"},
        ],
        "action_arc": (
            "0-3.5s: Sitting by a wrapped gift box, Ba Trung gently tugs a bright red satin ribbon asking Bé Mít to pass the other end. "
            "3.5-6.5s: Bé Mít giggles enthusiastically leaning back pulling the red ribbon like a tug-of-war match cheering herself on. "
            "6.5-10s: Ba Trung laughs pretending to lose dramatically falling backward onto a pillow while Mẹ Linh claps laughing from the sofa."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot in the cream living room. Foreground on the rug: Ba Trung sitting left next to a gift box holding one end of a long vivid crimson satin ribbon looking playfully surprised; "
            "right: Bé Mít leaning back giggling pulling the other end of the red ribbon like tug-of-war. Background sofa: Mẹ Linh laughing."
        ),
    },
    {
        "ep": 43,
        "slug": "ba_xach_tui_cho_me_quen_tui_mit",
        "blueprint": "D2",
        "title": "Ba xách giỏ cho Mẹ quên giỏ Mít",
        "caption": "Giỏ con cũng nặng lắm đó ba ơi 👜",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Tiny bright coral-pink plush rabbit mini purse held dramatically by Bé Mít",
        "hook_0_3s": "At 0.0s in the warm entryway, Ba Trung gallantly carries Mẹ Linh's stylish cream handbag on his shoulder; Bé Mít dramatically groans lifting her tiny feather-light bright pink mini purse right in front of Ba Trung!",
        "dialogue": [
            {"speaker": "Bé Mít", "voice": "dramatic adorable Vietnamese toddler voice", "line": "Ba ơi, túi con cũng nặng quá trời!"},
            {"speaker": "Ba Trung", "voice": "laughing doting Vietnamese father voice", "line": "Trong túi đựng gì mà nặng dữ vậy?"},
            {"speaker": "Bé Mít", "voice": "proud serious Vietnamese toddler voice", "line": "Đựng hai cục kẹo với một cái kẹp!"},
        ],
        "action_arc": (
            "0-3.5s: Ba Trung holds Mẹ Linh's handbag gallantly; Bé Mít exaggerates lifting her tiny bright pink bunny purse with both hands pretending it weighs a ton. "
            "3.5-6.5s: Ba Trung bends down grinning asking what's inside that makes it so heavy while Mẹ Linh laughs. "
            "6.5-10s: Bé Mít proudly lists two candies and a hair clip; Ba Trung happily slings her tiny pink purse onto his other shoulder like a gentleman!"
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot in the bright cream apartment entryway. Left: Ba Trung holding Mẹ Linh's cream handbag while Mẹ Linh smiles beside him. "
            "Foreground right: Bé Mít dramatically using both hands to lift a tiny bright pink mini purse up toward Ba Trung with adorable exaggerated effort."
        ),
    },
    {
        "ep": 44,
        "slug": "tranh_ngoi_ke_ba_xem_phim",
        "blueprint": "D3",
        "title": "Ai được ngồi sát bên Ba?",
        "caption": "Ghế còn rộng mà cứ thích chen chỗ này 🤣",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright yellow striped popcorn bucket resting on Ba Trung's lap",
        "hook_0_3s": "At 0.0s on the beige sofa, Ba Trung holds a bright yellow-striped popcorn bowl while Mẹ Linh and Bé Mít playfully squeeze from both sides trying to claim his favorite right shoulder!",
        "dialogue": [
            {"speaker": "Bé Mít", "voice": "cheeky loving Vietnamese toddler voice", "line": "Chỗ này của con, Mẹ ngồi bên kia!"},
            {"speaker": "Mẹ Linh", "voice": "playful teasing Vietnamese mother voice", "line": "Mẹ đặt chỗ này trước con ba năm!"},
            {"speaker": "Ba Trung", "voice": "happy bragging Vietnamese father voice", "line": "Khỏi giành, Ba có tới hai cái vai!"},
        ],
        "action_arc": (
            "0-3.5s: On the sofa with a bright yellow popcorn bucket, Bé Mít playfully tries to snuggle into the same shoulder Mẹ Linh is leaning on claiming the spot. "
            "3.5-6.5s: Mẹ Linh laughs teasingly reminding Bé Mít she booked that spot three years earlier. "
            "6.5-10s: Ba Trung grins opening both arms proudly offering both shoulders; Mẹ Linh leans left, Bé Mít snuggles right grabbing popcorn happily!"
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot on the beige sofa in the warm cream living room. Center: Ba Trung holding a bright yellow-striped popcorn bowl grinning warmly. "
            "Left and right: Mẹ Linh and Bé Mít playfully leaning in competing for the exact same cozy shoulder spot beside Ba Trung."
        ),
    },
    {
        "ep": 45,
        "slug": "xin_bong_len_hieu_nham_tang_hoa",
        "blueprint": "D1",
        "title": "Chìa tay xin điều hòa lại nhận kẹo",
        "caption": "Tay ba mở ra là mặc định nhận quà 🍬",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright orange wrapped fruit candy + white AC remote right beside Bé Mít",
        "hook_0_3s": "At 0.0s on the beige sofa, Ba Trung stretches out an open palm pointing toward the AC remote beside Bé Mít, and Bé Mít carefully places a bright orange candy right in his palm and closes his fingers gently!",
        "dialogue": [
            {"speaker": "Ba Trung", "voice": "warm amused Vietnamese father voice", "line": "Mít lấy dùm Ba cái remote máy lạnh!"},
            {"speaker": "Bé Mít", "voice": "sweet caring Vietnamese toddler voice", "line": "Nè Ba, con cho Ba viên kẹo cam!"},
            {"speaker": "Mẹ Linh", "voice": "melted laughing Vietnamese mother voice", "line": "Có kẹo của con là mát lòng rồi!"},
        ],
        "action_arc": (
            "0-3.5s: Seated on the sofa, Ba Trung extends an open hand asking Bé Mít for the AC remote sitting next to her. "
            "3.5-6.5s: Bé Mít beams sweetly, ignores the remote, places a bright orange wrapped candy into Ba Trung's palm and folds his fingers closed over it. "
            "6.5-10s: Ba Trung stares at the candy smiling ear to ear while Mẹ Linh laughs tenderly beside them."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot on the beige living room sofa. Left: Ba Trung extending his open hand toward Bé Mít. "
            "Center: Bé Mít sitting right next to a white AC remote, sweetly placing a bright orange wrapped candy directly into Ba Trung's open palm. "
            "Right: Mẹ Linh smiling warmly watching the sweet misunderstanding."
        ),
    },
    {
        "ep": 46,
        "slug": "con_thich_ngu_voi_ai_toi_nay",
        "blueprint": "D3",
        "title": "Tối nay Mít ngủ giữa tách Ba Mẹ",
        "caption": "Hàng rào ba tuổi vững chắc nhất nhà 🛏️",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright pastel-pink star pillow hugged proudly by Bé Mít in the middle",
        "hook_0_3s": "At 0.0s on the sofa cushions, Bé Mít plants a bright pink star pillow right between Ba Trung and Mẹ Linh and sits smack in the middle declaring her nighttime border!",
        "dialogue": [
            {"speaker": "Bé Mít", "voice": "bossy adorable Vietnamese toddler voice", "line": "Tối nay con ngồi giữa, cấm xích lại!"},
            {"speaker": "Ba Trung", "voice": "teasing pleading Vietnamese father voice", "line": "Cho Ba nắm tay Mẹ xíu được hông?"},
            {"speaker": "Bé Mít", "voice": "firm funny Vietnamese toddler voice", "line": "Nắm tay con nè, Ba Mẹ đừng giành!"},
        ],
        "action_arc": (
            "0-3.5s: Bé Mít places a bright pink star-shaped cushion squarely between Ba Trung and Mẹ Linh on the sofa and sits proudly proclaiming her rule. "
            "3.5-6.5s: Ba Trung playfully begs across the cushion to hold Mẹ Linh's hand while Mẹ Linh cracks up. "
            "6.5-10s: Bé Mít stretches out both tiny hands simultaneously grabbing Ba Trung's hand on the left and Mẹ Linh's hand on the right smiling triumphantly!"
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot on the beige sofa in the sunlit cream living room. Center: Bé Mít sitting proudly hugging a bright pink star-shaped pillow squarely between Ba Trung (left) and Mẹ Linh (right), "
            "extending both little hands to keep them happily separated."
        ),
    },
    {
        "ep": 47,
        "slug": "che_o_di_mua_trong_nha",
        "blueprint": "D4",
        "title": "Chị Mít diễn trời mưa giữa phòng khách",
        "caption": "Trời nắng chang chang mà chị đòi bung dù ☂️",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright yellow kids frog umbrella opened indoors in the sunlit living room",
        "hook_0_3s": "At 0.0s in the bright sunny living room, Bé Mít walks proudly holding an open bright yellow toddler umbrella over her head right indoors while Ba Trung stares bewildered from the sofa!",
        "dialogue": [
            {"speaker": "Ba Trung", "voice": "baffled amused Vietnamese father voice", "line": "Ủa, trong nhà nắng đẹp sao che dù?"},
            {"speaker": "Bé Mít", "voice": "playful cute Vietnamese toddler voice", "line": "Che nắng giống Mẹ hay làm á!"},
            {"speaker": "Mẹ Linh", "voice": "laughing surprised Vietnamese mother voice", "line": "Trời ơi, học nhanh hơn cả Mẹ nữa!"},
        ],
        "action_arc": (
            "0-3.5s: Sunlight streams through sheer curtains as Bé Mít strolls seriously across the living room rug holding a bright yellow toddler umbrella over her head. "
            "3.5-6.5s: Ba Trung leans forward on the sofa baffled asking why she opened an umbrella indoors. "
            "6.5-10s: Bé Mít grins happily explaining she's shading herself from the sun just like Mẹ always does; Mẹ Linh bursts out laughing hugging her."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot in the bright sunlit cream living room. Foreground center: Bé Mít standing proudly holding an open vivid bright yellow kids umbrella over her head indoors. "
            "Background sofa: Ba Trung looking comically puzzled and Mẹ Linh laughing with hands on her cheeks."
        ),
    },
    {
        "ep": 48,
        "slug": "me_khen_em_bap_mit_doi_khen",
        "blueprint": "D2",
        "title": "Khen em Bắp mũm mĩm, Mít đứng hình",
        "caption": "Khen một đứa là đứa kia đòi liền đó 🥰",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh", "bap"],
        "prop_color_anchor": "Bright pastel-peach baby blanket around smiling Bé Bắp + Bé Mít puffing both rosy cheeks",
        "hook_0_3s": "At 0.0s on the living room sofa, Mẹ Linh holds baby Bé Bắp gently pinching his chubby cheek praising how round and cute he is; Bé Mít immediately pops right into frame puffing out both cheeks as big as balloons!",
        "dialogue": [
            {"speaker": "Mẹ Linh", "voice": "adoring warm Vietnamese mother voice", "line": "Em Bắp có hai má bánh bao cưng quá!"},
            {"speaker": "Bé Mít", "voice": "cute competitive Vietnamese toddler voice", "line": "Nhìn nè! Má con cũng tròn xoe luôn!"},
            {"speaker": "Ba Trung", "voice": "laughing loving Vietnamese father voice", "line": "Hai cục bánh bao Ba ăn hết nha!"},
        ],
        "action_arc": (
            "0-3.5s: Mẹ Linh cuddles baby Bé Bắp wrapped in a soft peach blanket cooing over his chubby cheeks; Bé Mít steps right in front puffing both rosy cheeks huge. "
            "3.5-6.5s: Bé Mít taps her own chubby cheeks proudly showing she's just as round and adorable. "
            "6.5-10s: Ba Trung leans in laughing and gives Bé Mít's nose a gentle playful boop making both kids giggle happily."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot on the beige sofa in the warm cream living room. Right: Mẹ Linh smiling cradling chubby baby Bé Bắp in his peach bunny beanie. "
            "Foreground center: Bé Mít puffing both chubby rosy cheeks out wide while pointing at them with both tiny index fingers. Left: Ba Trung laughing warmly."
        ),
    },
    {
        "ep": 49,
        "slug": "ba_vo_y_lam_do_thap_go",
        "blueprint": "D4",
        "title": "Ba lỡ tay làm đổ tháp gỗ của Mít",
        "caption": "Thôi xong, tới công chuyện của Ba rồi 🧱",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright multicolored wooden block tower (red, orange, blue) toppling on the rug",
        "hook_0_3s": "At 0.0s on the living room rug, Ba Trung's elbow accidentally bumps a tall bright red-and-blue wooden block tower sending blocks tumbling softly onto the rug while Bé Mít freezes wide-eyed staring at him!",
        "dialogue": [
            {"speaker": "Ba Trung", "voice": "surprised guilty Vietnamese father voice", "line": "Ối giời! Ba lỡ tay thôi Mít ơi!"},
            {"speaker": "Bé Mít", "voice": "mock serious cute Vietnamese toddler voice", "line": "Bắt Ba xếp lại tháp gỗ liền!"},
            {"speaker": "Mẹ Linh", "voice": "bursting laughter Vietnamese mother voice", "line": "Lệnh chị đại rồi, xếp nhanh đi anh!"},
        ],
        "action_arc": (
            "0-3.5s: Bright wooden blocks lie freshly toppled on the rug between them; Ba Trung freezes holding his hands up guiltily apologizing immediately. "
            "3.5-6.5s: Bé Mít puts both hands on her hips with an adorable bossy expression pointing straight at the scattered blocks ordering Ba Trung to rebuild the tower immediately! "
            "6.5-10s: Ba Trung salutes comically and hurriedly starts stacking bright blocks again while Mẹ Linh on the sofa behind cracks up laughing."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot in the cream living room. Foreground on the rug: bright red, yellow, and blue wooden blocks freshly scattered from a toppled tower. "
            "Left: Ba Trung kneeling with both hands raised looking comically guilty; center-right: Bé Mít hands on hips pointing dramatically down at the blocks with an adorable bossy face. "
            "Background sofa: Mẹ Linh cracking up."
        ),
    },
    {
        "ep": 50,
        "slug": "xin_khan_giay_lau_sua_duoc_hon_tay",
        "blueprint": "D1",
        "title": "Chìa tay xin giấy lại nhận bắn tim",
        "caption": "Cứ chìa tay ra là ba tan chảy 🥰",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh"],
        "prop_color_anchor": "Bright sky-blue baby wet-wipes pack sitting right next to Bé Mít + tiny red heart sticker",
        "hook_0_3s": "At 0.0s at the low wooden table, Ba Trung wipes a small drop of milk off the table and stretches his hand out asking for the bright sky-blue wet wipes—and Bé Mít solemnly sticks a bright red heart sticker right into his palm and flashes a finger-heart!",
        "dialogue": [
            {"speaker": "Ba Trung", "voice": "gentle surprised Vietnamese father voice", "line": "Mít đưa Ba tờ giấy ướt xanh với!"},
            {"speaker": "Bé Mít", "voice": "sweet angelic Vietnamese toddler voice", "line": "Nè! Con tặng tim vô tay Ba nè!"},
            {"speaker": "Mẹ Linh", "voice": "delighted laughing Vietnamese mother voice", "line": "Ngọt kiểu này sao Ba giận nổi trời!"},
        ],
        "action_arc": (
            "0-3.5s: At the wooden coffee table, Ba Trung extends his open palm toward the bright blue pack of wet wipes next to Bé Mít. "
            "3.5-6.5s: Bé Mít sweetly ignores the wipes, presses a bright red heart sticker into the center of Ba Trung's palm and beams proudly making a cute mini heart gesture. "
            "6.5-10s: Ba Trung stares at the red heart in his palm smiling ear to ear while Mẹ Linh behind them covers her heart laughing softly."
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot in the sunlit cream living room at the low wooden table. Right beside Bé Mít sits a vivid bright sky-blue wet-wipes pack. "
            "Center: Bé Mít beaming sweetly placing a bright red heart sticker directly onto Ba Trung's outstretched open palm. "
            "Left: Ba Trung smiling melted; background sofa: Mẹ Linh smiling warmly."
        ),
    },
    {
        "ep": 51,
        "slug": "cuoi_tuan_di_dau_ca_nha_chot_don",
        "blueprint": "D3",
        "title": "Cuối tuần đi biển hay đi sở thú?",
        "caption": "Cuối tuần nhà Mít đi đâu đây ta 🦁",
        "hashtags": ["#giadinhviet", "#doithuong", "#embe", "#haigiadinh", "#mitfamily"],
        "cast": ["mit", "trung", "linh", "bap"],
        "prop_color_anchor": "Cute bright yellow plush lion held by Bé Mít + straw sunhat held by Mẹ Linh",
        "hook_0_3s": "At 0.0s on the living room sofa, Mẹ Linh holds up a stylish sunhat voting for the beach while Bé Mít waves a bright yellow plush lion voting for the zoo, both staring at Ba Trung to cast the deciding vote!",
        "dialogue": [
            {"speaker": "Mẹ Linh", "voice": "bright cheerful Vietnamese mother voice", "line": "Cuối tuần đi biển chụp hình đi anh!"},
            {"speaker": "Bé Mít", "voice": "excited adorable Vietnamese toddler voice", "line": "Đi sở thú coi sư tử đi Ba!"},
            {"speaker": "Ba Trung", "voice": "warm joyful Vietnamese father voice", "line": "Chốt luôn! Sáng sở thú, chiều ra biển!"},
        ],
        "action_arc": (
            "0-3.5s: On the bright beige sofa, Mẹ Linh holding baby Bé Bắp waves a sunhat pitching a beach trip; Bé Mít bounces waving a vivid bright yellow plush lion pitching the zoo. "
            "3.5-6.5s: Both look eagerly at Ba Trung in the middle waiting for his final ruling. "
            "6.5-10s: Ba Trung grins declaring they'll do BOTH—zoo in the morning and beach in the afternoon—making Bé Mít cheer hugging Ba Trung and Mẹ Linh laughing warmly!"
        ),
        "keyframe_scene": (
            "Static medium 9:16 shot of the whole happy family on the beige sofa in the sunlit cream living room. "
            "Left: Mẹ Linh holding a woven sunhat with smiling baby Bé Bắp sitting safely on her lap. "
            "Center: Ba Trung smiling cheerfully in the middle. Right: Bé Mít enthusiastically holding up a bright yellow plush lion."
        ),
    },
]


def build_keyframe_prompt(ep: dict[str, Any]) -> str:
    cast_desc = " ".join(DNA[c] for c in ep["cast"])
    return (
        f"Photorealistic candid vertical 9:16 film still (zero text, zero subtitles, zero watermarks). "
        f"{ep['keyframe_scene']} "
        f"Color-anchor prop clearly visible: {ep['prop_color_anchor']}. "
        f"Exact character DNA locked from reference images: {cast_desc} "
        f"Environment & camera: {DNA['setting']}"
    )


def build_video_prompt(ep: dict[str, Any]) -> str:
    cast_desc = " ".join(DNA[c] for c in ep["cast"])
    dialogue_lines = "\n".join(
        f'- {d["speaker"]} ({d["voice"]}): "{d["line"]}"'
        for d in ep["dialogue"]
    )
    return (
        f"Single continuous static 35mm vertical 9:16 smartphone-on-tripod domestic sitcom shot (8-10 seconds, ZERO cuts, ZERO text, ZERO subtitles, ZERO watermarks). "
        f"Exact locked family cast matching the reference images: {cast_desc} "
        f"Setting: {DNA['setting']} "
        f"Color-anchor prop: {ep['prop_color_anchor']}. "
        f"Action beat-by-beat:\n{ep['action_arc']}\n"
        f"Natural spoken Vietnamese dialogue with crisp pronunciation, accurate lip-sync, warm household acoustics, natural laughter, NO background narrator:\n"
        f"{dialogue_lines}"
    )


def audit_episode(ep: dict[str, Any], seen_slugs: set[str], seen_props: set[str]) -> dict[str, Any]:
    fatal_flaws: list[str] = []
    score = 0

    # 1. Star Toddler Girl & Character DNA (25 pts)
    if "mit" in ep["cast"]:
        score += 25
    else:
        fatal_flaws.append("Missing Bé Mít in cast")

    # 2. Zero-delay 0.0s Hook & Color-Anchor Prop (25 pts)
    hook_ok = "0.0s" in ep["hook_0_3s"] and len(ep["prop_color_anchor"]) >= 12
    if hook_ok:
        score += 25
    else:
        fatal_flaws.append("Missing 0.0s hook or color-anchor prop")

    # 3. Blueprint D1-D4 & >= 2 crisp Vietnamese dialogue lines (20 pts)
    dl = ep["dialogue"]
    max_words = max(len(d["line"].split()) for d in dl)
    if ep["blueprint"] in {"D1", "D2", "D3", "D4"} and len(dl) >= 2:
        score += 20 if max_words <= 8 else 15
    else:
        fatal_flaws.append(f"Invalid blueprint or <2 dialogue lines ({len(dl)})")
    if len(dl) < 2:
        fatal_flaws.append("Less than 2 Vietnamese dialogue lines")

    # 4. Clean 9:16 framing, audio, child safety (15 pts)
    combined_text = (
        ep["title"] + " " + ep["hook_0_3s"] + " " + ep["action_arc"] + " " + ep["keyframe_scene"]
    ).lower()
    unsafe_hits = [t for t in BANNED_SAFETY_TERMS if t in combined_text]
    if not unsafe_hits:
        score += 15
    else:
        fatal_flaws.append(f"Child safety risk keywords: {unsafe_hits}")

    # 5. Short teasing caption (<= 10 tokens) + 4-5 clean hashtags + uniqueness (15 pts)
    bad_tags = [t for t in ep["hashtags"] if t.lower() in BANNED_HASHTAGS or t.startswith("##")]
    cap_words = len(re.sub(r"[^\w\sÀ-ỹ]", "", ep["caption"]).split())
    if not bad_tags and 4 <= len(ep["hashtags"]) <= 5 and 3 <= cap_words <= 9:
        score += 15
    else:
        fatal_flaws.append(f"Caption/hashtag check failed: cap_words={cap_words}, bad_tags={bad_tags}")

    if ep["slug"] in seen_slugs:
        fatal_flaws.append(f"Duplicate slug: {ep['slug']}")
    seen_slugs.add(ep["slug"])

    prop_key = ep["prop_color_anchor"].lower()[:35]
    if prop_key in seen_props:
        fatal_flaws.append(f"Duplicate prop anchor: {prop_key}")
    seen_props.add(prop_key)

    return {
        "rubric_score": score,
        "fatal_flaws": fatal_flaws,
        "passed": score >= 80 and len(fatal_flaws) == 0,
        "dialogue_count": len(dl),
        "max_dialogue_words": max_words,
    }


def main() -> None:
    STAGING_DIR.mkdir(parents=True, exist_ok=True)
    assert len(RAW_EPISODES) == 50, f"Expected 50 episodes, got {len(RAW_EPISODES)}"

    master_json = STAGING_DIR / "series_50_master_plan.json"
    prev_done: dict[int, dict[str, Any]] = {}
    if master_json.exists():
        old_data = json.loads(master_json.read_text(encoding="utf-8"))
        for old_ep in old_data.get("episodes", []):
            if old_ep.get("production_status") == "DONE":
                prev_done[old_ep["episode_number"]] = old_ep

    seen_slugs: set[str] = set()
    seen_props: set[str] = set()
    enriched: list[dict[str, Any]] = []
    bp_counts: dict[str, int] = {"D1": 0, "D2": 0, "D3": 0, "D4": 0}

    for ep in RAW_EPISODES:
        ep_num = ep["ep"]
        filename_stem = f"MitFamily_Ep{ep_num:02d}_{ep['slug']}"
        audit = audit_episode(ep, seen_slugs, seen_props)
        bp_counts[ep["blueprint"]] += 1

        record = {
            "episode_number": ep_num,
            "filename_stem": filename_stem,
            "video_filename": f"{filename_stem}.mp4",
            "sidecar_filename": f"{filename_stem}.json",
            "blueprint": ep["blueprint"],
            "title": ep["title"],
            "cast": ep["cast"],
            "prop_color_anchor": ep["prop_color_anchor"],
            "hook_0_3s": ep["hook_0_3s"],
            "dialogue": ep["dialogue"],
            "caption": ep["caption"],
            "hashtags": ep["hashtags"],
            "video_cover_timestamp_ms": 500,
            "keyframe_prompt_en": build_keyframe_prompt(ep),
            "video_prompt_en": build_video_prompt(ep),
            "audit": audit,
            "production_status": "PENDING",
        }
        if ep_num in prev_done:
            for k in ("production_status", "model_used", "flow_asset_id", "credits_spent", "output_probe"):
                if k in prev_done[ep_num]:
                    record[k] = prev_done[ep_num][k]
        enriched.append(record)

    passed_count = sum(1 for r in enriched if r["audit"]["passed"])
    min_score = min(r["audit"]["rubric_score"] for r in enriched)
    total_fatal = sum(len(r["audit"]["fatal_flaws"]) for r in enriched)

    master_payload = {
        "series_name": "Mít Family Daily Life Series — Batch 50 (Ep02–Ep51)",
        "total_episodes": len(enriched),
        "passed_rubric_count": passed_count,
        "min_rubric_score": min_score,
        "total_fatal_flaws": total_fatal,
        "blueprint_distribution": bp_counts,
        "staging_dir": str(STAGING_DIR),
        "locked_character_media_ids": {
            "mit": "7d3da675-6dd9-4997-95da-f6828f21c78b",
            "bap": "c1fb1d91-f065-4ae8-bb9e-343e1d917c5a",
            "linh": "21212a3a-5461-45d1-a628-0006d8b56e06",
            "trung": "80e30e97-aa33-4f95-b28e-7360abc4dc40",
        },
        "episodes": enriched,
    }

    master_json = STAGING_DIR / "series_50_master_plan.json"
    master_json.write_text(json.dumps(master_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    # Also write readable Markdown summary table
    md_lines = [
        "# Kế hoạch Series 50 Tập Mít Family (`Ep02–Ep51`)",
        "",
        f"- **Tổng số tập:** `{len(enriched)}` · **Đạt Rubric (`>=80/100` & `0` lỗi tử huyệt):** `{passed_count}/50` (min score: `{min_score}/100`)",
        f"- **Phân bổ Blueprint:** `D1={bp_counts['D1']}` · `D2={bp_counts['D2']}` · `D3={bp_counts['D3']}` · `D4={bp_counts['D4']}`",
        "- **Định dạng:** `1` cảnh `8–10s`, `9:16` sạch `0` text banner, mỗi tập `2–3` câu thoại Việt ngắn tự nhiên.",
        "",
        "| Tập | Mã | Tiêu đề | Caption mồi | Số câu thoại | Rubric |",
        "|---:|---|---|---|---:|---:|",
    ]
    for r in enriched:
        md_lines.append(
            f"| Ep{r['episode_number']:02d} | `{r['blueprint']}` | {r['title']} | {r['caption']} | {r['audit']['dialogue_count']} | **{r['audit']['rubric_score']}/100** |"
        )
    (STAGING_DIR / "series_50_master_plan.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    print(
        json.dumps(
            {
                "total": len(enriched),
                "passed": passed_count,
                "min_score": min_score,
                "total_fatal": total_fatal,
                "blueprint_distribution": bp_counts,
                "master_json": str(master_json),
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
