---
trigger: always_on
description: >-
  Quy chuẩn vận hành tự động 4 bài/ngày mượt 60 FPS (08:30, 12:00, 17:30, 21:00 VN)
  cho nhánh độc lập Stickman Video Bot (`stickman_video_bot/`) đăng lên kênh `tiktok_2`
  (`@stickman.what_if`) + `yt_stickman` với engine Chrome Skia 2D Canvas 60 FPS, phủ đủ
  4 trụ cột mỗi ngày, caption hỏi chọn phe riêng từng tập, ảnh thumb Cover Poster 0.20s,
  khóa giọng Nam miền Nam và cách ly 100% với `emulator_bot`.
---

# Quy chuẩn Vận hành & Đăng Tự động 4 Bài/Ngày (60 FPS) cho Bot Stickman (`stickman-auto-publish`)

> **Phiên bản:** `v1.3` (Cập nhật: `2026-12-07` — Khôi phục tần suất **`4` bài/ngày** theo chỉ thị trực tiếp của chủ kênh sau khi nâng cấp toàn bộ pipeline lên engine **Chrome Skia 2D HTML5 `<canvas>` `60 FPS`** mượt, giữ nguyên cơ chế chống lặp caption hỏi chọn phe riêng từng tập)  
> **Nguyên tắc bảo toàn & cách ly tuyệt đối (Additive & Zero-Impact):** Rule này chỉ áp dụng riêng cho nhánh **`stickman_video_bot/`** và 2 kênh riêng của Stickman là **`tiktok_2` (`@stickman.what_if`) + `yt_stickman` (YouTube Stickman riêng Google Cloud Project & token)** — **giữ nguyên 100%** mọi rule cũ (`auto-run-publish.md` của `emulator_bot/`, `tiktok-content-rules.md`, `auto-commit-push.md`) và không tác động tới `yt_main` hay `tiktok_1` (`@gialap.game`).

---

## 1. Ủy quyền Vận hành 4 Bài/Ngày cho `@stickman.what_if` (`tiktok_2`) & `yt_stickman`
Theo chỉ thị trực tiếp của chủ kênh (`2026-12-07`):
- **Trần cứng & mục tiêu mỗi ngày:** Đúng **`4` video Stickman / ngày** theo múi giờ `Asia/Ho_Chi_Minh` (phủ trọn đủ 4 trụ cột mỗi ngày bằng engine **Chrome Skia 2D Canvas `60 FPS`**), đăng song song cùng lúc lên **`tiktok_2` (`@stickman.what_if`)** và **`yt_stickman` (YouTube Shorts)** (riêng file `.secrets/youtube_client_secret_stickman.json` & `.secrets/youtube_token_stickman.json`, quota 10.000 units/ngày độc lập với `yt_main`).
- **4 Khung giờ vàng chạy & đăng ngay trực tiếp (tách hẳn lịch `emulator_bot` `11:00` / `19:00` và `mit_family` `07:30` / `11:45` / `18:15` / `20:45`):**
  1. **`08:30`** — **Slot #1:** `what_if` (Giả định siêu năng lực / tâm lý).
  2. **`12:00`** — **Slot #2:** `explainer` (Khoa học / quy luật / tư duy).
  3. **`17:30`** — **Slot #3:** `prehistoric_satire` (Châm biếm hài đen / ngụ ngôn).
  4. **`21:00`** — **Slot #4:** `survival_clock` (Sinh tồn tâm lý / đồng hồ đếm ngược).
- **Lệnh chuẩn mặc định cho mỗi lượt chạy (`--engine canvas --fps 60 --upload-schedule now`):**
  ```powershell
  python -u d:/Project/AI_video_tiktok/stickman_video_bot/cli.py run-once --daily-limit 4 --engine canvas --fps 60 --workers 4 --ratio 9:16 --lang vi --channels tiktok_2,yt_stickman --commit-seen --skip-preview --auto-upload --upload-live --upload-schedule now
  ```

---

## 2. Quy chuẩn Tự Động Sinh Chủ Đề Hay & Chống Lặp Caption
Để kênh `@stickman.what_if` luôn giữ cảm giác mới lạ, tránh lặp đề tài và kích bình luận tự nhiên:
1. **Đa dạng Đủ 4 Trụ cột/Ngày & Đổi Phong cách Liên tục (`S1`–`S8`):**
   - Mỗi lượt chạy tự kiểm tra trụ cột đã chạy trong ngày và tập gần nhất trong `stickman_video_bot/data/seen_episodes.json` để xoay đều `what_if -> explainer -> prehistoric_satire -> survival_clock` và đổi phong cách thị giác khác tập ngay trước đó.
