from __future__ import annotations

import re
import unicodedata
from datetime import datetime
from zoneinfo import ZoneInfo

from affiliate_flow_studio.config import (
    BANNED_HASHTAGS,
    FLOW_VIDEO_PRESETS,
    GOOGLE_FLOW_IMAGE_MODEL,
    HYPE_RED_FLAGS,
)
from affiliate_flow_studio.schemas import (
    AffiliateJobInput,
    AffiliateJobManifest,
    CreditEstimate,
    DNARegistry,
    RubricCriterion,
    RubricReport,
    ScenePlan,
)


def slugify_vi(text: str, max_len: int = 36) -> str:
    text = text.replace("đ", "d").replace("Đ", "D")
    norm = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", norm.lower()).strip("_")
    return (slug[:max_len].strip("_")) or "affiliate_job"


def _detect_niche(product_name: str, ad_brief: str) -> str:
    blob = f"{product_name} {ad_brief}".lower()
    if any(k in blob for k in ["váy", "đầm", "áo", "quần", "giày", "túi", "thời trang", "jean", "sơ mi", "polo", "khoác", "dép"]):
        return "fashion"
    if any(k in blob for k in ["son", "kem", "serum", "sữa rửa mặt", "chống nắng", "mỹ phẩm", "da", "tóc", "nước hoa", "mặt nạ", "trang điểm"]):
        return "beauty"
    if any(k in blob for k in ["nồi", "bếp", "chiên", "máy xay", "gia dụng", "lau nhà", "hút bụi", "bình giữ nhiệt", "chảo", "nhà cửa", "kệ", "giặt"]):
        return "home"
    if any(k in blob for k in ["bé", "mẹ", "bỉm", "sữa", "xe đẩy", "đồ chơi", "ăn dặm"]):
        return "mom_baby"
    if any(k in blob for k in ["tai nghe", "sạc", "điện thoại", "phụ kiện", "loa", "đồng hồ", "bàn phím", "chuột", "đèn"]):
        return "tech"
    return "lifestyle"


def _extract_benefits(inp: AffiliateJobInput) -> list[str]:
    cleaned = [b.strip(" -•\t\r\n") for b in inp.key_benefits if b.strip()]
    if len(cleaned) >= 3:
        return cleaned[:4]
    parts = re.split(r"[\n.;!]+", inp.ad_brief)
    for part in parts:
        p = part.strip(" -•\t")
        if len(p) >= 8 and p not in cleaned:
            cleaned.append(p)
        if len(cleaned) >= 4:
            break
    while len(cleaned) < 3:
        defaults = [
            f"dùng {inp.product_name} gọn nhanh tiết kiệm thời gian mỗi ngày",
            "thiết kế chắc chắn, dễ sử dụng ngay từ lần đầu tiên",
            "phù hợp nhu cầu hằng ngày với mức giá dễ tiếp cận",
        ]
        cleaned.append(defaults[len(cleaned)])
    return cleaned[:4]


def _trim_words(text: str, max_words: int = 12) -> str:
    words = text.split()
    if len(words) <= max_words:
        return text
    return " ".join(words[:max_words]).rstrip(",;:") + "..."


def _build_hashtags(niche: str, product_name: str) -> list[str]:
    base_map = {
        "fashion": ["#thoitrangnu", "#phoidoxinh", "#reviewthat", "#goclamdep"],
        "beauty": ["#chamsocda", "#skincareviet", "#reviewthat", "#lamdep"],
        "home": ["#dogiadung", "#tienichnhacua", "#reviewthat", "#meovat"],
        "mom_baby": ["#mebimsua", "#chambekhoe", "#reviewthat", "#dogiadinh"],
        "tech": ["#phukiencongnghe", "#reviewcongnghe", "#reviewthat", "#tienich"],
        "lifestyle": ["#reviewthat", "#gocchiase", "#tienichhangngay", "#muasamthongminh"],
    }
    tags = list(base_map.get(niche, base_map["lifestyle"]))
    prod_slug = re.sub(r"[^a-z0-9]", "", slugify_vi(product_name, max_len=18))
    if prod_slug and len(prod_slug) >= 3 and prod_slug not in BANNED_HASHTAGS:
        custom_tag = f"#{prod_slug}"
        if custom_tag not in tags:
            tags.append(custom_tag)
    return tags[:5]


