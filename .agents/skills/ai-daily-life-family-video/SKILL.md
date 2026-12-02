---
name: ai-daily-life-family-video
description: >-
  Standalone, isolated skill for researching, scripting, batch-planning (5–10
  non-duplicate episodes), auditing, and producing photorealistic 9:16 AI daily
  life & Vietnamese family comedy micro-stories (10s–20s) inspired by
  @linhmitdaily (15.66M views across 42 posts, 125.4x Winner vs Control lift)
  directly on Google Flow Ultra using Nano Banana 2.1 (0 credits), Omni 1.2
  Flash (720p 10s), and Veo 3.1 - Lite (8s) with optional FFmpeg.wasm audio-safe
  multi-scene stitching. Completely independent from and zero-impact on
  new-style-ai-affiliate-video, affiliate_flow_studio, emulator_bot,
  custom_video_bot, stickman_video_bot, uploader_bot, and
  .agents/rules/tiktok-content-rules.md.
---

# Kỹ năng Sản xuất Video AI Đời Thường & Gia Đình Triệu View (`ai-daily-life-family-video`)

> **Phạm vi Cách ly Tuyệt đối (Zero-Impact Isolation):**  
> Skill này hoạt động **100% độc lập** trong hệ sinh thái **`Bot_ai_daily_life_studio`**. Tuyệt đối **KHÔNG** sửa đổi, ghi đè hoặc can thiệp vào `new-style-ai-affiliate-video`, `affiliate_flow_studio/`, Tool `Affiliate Pro 10s (New-Style)` (`5bebd13d-620e-40e6-b503-59e19d3fa799`), `emulator_bot/`, `custom_video_bot/`, `stickman_video_bot/`, `uploader_bot/` hay file rule `always_on` `.agents/rules/tiktok-content-rules.md`.

Quy trình thực chiến **7 bước** để thiết kế bộ nhân vật gia đình cố định, sinh hàng loạt **`5–10` tập kịch bản series không trùng lặp** và tự động sản xuất video **AI Đời thường / Đời tư / Gia đình (`9:16`, `10s–20s`)** trên **Google Flow Ultra** — rút ra trực tiếp từ dữ liệu quan sát `42/42` bài (`15,655,565` views · `median = 89,400`) và mổ xẻ sâu `8` video đại diện (`5` Winner `762.8K–3.7M` vs `3` Control đáy `8.2K–12.3K`, chênh lệch **`125.4x`**) của `@linhmitdaily`.

> **Tài liệu tham chiếu đi kèm (Progressive Disclosure — mở khi tới bước tương ứng):**
> - Quy chuẩn **Bộ 4 Nhân vật (`FAMILY_CHARACTER_DNA`)**, **Khung hình Sạch `9:16` không Banner**, **Pipeline Google Flow Ultra (`Nano Banana 2.1` + `Omni 1.2 Flash 720p 10s` / `Veo 3.1 - Lite 8s` + `FFmpeg.wasm`)** & Chống Flop Thị giác: [visual-and-production-spec.md](./references/visual-and-production-spec.md)
> - **4 Công thức Kịch bản Triệu View (`D1–D4`)**, **Prompt Nhà máy Đẻ `5–10` Tập Series**, Kho `12` Hook `0.0s`, Caption & `4–5` Hashtag Sạch, Đối chiếu Thắng–Thua Thực tế: [script-and-hook-blueprints.md](./references/script-and-hook-blueprints.md)
> - Kho dữ liệu phân tích 3 trụ cột gốc `@linhmitdaily`: [deep_analysis_report.md](../../../training_data/deep_format_analyzer/linhmitdaily_ai_daily_life/deep_analysis_report.md) · [production_blueprint.md](../../../training_data/deep_format_analyzer/linhmitdaily_ai_daily_life/production_blueprint.md) · [videos_breakdown.json](../../../training_data/deep_format_analyzer/linhmitdaily_ai_daily_life/videos_breakdown.json)
> - **Tool Google Flow Ultra đã lưu & ghim Dock (`0` tín dụng):** **`Daily Life AI Studio (Auto-Gen)`** — `https://flow.google.com/project/0d72be6e-1624-47e7-9b05-6151613a3ae4/tool/eba97423-478e-4a56-ba74-87e38a2305d2` (`ID: eba97423-478e-4a56-ba74-87e38a2305d2`)