2. **Động cơ 2 Tầng Nguồn Ý Tưởng (`stickman_topics_bank.json` → `idea_generator.py`):**
   - **Tầng 1 (Kho kịch bản tuyển chọn):** Ưu tiên chạy các tập chưa dùng trong `training_data/stickman_video_bot/stickman_topics_bank.json`.
   - **Tầng 2 (Tự động sinh chủ đề mới mẻ 100% không trùng):** Khi kho tuyển chọn hết tập thuộc trụ cột cần đăng (hoặc bật `--prefer-fresh`), `stickman_video_bot/idea_generator.py` tự động tạo tập kịch bản 6 cảnh hoàn chỉnh (Hook sốc 0–3s → Leo thang 3 cấp → Cái giá thật → Plot Twist bất ngờ → Cliffhanger poll cụ thể mở sang `PART 2`) + tự sinh tập nối tiếp **`PART 2`** cho các tập `PART 1` đã từng chạy.
3. **Tiêu chuẩn Hấp dẫn & Chống Lặp Caption Bắt buộc cho Mọi Tập:**
   - Phải có **con số hoặc giới hạn cụ thể ngay 3 giây đầu** (`24 giờ`, `10 mét`, `1 triệu/bước`, `00:05:00`, `4%`).
   - Phải có **ít nhất 1 cú ngoặt bất ngờ (`twist`)** ở cảnh 5 (có `0.42s` im lặng trước cao trào `1.45×`).
   - **CẤM lặp 1 câu đuôi caption chung** (`"Bạn chọn số 1 hay số 2? Bình luận nhiều like nhất mình làm ngay Phần 2!"`). Caption & bình luận ghim bắt buộc trích xuất trực tiếp **2 phương án cụ thể `(1) ... hay (2) ...`** (hoặc câu hỏi mở riêng của tập đó) từ cảnh kết qua `build_episode_comment_cta()` để người lướt qua hiểu ngay và bấm bình luận lập tức.

---

## 3. Hàng rào An toàn Không Được Bỏ qua
1. **Cách ly kênh tuyệt đối:** Chỉ đăng lên **`tiktok_2` (`@stickman.what_if`)** và **`yt_stickman` (YouTube Stickman riêng)** và chỉ quét `output/stickman_videos/`. **TUYỆT ĐỐI KHÔNG** gửi video Stickman sang `yt_main` hay `tiktok_1` (`@gialap.game`) (được khóa cứng trong `publisher_bridge.py`).
2. **Trần cứng 4 bài/ngày (mặc định):** Nếu ngày hiện tại (giờ `Asia/Ho_Chi_Minh`) đã đủ `4/4` tập trong `seen_episodes.json` (trừ khi chủ kênh chủ động truyền `--daily-limit` khác hoặc `--force-daily-limit`), bot tự động dừng an toàn và bỏ qua lượt chạy dư.
3. **Khóa giọng, Engine 60 FPS & Ảnh bìa Thumb tự động:** Bắt buộc giọng Nam miền Nam `vi-VN-NamMinhNeural` (`+14%`), render mặc định bằng Chrome Skia 2D Canvas `60 FPS` (tự động fallback Pillow nếu thiếu Chrome), nhúng **Cover Poster `0.20s` (`12` frame đầu ở `60 FPS`)** + truyền **`video_cover_timestamp_ms: 60`** cho Zernio.
4. **Cổng QA Gate bắt buộc:** Mọi tập tự sinh đều phải qua `audit_stickman_project()` đạt **`Rubric >= 80/100`**, **`0` lỗi tử huyệt**, `4–5` hashtag ngách sạch (không chứa `#xuhuong`, `#viral`, `#hottiktok`), và chống trùng 2 lớp (`seen_episodes.json` + `upload_state.json`/`publisher.db`).
5. **Ngoại lệ:** Khi người dùng yêu cầu *"chỉ test"*, *"dry-run"* hoặc *"chưa đăng"*, tạm tắt `--upload-live` cho phiên đó.
