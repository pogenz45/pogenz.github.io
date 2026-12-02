# Quy chuẩn Hình ảnh, Khóa DNA Nhân vật/Sản phẩm, Safe Zone Giỏ hàng & Pipeline Độc lập (`visual-and-production-spec.md`)

> **Phạm vi Độc lập:** Toàn bộ quy chuẩn và quy trình dưới đây phục vụ riêng cho **`new-style-ai-affiliate-video`** — **KHÔNG** yêu cầu chỉnh sửa hay phụ thuộc vào mã nguồn của `emulator_bot/`, `custom_video_bot/` hay `uploader_bot/`.  
> **Nguồn kiểm chứng thực tế:** Giải mã 38/38 video & 10 video mổ xẻ sâu từ `@khositainguyengiare` (nhấn mạnh việc vá triệt để 4 lỗi làm tụt view của Affiliate kiểu cũ `#1`, `#9`, `#10`, `#32`).

---

## 1. Hệ thống Khóa Đồng nhất `Master DNA Registry` (Giải quyết Lỗi Biến dạng Nhân vật & Sản phẩm)

Bình luận thực tế dưới `#8` và `#6` chỉ rõ rào cản kỹ thuật lớn nhất khi làm video AI hàng loạt là **nhân vật và sản phẩm bị đổi mặt/đổi form giữa các cảnh**. Trước khi chạy batch, bắt buộc khóa 1 hồ sơ JSON/Text cố định và dán nguyên văn vào mọi prompt trong series:

```text
[CHARACTER_DNA]
- Nhân vật chính: Phụ nữ Việt Nam 28 tuổi, tóc bob ngang vai màu nâu hạt dẻ, gương mặt hiền tự nhiên, mặc áo len mỏng màu kem + tạp dề linen màu be nhạt (hoặc trang phục cố định của tập).
- Nhân vật phụ (nếu có): Bé gái 3 tuổi mặc yếm nâu đội mũ nồi nhỏ.

[PRODUCT_DNA]
- Sản phẩm Affiliate: Nồi chiên không dầu mặt kính màu trắng kem, tay cầm mạ vàng mờ, dung tích 6L (giữ đúng hình dáng và màu sắc từ ảnh tham chiếu, KHÔNG tự vẽ chữ/logo méo lên thân máy).

[STYLE_AND_LIGHTING_DNA]
- Khung hình dọc 9:16, quay bằng ống kính 35mm tự nhiên giống điện thoại cầm tay, ánh sáng nắng sáng ấm áp trong căn bếp gỗ hiện đại, độ sâu trường ảnh nhẹ, chuyển động tự nhiên, không bóng nhựa CGI.
```

**3 Quy tắc vàng chống biến dạng hàng Affiliate:**
1. **Ảnh tham chiếu chuẩn (Reference First):** Chụp/chọn 1 ảnh nền sạch của sản phẩm thật và 1 ảnh chân dung nhân vật cố định (tạo 1 lần bằng image generator rồi tái dùng cho cả 10 tập).
2. **Tách cảnh Storytelling AI và cảnh Cận sản phẩm:** Cảnh kể chuyện/biểu cảm tạo bằng AI Video (`5–10s`); cảnh zoom cận chất liệu vải, bề mặt, công dụng sản phẩm khuyến nghị ghép **2–4 giây clip quay thật bằng điện thoại** để bảo đảm trung thực `100%` với hàng trong giỏ TikTok Shop!
3. **Khóa 1 tông màu hậu kỳ (LUT/Color Match nhẹ):** Chỉnh đồng nhất độ ấm/độ sáng giữa các clip AI và clip thật trước khi xuất bản.

---

## 2. Bản đồ Tọa độ Safe Zone Đặc thù Cho Video Affiliate TikTok Shop (`1080 × 1920 px`)

Video gắn **Giỏ hàng TikTok Shop (`Product Anchor`)** mất nhiều không gian đáy hơn video thường (thẻ sản phẩm màu cam nổi ngay phía trên tên kênh + caption!). Do đó, **bắt buộc khóa cứng toàn bộ phụ đề ở `y <= 71%`**:

```text
┌────────────────────────────────────────────────────┐ y = 0% (0 px)
│  VÙNG TRỐNG TRÊN (Following / For You / Search)    │ 0% – 10% (0 – 192 px)
├────────────────────────────────────────────────────┤
│  VÙNG 1: Top Story / Pain-Point Hook Pill (1-2 dòng)│ 11% – 18% (211 – 345 px)
│  x = 6% – 94% (65 – 1015 px)                       │
│  • Story/Drama: Nền Đỏ #DC2626 chữ Trắng đậm       │
│  • So sánh/Mẹo: Nền Vàng #FACC15 chữ Đen đậm       │
├────────────────────────────────────────────────────┤
│                                                    │
│  VÙNG 2: Main Visual Stage (Nhân vật AI / Sản phẩm)│ 19% – 61% (365 – 1171 px)
│  - Mặt nhân vật & sản phẩm đặt gọn trong x=6%–82%  │
│  - Chừa cột phải >= 18% cho nút Like/Cmt/Save/Share│
│  - Nhịp đổi góc cảnh mỗi 2.5–6 giây để giữ mắt     │
│                                                    │
├────────────────────────────────────────────────────┤
│  VÙNG 3: Burnt-In Subtitle Box (Tối đa 2 dòng)     │ 62% – 71% (1190 – 1363 px)
│  x = 6% – 82% (CHỪA PHẢI >= 18%)                   │
│  Nền rgba(10,13,20,0.82), chữ Trắng nhấn Vàng      │
├────────────────────────────────────────────────────┤
│  VÙNG ĐỆM CẤM ĐÈ TUYỆT ĐỐI (29% đáy khung hình!)   │ 72% – 100% (1382 – 1920 px)
│  • 72%–79%: Thẻ Giỏ hàng TikTok Shop + Auto-Caption│
│  • 80%–100%: Tên kênh, Caption, Nhạc nền, Seekbar  │
└────────────────────────────────────────────────────┘
```

