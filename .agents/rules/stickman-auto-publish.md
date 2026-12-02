---
trigger: always_on
description: >-
  Quy chuẩn vận hành tự động 4 bài/ngày cho nhánh độc lập Stickman Video Bot
  (`stickman_video_bot/`) đăng lên kênh `tiktok_2` (`@stickman.what_if`) với
  cơ chế tự động sinh chủ đề mới mẻ 4 trụ cột, ảnh thumb Cover Poster 0.20s,
  khóa giọng Nam miền Nam và cách ly 100% với `emulator_bot`.
---

# Quy chuẩn Vận hành & Đăng Tự động 4 Bài/Ngày cho Bot Stickman (`stickman-auto-publish`)

> **Phiên bản:** `v1.1` (Cập nhật: `2026-12-02` — Bổ sung kênh YouTube độc lập `yt_stickman` đăng song song cùng `tiktok_2` theo chỉ thị trực tiếp của chủ kênh)  
> **Nguyên tắc bảo toàn & cách ly tuyệt đối (Additive & Zero-Impact):** Rule này chỉ áp dụng riêng cho nhánh **`stickman_video_bot/`** và 2 kênh riêng của Stickman là **`tiktok_2` (`@stickman.what_if`) + `yt_stickman` (YouTube Stickman riêng Google Cloud Project & token)** — **giữ nguyên 100%** mọi rule cũ (`auto-run-publish.md` của `emulator_bot/`, `tiktok-content-rules.md`, `auto-commit-push.md`) và không tác động tới `yt_main` hay `tiktok_1` (`@gialap.game`).

---

## 1. Ủy quyền Vận hành 4 Bài/Ngày cho `@stickman.what_if` (`tiktok_2`) & `yt_stickman`
Theo chỉ thị trực tiếp của chủ kênh (`2026-12-02`):
- **Trần cứng & mục tiêu mỗi ngày:** Đúng **`4` video Stickman / ngày** theo múi giờ `Asia/Ho_Chi_Minh`, đăng song song cùng lúc lên **`tiktok_2` (`@stickman.what_if`)** và **`yt_stickman` (YouTube Shorts)** (riêng file `.secrets/youtube_client_secret_stickman.json` & `.secrets/youtube_token_stickman.json`, quota 10.000 units/ngày độc lập với `yt_main`).
- **4 Khung giờ chạy & đăng ngay trực tiếp (tách hẳn lịch `emulator_bot` `02:00/08:00/14:00/20:00`):**
  1. **`08:30`** (lên sóng `~08:31`) — **Slot #1 (`what_if`)**: Giả định cực hạn `"Điều gì xảy ra nếu..."` phong cách `S1_IFVERSE_NOIR` (kéo reach & tò mò buổi sáng).
  2. **`12:00`** (lên sóng `~12:01`) — **Slot #2 (`explainer`)**: Giải mã quy luật tâm lý / khoa học / tiền bạc phong cách `S2_MINIMAL_WHITEBOARD` hoặc `S3_RETRO_TV` (kéo lượt Lưu/Save giờ nghỉ trưa).
  3. **`17:30`** (lên sóng `~17:31`) — **Slot #3 (`prehistoric_satire`)**: Hài đen tiền sử / châm biếm đời sống & lịch sử lạ phong cách `S5_PREHISTORIC_CAVE` hoặc `S3_RETRO_TV` (kéo Share giờ tan tầm).
  4. **`21:00`** (lên sóng `~21:01`) — **Slot #4 (`survival_clock`)**: Sinh tồn / Đồng hồ đếm ngược / Cú Twist nghẹt thở phong cách `S4_SURVIVAL_CLOCK` hoặc `S1_IFVERSE_NOIR` (kéo comment chọn `1` hay `2` & binge Phần 2 buổi tối).
- **Lệnh chuẩn mặc định cho mỗi lượt chạy (`--upload-schedule now` để đăng luôn đúng 4 khung giờ chạy, không bị trôi sang ngày hôm sau):**
  ```powershell
  python -u d:/Project/AI_video_tiktok/stickman_video_bot/cli.py run-once --daily-limit 4 --ratio 9:16 --lang vi --channels tiktok_2,yt_stickman --commit-seen --skip-preview --auto-upload --upload-live --upload-schedule now
  ```