---

## Tại sao Công thức Đời thường Gia đình AI Lại Tạo Chênh lệch `125.4x` – `451.3x`?

| Biến số Quan sát Trực tiếp | Nhóm THẮNG (`762.8K – 3.7M` · median **`1.2M`**) | Nhóm THUA (`8.2K – 12.3K` · median **`9,566`**) |
|---|---|---|
| **Nhân vật Trung tâm** | **`5/5` bài** có **Bé gái `3–4` tuổi** diễn biểu cảm trực diện cùng **Ba & Mẹ** (`#11` `3.7M`, `#28` `1.8M`, `#17` `1.2M`, `#30` `1.1M`, `#6` `762.8K`). | `#21` (`12.3K`) vắng hẳn trẻ em; `#14` (`8.2K`) chỉ có Bé trai từ sau lưng, không có Bé gái & Ba/Mẹ. |
| **Hook `0.0s – 0.5s`** | **Thả thẳng vào giữa xung đột/đạo cụ ngay Frame 0** (vết son đỏ trên má Ba, đầu đầy bọt tay chữ C, Mẹ–Con túm tóc, tay ghép tim sửa quạt). | `#12` (`9.6K`) tốn 2–3s cho Mẹ đi bộ 1 mình qua cửa tối; `#14` giấu mặt bé suốt 5s đầu; `#21` đứng cắt táo bình thường. |
| **Thời lượng & Góc máy** | **`15–24s`**, **`1` góc máy cố định** liên tục (hoặc 2 cảnh `10s` nối cực mượt cùng góc máy/ánh sáng như camera nhà quay thật). | `#21` kéo lê thê **`30s`** cắt montage `3` cảnh rời rạc không twist. |
| **Rào cản Ngôn ngữ & An toàn** | **`4/5` bài** hiểu 100% ngay cả khi tắt tiếng → kéo bình luận quốc tế (`JP/KR/TH/TR/AR/ES/EN`) + Việt Nam; 100% ấm áp an toàn. | `#12` câu thoại dài bị méo ASR (`"bụi con Kia"`); `#14` cảnh bé trèo tủ/nồi cơm gây lo âu té ngã (`"ya düşecen kuzum"`). |
| **Khung hình & Booking Mềm** | Sạch 100% **không text banner / không sub karaoke**; lồng nhãn hàng bằng cách **mặc chính bộ đồ/dùng đạo cụ trong hài gia đình** (`#23` `363.4K`, `#24` `337.9K` `#tohahomewear`). | Bán lộ liễu hoặc quay chậm kiểu quảng cáo → rơi về vùng `10K` views. |

---

## Quy trình 7 Bước Sản xuất Video AI Đời Thường & Gia Đình

