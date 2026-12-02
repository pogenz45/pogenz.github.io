---
name: new-style-ai-affiliate-video
description: >-
  Standalone, isolated skill for creating new-style AI Affiliate videos on TikTok,
  Facebook Reels, and YouTube Shorts (traffic-first AI character/story series leading
  to soft affiliate & product cart, 4-step ChatGPT 10-episode prompt factory with
  Character/Product DNA Lock, batch AI video generation, upgraded voice-led product
  showcases, and TikTok Shop Cart Safe Zone <= 71%). Completely independent from and
  zero-impact on existing emulator_bot, custom_video_bot, or uploader_bot tools.
---

# Kỹ năng Sản xuất Video Affiliate AI Kiểu Mới (`new-style-ai-affiliate-video`)

> **Phạm vi Độc lập Tuyệt đối (Zero-Impact Isolation):**  
> Skill này hoạt động **100% độc lập**, **KHÔNG can thiệp**, **KHÔNG sửa đổi** quy chuẩn `always_on`, mã nguồn hay quy trình vận hành của bất kỳ tool cũ nào (`emulator_bot/`, `custom_video_bot/`, `uploader_bot/`, `remotion_renderer/`, hay các skill hiện có). Chỉ kích hoạt khi người dùng yêu cầu lên ý tưởng, viết kịch bản, thiết kế prompt hàng loạt, audit hoặc sản xuất **video Affiliate AI kiểu mới**.

Quy trình thực chiến **7 bước** tạo **Video Affiliate Kiểu Mới bằng AI** (`9:16` · `1080×1920`) — rút ra trực tiếp từ dữ liệu đối chiếu **38/38 video** và **10 video mổ xẻ sâu** của `@khositainguyengiare` (kênh thực chiến demo quy trình làm video AI & Affiliate với **`241.4K` views**, `6` Mega Outlier `16.4K–66.9K`, `Save/Like = 59%–83%`), giúp vượt thoát hoàn toàn cái bẫy **Affiliate kiểu cũ chết view (`524–1,298` views)** để chuyển sang mô hình **Affiliate AI kiểu mới kéo triệu view & chuyển đổi bền vững**.

> **Tài liệu tham chiếu đi kèm (Progressive Disclosure — chỉ mở khi tới bước tương ứng):**
> - Quy chuẩn **Khóa Nhân vật/Sản phẩm (DNA Lock)**, **Safe Zone Giỏ hàng TikTok Shop (`y <= 71%`)** & Pipeline sản xuất độc lập: [visual-and-production-spec.md](./references/visual-and-production-spec.md)
> - Kho mẫu Hook 0–3s, **4 Khung kịch bản Affiliate Kiểu Mới (`A1–A4`)**, **Bộ 3 Prompt ChatGPT đẻ 10 tập hàng loạt** & Đối chiếu Thắng/Thua: [script-and-hook-blueprints.md](./references/script-and-hook-blueprints.md)
> - **Quy trình Tự động Chạy Google Flow Ultra (`affiliate_flow_studio/` — Web Form dán ảnh SP + Model → Nano Banana 2.1 `0` credit + Veo 3.1 - Lite `40` credit → Tự ghép MP4):** [google-flow-ultra-automation.md](./references/google-flow-ultra-automation.md)
> - **Khung Kịch bản Đa Ngành Chống Gậy & Chống Khóa Acc (`Thời trang` · `Hàng tiêu dùng` · `Hàng điện tử` — Bộ lọc từ cấm ASR/OCR & Prompt Guardrails):** [multi-niche-anti-strike-framework.md](./references/multi-niche-anti-strike-framework.md)
> - Kho dữ liệu phân tích gốc 38 video `@khositainguyengiare`: [deep_analysis_report.md](../../../training_data/deep_format_analyzer/khositainguyengiare_ai_tool_workflow/deep_analysis_report.md)

---

## Tại sao Phải Chuyển sang "Affiliate Kiểu Mới"? (Bằng chứng A/B `21.9x`)

Dữ liệu thực tế ngay trên cùng 1 kênh (`@khositainguyengiare`) cho thấy sự phân hóa khốc liệt giữa 2 cách làm video Affiliate bằng AI:

