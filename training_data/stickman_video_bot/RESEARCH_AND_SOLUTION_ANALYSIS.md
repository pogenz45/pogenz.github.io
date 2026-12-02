# Nghiên cứu Chuyên sâu & Phân tích Giải pháp Làm Video Hoạt Hình Người Que (`stickman_video_bot`)

> **Ngày nghiên cứu:** `2026-12-02`  
> **Nguồn đầu vào trực tiếp từ 3 link TikTok của người dùng:**
> 1. **Kênh mẫu YouTube #1 — Ifverse (`@IfverseTales`)** *(từ Link 1 `@loglee846`)*: `60.4K` subs · `32` videos · Top video *"What If Your Reaction Time Was 10x Faster?"* (`4.6M` views / 4 tuần) · *"What If You Had 500 IQ?"* (`1.4M` views / 3 tuần).
> 2. **Kênh mẫu YouTube #2 — `@stickknowsmedia`** *(từ Link 2 `@loglee846`)*: `107` videos · `403,102` views · Cú bẻ lái từ người que tiền sử (`<1K` views) sang *"What If You Have Infinite Aura?"* (`159K` views / 7 ngày) — **4 video = 4% số video dài kéo gần 2/3 tổng view kênh**.
> 3. **Mã nguồn mở tham chiếu — [`kaomei/stickman-video-director`](https://github.com/kaomei/stickman-video-director)** *(từ Link 3 `@marketingthucchien`)*: **`9,501` stars · MIT License** · AI Agent Skill chuẩn mực biến chủ đề/kịch bản thành video hoạt hình người que hoàn chỉnh.

---

## 1. Giải phẫu Công thức Kênh Stickman YouTube Triệu View (`@IfverseTales` & `@stickknowsmedia`)

### 1.1. Bốn Quy luật Sống còn (Đúc rút từ 2 kênh mẫu)
1. **Tiền đề 1 câu `"What If..."` (Giả định Cực hạn):**
   - Không giảng lý thuyết khô khan; đưa 1 nhân vật người que bình thường vào **giả định phi thường** (phản xạ nhanh gấp 10 lần, IQ 500, 1 giây dài bằng 10 giây, hào quang vô hạn `Infinite Aura`, đồng hồ đếm ngược tuổi thọ `42Y 08:21:13`).
   - **Cấu trúc leo thang 3 tầng:** *Tầng 1 (Bình thường/Nỗi đau) → Tầng 2 (Sức mạnh siêu phàm / Thỏa mãn) → Tầng 3 (Hệ quả ngược bất ngờ / Plot Twist) → Cliffhanger mở sang Phần 2*.
2. **Đóng gói Series (`PART 2` / `FINAL PART`):**
   - Ngay khi 1 tập đột biến view (quy luật Pareto 4% ở `@stickknowsmedia`), lập tức ra tiếp `PART 2` (`690K`) và `FINAL PART` (`387K`) giữ nguyên nhân vật để kéo chuỗi xem nối tiếp (binge-watching).
3. **Nhận diện Nhân vật & Ảnh bìa 2–3 Chữ Siêu Đậm:**
   - Nhân vật tối giản nhưng **nhận diện ngay từ 100ms**: người que đen + **đôi mắt trắng phát sáng** + **áo hoodie màu cam/vàng** cố định xuyên suốt kênh.
   - Thumbnail chỉ **2–3 chữ cực lớn** phối **Trắng + Vàng `#FFD600`** trên nền tối kịch tính (`TOO SLOW.`, `INFINITE AURA?`, `500 IQ`, `LOOP BROKE.`).
4. **Thử nghiệm Tần suất Cao & Dám Bẻ Lái:**
   - Giữ bộ nhân vật & quy trình sản xuất thật nhẹ để ra video đều tay; khi phát hiện 1 nhánh chủ đề ăn mạnh (`What If / Aura`), xoay trục ngay thay vì cố bám nhánh cũ `< 1K` views.

---

## 2. Mổ xẻ Kiến trúc Mã nguồn Mở `kaomei/stickman-video-director` (MIT · 9.5K Stars)

Qua đọc trực tiếp mã nguồn `SKILL.md`, `style-selection.md`, `autopilot.mjs`, `autopilot-render.mjs`, `autopilot-sound-system.md` và `youtube-title-formats.md` của repo `kaomei/stickman-video-director`, hệ thống này thành công nhờ **4 trụ cột kỹ thuật**:

### 2.1. Hai Động cơ Sản xuất Song song (`Engine A` vs `Engine B`)
| Tiêu chí | **Engine A — Model Engine (`A1–A9`)** | **Engine B — Code Engine / Autopilot (`B1–B8`)** |
|---|---|---|
| **Cách chạy** | Viết Storyboard + **4-Block Frozen Prompts** (Khóa nhân vật + Khóa nét vẽ + Bối cảnh + Hành động/Camera) → đưa vào **Google Flow / Kling / Veo** sinh clip từng 5–10s rồi ghép âm thanh. | Dùng **mã nguồn vẽ & ghép lớp cục bộ** (`Canvas/Pillow/Python` + `FFmpeg`) điều khiển trực tiếp nhân vật, nền, đạo cụ, phụ đề theo timeline JSON (`project.json`) + TTS + SFX. |
| **Phong cách nổi bật** | `A1` Đen trắng cổ điển, `A2` Pop hiện đại, `A3` Hang động tiền sử, `A4` Kể chuyện ấm áp, `A5` Hoạt hình lịch sử, `A6` Amber Noir (rất hợp `What If`), `A7` Rubber Hose, `A8` Ghibli, `A9` Voxel. | `B1` Minimal Whiteboard, `B2` Colorful Hand-Drawn, `B3` Retro TV CRT, `B4` Survival Thriller (`Death Clock`), `B5` Avatar Explainer, `B6` Dynamic Meme, `B7` Pixel Theater, `B8` Greek Mythology. |
| **Chi phí / Tốc độ** | Tốn credit trả phí theo clip (~$2–$15/video), cần kiểm tra tránh lệch nhân vật giữa các cảnh. | **`$0` chi phí render cục bộ**, tốc độ nhanh (vài giây–vài chục giây), nhất quán nhân vật 100%, phù hợp cả **Shorts 45–60s** lẫn **YouTube dài 5–15 phút**. |

### 2.2. Hệ thống Âm thanh 3 Lớp (`Story-Led Sound System`)
Thay vì chỉ ghép 1 file giọng đọc khô khan, `kaomei` chia âm thanh làm **3 lớp chức năng** đặt sau giọng đọc (`VO` luôn ở tiền cảnh):
1. **Ambience (Nền không gian):** Drone tối nhẹ cho `What If / Thriller`, tiếng phòng ấm cho `Whiteboard`, tiếng sóng/CRT nhẹ cho `Retro TV` — tuyệt đối tránh khoảng lặng chết kỹ thuật số.
2. **Foley / Action SFX:** Tiếng vút (`whoosh`), tiếng đạn xé gió (`bullet_zip`), tiếng tụ năng lượng (`aura_hum`), tiếng tích tắc đồng hồ (`tick`), tiếng nảy bóng đèn (`ding`).
3. **Emotional Punctuation:** Cú đập bass (`impact_boom`) ở khoảnh khắc twist, tiếng kéo căng (`riser`) trước cao trào, chuẩn hóa tổng thể **`-14 LUFS`**.

### 2.3. Cổng Kiểm Duyệt 4 Bước có Bản Xem Thử 20 Giây (`20s Preview Gate`)
1. `plan` — Chốt tiền đề, phong cách, tỷ lệ (`9:16` / `16:9` / `1:1`), ngôn ngữ (`vi` / `en`) và bảng phân cảnh JSON.
2. `audit` — Tự kiểm tra nhịp cắt cảnh, Safe Zone, độ phủ glyph font tiếng Việt/Anh và Rubric `>= 80/100`.
3. **`preview` (20 giây có đủ hình + giọng đọc + phụ đề + SFX)** — Kiểm tra trực quan trước khi tốn thời gian render video dài.
4. `render` + **Thumbnail & Publishing Kit** — Xuất MP4 hoàn chỉnh + Thumbnail `16:9` / Cover `9:16` + 5 biến thể tiêu đề (theo 30 khung tâm lý YouTube) + mô tả + bình luận ghim.

---

## 3. Phân tích & Lựa chọn Giải pháp cho Nhánh Mới `stickman_video_bot/`

Để tối ưu tối đa cho hạ tầng máy hiện tại (`Python 3.10 + Pillow + numpy + edge-tts + FFmpeg 8.0.1` đã có sẵn) và phục vụ cả **TikTok/Shorts Việt Nam** lẫn **YouTube View Ngoại Tiếng Anh**, chúng ta xây dựng **`stickman_video_bot/`** theo kiến trúc **Hybrid Dual-Engine độc lập 100%**:

1. **Độc lập tuyệt đối với nhánh game giả lập (`Zero Side-Effects`):**
   - Toàn bộ mã nguồn nằm riêng tại `d:\Project\AI_video_tiktok\stickman_video_bot\`.
   - Toàn bộ dữ liệu xuất nằm riêng tại `d:\Project\AI_video_tiktok\output\stickman_videos\`.
   - **KHÔNG sửa bất kỳ 1 dòng nào** trong `emulator_bot/`, `remotion_renderer/`, `custom_video_bot/`, `uploader_bot/`, `publisher/`.
2. **Tích hợp cả 2 Động cơ ngay trong 1 CLI (`stickman_video_bot/cli.py`):**
   - **Động cơ B (Code Engine Local — `$0`):** Bộ vẽ Stickman 2D thủ tục siêu nét (khử răng cưa `2× supersampling` trên Pillow + pipe RGB24 trực tiếp sang FFmpeg 30 fps) hỗ trợ **5 phong cách hoàn chỉnh** (`S1_IFVERSE_NOIR`, `S2_MINIMAL_WHITEBOARD`, `S3_RETRO_TV`, `S4_SURVIVAL_CLOCK`, `S5_PREHISTORIC_CAVE`), **11 dáng diễn động**, **11 đạo cụ/sơ đồ động**, hỗ trợ chèn thêm ảnh nền/đạo cụ PNG AI nếu muốn, chạy mượt cả **`9:16`, `16:9`, `1:1`**.
   - **Động cơ A (Director Prompt Pack):** Tự động sinh trọn bộ **4-Block Frozen Prompts (`model_a_prompts.md`)** sẵn sàng dán vào **Google Flow / Kling / Veo** nếu người dùng muốn sản xuất phiên bản AI Video siêu điện ảnh.
3. **Khóa chuẩn Giọng đọc & Âm thanh 3 Lớp Bản địa:**
   - **Tiếng Việt (`--lang vi`):** Khóa cứng **giọng Nam miền Nam `vi-VN-NamMinhNeural` (`+14%`)**, tuyệt đối không dùng giọng nữ.
   - **Tiếng Anh YouTube View Ngoại (`--lang en`):** Dùng giọng nam kể chuyện trầm sắc nét **`en-US-AndrewMultilingualNeural` (`+6%`)**.
   - **Bộ tổng hợp Ambience + SFX 3 lớp bằng `numpy`:** Không dính bản quyền Content ID YouTube, đồng bộ chính xác từng millisecond theo thời lượng thoại thực tế đo từ `ffprobe`, chuẩn hóa `-14 LUFS`.
