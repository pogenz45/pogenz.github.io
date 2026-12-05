---
trigger: always_on
description: >-
  Ủy quyền mặc định từ chủ kênh cho phép tự động chạy khép kín toàn bộ quy trình
  2 bài/ngày chất lượng cao cho @gialap.game (70–80% Hướng dẫn/Mẹo/So sánh @muaz_emulation
  + tối đa 1 Tin Lớn >=85 đã cắt lọc alpha/beta nhỏ) -> dựng video Remotion v4 -> đăng thật
  lên YouTube & TikTok (vẫn giữ nguyên các cổng an toàn QA, chống trùng và chống bot).
---

# Quy chuẩn Chạy & Đăng Video Tự động Mặc định (`auto-run-publish`)

> **Phiên bản:** `v1.2` (Cập nhật: `2026-12-05` — Tối ưu mật độ từ `4` → `2` bài/ngày chất lượng cao để gỡ kẹt trần ~100 view, cắt lọc bản vá alpha/beta nhỏ và bỏ mẫu caption lặp lại theo chỉ thị trực tiếp của chủ kênh)  
> **Nguyên tắc bảo toàn (Additive Only):** Rule này bổ sung ủy quyền vận hành tự động từ chủ kênh và **giữ nguyên 100%** mọi rule trước đó (`tiktok-content-rules.md`, `auto-commit-push.md`, nguyên tắc trung thực dữ liệu và tôn trọng chống bot).

---

## 1. Ủy quyền Tự động Mặc định (Standing Live Authorization)
Theo chỉ thị trực tiếp của chủ kênh (`2026-11-27`, cập nhật ngày `2026-11-30` và tối ưu ngày `2026-12-05`):
- Khi chạy theo lịch định kỳ **2 lần/ngày (`11:00`, `19:00` giờ `Asia/Ho_Chi_Minh`)** hoặc khi hoàn tất render một video bằng `emulator_bot/`:
  - **Mặc định tự động chạy khép kín tới bước đăng/hẹn giờ thật lên YouTube (`yt_main`) và TikTok (`tiktok_1` / `@gialap.game`)** mà **không cần dừng hỏi xác nhận lại** từng video.
  - Lệnh chuẩn mặc định (đã tích hợp chính sách **`2x_quality` — tối đa `2` video/ngày, ưu tiên `70–80%` Hướng dẫn/Mẹo/So sánh `@muaz_emulation` + tối đa `1` Tin Lớn `score >= 85` đã lọc bỏ alpha/beta/vá nhỏ**, & khóa cứng giọng Nam miền Nam `vi-VN-NamMinhNeural`):
    ```powershell
    python -u d:/Project/AI_video_tiktok/emulator_bot/pipeline.py run-once --daily-policy 2x_quality --total-daily-limit 2 --news-daily-limit 1 --editorial-daily-limit 2 --max-per-source 1 --min-score 85 --unseen-only --commit-seen --tts-provider edge --voice vi-VN-NamMinhNeural --rate +14% --auto-upload --upload-live --upload-schedule smart
    ```

---

## 2. Quy chuẩn Phân bổ 2 Video/Ngày Chất lượng Cao (`2x_quality` cho `@gialap.game`)
Theo chỉ thị trực tiếp của chủ kênh (`2026-12-05`), `emulator_bot` chuyển sang chế độ **ít bài hơn nhưng giá trị Lưu/Save cao hơn** (`Template F` Editorial Micro-Diagram 4 vùng `35–50s`, kèm `cover_poster.png`) và **cắt bỏ hoàn toàn tình trạng xả tin changelog nhỏ lặp mẫu**:
1. **Tổng trần cứng `2` video / ngày (`total_daily_limit = 2` theo giờ `Asia/Ho_Chi_Minh`):**
   - **Slot #1 (`11:00` trưa, hẹn đăng khung `11:30`):** Luôn sản xuất **Hướng dẫn thực dụng / Mẹo tối ưu FPS / So sánh đối đầu (`explainer_tip` hoặc `head_to_head`)** từ `training_data/emulator_news_bot/muaz_editorial_topics_bank.json`.
   - **Slot #2 (`19:00` tối, hẹn đăng khung `20:30`):** Kiểm tra **tối đa 1 bản phát hành LỚN (`score >= 85`, đã qua bộ lọc phạt `-16` đến `-18` điểm cho bản `alpha`/`beta`/`nightly`/port nhỏ không chạm game AAA)**. Nếu không có bản cập nhật nào thật sự lớn đạt `>= 85`, tự động chuyển sang **Editorial #2** (`explainer_tip` / `head_to_head` / `impossible_story`).
2. **Tỷ trọng `70–80%` Hướng dẫn / Mẹo Thực dụng & So sánh:**
   - Chu kỳ trụ cột ưu tiên: `explainer_tip` → `head_to_head` → `explainer_tip` → `impossible_story`, tập trung vào các chủ đề kéo Lưu (Save) mạnh như *Fix tụt FPS & nóng máy*, *Cài đặt cho máy 8 GB RAM*, *Chọn bản Turnip theo từng đời Snapdragon*, *Khóa 30 FPS + AI Frame Gen*, *So sánh giả lập & sò lạnh tản nhiệt*.
3. **Cấm lặp mẫu Caption Tin Mới:**
   - Tuyệt đối KHÔNG lặp cứng mẫu `"{app} {ver} vừa ra mắt — máy bạn dùng chip gì, test chung nhé!"`; mọi tin lớn bắt buộc qua trình tạo caption động `_build_dynamic_news_caption()` bám đúng tính năng/game/lỗi nổi bật của bản phát hành đó.
4. **Khóa cứng 1 Giọng nói Duy nhất:** Mọi video bắt buộc dùng duy nhất **giọng Nam miền Nam (`vi-VN-NamMinhNeural`, `+14%`)**; **TUYỆT ĐỐI KHÔNG** dùng giọng nữ (`vi-VN-HoaiMyNeural`) hay fallback sang `gTTS` giọng nữ chậm.

---

## 3. Hàng rào An toàn Không Được Bỏ qua
Mọi lượt chạy tự động vẫn **bắt buộc** đi qua đầy đủ 5 chốt chặn sau:
1. **QA Gate bắt buộc:** Video chỉ được đăng khi MP4 hợp lệ (`1080×1920`, `H.264`, `AAC`, `-14 LUFS`) và `rubric.json` đạt `passed: true`, `total_score >= 80/100`, `0` lỗi tử huyệt.
2. **Chống trùng lặp 2 lớp:** `emulator_bot/data/seen_updates.json` + `(video_sha256, channel_key)` trong `uploader_bot/data/upload_state.json` & `publisher/data/publisher.db`.
3. **Chống spam khung giờ vàng:** Dùng `--upload-schedule smart` (`11:30`, `18:30`, `20:30`, giãn tối thiểu 120 phút/kênh, giữ tần suất mục tiêu `2` bài/ngày trên `@gialap.game`).
4. **Tôn trọng chống bot & bản quyền:** Dừng ngay với nguồn bị CAPTCHA / Cloudflare / Anubis PoW / HTTP 451; không chia sẻ ROM bản quyền.
5. **Ngoại lệ:** Nếu người dùng chỉ thị rõ *"chỉ test"*, *"dry-run"* hoặc *"chưa đăng"*, tạm tắt `--upload-live` cho phiên đó.