| Tiêu chí | Affiliate Kiểu Cũ *(Bị bóp reach — `median = 918` views)* | Affiliate Kiểu Mới *(Bùng traffic — `median = 20,100` views, **gấp `21.9x`**)* |
|---|---|---|
| **Mở đầu 0–3s** | Clip mẫu AI đứng tạo dáng mặc đầm (`#10` `524` views), dán link áo polo/nước giặt (`#1` `1,298` views), hoặc dán chữ chào mua / `"Tiền tỷ"` (`#9` `1,039` views). | **Traffic-First (Kéo xem trước, bán sau):** Mở bằng câu chuyện gia đình ấm áp (`Linh Mít Daily` `2.1M` followers, `2.9M–14M` views/clip), tình huống hài nhân vật cố định, hoặc phim ngắn AI drama (`#6` `17.9K`, `#12` `30.6K`, `#8` `20.1K`). |
| **Quy trình ý tưởng** | Nghĩ rời rạc từng sản phẩm, mau cạn ý tưởng, làm thủ công từng clip. | **Nhà máy 4 bước:** Lọc 10–20 clip triệu view cùng tệp → ChatGPT giải mã DNA → **Đẻ bảng chọn 10 tập nối tiếp** → Chia 3–6 cảnh viết Prompt khóa nhân vật chạy hàng loạt (`50–150+` clip). |
| **Cách ghép sản phẩm** | Bán thẳng mặt từ giây 1 → người xem lướt ngay, tỷ lệ xem hết thấp. | **Lồng ghép tự nhiên (Soft Integration):** Sản phẩm là đạo cụ/giải pháp xuất hiện đúng lúc giải quyết nút thắt câu chuyện, hoặc dùng series kéo tệp follower nóng rồi gắn giỏ hàng/link bio. |
| **Âm thanh & Nhãn AI** | Clip AI thô 10–20s tắt tiếng / mất nhạc (`#10`), dễ bị gắn `Contains AI-generated media`, `0` comment. | Ghép nhiều cảnh ngắn `10s` thành câu chuyện hoàn chỉnh `25–60s` có **giọng kể chuyện tự nhiên 100%**, nhạc bản quyền sạch và nhịp dựng biến đổi gốc (transformative edit). |
| **Safe Zone Giỏ hàng** | Đẩy chữ xuống `73%–85%` → bị **Giỏ hàng TikTok Shop (Anchor)**, Auto-Caption và mô tả đè nát chữ. | **Khóa cứng toàn bộ phụ đề & CTA ở `y <= 71%`**, chừa trọn `29%` đáy cho thẻ Giỏ hàng TikTok Shop & UI nền tảng! |

---

## Quy trình 7 Bước Sản xuất Video Affiliate AI Kiểu Mới

### Bước 1 — Chọn Đúng Định dạng Affiliate Kiểu Mới (`A1`–`A4`) Theo Mục tiêu Kênh
Không làm 1 kiểu duy nhất cho mọi mục tiêu — chọn đúng **1 trong 4 Blueprint** dưới đây:

| Mã | Định dạng Affiliate Kiểu Mới | Thời lượng vàng | Mục tiêu chiến lược | Khi nào dùng? |
|---|---|---:|---|---|
| **`A1`** | **Story-First Soft Affiliate (Chuỗi Nhân vật Đời thường)** | **`20–45s`** *(ghép 2–4 cảnh 10s)* | Kéo triệu view đại chúng → nuôi kênh/gắn giỏ hàng đồ gia dụng, mẹ & bé, thực phẩm, đời sống | Xây kênh Affiliate bền vững như mô hình gia đình (`Linh Mít Daily`) hoặc nhân vật hài cố định (`Chó–Trâu–Lợn`). |
| **`A2`** | **AI Mini-Drama → Product Bridge (Phim ngắn dẫn Sản phẩm)** | **`35–60s`** | Kéo Watch Time + bình luận tranh luận → bẻ lái sang sản phẩm ở giây 20–45 | Ngách làm đẹp, thời trang, sức khỏe, đồ tiện ích nhà cửa (gắn drama công sở, mẹ bỉm, tổng tài, xuyên không — mẫu `#6` `17.9K`). |
| **`A3`** | **Upgraded Batch Product/Fashion AI Showcase (Đã vá 4 lỗi Flop)** | **`25–40s`** | Sản xuất số lượng lớn clip review/thử đồ không cần thuê mẫu, vẫn giữ chuyển đổi trực tiếp | Khi cần ra `10–30` clip/ngày cho giỏ hàng Shopee/TikTok Shop — **BẮT BUỘC** có Hook nỗi đau + Voice-over thật + 3 góc cảnh sống động (cấm clip câm `#10`!). |
| **`A4`** | **Affiliate Behind-the-Scenes / Case-Study Workflow** | **`49–120s`** | Xây kênh cá nhân KOC/chia sẻ quy trình làm Affiliate AI để kéo follower, Save (`64–83%`) & cộng đồng | Khi làm kênh chia sẻ kiến thức xây kênh Affiliate AI theo kiểu Desk-POV (`#3`, `#8`, `#12`, `#2`). |