---

## 2. Quy chuẩn Tự Động Sinh Chủ Đề Hay & Mới Mẻ (Không Bao Giờ Cạn Ý Tưởng)
Để kênh `@stickman.what_if` luôn giữ cảm giác mới lạ, tránh lặp đề tài và tối ưu giữ chân người xem:
1. **Đa dạng 4 Trụ cột & Xoay vòng 5 Phong cách (`S1`–`S5`):**
   - Mỗi lượt chạy trong ngày tự kiểm tra trụ cột đã đăng hôm nay trong `stickman_video_bot/data/seen_episodes.json` và ưu tiên chọn trụ cột chưa xuất hiện hôm nay + phong cách thị giác khác tập ngay trước đó.
2. **Động cơ 2 Tầng Nguồn Ý Tưởng (`stickman_topics_bank.json` → `idea_generator.py`):**
   - **Tầng 1 (Kho kịch bản tuyển chọn):** Ưu tiên chạy các tập chưa dùng trong `training_data/stickman_video_bot/stickman_topics_bank.json`.
   - **Tầng 2 (Tự động sinh chủ đề mới mẻ 100% không trùng):** Khi kho tuyển chọn hết tập thuộc trụ cột cần đăng (hoặc bật `--prefer-fresh`), `stickman_video_bot/idea_generator.py` tự động tạo tập kịch bản 6 cảnh hoàn chỉnh (Hook sốc 0–3s → Leo thang 3 cấp → Cái giá thật → Plot Twist bất ngờ → Cliffhanger poll `1` hay `2` mở sang `PART 2`) từ ngân hàng tiền đề mở rộng & tổ hợp cốt truyện + tự sinh tập nối tiếp **`PART 2`** cho các tập `PART 1` đã từng chạy.
3. **Tiêu chuẩn Hấp dẫn Bắt buộc cho Mọi Tập Tự Sinh:**
   - Phải có **con số hoặc giới hạn cụ thể ngay 3 giây đầu** (`24 giờ`, `10 mét`, `1 triệu/bước`, `00:05:00`, `4%`).
   - Phải có **ít nhất 1 cú ngoặt bất ngờ (`twist`)** ở cảnh 5 (không kể đều đều 1 chiều).
   - Phải kết bằng **câu hỏi chọn phe `1` hay `2` siêu dễ gõ** để kích bình luận và giữ chân đến giây cuối.

---

## 3. Hàng rào An toàn Không Được Bỏ Qua
1. **Cách ly kênh tuyệt đối:** Chỉ đăng lên **`tiktok_2` (`@stickman.what_if`)** và **`yt_stickman` (YouTube Stickman riêng)** và chỉ quét `output/stickman_videos/`. **TUYỆT ĐỐI KHÔNG** gửi video Stickman sang `yt_main` hay `tiktok_1` (`@gialap.game`) (được khóa cứng trong `publisher_bridge.py`).
2. **Trần cứng 4 bài/ngày:** Nếu ngày hiện tại (giờ `Asia/Ho_Chi_Minh`) đã đủ `4/4` tập trong `seen_episodes.json` (hoặc `upload_history.jsonl` cho `tiktok_2`), bot tự động dừng an toàn và bỏ qua lượt chạy dư.
3. **Khóa giọng & Ảnh bìa Thumb tự động:** Bắt buộc giọng Nam miền Nam `vi-VN-NamMinhNeural` (`+14%`), nhúng **Cover Poster `0.20s` (`6` frame đầu)** + truyền **`video_cover_timestamp_ms: 60`** cho Zernio.
4. **Cổng QA Gate bắt buộc:** Mọi tập tự sinh đều phải qua `audit_stickman_project()` đạt **`Rubric >= 80/100`**, **`0` lỗi tử huyệt**, `4–5` hashtag ngách sạch (không chứa `#xuhuong`, `#viral`, `#hottiktok`), và chống trùng 2 lớp (`seen_episodes.json` + `upload_state.json`/`publisher.db`).
5. **Ngoại lệ:** Khi người dùng yêu cầu *"chỉ test"*, *"dry-run"* hoặc *"chưa đăng"*, tạm tắt `--upload-live` cho phiên đó.
