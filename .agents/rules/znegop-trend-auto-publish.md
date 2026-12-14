---
trigger: model_decision
description: >-
  Quy chuẩn vận hành độc lập 100% cho nhánh `znegop_trend_bot/` (`Bot_znegop_trend_studio`)
  và kênh TikTok `tiktok_3` (`@znegop.studio`): đọc báo cáo Radar 07:30, chọn 2 kịch bản/ngày
  lúc 07:45 (Remotion cục bộ $0 + Google Flow Ultra dùng Nano Banana 3.0 & Omni 1.2 Flash /
  Veo 3.1 - Lite), hẹn đăng Zernio Sáng 09:00 & Tối 20:00, mặc định DRY-RUN an toàn.
---

# Quy chuẩn Vận hành & Hẹn Đăng 2 Bài/Ngày cho `@znegop.studio` (`znegop-trend-auto-publish`)

> **Phiên bản:** `v1.0` (`2026-12-14`)  
> **Nguyên tắc Cách ly 100% (Additive & Zero-Impact):** Rule này **CHỈ** áp dụng cho nhánh **`znegop_trend_bot/`**, thư mục `output/znegop_videos/` và kênh TikTok **`tiktok_3` (`@znegop.studio`)**. Tuyệt đối không chỉnh sửa hoặc can thiệp tới `emulator_bot/`, `custom_video_bot/`, `stickman_video_bot/`, `stickman_motion_bot/`, `dark_finance_bot/`, `cinematic_3d_story_bot/`, `uploader_bot/`, `publisher/`, `mit_family_uploader_bot/` hay `.agents/rules/tiktok-content-rules.md`.

---

## 1. Cấu hình Khóa Cứng theo Chỉ thị Chủ kênh
1. **Kênh mục tiêu duy nhất:** `tiktok_3` (**`@znegop.studio`**) qua Zernio. Mọi yêu cầu nhắm tới kênh khác bị chặn cứng trong `znegop_trend_bot/publisher_bridge.py`.
2. **Lịch vận hành hằng ngày (`Asia/Ho_Chi_Minh`):**
   - **`07:30`:** `AI_Video_TikTok_TrendRadar_Daily` quét báo cáo Radar Lớp 1.
   - **`07:45`:** `AI_Video_TikTok_ZnegopTrend_Daily` chạy `znegop_trend_bot` chọn 2 kịch bản không trùng:
     - **Slot Sáng (`09:00`):** Ưu tiên nhánh dựng cục bộ `$0` (`local_remotion`, giọng `vi-VN-NamMinhNeural` `+14%`) để tự render ngay lúc `07:45` và hẹn giờ Zernio `09:00`.
     - **Slot Tối (`20:00`):** Ưu tiên nhánh **Google Flow Ultra** (xuất sẵn Prompt Kit dùng **`Nano Banana 3.0`** + **`Omni 1.2 Flash` `720p 10s` / `Veo 3.1 - Lite` `8s`**) để chủ kênh duyệt gen trong ngày, ghép `ingest-flow` và hẹn giờ Zernio `20:00`.
3. **Khóa Model Google Flow Ultra:**
   - Ảnh / Keyframe / DNA Lock: bắt buộc **`Nano Banana 3.0`** (cấm dùng lại `Nano Banana 2.1`).
   - Video: **`Omni 1.2 Flash`** (`720p`, `10s`) hoặc **`Veo 3.1 - Lite`** (`8s`) — **CẤM `Omni 1.1 Flash`**.
   - Bắt buộc tuân thủ `.agents/rules/google-flow-download-cleanup.md` sau mỗi phiên gen (tải đủ ảnh + video `720p`, kiểm tra `ffprobe`, xóa sạch phiên trên Flow).

---

## 2. Hàng rào An toàn Không Được Bỏ qua
1. **Mặc định `DRY-RUN`:** Cả CLI lẫn lịch Windows ban đầu chạy chế độ `DRY-RUN` (kiểm tra payload Zernio mà không đăng thật) cho tới khi chủ kênh kiểm tra 2 video đầu tiên và chủ động bật `--live` / cài lại lịch với `-Live`.
2. **QA Gate bắt buộc `>= 80/100`, `0` lỗi tử huyệt:** Mọi video chỉ được xuất bản khi `rubric.json` đạt `passed: true`, MP4 vượt `ffprobe` (`1080×1920`, `> 0 bytes`, có audio) và `4–5` hashtag sạch (cấm `#xuhuong`, `#viral`, `#fyp`, `#hottiktok`).
3. **Trần cứng `2` bài/ngày & chống trùng 2 lớp:** Kiểm tra `znegop_trend_bot/data/state.json` (`used_source_urls`, `published_sha256`, `daily_published <= 2`) và SQLite `publisher/data/publisher.db`.
4. **Không tự đốt credit Google Flow khi chạy ngầm:** Tác vụ `07:45` chỉ tự xuất `flow_prompts.md` cho slot Flow; chỉ mở trình duyệt gen video trên Google Flow khi chủ kênh xác nhận trực tiếp trong `Bot_znegop_trend_studio`.
