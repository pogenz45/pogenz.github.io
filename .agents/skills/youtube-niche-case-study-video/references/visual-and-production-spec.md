# Quy chuẩn Hình ảnh, Pixel & Kỹ thuật Sản xuất (`youtube-niche-case-study-video`)

> Tài liệu kỹ thuật reverse-engineered từ 2 video thực tế của `@loglee846` (`7705299091256773906` — `62s`, Save/Like `62.2%`; `7705391978778856712` — `~67s`, Save/Like `40.4%`).

---

## 1. Thông số Khung hình & Phân vùng Pixel (`1080×1920`, `30 fps`)

| Vùng | Tọa độ `Y` (`%` / `px`) | Tọa độ `X` (`px`) | Vai trò & Nội dung |
|---|---|---|---|
| **Nền Canvas** | `0%–100%` (`0–1920px`) | `0–1080px` | Màu `#0E0E10` + 35–50 hạt bụi/tuyết mờ (`rgba(255,255,255,0.12–0.32)`, bán kính `1.5–4px`) trôi chéo nhẹ từ trên phải xuống dưới trái. |
| **Vùng 1: YouTube Mockup Card** | `5%–64%` (`96–1228px`) | `48–1032px` *(rộng `984px`, căn giữa)* | Thẻ trắng `#FFFFFF` bo góc `32px`, `overflow: hidden`, đổ bóng mềm `0 20px 60px rgba(0,0,0,0.55)`. Chứa ảnh chụp màn hình YouTube độ phân giải >= 2x để zoom không vỡ nét. |
| **Watermark Thẻ** | Góc dưới phải bên trong Vùng 1 (`bottom: 16px, right: 16px`) | — | Viên thuốc mờ tối `rgba(14,14,16,0.78)` chữ trắng `22px` đậm: `TikTok @<handle>`. |
| **Vùng 2: 2-Line Caption Stage** | `66%–82%` (`1267–1574px`) | `72–880px` *(chừa phải `>= 18.5%` tránh nút tương tác TikTok)* | Phụ đề 2 dòng căn giữa, cỡ `64–78px`, `font-weight: 800–900`, `line-height: 1.15`, đổ bóng nhẹ; tối đa `1–4` từ mỗi dòng. |
| **Vùng Đáy Bảo vệ UI** | `82%–100%` (`1574–1920px`) | `0–1080px` | **KHÔNG đặt thông tin chính** (dành cho tên tác giả, caption và thanh tiến độ TikTok). |

---

## 2. Hệ Bảng Màu & Typography Chuẩn

- **Bảng màu cố định (5 mã màu):**
  - `Canvas Dark`: `#0E0E10`
  - `Stage Card White`: `#FFFFFF` (thẻ YouTube) & `#1B1B1F` (thẻ profile DM cuối clip)
  - `Poll Pill Dark`: `#1F1F23` (viền `1px solid rgba(255,255,255,0.08)`)
  - `Highlight Yellow`: `#FFD600` (dòng từ khóa phụ đề, vòng tròn số `1–4`, highlight `"What If"`, nút `Tin nhắn` khi được bấm, bóng chat mẫu, nút CTA đáy)
  - `Alert / Focus Red`: `#E53935` (khung chữ nhật khoanh số view/thumbnail, lõi con trỏ chuột, nút `Follow`)
- **Typography:**
  - Ưu tiên `Montserrat ExtraBold` / `Be Vietnam Pro ExtraBold` (hỗ trợ dấu tiếng Việt sắc nét hoàn hảo trong `remotion_renderer/src/useVietnameseFont.ts`).
  - **Quy tắc tương phản 2 dòng:** Luôn xen kẽ `Dòng 1 Trắng / Dòng 2 Vàng` (hoặc ngược lại khi nhấn con số đầu dòng như `159.000` [Vàng] / `lượt xem trong 7 ngày` [Trắng]).

---

## 3. Thông số 5 Micro-Animation Đặc trưng

1. **Red-White Cursor (`PointerOverlay`):**
   - Mũi tên tam giác SVG lõi `#E53935`, viền `#FFFFFF` dày `4px`, đổ bóng mềm.
   - Chuyển động nội suy bằng `spring({ damping: 16, stiffness: 120 })`, chạm điểm đích rồi nhún nhẹ `scale: 1 → 0.88 → 1` khi click.
2. **Red Focus Rectangle (`RedBoxHighlight`):**
   - Viền `#E53935` dày `5px`, bo góc `10px`, vẽ dần chu vi bằng `strokeDashoffset` trong `0.35s` ngay khi voice-over nhắc tới con số/chữ cần chú ý (`TOO SLOW.`, `159K`).
3. **Multi-Title Yellow Marker (`KeywordHighlight`):**
   - Phủ lớp màu `rgba(255,214,0,0.45)` quét ngang từ trái sang phải (`width: 0% → 100%`) lên cụm từ lặp lại (`"What If"`) trên các dòng tiêu đề trong lưới 3×3.
4. **Proof Scroll & Zoom (`PanZoomViewport`):**
   - Chuyển cảnh giữa các beat bằng zoom mượt (`scale 1.0 → 1.45`) hoặc cuộn dọc liên tục (`translateY`) trong `3–6s` để chứng minh độ dày danh sách video.
5. **Animated TikTok DM-Funnel End-Card (`DmFunnelCard` — 3.5 giây cuối):**
   - `t = 0.0–1.0s`: Thẻ tối `#1B1B1F` (bo góc `28px`) hiện Avatar tròn, tên kênh, `@handle`, bio 1 dòng, nút `Follow` (`#FE2C55`) và nút `Tin nhắn` (nền xám `#2E2E34`).
   - `t = 1.0–1.6s`: Con trỏ đỏ-trắng bay từ góc phải vào giữa nút `Tin nhắn`.
   - `t = 1.6–2.0s`: Con trỏ nhấn xuống (`scale 0.86`), nút `Tin nhắn` đổi ngay sang nền **Vàng `#FFD600` chữ đen**.
   - `t = 2.0–3.5s`: Bóng chat vàng bo góc (`Mình muốn học xây kênh!`) bật nảy (`spring`) ngay dưới 2 nút; bên dưới thẻ là nút pill vàng lớn `Inbox cho mình nhé` và dòng `TikTok @<handle>`.

---

## 4. Quy chuẩn Âm thanh & Tự động hóa trong `AI_video_tiktok`

- **Giọng đọc (Khóa cứng theo `auto-run-publish.md`):**
  - Provider: `edge` · Voice: **`vi-VN-NamMinhNeural`** · Rate: **`+14%`** (Nam miền Nam, tốc độ gọn sắc, tuyệt đối không dùng giọng nữ).
- **Nhạc nền & Mixing:**
  - Nhạc nền dark electronic / lo-fi bass nhịp ổn định (cùng sắc thái `MAFIA - Soothewave`), ducking xuống `-21 dB` khi có giọng nói; chuẩn hóa tổng thể `-14 LUFS`, `AAC 192 kbps`.
  - SFX tinh gọn: `pop` nhẹ khi vẽ khung đỏ, `click` chuột khi bấm nút `Tin nhắn`, `whoosh` mềm khi chuyển sang bảng khảo sát.
- **Khả năng tự động hóa:**
  - **90% tự động bằng Remotion v4 + React/SVG** (`remotion_renderer/`): chỉ cần chuẩn bị 3–4 ảnh chụp màn hình độ phân giải cao của kênh YouTube mẫu (tab `Videos`, `Popular`, `More info`) rồi truyền tọa độ focus box + kịch bản beats vào pipeline render.
