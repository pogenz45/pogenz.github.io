# Bản Thiết kế Quy trình Sản xuất Độc lập: Video Affiliate AI Kiểu Mới (`production_blueprint.md`)

> **Mục tiêu áp dụng:** Quy trình sản xuất **Video Affiliate AI Kiểu Mới (`new-style-ai-affiliate-video`)** — Reverse-engineered từ `38/38` video của `@khositainguyengiare` (`66.9K`, `30.6K`, `22.2K`, `20.1K`, `17.9K`, `16.4K` vs nhóm Affiliate cũ `524–1,298` views — chênh lệch **`21.9x`**).  
> **Nguyên tắc Tách biệt Tuyệt đối (Zero-Impact Isolation):** Quy trình này chạy **100% độc lập** bên ngoài các tool cũ — **KHÔNG sửa đổi, KHÔNG phụ thuộc** vào `emulator_bot/`, `custom_video_bot/`, `uploader_bot/`, `remotion_renderer/` hay rule `always_on` `.agents/rules/tiktok-content-rules.md`.

---

## 1. Kiến trúc Khung hình Affiliate `1080 × 1920 px` (Khóa Safe Zone Giỏ hàng `y <= 71%`)

```text
┌───────────────────────────────────────────────────┐  y = 0% (0 px)
│  [Vùng an toàn trên cho UI TikTok: Following/FYP] │  0% – 10% (0 – 192 px)
├───────────────────────────────────────────────────┤
│  VÙNG 1: Top Story / Pain-Point Hook Pill         │  11% – 18% (211 – 345 px)
│  [Tập 3 · Bố vụng vào bếp] / [❌ Cũ / ✅ Mới]      │  Nền Đỏ #DC2626 / Vàng #FACC15
├───────────────────────────────────────────────────┤
│                                                   │
│  VÙNG 2: Main Visual Stage (Nhân vật AI & SP)     │  19% – 61% (365 – 1171 px)
│  - Ghép 2–5 cảnh AI (5–10s/cảnh) đồng nhất DNA    │  Mặt nhân vật & sản phẩm giữ trong
│  - Xen 2–4s clip quay thật cận chất liệu/công dụng│  x = 6% – 82% (chừa phải >= 18%)
│  - Nếu làm nhánh A4 Desk-POV: Chuyển 4 tab PC     │
│                                                   │
├───────────────────────────────────────────────────┤
│  VÙNG 3: Burnt-In Subtitle + Chỉ Giỏ hàng Mềm     │  62% – 71% (1190 – 1363 px)
│  "Bỏ vô bấm 1 nút — 5 phút thơm lừng!"            │  KHÓA CỨNG đáy <= 71% (1363 px)
├───────────────────────────────────────────────────┤
│  [VÙNG ĐỆM CẤM ĐÈ TUYỆT ĐỐI — 29% ĐÁY KHUNG HÌNH] │  72% – 100% (1382 – 1920 px)
│  • 72%–79%: Thẻ Giỏ hàng TikTok Shop + Auto-Cap   │  (Chừa trống 100%!)
│  • 80%–100%: Tên kênh + Caption + Âm thanh + Bar  │
└───────────────────────────────────────────────────┘
```

---

## 2. Pipeline Sản xuất 5 Bước Độc lập (Từ Ý tưởng Đến Chuỗi Video Affiliate Hàng loạt)

| Bước | Công cụ Độc lập | Đầu ra cụ thể | Độ tự động hóa |
|---|---|---|---:|
| **1. Giải mã DNA Kênh Thắng** | Quan sát `10–20` video triệu view cùng tệp khách hàng Affiliate | Bảng 4 trục DNA (`Hook / Nhân vật / Bối cảnh / Cú chốt`) | `40%` *(chủ động chọn đúng ngách)* |
| **2. Khóa `Master DNA Registry`** | Khối Prompt bất biến (`CHARACTER_DNA` + `PRODUCT_DNA` + `STYLE_AND_LIGHTING_DNA`) + ảnh tham chiếu sạch | Hồ sơ DNA chống biến dạng khuôn mặt & chống sai khác màu/form sản phẩm | `90%` |
| **3. Nhà máy Đẻ `Bảng chọn 10 tập` + Prompt Cảnh** | ChatGPT / Claude / Gemini (Bộ 3 Prompt chuẩn trong `new-style-ai-affiliate-video`) | 10 ý tưởng tập nối tiếp + `3–6` phân cảnh kèm prompt khóa DNA & lời thoại Việt cho mỗi tập | `95%` |
| **4. Sinh Video AI Batch Hàng loạt** | AI Video Generator bạn chọn (*Muse, Seedance, Veo 3, Kling, Sora 2...*) | Thư mục `30–150+` clip dọc `9:16` (`5–10s`/clip) chạy hàng loạt theo hàng đợi | `90%` |
| **5. Hậu kỳ Transformative & Kiểm duyệt QA** | CapCut Desktop / Premiere / FFmpeg độc lập (tắt CapCut Outro!) | MP4 `1080×1920` (`20–60s`), xen `2–4s` clip cận sản phẩm thật, **giọng kể chuyện tiếng Việt 100%**, nhạc thương mại sạch `-25 dB`, loudness `-14 LUFS`, phụ đề `y <= 71%`, `0` frame đen cuối | `75%` |

---

## 3. Quy tắc Đảm bảo An toàn Giỏ hàng TikTok Shop & Tránh Bị Bóp Reach
1. **Không đăng 1 clip AI `10s` thô không tiếng:** Luôn ghép nhiều cảnh có nhịp kể chuyện + giọng dẫn tiếng Việt tự nhiên để tạo giá trị biến đổi gốc (tránh trường hợp `#10` `524` views, bị gắn `Contains AI-generated media`, `0` comment).
2. **Xen cảnh thật cho sản phẩm bán giỏ hàng:** Với `A1`, `A2`, `A3`, chèn `2–4` giây quay thật sản phẩm bằng điện thoại vào cảnh chốt công dụng giúp hình ảnh khớp 100% hàng khách nhận được.
3. **Nhạc thương mại sạch 100%:** Chỉ dùng âm thanh Commercial/Royalty-Free để không bị lỗi `This sound isn't available.` làm video câm sau khi đăng.
4. **Không chạm code tool cũ:** Toàn bộ quy trình vận hành riêng trong thư mục/workspace làm Affiliate của bạn; nếu sau này bạn muốn tách thành một module Python độc lập riêng biệt (vd. `affiliate_ai_studio/`), chỉ tạo mới hoàn toàn thư mục riêng, không chỉnh sửa `emulator_bot/` hay `custom_video_bot/`.