### Bước 1 — Chọn Đúng Blueprint (`D1`–`D4`) & Chế độ Âm thanh Theo Mục tiêu Tập
| Mã | Tên Blueprint | Thời lượng vàng | Chế độ Âm thanh | Mục tiêu Thuật toán |
|---|---|---:|---|---|
| **`D1`** | **Hiểu lầm Cử chỉ Hình thể Toàn cầu** *(mẫu `#28` `1.8M`, `#6` `762.8K`)* | `10s` (1 cảnh) hoặc `16–20s` (2 cảnh 2 nhịp) | **Không lời + Foley nhẹ** *(hoặc chỉ 1 tiếng `"huh"`)* | Kéo `Like/View` cực cao (`5.9%–6.5%`) & đẩy FYP toàn cầu 0 rào cản ngôn ngữ. Dễ đẻ sequel chỉ bằng cách đổi đạo cụ! |
| **`D2`** | **Bé gái Hờn dỗi / Đòi Công bằng Tình cảm** *(mẫu `#11` `3.7M`, `#27` `868.2K`)* | `16–20s` (2 cảnh nối mượt) | **Thoại Việt siêu ngắn (`1–2` câu `<= 8` từ)** | Kéo triệu view đại chúng + hiệu ứng `"xin vía con gái"` (Việt Nam + châu Á). |
| **`D3`** | **Thế khó `"Ba chọn ai?!"` Kích Tranh luận** *(mẫu `#17` `1.2M`, `#34` `670K`)* | `16–20s` (2 cảnh nối mượt) | **Thoại Việt tự nhiên gọi tên thật** (`"Trung ơi cứu em!"`) | Kích nổ bình luận tranh phe vợ vs con gái tại Việt Nam → kéo tệp gia đình trẻ có sức mua cao. |
| **`D4`** | **Lém lỉnh Đời thường Việt Nam & Lồng Sản phẩm Mềm** *(mẫu `#30` `1.1M`, `#23` `363.4K`)* | `10s` hoặc `16–20s` | Linh hoạt *(Không lời hoặc Thoại Việt ngắn)* | Giữ chất đời thường Việt gần gũi (hẻm nhỏ, mẹt gạo, phòng khách đồ bộ) & mở khóa booking/affiliate mềm không tụt reach. |

---

### Bước 2 — Khóa Hồ sơ Gia đình (`FAMILY_CHARACTER_DNA`) & Tạo Ảnh Khóa `0` Tín dụng
Mở [visual-and-production-spec.md](./references/visual-and-production-spec.md) để khóa cứng 3 khối trước khi tạo bất kỳ tập nào:
1. **`FAMILY_CHARACTER_DNA`:** Khóa tên gọi thật (vd: `Bé Mít`, `Ba Trung`, `Mẹ Linh`, `Bé Bắp`), tuổi, kiểu tóc cố định (Bé gái **búi củ tỏi + kẹp ngọc trai nhỏ, KHÔNG đeo kính**; Ba **kính gọng đen chữ nhật mảnh**; Mẹ **tóc đen dài xoăn sóng nhẹ**).
2. **Ảnh Tham chiếu Khóa DNA (`0` tín dụng):** Tạo bằng **`Nano Banana 2.1`** (`9:16`) ngay trên Tool **`Daily Life AI Studio (Auto-Gen)`** của Google Flow (hoặc tải ảnh mẫu có sẵn lên) để đính kèm vào mọi Keyframe.
3. **`SETTING_LIGHTING_DNA`:** Căn hộ Việt Nam hiện đại tường kem ấm `#F5EDE2` (hoặc hẻm Việt sáng ban ngày), góc máy tĩnh `35mm` như điện thoại đặt trên chân máy, ánh sáng cửa sổ mềm tự nhiên, **sạch 100% không text, không phụ đề cứng**.

---

### Bước 3 — Vận hành Nhà máy Đẻ `5–10` Tập Series Không Trùng Lặp (`Flow.generate.text`)
Mở [script-and-hook-blueprints.md](./references/script-and-hook-blueprints.md) (hoặc dùng Tab 2 trên Tool **`Daily Life AI Studio (Auto-Gen)`**):
- Gen đồng loạt **`5` đến `10` tập** xoay vòng `D1–D4`, đảm bảo **100% không lặp đạo cụ/tình huống** với các tập trước.
- Mỗi tập bắt buộc có đủ:
  1. **Điểm màu Đạo cụ Thumbnail Anchor** xuất hiện sẵn ở giây `0.0s` (dấu son đỏ, bọt trắng, cánh quạt cam, kem dâu, ly trà sữa...).
  2. **Tiền đề thị giác `0.0s`** có mặt trực diện Bé gái + Ba/Mẹ đang giữa tình huống (**CẤM** đi bộ từ cửa tối hoặc quay lưng).
  3. **Bố cục 2 lớp:** Tiền cảnh diễn hành động chính + Hậu cảnh có nhân vật thứ 3 làm **"cười mồi" (`laugh cue`)** hoặc bước vào rồi quay lưng chuồn êm.
  4. **Lời thoại Việt `<= 8` từ/câu rõ dấu** (hoặc `0` thoại ở chế độ Toàn cầu).