def _build_dna(inp: AffiliateJobInput, niche: str, has_model_image: bool) -> DNARegistry:
    setting_by_niche = {
        "fashion": "bright modern Vietnamese city cafe and sunlit minimalist apartment hallway, warm natural daylight",
        "beauty": "clean warm sunlit bathroom vanity mirror with soft morning light and neutral beige tiles",
        "home": "cozy modern Vietnamese apartment kitchen and living room with warm wooden table and natural morning sunlight",
        "mom_baby": "warm sunlit Vietnamese family living room with soft pastel tones and tidy wooden furniture",
        "tech": "clean aesthetic modern workspace desk with warm ambient lamp and natural window light",
        "lifestyle": "cozy sunlit modern Vietnamese home interior with warm natural daylight and clean background",
    }
    default_model = (
        "Exact same Vietnamese person from the uploaded model reference image (preserve identical face, hairstyle, skin tone, build, and outfit styling)"
        if has_model_image
        else "Friendly 26-year-old Vietnamese creator with natural warm smile, neat casual outfit, expressive authentic facial reactions"
    )
    if inp.model_visual_notes.strip():
        char_dna = f"{default_model}. Additional model traits: {inp.model_visual_notes.strip()}"
    else:
        char_dna = default_model

    prod_extra = f" Visual details: {inp.product_visual_notes.strip()}." if inp.product_visual_notes.strip() else ""
    prod_dna = (
        f"Exact product '{inp.product_name}' from the uploaded product reference image — preserve exact silhouette, color, material texture, and proportions.{prod_extra} "
        "Do NOT distort labels, do NOT invent gibberish text, keep product clean and true to real TikTok Shop item."
    )

    style_dna = (
        f"Vertical 9:16 portrait video, authentic handheld 35mm smartphone look, {setting_by_niche.get(niche, setting_by_niche['lifestyle'])}, "
        "shallow depth of field, natural skin texture, realistic everyday motion, no glossy CGI plastic look, no on-screen text or watermarks."
    )

    return DNARegistry(
        character_dna=char_dna,
        product_dna=prod_dna,
        style_and_lighting_dna=style_dna,
        consistency_rules=[
            "Luôn gắn đồng thời ảnh sản phẩm thật + ảnh mẫu model trong mục Thành phần (Ingredients) của Google Flow.",
            "Tạo trước 4 ảnh Keyframe 9:16 bằng Nano Banana 2.1 (0 tín dụng) rồi đưa vào chế độ Khung hình (Bắt đầu) khi gen Veo 3.1 - Lite.",
            "Không để AI vẽ chữ/giá tiền lên hình video; toàn bộ chữ & phụ đề khóa Safe Zone <= 71% sẽ do studio tự vẽ sắc nét.",
            "Với cảnh 3 cận sản phẩm, khuyến nghị xen thêm 2–4 giây clip quay sản phẩm thật bằng điện thoại nếu có.",
        ],
    )


def _estimate_credits(inp: AffiliateJobInput, scenes_count: int = 4) -> CreditEstimate:
    preset = FLOW_VIDEO_PRESETS[inp.flow_model]
    per_clip = int(preset["credits_per_clip"])
    total_credits = scenes_count * inp.outputs_per_scene * per_clip
    est_videos = 23700 // max(1, total_credits)
    return CreditEstimate(
        image_model=GOOGLE_FLOW_IMAGE_MODEL,
        image_credits=0,
        video_model_ui=preset["ui_model_name"],
        video_resolution=preset["resolution"],
        scene_duration_sec=int(preset["duration_sec"]),
        scenes_count=scenes_count,
        outputs_per_scene=inp.outputs_per_scene,
        credits_per_clip=per_clip,
        total_video_credits=total_credits,
        estimated_videos_per_23700=est_videos,
    )