---

### Bước 2 — Giải mã DNA Từ `10–20` Video Thắng Cùng Tệp Khách hàng (Bước 1–2 Nhà máy)
Thay vì tự đoán nội dung, áp dụng đúng quy trình đã kiểm chứng tại Video `#8` & `#12`:
1. **Chọn 1 kênh/format đang tăng trưởng mạnh** có **đúng tệp khách hàng mua sản phẩm Affiliate của bạn** (vd: bán đồ bếp/mẹ bé → chọn kênh gia đình ấm áp; bán thời trang/mỹ phẩm → chọn kênh tình huống công sở/biến hình; bán đồ gia dụng thông minh → chọn kênh mẹo vặt/hài gia đình).
2. **Lọc `10–20` video view cao nhất** của kênh mẫu → ghi lại/phân tích 4 trục DNA:
   - **Hook 0–3s:** Tình huống mở màn hoặc câu nói gây tò mò ngay giây 1 là gì?
   - **Nhân vật cố định (Character DNA):** Độ tuổi, ngoại hình, trang phục, tính cách lặp lại qua mọi tập?
   - **Bối cảnh (Setting):** 1–2 bối cảnh quen thuộc dễ nhận diện (căn bếp ánh sáng ấm, bàn trà gara, phòng thử đồ sáng...)?
   - **Nhịp cao trào & Cú chốt:** Cao trào ở giây nào, cú twist kết thúc ra sao?

---

### Bước 3 — Khóa Nhân vật & Sản phẩm (`Master DNA Registry`) Để Tránh Lỗi Biến dạng AI
Một trong những nỗi đau lớn nhất ghi nhận trực tiếp từ bình luận người dùng thật (`#8` `@subin._.94` & `#6` `Góc nhỏ của Nga`: *"sao tạo video nhân vật không đồng nhất với ảnh mẫu ban đầu?"*) xuất phát từ việc viết prompt rời rạc giữa các cảnh.
Mở [visual-and-production-spec.md](./references/visual-and-production-spec.md) mục **Master DNA Registry** và khóa cứng 3 khối trước khi sinh hàng loạt:
1. **`CHARACTER_DNA` (Bất biến mọi cảnh):** Mô tả cố định khuôn mặt, kiểu tóc, độ tuổi, kính/phụ kiện, trang phục cụ thể (kèm `Reference Image` góc thẳng + góc nghiêng sắc nét nếu công cụ hỗ trợ Image-to-Video / Character Ref).
2. **`PRODUCT_DNA` (Bất biến khi gắn Affiliate):** Màu sắc chính xác, kiểu dáng, chất liệu, vị trí cầm/mặc sản phẩm thật (không để AI tự bịa logo méo hoặc đổi màu sản phẩm gây sai hàng trên giỏ TikTok Shop!).
3. **`ENVIRONMENT_LIGHTING_DNA`:** 1 tông ánh sáng cố định (vd: *warm golden kitchen lighting, shallow depth of field, handheld 35mm realistic vertical 9:16*) để khi ghép 3–5 clip `10s` lại không bị "giật tông màu".

---