---

### Bước 4 — Sinh Keyframe Khóa Góc Máy `0` Tín dụng (`Nano Banana 2.1`)
- Luôn tạo Keyframe `9:16` bằng **`Nano Banana 2.1` (`0` tín dụng)** gắn kèm ảnh tham chiếu nhân vật trước khi bấm gen video.
- **Kiểm tra nhanh Keyframe trước khi tốn tín dụng video:**
  - Có đủ nhân vật rõ mặt không? Bé gái có giữ đúng tóc búi ngọc trai & không tự mọc kính lạ không?
  - Đạo cụ nổi màu đã nằm đúng tay/mặt chưa? Có bị AI tự vẽ chữ rác lên khung hình không?
  - Nếu chưa ưng → gen lại `Nano Banana 2.1` miễn phí (`0` credit) cho tới khi hoàn hảo!

---

### Bước 5 — Sinh Video Tự động Bằng Model Dài hạn Trên Google Flow Ultra
> **QUY TẮC BẢO TOÀN TÍN DỤNG & MODEL DÀI HẠN:**
> - **Mặc định:** **`Omni 1.2 Flash`** (`720p`, `10s`, `9:16`) — chi phí tối ưu, giữ thoại Việt/âm thanh môi trường tự nhiên.
> - **Tùy chọn:** **`Veo 3.1 - Lite`** (`8s`, `9:16`) — khi cần độ mịn khuôn mặt cận cảnh tối đa.
> - **TUYỆT ĐỐI CẤM dùng `Omni 1.1 Flash`** (sắp ngừng `05/12`).
> - **KHÔNG tự bấm gen video tiêu tín dụng** khi chưa có lệnh xác nhận trực tiếp từ chủ kênh!
- **Chế độ `1 Cảnh Siêu tốc (8–10s)`:** 1 Keyframe → 1 clip `Omni 1.2 Flash` (`10s`) hoặc `Veo 3.1 - Lite` (`8s`).
- **Chế độ `2 Cảnh Sitcom Nối Mượt (16–20s)` (Đúng điểm vàng `@linhmitdaily`):**
  - Cảnh 1 (`0–10s`): Hook `0.0s` + Biểu cảm hiểu lầm/hờn dỗi bậc 1.
  - Cảnh 2 (`10–20s`): Cùng 1 góc máy tĩnh & cùng ánh sáng → Cú twist bậc 2 + Payoff ngọt ngào/cười vỡ òa ở hậu cảnh.
  - Tự động nối 2 clip bằng **`FFmpeg.wasm` giữ nguyên 100% âm thanh & thoại gốc**, rồi gọi `Flow.save()` & `Flow.download()`.

---

### Bước 6 — Xuất bản Sạch, Caption Mồi Nửa Câu & `4–5` Hashtag Ngách Sạch
- **Giữ khung hình Sạch 100%:** Không dán tiêu đề hộp chữ lớn đè mặt; nếu muốn gắn dấu ấn kênh chỉ đặt 1 watermark chữ ký mảnh không nền ở góc dưới trái (`y ~ 78%–82%`, tránh chạm thanh tiến trình & UI TikTok).
- **Caption mồi ngắn `3–7` từ (KHÔNG spoil cú chốt!):**
  - *Tốt:* `"Ủa sao con không có ta"`, `"Vậy mà hông có hỉu"`, `"Ba chọn lẹ đi"`, `"Kế trong kế"`, `"Lần này tới công chuyện"`.
  - *Tránh:* `"Ba tặng hoa mẹ bảo lãng phí xong ôm đi nấu cơm"` (lộ hết nội dung như `#21` flop).
