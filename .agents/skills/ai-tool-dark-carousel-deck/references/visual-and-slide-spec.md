# Quy chuẩn Thiết kế 6 Slide, Pixel Safe Zone & Tự động Hóa (`ai-tool-dark-carousel-deck`)

> Tài liệu kỹ thuật reverse-engineered từ bài Photo Mode 6 slide của `@marketingthucchien` (`7704991299694251282` — `1,125` likes, `821` saves = **`73.0%` Save/Like**, `152` shares), kèm bản vá Safe Zone đáy `>= 22%`.

---

## 1. Hệ Lưới & Bảng Màu Dark-Mode SaaS (`1080×1920`, `9:16`)

- **Kích thước ảnh xuất:** `1080 × 1920 px` (`PNG`, sRGB, `deviceScaleFactor: 2` nếu chụp bằng Chromium).
- **Nền Canvas:**
  - `background-color: #0A0A0A;`
  - Lưới kỹ thuật siêu mờ: `background-image: linear-gradient(rgba(255,255,255,0.035) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.035) 1px, transparent 1px); background-size: 48px 48px;`
- **Bảng màu chuẩn (Chỉ 1 màu nhấn duy nhất):**
  - `Surface Card`: `#161616`–`#1B1B1E`, viền `1.5px solid rgba(255,255,255,0.10)`, bo góc `22px`.
  - `Accent Primary (Crimson Red)`: **`#DC2626`** (thanh nền dòng giữa Slide 1, viền thẻ Repo Slide 2, badge mã `A1–B4`, icon vuông Slide 4–5, nền đặc thẻ `04` Slide 6).
  - `Accent Soft Tint`: `rgba(220,38,38,0.16)` (pill badge trên cùng Slide 1, pill nhãn phụ).
  - `Text Primary`: `#FFFFFF` (`font-weight: 800`, tiêu đề `56–74px`).
  - `Text Secondary`: `#A1A1AA`–`#D4D4D8` (`font-weight: 500`, mô tả `26–32px`).

---

## 2. Khóa Safe Zone Tuyệt Đối cho TikTok Photo Mode (Vá Lỗi Bản Gốc)

Trong bài gốc `@marketingthucchien`, nội dung tràn xuống vùng `y = 1520–1780px`, khiến 5/6 slide bị dải chấm chuyển slide (`• • • • • •`), tên kênh và caption che khuất. Khi sản xuất mới, **BẮT BUỘC áp vùng an toàn sau**:

| Vùng | Tọa độ `Y` (`px` / `%`) | Quy định bắt buộc |
|---|---|---|
| **Top Guard** | `0–110px` (`0%–5.7%`) | Để trống (tránh thanh tai thỏ / thanh điều hướng TikTok). |
| **Safe Content Stage** | **`110–1495px` (`5.7%–77.9%`)** | **100% tiêu đề, ảnh mẫu, thẻ repo, ma trận, 4 bước và pill thông số PHẢI nằm trọn trong chiều cao `1385px` này.** |
| **Right Icon Guard (ở nửa dưới)** | `x = 890–1080px` khi `y > 850px` | Tránh đặt text quan trọng hoặc số bước sát mép phải dưới `y = 850px` (chừa `padding-left: 64px; padding-right: 64px;` và kéo nhẹ cột phải khi cần). |
| **Bottom UI Guard (Khóa cứng)** | **`1495–1920px` (`77.9%–100%`, cao `425px` = `22.1%`)** | **HOÀN TOÀN TRỐNG** (chỉ nền đen lưới `#0A0A0A`) để dải chấm slide, tên kênh, caption và thanh âm thanh TikTok hiển thị sạch đẹp không đè chữ. |

---

## 3. Khung Bố Cục Chi Tiết Từng Slide (Trong Vùng `1385px` An Toàn)

1. **Slide 1 (Hook + 6-Frame Proof):**
   - Badge đỏ mềm trên cùng (`height ~52px`), căn giữa.
   - Tiêu đề 3 dòng (`64px`, `line-height: 1.2`), dòng 2 bọc trong thẻ nền `#DC2626` bo góc `12px`, `padding: 4px 20px`.
   - Lưới `2 cột × 3 hàng` (`gap: 18px`), mỗi ảnh tỷ lệ `16:9` (`466×262px`, bo góc `16px`) → tổng chiều cao lưới `822px`, kết thúc gọn quanh `y = 1440px` (**sạch 100% đáy `480px`**!).
2. **Slide 2 (Repo / Tool Reveal):**
   - Tiêu đề căn trái (`62px`).
   - Thẻ Repo viền `2px solid #DC2626` nền `#141416`, `padding: 28px`, chứa tên `owner / repo` (`38px` mono/bold), mô tả `2` dòng, `3` pill tags.
   - Nhãn nhỏ `"Sản phẩm mẫu làm bằng chính công cụ này"` + lưới `2×2` ảnh `16:9` (`466×262px`) → kết thúc gọn quanh `y = 1430px`.
3. **Slide 3 (Style / Use-Case Matrix — 8 đến 10 mục):**
   - Tiêu đề (`56px`) + phụ đề (`26px` màu `#A1A1AA`).
   - Lưới `2 cột × 4 hàng` (tối ưu độ thoáng) hoặc `2 cột × 5 hàng` (ảnh gọn `16:9` cao `150px` + thanh tiêu đề `42px` mang badge mã đỏ `A1..B4`), đảm bảo hàng cuối kết thúc **trước `y = 1480px`**.
4. **Slide 4 & Slide 5 (Đối xứng Cách 1 ↔ Cách 2):**
   - Tiêu đề (`58px`) + phụ đề (`28px`).
   - `1` ảnh Hero `16:9` lớn rộng `952px × 535px` bo góc `20px`.
   - `2` thẻ tính năng xếp dọc (`height ~155px/thẻ`, `gap: 16px`), bên trái có icon vuông nền `rgba(220,38,38,0.18)` viền `#DC2626` (`56×56px`).
   - Hàng `2` pill ngữ cảnh gọn (`height: 48px`) đặt ngay dưới thẻ 2 → kết thúc quanh `y = 1450px`.
5. **Slide 6 (4 Bước Climax + CTA Bản Địa):**
   - Tiêu đề (`58px`).
   - `4` thẻ bước dọc (`01`–`03` nền `#161616`, số đỏ `#DC2626`; thẻ **`04` nền đặc `#DC2626`** chữ trắng đậm, `height ~175px/thẻ`, `gap: 16px`).
   - Hàng pill đầu ra (`9:16 | 16:9 | 1:1 | ...`) + **1 thanh CTA nhỏ gọn** (`"🔖 Lưu lại kẻo trôi · Comment 'QUAN TÂM' nhận hướng dẫn"`) nằm gọn trên `y = 1485px`!

---

## 4. Pipeline Tự động Hóa Xuất 6 Ảnh PNG Sắc Nét

- Tạo 1 file HTML duy nhất chứa 6 thẻ `<section class="slide" data-slide="1..6">` (`width: 1080px; height: 1920px; padding: 110px 64px 425px 64px; box-sizing: border-box;`).
- Chạy Playwright/Chromium hoặc Remotion `<Still>` chụp lần lượt từng `<section>` thành `slide_01.png` … `slide_06.png`.
- Kiểm thử tự động Safe Zone: xác nhận `lastElement.getBoundingClientRect().bottom <= 1495` cho cả 6 slide trước khi đăng!
