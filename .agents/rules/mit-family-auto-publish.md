---
trigger: model_decision
description: >-
  Quy chuẩn vận hành và đăng tự động 4 bài/ngày độc lập 100% cho nhánh
  `mit_family_uploader_bot/` và kênh TikTok `@mit.family.vlog` (Mít Family,
  account_id `6b10d28be67d38a932c92614` qua Zernio API key riêng), cách ly
  tuyệt đối với `emulator_bot/`, `stickman_video_bot/`, `custom_video_bot/`,
  `uploader_bot/`, `publisher/` và `affiliate_flow_studio/`.
---

# Quy chuẩn Đăng Tự động 4 Bài/Ngày Độc lập cho Kênh `@mit.family.vlog` (`mit-family-auto-publish`)

> **Phiên bản:** `v1.0` (`2026-12-03`)  
> **Nguyên tắc Cách ly & Bảo toàn Tuyệt đối (Additive & Zero-Impact):** Rule này **CHỈ** áp dụng cho nhánh **`mit_family_uploader_bot/`**, thư mục `output/mit_family_videos/` và kênh TikTok **`@mit.family.vlog`** (`account_id: 6b10d28be67d38a932c92614`). Tuyệt đối **KHÔNG** chỉnh sửa, ghi đè hoặc tác động tới `emulator_bot/`, `stickman_video_bot/`, `custom_video_bot/`, `uploader_bot/`, `publisher/`, `affiliate_flow_studio/`, `.agents/rules/tiktok-content-rules.md` hay các kênh `yt_main`, `yt_stickman`, `tiktok_1`, `tiktok_2`.

---

## 1. Ủy quyền Vận hành 4 Bài/Ngày cho `@mit.family.vlog` (`Mít Family`)
Theo chỉ thị trực tiếp của chủ kênh (`2026-12-03`):
- **Kênh mục tiêu khóa cứng:** `@mit.family.vlog` (`Mít Family` · Zernio `account_id = 6b10d28be67d38a932c92614` · dùng biến API key cục bộ riêng `ZERNIO_MIT_FAMILY_API_KEY` trong `mit_family_uploader_bot/.env`).
- **Trần cứng hằng ngày:** Đúng **`4` bài / ngày** theo múi giờ `Asia/Ho_Chi_Minh`.
- **4 Khung giờ vàng chạy tự động độc lập (tách hoàn toàn khỏi lịch `emulator_bot` `02:00/08:00/14:00/20:00` và `stickman_video_bot` `08:30/12:00/17:30/21:00`):**
  1. **`07:30`** — Slot #1 (Sáng nhẹ nhàng)
  2. **`11:45`** — Slot #2 (Nghỉ trưa gia đình)
  3. **`18:15`** — Slot #3 (Tan tầm / Cơm tối)
  4. **`20:45`** — Slot #4 (Giờ vàng buổi tối)
- **Tác vụ Windows Task Scheduler độc lập:** `AI_Video_TikTok_MitFamily_4xDaily` (cài qua `mit_family_uploader_bot/scripts/install_mit_family_schedule.ps1`, thực thi `mit_family_uploader_bot/scripts/run_mit_family_bot.ps1`).
- **Thư mục thả video chờ đăng:** `output/mit_family_videos/inbox/` (sau khi đăng thành công tự chuyển sang `output/mit_family_videos/published/`).

---

## 2. Hàng rào An toàn Không Được Bỏ qua
1. **Khóa cứng `account_id`:** Mọi yêu cầu gửi Zernio đều kiểm tra cứng `account_id == "6b10d28be67d38a932c92614"` trong cả `config.py` lẫn `zernio_client.py` — tuyệt đối không thể bắn nhầm sang kênh khác.
2. **Chống trùng lặp `SHA-256` & Chống spam:**
   - Kiểm tra `(video_sha256, account_id)` trong `mit_family_uploader_bot/data/upload_state.json` & `upload_history.jsonl`.
   - Giãn cách tối thiểu **`120` phút** giữa 2 lần đăng liên tiếp (trừ khi chủ kênh hẹn lịch bằng `schedule-batch` hoặc truyền `--ignore-gap`).
   - Dừng an toàn (`SKIPPED_DAILY_LIMIT`) ngay khi ngày hiện tại đã đủ `4/4` bài, hoặc `SKIPPED_EMPTY_INBOX` khi thư mục `inbox/` trống.
3. **Chuẩn Caption & Hashtag sạch cho `@mit.family.vlog`:**
   - Hỗ trợ file `.mp4` trần (tự làm sạch tên file thành caption mồi `3–7` từ + `4–5` hashtag sạch `#giadinhviet #doithuong #embe #haigiadinh #mitfamily`) hoặc file sidecar `.json` / `.txt` cùng tên.
   - Tự động loại bỏ hashtag rác (`#viral`, `#virals`, `#xuhuong`, `#fyp`, `#hottiktok`) và sửa lỗi gõ dính `##`.
4. **Bảo mật tuyệt đối Secret:**
   - **TUYỆT ĐỐI KHÔNG** in giá trị `ZERNIO_MIT_FAMILY_API_KEY` ra màn hình/log và **TUYỆT ĐỐI KHÔNG** commit `mit_family_uploader_bot/.env` hoặc `mit_family_uploader_bot/data/upload_state.json` lên Git (đã khóa trong `mit_family_uploader_bot/.gitignore`).
5. **Mặc định an toàn khi gọi tay trong chat:** Khi chạy CLI theo yêu cầu kiểm tra, mặc định chạy `DRY-RUN` (không truyền `--live`); chỉ chạy `--live` trong lịch tự động đã ủy quyền hoặc khi chủ kênh ra lệnh đăng thật rõ ràng.