def audit_affiliate_job(manifest: AffiliateJobManifest) -> RubricReport:
    fatal_errors: list[str] = []
    criteria: list[RubricCriterion] = []

    # 1. Traffic-First & Độ khớp Tệp Affiliate (20đ)
    s1 = 20
    first_vo = manifest.scenes[0].voiceover_vi.lower() if manifest.scenes else ""
    hook_blob = f"{manifest.hook_top_pill} {first_vo} {manifest.tiktok_caption}".lower()
    if any(flag in hook_blob for flag in HYPE_RED_FLAGS):
        fatal_errors.append("Chứa từ khóa hype/sai chính tả gây flop ('tiền tỷ', 'bán hành', 'affilate'...).")
        s1 -= 10
    if any(bad in first_vo for bad in ["bên em bán", "mua ngay đi", "giá chỉ còn"]):
        fatal_errors.append("Rao bán lộ liễu ngay 0–3 giây đầu (vi phạm tư duy Traffic-First Affiliate kiểu mới).")
        s1 -= 8
    criteria.append(RubricCriterion(name="1. Tư duy Traffic-First & Độ khớp Tệp Affiliate", score=max(0, s1), max_score=20, note="Mở bằng tình huống/nỗi đau đời thường, không rao bán thô ở giây đầu."))

    # 2. Hook 3 Lớp & Khóa DNA Nhân vật/Sản phẩm (25đ)
    s2 = 0
    if manifest.hook_top_pill.strip():
        s2 += 8
    if manifest.dna.character_dna.strip() and manifest.dna.product_dna.strip():
        s2 += 10
    if len(manifest.scenes) >= 4 and all(len(sc.flow_video_prompt) >= 40 for sc in manifest.scenes):
        s2 += 7
    else:
        fatal_errors.append("Thiếu đủ 4 cảnh có prompt khóa DNA chi tiết.")
    criteria.append(RubricCriterion(name="2. Hook 3 Lớp (0–3s) & Master DNA Lock", score=s2, max_score=25, note="Đủ Top Pill tương phản + Character/Product DNA Lock xuyên suốt 4 cảnh."))

    # 3. Mạch Chuyện, Nhịp Dựng & Lồng Sản phẩm Tự nhiên (20đ)
    total_dur = sum(sc.duration_sec for sc in manifest.scenes)
    s3 = 20 if 24 <= total_dur <= 48 and len(manifest.scenes) == 4 else 14
    criteria.append(RubricCriterion(name="3. Mạch Chuyện 4 Cảnh & Lồng Sản phẩm Tự nhiên", score=s3, max_score=20, note=f"Tổng thời lượng dự kiến ~{total_dur}s (4 cảnh chuyển góc liên tục)."))

    # 4. Safe Zone Giỏ hàng (y <= 71%) & Voice-Led 100% (20đ)
    all_voiced = all(bool(sc.voiceover_vi.strip()) for sc in manifest.scenes)
    all_sub_ok = all(1 <= len(sc.subtitle_text.split()) <= 16 for sc in manifest.scenes)
    s4 = 0
    if all_voiced:
        s4 += 12
    else:
        fatal_errors.append("Có cảnh trống giọng dẫn tiếng Việt (cấm clip AI câm như lỗi #10).")
    if all_sub_ok:
        s4 += 8
    else:
        s4 += 4
    criteria.append(RubricCriterion(name="4. Safe Zone Giỏ hàng (<= 71%) & Voice-Led 100%", score=s4, max_score=20, note="Khóa cứng phụ đề & gợi giỏ hàng ở y <= 71%, chừa 29% đáy cho TikTok Shop."))

    # 5. CTA Mềm, Câu hỏi Bình luận & 4–5 Hashtag Sạch (15đ)
    clean_tags = [t.lstrip("#").strip().lower() for t in manifest.hashtags if t.strip()]
    bad_tags = [t for t in clean_tags if t in BANNED_HASHTAGS]
    s5 = 0
    if 4 <= len(clean_tags) <= 5 and not bad_tags:
        s5 += 8
    else:
        fatal_errors.append(f"Hashtag chưa đạt chuẩn 4–5 thẻ sạch (hiện có {len(clean_tags)}, cấm={bad_tags}).")
    if manifest.cta_comment_question.strip():
        s5 += 7
    criteria.append(RubricCriterion(name="5. CTA Mềm, Comment Trigger & 4–5 Hashtag Sạch", score=s5, max_score=15, note=f"{len(clean_tags)} hashtag ngách sạch + câu hỏi kéo bình luận."))

    total_score = sum(c.score for c in criteria)
    passed = total_score >= 80 and len(fatal_errors) == 0
    return RubricReport(total_score=total_score, passed=passed, fatal_errors=fatal_errors, criteria=criteria)


