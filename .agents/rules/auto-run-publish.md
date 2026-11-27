---
trigger: always_on
description: >-
  Ủy quyền mặc định từ chủ kênh cho phép tự động chạy khép kín toàn bộ quy trình
  quét tin giả lập/APKVision -> dựng video Remotion v4 -> đăng thật lên YouTube & TikTok
  không cần hỏi xác nhận lại từng lần (vẫn giữ nguyên các cổng an toàn QA, chống trùng và chống bot).
---

# Quy chuẩn Chạy & Đăng Video Tự động Mặc định (`auto-run-publish`)

> **Phiên bản:** `v1.0` (Cập nhật: `2026-11-27`)  
> **Nguyên tắc bảo toàn (Additive Only):** Rule này bổ sung ủy quyền vận hành tự động từ chủ kênh và **giữ nguyên 100%** mọi rule trước đó (`tiktok-content-rules.md`, `auto-commit-push.md`, nguyên tắc trung thực dữ liệu và tôn trọng chống bot).

---

## 1. Ủy quyền Tự động Mặc định (Standing Live Authorization)
Theo chỉ thị trực tiếp của chủ kênh (`2026-11-27`):
- Khi chạy theo lịch định kỳ (`02:00`, `08:00`, `14:00`, `20:00` giờ `Asia/Ho_Chi_Minh`) hoặc khi hoàn tất render một video tin tức giả lập/port game mới bằng `emulator_bot/`:
  - **Mặc định tự động chạy khép kín tới bước đăng/hẹn giờ thật lên YouTube (`yt_main`) và TikTok (`tiktok_1` / các kênh `enabled=true`)** mà **không cần dừng hỏi xác nhận lại** từng video.
  - Lệnh chuẩn mặc định:
    ```powershell
    python -u d:/Project/AI_video_tiktok/emulator_bot/pipeline.py run-once --max-per-source 1 --min-score 75 --unseen-only --commit-seen --auto-upload --upload-live --upload-schedule smart
    ```

---

## 2. Hàng rào An toàn Không Được Bỏ qua
Mọi lượt chạy tự động vẫn **bắt buộc** đi qua đầy đủ 5 chốt chặn sau:
1. **QA Gate bắt buộc:** Video chỉ được đăng khi MP4 hợp lệ (`1080×1920`, `H.264`, `AAC`, `-14 LUFS`) và `rubric.json` đạt `passed: true`, `total_score >= 80/100`, `0` lỗi tử huyệt.
2. **Chống trùng lặp 2 lớp:** `emulator_bot/data/seen_updates.json` + `(video_sha256, channel_key)` trong `uploader_bot/data/upload_state.json` & `publisher/data/publisher.db`.
3. **Chống spam khung giờ vàng:** Dùng `--upload-schedule smart` (`11:30`, `18:30`, `20:30`, giãn tối thiểu 120 phút/kênh, giữ trần tối đa 4 bài/ngày TikTok & 6 bài/ngày YouTube).
4. **Tôn trọng chống bot & bản quyền:** Dừng ngay với nguồn bị CAPTCHA / Cloudflare / Anubis PoW / HTTP 451; không chia sẻ ROM bản quyền.
5. **Ngoại lệ:** Nếu người dùng chỉ thị rõ *"chỉ test"*, *"dry-run"* hoặc *"chưa đăng"*, tạm tắt `--upload-live` cho phiên đó.