- **Đúng `4–5` Hashtag Ngách Sạch (Nâng cấp sạch hơn kênh gốc):**
  - Bỏ `#viral`, `#virals`, `#viralvideos`, `##cute` bị lỗi chính tả của kênh gốc; thay bằng `4–5` hashtag ngách gia đình/đời thường sạch, ví dụ: `#giadinhviet #doithuong #embe #haigiađinh #khoanhkhacgiadinh` (hoặc thêm 1 tag quốc tế sạch `#cute` / `#familycomedy` cho chế độ `D1` không lời).
- **Khuyến nghị bật TikTok Auto-Caption (nếu có thoại Việt ngắn):** Giữ phụ đề bản địa gọn nhẹ, dễ đọc mà vẫn nguyên vẹn cảm giác "clip quay thật".

---

### Bước 7 — Cổng Kiểm duyệt Rubric Tự Chứa 100 Điểm (Bắt buộc `>= 80/100` & `0` Lỗi Tử Huyệt)

| Tiêu chí | Điểm tối đa | Chuẩn đạt tối đa |
|---|---:|---|
| 1. Vai diễn Ngôi sao (`Bé gái`) & Tính nhất quán `FAMILY_CHARACTER_DNA` | **25 đ** | Có Bé gái `3–4` tuổi ở trung tâm tương tác cùng Ba/Mẹ; khuôn mặt, kiểu tóc, kính (Ba có, Bé KHÔNG), trang phục & bối cảnh đồng nhất 100% suốt clip. |
| 2. Tiền đề `0.0s` (Zero-Delay Visual Hook) & Đạo cụ Điểm màu | **25 đ** | Ngay giây `0.0` đã thả người xem vào giữa tình huống + thấy rõ mặt nhân vật + có 1 đạo cụ màu nổi; **0s** đi bộ cửa tối hay quay lưng. |
| 3. Mạch Chuyện `D1–D4`, Nhịp Cú Twist & Độ Hiểu Không Cần Tiếng | **20 đ** | Thời lượng đúng chuẩn **`8–10s`** (1 cảnh) hoặc **`16–20s`** (2 cảnh cùng 1 góc máy tĩnh, không kéo `>= 28s` montage rời rạc); kể chuyện bằng hành động/biểu cảm rõ ràng có cú chốt bất ngờ + nhân vật hậu cảnh cười mồi. |
| 4. Khung hình Sạch `9:16`, Âm thanh Tự nhiên & An toàn Trẻ nhỏ | **15 đ** | 0 text banner/sub karaoke lòe loẹt, 0 chữ AI méo; thoại Việt `<= 8` từ/câu rõ dấu (hoặc 0 thoại ở chế độ Toàn cầu); 100% an toàn, không cảnh trẻ trèo cao/nguy hiểm. |
| 5. Caption Mồi Ngắn, `4–5` Hashtag Sạch & Đúng Model Dài hạn Flow | **15 đ** | Caption `3–7` từ không spoil cú chốt, đúng `4–5` hashtag ngách sạch (0 typo, 0 thẻ rác); tuân thủ tuyệt đối `Nano Banana 2.1` + `Omni 1.2 Flash` / `Veo 3.1 - Lite` (0 dùng `Omni 1.1 Flash`). |
| **Tổng điểm chuẩn xuất bản** | **100 đ** | **Bắt buộc `>= 80/100` và `0` lỗi tử huyệt** *(tử huyệt: vắng Bé gái dù làm kênh gia đình trẻ nhỏ, mở `0–3s` bằng cửa tối đi bộ chậm hoặc quay lưng giấu mặt, kéo dài `>= 28s` cắt montage thiếu twist, câu thoại dài bị AI đọc méo dấu, có cảnh nguy hiểm cho trẻ như trèo tủ/bếp nóng, dính text rác/AI biến dạng nặng, hoặc dùng `Omni 1.1 Flash`)*. |