### Bước 4 — Vận hành "Nhà máy Đẻ Series" (`Bảng chọn 10 tập` → Chia Cảnh & Prompt)
Mở [script-and-hook-blueprints.md](./references/script-and-hook-blueprints.md), sử dụng **Bộ 3 Prompt ChatGPT/LLM chuẩn** (được chuẩn hóa trực tiếp từ màn hình ChatGPT trong Video `#8` & `#12`):
1. **Prompt 1 (Phân tích DNA):** Nạp mô tả/transcript của 10–20 video mẫu để AI hiểu phong cách kể chuyện và tệp người xem.
2. **Prompt 2 (Sinh `Bảng chọn 10 tập`):** Yêu cầu xuất bảng 4 cột: `| Tập | Tình huống Hook 0–3s | Cách lồng Sản phẩm Affiliate tự nhiên | Cú chốt / CTA |` → chọn ra **3 tập đinh nhất** để sản xuất trước.
3. **Prompt 3 (Chia `3–6` Phân cảnh + Prompt Khóa DNA):** Với mỗi tập đã chọn, chia thành `3–6` cảnh (mỗi cảnh `5–10s`), mỗi cảnh có đủ: `[Mô tả hình ảnh kèm CHARACTER_DNA + PRODUCT_DNA]`, `[Góc máy & chuyển động]`, `[Lời thoại / Voice-over tiếng Việt ngắn gọn]`.

---

### Bước 5 — Sản xuất Hàng loạt Độc lập (Batch AI Generation) & Dựng Hậu kỳ Chuẩn Transformative
- **Tạo clip hàng loạt bằng công cụ AI độc lập của bạn** (*Muse / Seedance / Veo 3 / Kling / Sora 2 / công cụ AI video bất kỳ* — **không cần và không đụng vào `emulator_bot` hay `custom_video_bot`**).
- **Quy tắc Hậu kỳ "Biến đổi Gốc" (Giúp kênh Affiliate Bền vững, Không bị bóp reach/gậy nội dung AI thô):**
  - **KHÔNG** đăng nguyên 1 clip AI `10s` thô không tiếng lên TikTok (`#10` flop `524` views, bị gắn nhãn AI, `0` tương tác).
  - **BẮT BUỘC** ghép tối thiểu `2–5` cảnh thành 1 mạch chuyện `20–60s` có cắt nhịp chặt (`2.5–5s/shot` đổi góc máy hoặc biểu cảm), thêm **giọng đọc tiếng Việt có cảm xúc (100% voice-led)**, **phụ đề cứng nổi bật** và **SFX đời thường** (tiếng xèo chảo, bước chân, pop, whoosh) + nhạc nền bản quyền sạch ở `-24 dB` đến `-28 dB`, tổng âm lượng chuẩn `-14 LUFS`.
  - **Kiểm tra sản phẩm thật (nếu gắn Giỏ hàng TikTok Shop):** Ở giây cận cảnh sản phẩm (`A2`/`A3`), khuyến nghị chèn **2–4 giây clip quay thật cận chất liệu/công dụng sản phẩm** xen giữa các cảnh storytelling AI — vừa tăng độ tin tưởng mua hàng gấp đôi, vừa giúp video vượt duyệt giỏ hàng TikTok Shop cực mượt!

---

### Bước 6 — Khóa Safe Zone Giỏ hàng (`y <= 71%`), Caption Sạch & Phễu Bình luận Chuyển đổi
- **Safe Zone Đặc thù Affiliate (`1080×1920`):**
  - **Vùng 1 (`y = 11%–18%`):** Hook Pill ngắn (`1–2` dòng, tương phản cao) nêu tình huống hoặc nỗi đau — tuyệt đối KHÔNG ghi giá bán hay `"Mua ngay đi"` ở đây!
  - **Vùng 2 (`y = 19%–61%`):** Sân khấu chính cho nhân vật AI & sản phẩm (giữ chi tiết quan trọng trong `x = 6%–82%`).
  - **Vùng 3 (`y = 62%–71%`):** Phụ đề cứng 2 dòng (`Be Vietnam Pro Bold`, chữ trắng nhấn vàng trên hộp tối mờ `rgba(10,13,20,0.82)`).
  - **Vùng Đệm Cấm Đè (`y = 72%–100%`):** **Chừa trống 100%** cho **Thẻ Giỏ hàng màu cam TikTok Shop (`Product Anchor`)**, Auto-Caption, Tên kênh & Caption!
