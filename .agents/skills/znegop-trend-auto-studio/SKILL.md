---
name: znegop-trend-auto-studio
description: >-
  Standalone, zero-impact skill for operating znegop_trend_bot (Bot_znegop_trend_studio) —
  reads daily_radar_YYYY-MM-DD.json from Bot_tiktok_ai_trend_radar after 07:30, picks 2
  high-viral non-duplicate trends per day, produces BOTH Morning (09:00) and Evening (20:00)
  videos 100% via Google Flow Ultra (Nano Banana 3.0 + Omni 1.2 Flash / Veo 3.1 - Lite, mode flow_only),
  enforces 100-point QA Gate >= 80, and schedules strictly to tiktok_3 (@znegop.studio) via Zernio
  with DRY-RUN default safety.
---

# Znegop Trend Auto Studio (`znegop-trend-auto-studio`)

Kỹ năng vận hành độc lập 100% cho nhánh **`znegop_trend_bot/`** và kênh TikTok **`tiktok_3` (`@znegop.studio`)** — mặc định dựng **100% bằng Google Flow Ultra (`--mode flow_only`)** cho cả 2 slot Sáng (`09:00`) & Tối (`20:00`).

> **Tài liệu liên kết:**
> - Protocol vận hành: [PROTOCOL.md](../../../training_data/znegop_trend_bot/PROTOCOL.md)
> - Quy chuẩn đăng tự động riêng: [znegop-trend-auto-publish.md](../../rules/znegop-trend-auto-publish.md)
> - Quy chuẩn tải & dọn Google Flow: [google-flow-download-cleanup.md](../../rules/google-flow-download-cleanup.md)

## Quy trình Thực thi Chuẩn

1. **Kiểm tra trạng thái (chỉ đọc):**
   ```powershell
   D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -m znegop_trend_bot.cli doctor
   D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -m znegop_trend_bot.cli slot-status
   ```
2. **Chạy chu trình hằng ngày `07:45` (mặc định `flow_only` + `DRY-RUN` an toàn):**
   ```powershell
   D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -m znegop_trend_bot.cli run-daily --mode flow_only
   ```
   - **Slot Sáng (`09:00`) & Slot Tối (`20:00`):** Tự chọn 2 xu hướng nổi bật khác định dạng/kênh nguồn, chấm QA Gate (`>= 80/100`), xuất sẵn 2 bộ Prompt **Google Flow Ultra** dùng **`Nano Banana 3.0`** + **`Omni 1.2 Flash`** (`720p`, `10s`) / **`Veo 3.1 - Lite`** (`8s`) (cấm `Omni 1.1 Flash` & `Nano Banana 2.1`).
3. **Khi chủ kênh duyệt tạo video trên Google Flow Ultra (`Nano Banana 3.0`):**
   - Gen ảnh Keyframe / DNA Lock bằng **`Nano Banana 3.0`**, gen video bằng **`Omni 1.2 Flash`** (`720p`, `10s`) hoặc **`Veo 3.1 - Lite`** (`8s`).
   - Tuân thủ bắt buộc `.agents/rules/google-flow-download-cleanup.md`: tải toàn bộ ảnh keyframe + video `720p` gốc về `output/znegop_videos/<date>/<slot_slug>/flow_raw/`, xác minh `ffprobe`, rồi tự động xóa đúng các ảnh và video vừa tạo của phiên đó khỏi Google Flow.
   - Ghép Clean Master `1080×1920` `-14 LUFS` (giữ âm thanh gốc):
     ```powershell
     D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -m znegop_trend_bot.cli ingest-flow output/znegop_videos/YYYY-MM-DD/morning_<slug> --trim-overlap 0.3
     D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -m znegop_trend_bot.cli ingest-flow output/znegop_videos/YYYY-MM-DD/evening_<slug> --trim-overlap 0.0
     ```
4. **Kiểm tra & Hẹn đăng lên `@znegop.studio` (`tiktok_3`):**
   - Mặc định chạy `publish` (`DRY-RUN`). Chỉ truyền `--live` khi chủ kênh đã duyệt video và cho phép hẹn lịch thật (`09:00` & `20:00` qua Zernio).
   - **Cấm tuyệt đối:** Không gửi sang `yt_main`, `yt_stickman`, `tiktok_1`, `tiktok_2` hay `@mit.family.vlog`; không in secret `.env`.