---

## 3. Hệ Màu, Typography & Âm thanh Chuẩn Chuyển đổi

### Bảng màu & Font
- **Font phụ đề & tiêu đề:** `Be Vietnam Pro Bold / ExtraBold` (hỗ trợ đầy đủ dấu tiếng Việt, dễ đọc trên điện thoại 6 inch).
- **Màu chữ phụ đề:** Chữ chính `#FFFFFF` (`40–44px`), tô **Vàng `#FACC15`** cho từ khóa nỗi đau/công dụng/con số (`tiết kiệm 15 phút`, `không dính đáy`, `dưới 200K`) trên hộp nền tối mờ `rgba(10, 13, 20, 0.82)` bo góc `16px`.
- **Gợi nhắc Giỏ hàng tinh tế (chỉ hiện ở `4–6` giây cuối):** 1 mũi tên/nhãn nhỏ gọn đặt ngay mép dưới trái Vùng 3 (`x = 6%–45%`, `y = 66%–71%`): `👇 Mẫu này để ở giỏ góc trái nhé!` — **KHÔNG** đẩy xuống dưới `72%` để khỏi bị chính thẻ Giỏ hàng che mất!

### Chuẩn Âm thanh Chống Mất Tiếng & Thoát Nhãn Spam
- **Giọng nói (Voice-Led 100%):** Thu giọng thật tự nhiên kiểu tâm sự bạn bè (hoặc giọng AI tiếng Việt truyền cảm, tốc độ vừa phải `+8%` đến `+14%`). Cấm tuyệt đối clip câm / chỉ nhạc nền (`#10` `524` views, `#32` `97` views).
- **Nhạc nền bản quyền sạch:** Chọn nhạc lofi nhẹ, acoustic gia đình hoặc beat trend nhẹ từ kho thương mại sạch (TikTok Commercial Audio / Royalty-Free) để **không bao giờ bị gỡ âm thanh (`This sound isn't available.`)** khi gắn giỏ hàng Affiliate! Đặt mức `-24 dB` đến `-28 dB` dưới giọng nói.
- **Chuẩn loudness đầu ra:** `-14 LUFS`, True Peak `-1.5 dBTP`; luôn có **2–3 giây khung hình sáng rõ ở cuối clip** (tuyệt đối không cắt màn hình đen như `#8` ở `02:08`).

---

## 4. Pipeline Sản xuất Hàng loạt 100% Độc lập (Zero-Touch Với Tool Cũ)

| Bước | Công cụ Độc lập Khuyến nghị | Đầu ra cụ thể | Ghi chú tách biệt |
|---|---|---|---|
| **1. Soi kênh & Lọc mẫu** | Trình duyệt / ghi chú thủ công 10–20 video thắng cùng tệp | Bảng 4 trục DNA (`Hook / Nhân vật / Bối cảnh / Cú chốt`) | Không dùng script cào trái phép. |
| **2. Đẻ Series & Prompt** | ChatGPT / Claude / Gemini (dùng Bộ 3 Prompt ở `script-and-hook-blueprints.md`) | `Bảng chọn 10 tập` + `3–6` Prompt khóa `CHARACTER_DNA` & `PRODUCT_DNA` / tập | Tái sử dụng 1 bộ DNA cho cả tháng nội dung. |
| **3. Sinh Video AI Batch** | Công cụ AI Video bạn đang dùng (*Muse, Seedance, Veo 3, Kling, Sora 2...*) | Thư mục `downloads/series_<ten>/` chứa `30–150` clip dọc `9:16` (`5–10s`/clip) | Hoàn toàn độc lập bên ngoài `emulator_bot` & `custom_video_bot`. |
| **4. Hậu kỳ & Ghép Clip Thật** | CapCut Desktop / Premiere / FFmpeg độc lập | Video `20–60s` (`1080×1920`, `30/60fps`, `-14 LUFS`, phụ đề `y <= 71%`) + xen `2–4s` clip quay cận sản phẩm thật (nếu bán giỏ hàng) | **Tắt CapCut Outro**, không gắn nhạc dính bản quyền, kiểm tra 3 khung hình Safe Zone trước khi đăng. |
| **5. Đăng Đa Kênh & Reply** | Đăng TikTok (gắn Giỏ hàng) + Facebook Reels + YouTube Shorts (bản sạch không logo) | Thu traffic đa nền tảng + lọc bình luận hỏi sản phẩm làm tập `Reply` kế tiếp | Giữ đồng nhất nhân vật để khán giả nhận ra kênh ngay ở giây 1! |