def build_affiliate_job(
    inp: AffiliateJobInput,
    *,
    product_image_rel: str,
    model_image_rel: str | None = None,
) -> AffiliateJobManifest:
    tz = ZoneInfo("Asia/Ho_Chi_Minh")
    now = datetime.now(tz)
    job_id = f"{now.strftime('%Y%m%d_%H%M%S')}_{slugify_vi(inp.product_name, max_len=24)}"

    niche = _detect_niche(inp.product_name, inp.ad_brief)
    benefits = _extract_benefits(inp)
    b1, b2, b3 = benefits[0], benefits[1], benefits[2]
    offer_suffix = f" ({inp.price_or_offer.strip()})" if inp.price_or_offer.strip() else ""

    preset = FLOW_VIDEO_PRESETS[inp.flow_model]
    scene_dur = int(preset["duration_sec"])
    dna = _build_dna(inp, niche, has_model_image=bool(model_image_rel))
    hashtags = _build_hashtags(niche, inp.product_name)

    if inp.blueprint == "A1":
        hook_pill = _trim_words(f"Mẹo cực nhàn với {inp.product_name}", 7)
        cta_q = f"Nhà bạn đã dùng thử {inp.product_name} kiểu này chưa? Comment chia sẻ nhé!"
        scene_specs = [
            (
                "Cảnh 1 — Hook Tình huống Đời thường (0–8s)",
                f"Tưởng hôm nay lại tốn cả buổi loay hoay vì chuyện nhỏ này, ai ngờ đổi sang cách này gọn hẳn luôn mọi người ạ.",
                "Tưởng tốn cả buổi — ai ngờ gọn hẳn!",
                "Medium close-up slight handheld push-in showing authentic relatable everyday frustration before the solution",
                f"Photorealistic 9:16 vertical still keyframe. {dna.character_dna}. Relatable everyday moment in the setting, slightly tired or puzzled expression dealing with a daily hassle before discovering the solution. {dna.style_and_lighting_dna}",
                f"Smooth natural handheld smartphone motion. Using the start keyframe, the Vietnamese character sighs slightly with a relatable expression, looks up as an idea hits, and reaches off-camera toward the side. Natural eye blinks and realistic breathing. {dna.style_and_lighting_dna}",
                "",
                False,
            ),
            (
                "Cảnh 2 — Xuất hiện Sản phẩm & Giải quyết Nút thắt",
                f"Bí kíp là em {inp.product_name} này đây: {_trim_words(b1, 14)}. Cầm lên dùng một phát thấy khác biệt ngay.",
                f"{_trim_words(b1, 10)}",
                "Smooth medium shot following the character naturally holding and introducing the product in use",
                f"Photorealistic 9:16 vertical still keyframe. {dna.character_dna} smiling naturally while holding and using {dna.product_dna}. Clear natural hand grip, product cleanly visible in center-left frame. {dna.style_and_lighting_dna}",
                f"Natural steady camera movement. The character effortlessly demonstrates {inp.product_name} in real daily use with relaxed confident hands, genuine satisfied smile as it works smoothly. Keep product shape and color 100% locked. {dna.style_and_lighting_dna}",
                "Nếu bạn có clip 2–3 giây tự quay tay cầm sản phẩm thật, hãy tải lên ở mục 'Clip quay sản phẩm thật' để ghép tăng độ uy tín.",
                False,
            ),
            (
                "Cảnh 3 — Cận Công dụng & Chi tiết Đáng tiền",
                f"Điểm mình mê nhất là {_trim_words(b2, 13)}, thêm khoản {_trim_words(b3, 12)} nên dùng hằng ngày cực kỳ sướng tay.",
                f"Cận chi tiết: {_trim_words(b2, 9)}",
                "Clean slow close-up pan highlighting real product texture, build quality, and practical result",
                f"Photorealistic 9:16 vertical close-up product-in-hand keyframe. Close-up of {dna.product_dna} being used cleanly by the character's hands, showing fine material texture and neat finish in warm natural light. {dna.style_and_lighting_dna}",
                f"Gentle macro close-up camera glide across {inp.product_name} while in action, highlighting crisp texture, quality finish, and effortless result with zero distortion. {dna.style_and_lighting_dna}",
                "Khuyến nghị ưu tiên chèn clip quay cận sản phẩm thật (2–4s) tại Cảnh 3 để khớp 100% hàng khách nhận từ giỏ TikTok Shop.",
                False,
            ),
            (
                "Cảnh 4 — Phản ứng Hài lòng + Gợi Giỏ hàng Mềm",
                f"Xong gọn trong tích tắc{offer_suffix}. Mẫu {inp.product_name} chuẩn này mình để sẵn ở giỏ góc trái cho bạn nào cần tham khảo nha!",
                "Gọn trong tích tắc — lưu lại ngay nhé!",
                "Warm medium shot pulling back slightly as the character smiles proudly enjoying the tidy result",
                f"Photorealistic 9:16 vertical still keyframe. {dna.character_dna} looking genuinely happy and relaxed next to {dna.product_dna} after finishing effortlessly, warm authentic smile toward camera. {dna.style_and_lighting_dna}",
                f"Warm natural handheld camera shot. The character smiles brightly at the camera, gives a subtle natural nod of satisfaction while keeping {inp.product_name} neatly visible on the left side of the frame. {dna.style_and_lighting_dna}",
                "",
                True,
            ),
        ]
    elif inp.blueprint == "A2":
        hook_pill = _trim_words(f"Tình huống gấp và cú cứu của {inp.product_name}", 8)
        cta_q = "Bạn có hay gặp cảnh gấp rút kiểu này không? Comment bên dưới nhé!"
        scene_specs = [
            (
                "Cảnh 1 — Mini-Drama Hook (0–8s)",
                "Còn đúng năm phút nữa là tới giờ quan trọng mà nhìn lại vẫn chưa đâu vào đâu, đúng kiểu rối tung lên luôn.",
                "Còn 5 phút mà vẫn chưa xong!",
                "Dynamic slightly hurried handheld medium shot capturing real urgency and tension",
                f"Photorealistic 9:16 vertical still keyframe. {dna.character_dna} checking watch or phone with a surprised urgent expression in a realistic busy moment. {dna.style_and_lighting_dna}",
                f"Dynamic authentic handheld motion. The character glances quickly at the time with playful urgency, pauses, then eyes light up remembering a quick lifesaver. {dna.style_and_lighting_dna}",
                "",
                False,
            ),
            (
                "Cảnh 2 — Bẻ lái Nhanh bằng Sản phẩm Cứu cánh",
                f"May sao có sẵn {inp.product_name} ngay cạnh. Chỉ cần thao tác nhẹ một cái là xử lý gọn vì {_trim_words(b1, 13)}.",
                f"Cứu cánh kịp lúc: {_trim_words(b1, 8)}",
                "Crisp medium tracking shot as the character pulls out and uses the product smoothly",
                f"Photorealistic 9:16 vertical still keyframe. {dna.character_dna} quickly picking up and using {dna.product_dna} with focused relieved expression, product prominently clear. {dna.style_and_lighting_dna}",
                f"Smooth energetic camera push-in as the character uses {inp.product_name} smoothly and swiftly, tension turning immediately into visible relief. Keep product identical to reference. {dna.style_and_lighting_dna}",
                "",
                False,
            ),
            (
                "Cảnh 3 — Biến đổi Trước/Sau & Điểm Ăn tiền",
                f"Nhìn kỹ nè: {_trim_words(b2, 13)}, lại còn {_trim_words(b3, 12)} nữa nên mang theo lúc nào cũng yên tâm.",
                f"Kết quả rõ rệt: {_trim_words(b2, 8)}",
                "Clean slow close-up showing the crisp finished result and product detail",
                f"Photorealistic 9:16 vertical close-up keyframe highlighting {dna.product_dna} and the neat polished result right next to it in crisp daylight. {dna.style_and_lighting_dna}",
                f"Steady cinematic smartphone close-up gliding smoothly over {inp.product_name} and the clean finished result, zero warping, authentic lighting. {dna.style_and_lighting_dna}",
                "Chèn 2–4s clip cận cảnh sản phẩm thật ở đây sẽ tăng tỷ lệ bấm giỏ hàng cực mạnh.",
                False,
            ),
            (
                "Cảnh 4 — Bước ra Tự tin + Gợi Giỏ hàng Mềm",
                f"Vừa kịp giờ mà vẫn cực kỳ chỉnh chu{offer_suffix}. Ai hay bận rộn nhớ lưu lại, mình gắn sẵn giỏ góc trái nhé!",
                "Kịp giờ & chỉnh chu — lưu liền nha!",
                "Confident medium tracking shot as the character smiles ready to head out",
                f"Photorealistic 9:16 vertical still keyframe. {dna.character_dna} looking polished, confident, and smiling warmly while holding or wearing {dna.product_dna}. {dna.style_and_lighting_dna}",
                f"Smooth confident handheld shot as the character gives a relaxed smile to the camera and steps forward smoothly, product clearly visible. {dna.style_and_lighting_dna}",
                "",
                True,
            ),
        ]
    else:  # A3 Upgraded Batch Product/Fashion AI Showcase
        hook_pill = _trim_words(f"Review nhanh {inp.product_name} có đáng không?", 8)
        cta_q = "Bạn thích phiên bản hay cách phối nào hơn? Comment mình tư vấn nhé!"
        scene_specs = [
            (
                "Cảnh 1 — Hook Nỗi đau + Lên Dáng/Bối cảnh Thật",
                f"Bạn nào đang tìm một mẫu {_trim_words(inp.product_name, 6)} vừa đẹp vừa tiện thì xem kỹ phom thực tế này nhé.",
                f"Xem thực tế {inp.product_name} lên dáng!",
                "Natural full-to-medium lifestyle tracking shot in a bright real-world scene, never stiff static pose",
                f"Photorealistic 9:16 vertical lifestyle keyframe. {dna.character_dna} naturally wearing or presenting {dna.product_dna} in an authentic sunlit everyday setting, candid relaxed movement. {dna.style_and_lighting_dna}",
                f"Smooth natural smartphone tracking motion. The character walks slightly forward or turns naturally in bright daylight showing off {inp.product_name} effortlessly with a friendly expression. {dna.style_and_lighting_dna}",
                "",
                False,
            ),
            (
                "Cảnh 2 — Góc Chuyển động & Điểm Đáng tiền #1",
                f"Điểm ăn tiền đầu tiên là {_trim_words(b1, 14)}, nhìn góc nào cũng gọn gàng và rất tôn dáng.",
                f"Điểm #1: {_trim_words(b1, 9)}",
                "Gentle 30-degree side orbit highlighting silhouette, fit, and natural ergonomics",
                f"Photorealistic 9:16 vertical three-quarter angle keyframe of {dna.character_dna} interacting naturally with {dna.product_dna}, crisp form and accurate colors. {dna.style_and_lighting_dna}",
                f"Gentle realistic orbit camera movement showing the side profile and practical form of {inp.product_name} in motion, preserving exact design details. {dna.style_and_lighting_dna}",
                "",
                False,
            ),
            (
                "Cảnh 3 — Cận Chất liệu & Ứng dụng Thực tế",
                f"Soi cận chất liệu nè: {_trim_words(b2, 13)}, kết hợp {_trim_words(b3, 12)} nên xài đi làm hay đi chơi đều hợp.",
                f"Cận chất liệu: {_trim_words(b2, 9)}",
                "Crisp macro close-up tilt focusing strictly on authentic surface texture and craftsmanship",
                f"Photorealistic 9:16 vertical close-up detail keyframe of {dna.product_dna} held gently in natural light, sharp focus on fabric weave or material finish. {dna.style_and_lighting_dna}",
                f"Slow steady close-up camera tilt revealing fine texture, stitching, or surface finish of {inp.product_name} with sharp focus and zero artifacts. {dna.style_and_lighting_dna}",
                "Rất nên chèn 2–4s clip quay thật cận chất liệu vải/bề mặt tại Cảnh 3 để chuẩn hàng TikTok Shop.",
                False,
            ),
            (
                "Cảnh 4 — Chốt Ứng dụng + Gợi Tư vấn Size/Mẫu",
                f"Tầm giá này{offer_suffix} quá hời cho một món dùng quanh năm. Mẫu chuẩn mình để ngay giỏ góc trái, cần tư vấn cứ bình luận nha!",
                "Dùng quanh năm — comment để tư vấn!",
                "Warm medium shot smiling toward camera with natural relaxed gesture",
                f"Photorealistic 9:16 vertical still keyframe. {dna.character_dna} smiling warmly at the camera in a second casual context with {dna.product_dna} neatly framed. {dna.style_and_lighting_dna}",
                f"Warm steady handheld close-medium shot as the character smiles warmly and nods naturally, keeping {inp.product_name} clearly visible. {dna.style_and_lighting_dna}",
                "",
                True,
            ),
        ]

    scenes: list[ScenePlan] = []
    for idx, (role, vo, sub, cam, nb_prompt, vid_prompt, broll_tip, show_cart) in enumerate(scene_specs, start=1):
        scenes.append(
            ScenePlan(
                scene_index=idx,
                role=role,
                duration_sec=scene_dur,
                top_pill_text=hook_pill,
                subtitle_text=sub,
                voiceover_vi=vo,
                camera_motion=cam,
                nano_banana_prompt=nb_prompt,
                flow_video_prompt=vid_prompt,
                flow_mode_recommended="Khung hình" if inp.use_nano_banana_keyframes else "Thành phần",
                show_cart_hint=show_cart,
                cart_hint_text="👇 Xem mẫu ở giỏ góc trái nhé!" if show_cart else "",
                real_product_broll_tip=broll_tip,
            )
        )

    caption = (
        f"{_trim_words(hook_pill, 9)} — xem hết để thấy điểm đáng tiền của {inp.product_name} nhé! "
        f"{' '.join(hashtags)}"
    )

    credit_estimate = _estimate_credits(inp, scenes_count=len(scenes))

    manifest = AffiliateJobManifest(
        job_id=job_id,
        created_at=now.strftime("%Y-%m-%d %H:%M:%S %z"),
        status="planned",
        input=inp,
        product_image=product_image_rel,
        model_image=model_image_rel,
        dna=dna,
        hook_top_pill=hook_pill,
        tiktok_caption=caption,
        hashtags=hashtags,
        cta_comment_question=cta_q,
        credit_estimate=credit_estimate,
        rubric=RubricReport(total_score=0, passed=False),
        scenes=scenes,
        agent_trigger_command=(
            f"Chạy tự động Google Flow Ultra cho job {job_id} "
            f"(upload ảnh SP + Model, gen 4 keyframe Nano Banana 2.1 [0 credit] + 4 clip {credit_estimate.video_model_ui} 9:16, "
            f"tải về và tự ghép MP4 Affiliate hoàn chỉnh)"
        ),
    )
    manifest.rubric = audit_affiliate_job(manifest)
    return manifest