- **Caption & `4–5` Hashtag Sạch:**
  - Viết 1 câu tự nhiên gợi tò mò hoặc nhắc nhẹ sản phẩm (*"Đúng món cứu cánh buổi sáng cho nhà có con nhỏ, để sẵn ở góc trái nhé!"*), kiểm tra kỹ **0 lỗi chính tả** (tránh `"bán hành"`, `"Affilate"`).
  - Dùng đúng **`4–5` hashtag ngách sản phẩm/chủ đề** (vd: `#dogiadung #mebim #reviewthat #tienichnhacua #gocchiase`) — tránh spam `#xuhuong`, `#fyp`, `#viral`.
- **Phễu Bình luận Kích Chuyển đổi & Vòng lặp Phần 2:**
  - Gài 1 chi tiết dễ bình luận hoặc hỏi lựa chọn ngắn (*"Nhà mấy bà hay chọn màu trắng hay đen?"* / *"Ai cần link mẫu này ở giỏ góc trái nhé"*).
  - Lấy chính bình luận thắc mắc nhiều nhất dưới clip trước (*"dùng bền không?"*, *"có size lớn không?"*, *"cảnh này làm sao?"*) gắn **Sticker Reply** làm tập tiếp theo (công thức `#12` `30.6K` → `#8` `20.1K`).

---

### Bước 7 — Cổng Kiểm duyệt Rubric 100 Điểm (Bắt Buộc `>= 80/100` & `0` Lỗi Tử Huyệt)

| Tiêu chí | Điểm tối đa | Chuẩn đạt tối đa |
|---|---:|---|
| 1. Tư duy Traffic-First & Độ khớp Tệp Affiliate (`A1–A4`) | **20 đ** | Mở bằng câu chuyện/nỗi đau/drama đại chúng đúng tệp khách mua; KHÔNG bán hàng thô ngay giây 1 hay làm tờ rơi bảng giá. |
| 2. Hook 3 Lớp (`0–3s`) & Độ Sắc nét Hình ảnh / DNA Lock | **25 đ** | 3s đầu có chuyển động/tình huống hút mắt + Top Pill gọn + câu thoại mở Open Loop; nhân vật & sản phẩm đồng nhất DNA giữa các cảnh. |
| 3. Mạch Chuyện, Nhịp Dựng & Lồng Sản phẩm Tự nhiên | **20 đ** | Thời lượng đúng khung (`20–60s` cho `A1–A3`, `49–120s` cho `A4`); chuyển cảnh mỗi `3–8s` (hoặc đổi bước rõ); sản phẩm xuất hiện mượt mà, trung thực công dụng. |
| 4. Safe Zone Giỏ hàng (`y <= 71%`) & Âm thanh Voice-Led Sạch | **20 đ** | 100% chữ/phụ đề nằm trên `y <= 71%`, chừa phải `>= 18%` (không đè thẻ Giỏ hàng TikTok Shop); giọng dẫn rõ 100%, nhạc bản quyền sạch `-14 LUFS`, 0 frame đen. |
| 5. CTA Chuyển đổi Mềm, Save/Comment Trigger & `4–5` Hashtag | **15 đ** | Có lý do bấm Lưu/Bình luận tự nhiên, chỉ hướng giỏ hàng/link gọn gàng, đúng `4–5` hashtag ngách sạch, `0` lỗi chính tả, không thổi phồng sai sự thật. |
| **Tổng điểm chuẩn xuất bản** | **100 đ** | **Bắt buộc `>= 80/100` và `0` lỗi tử huyệt** *(tử huyệt: đăng clip AI 10–20s thô không giọng dẫn/mất tiếng, mở 0–3s bằng bảng giá hoặc câu rao bán lộ liễu / hype `"tiền tỷ"`, nhân vật/sản phẩm biến dạng sai khác hàng thật trên giỏ, chữ đè xuống `> 72%` bị giỏ hàng TikTok Shop che, hoặc kết bằng màn hình đen)*. |