def render_flow_runbook_markdown(manifest: AffiliateJobManifest) -> str:
    ce = manifest.credit_estimate
    lines = [
        f"# Google Flow Ultra Runbook — `{manifest.job_id}`",
        "",
        f"- **Sản phẩm:** {manifest.input.product_name}",
        f"- **Blueprint Affiliate Kiểu Mới:** `{manifest.input.blueprint}` · **Rubric:** `{manifest.rubric.total_score}/100` (`{'PASSED' if manifest.rubric.passed else 'FAILED'}`)",
        f"- **Dự toán tín dụng Google Flow Ultra:** `{ce.image_credits}` tín dụng ảnh (`{ce.image_model}`) + **`{ce.total_video_credits}` tín dụng video** (`{ce.video_model_ui}`, `{ce.scene_duration_sec}s`, `x{ce.outputs_per_scene}`, `9:16`)",
        f"- **Ảnh sản phẩm:** `{manifest.product_image}`",
        f"- **Ảnh mẫu model:** `{manifest.model_image or 'Chưa tải lên (tự sinh từ CHARACTER_DNA)'}`",
        "",
        "## 1. Master DNA Lock",
        f"- **CHARACTER_DNA:** {manifest.dna.character_dna}",
        f"- **PRODUCT_DNA:** {manifest.dna.product_dna}",
        f"- **STYLE_AND_LIGHTING_DNA:** {manifest.dna.style_and_lighting_dna}",
        "",
        "## 2. Quy trình 2 Tầng trên Tab `flow.google.com`",
        "1. Bấm `+` → Tải `product` và `model` lên kho **Thành phần**.",
        f"2. Chuyển chế độ **Hình ảnh** → Chọn **`{ce.image_model}` (`0` tín dụng)** → Tỷ lệ **`9:16`** → Gắn 2 ảnh Thành phần → Chạy 4 prompt Keyframe bên dưới và lưu 4 ảnh tốt nhất.",
        f"3. Chuyển chế độ **Video** → Chọn loại **`Khung hình`** (gắn ảnh Keyframe tương ứng vào `Bắt đầu`) → Tỷ lệ **`9:16`** → Chọn model **`{ce.video_model_ui}`** (`{ce.scene_duration_sec} giây`, `x{ce.outputs_per_scene}`) → Chạy 4 prompt Video bên dưới và tải 4 file `.mp4` đẹp nhất lưu vào thư mục `clips/scene_01.mp4 .. scene_04.mp4`.",
        f"4. Chạy lắp ráp MP4 hoàn chỉnh: `python -m affiliate_flow_studio.cli assemble {manifest.job_id}`",
        "",
        "## 3. Chi tiết 4 Cảnh (Prompt + Thoại + Phụ đề Safe Zone `<= 71%`)",
        "",
    ]
    for sc in manifest.scenes:
        lines.extend(
            [
                f"### {sc.role}",
                f"- **Phụ đề cứng (`y <= 71%`):** `{sc.subtitle_text}`",
                f"- **Voice-over tiếng Việt:** \"{sc.voiceover_vi}\"",
                f"- **Prompt Ảnh Keyframe (`{ce.image_model}` · `0` credit · `9:16`):**",
                "```text",
                sc.nano_banana_prompt,
                "```",
                f"- **Prompt Video (`{ce.video_model_ui}` · `{sc.duration_sec}s` · `9:16` · `{sc.flow_mode_recommended}`):**",
                "```text",
                sc.flow_video_prompt,
                "```",
                "",
            ]
        )
    lines.extend(
        [
            "## 4. Caption & Hashtag Chuẩn Đăng",
            f"- **Caption:** `{manifest.tiktok_caption}`",
            f"- **Gợi bình luận:** `{manifest.cta_comment_question}`",
        ]
    )
    return "\n".join(lines)
