---
trigger: model_decision
description: >-
  Quy chuẩn vận hành độc lập 100% cho nhánh `znegop_trend_bot/` (`Bot_znegop_trend_studio`)
  và kênh TikTok `tiktok_3` (`@znegop.studio`): đọc báo cáo Radar 07:30, chọn 2 kịch bản/ngày
  lúc 07:45 (100% Google Flow Ultra `flow_only` dùng Nano Banana 3.0 & Omni 1.2 Flash /
  Veo 3.1 - Lite cho cả 2 slot Sáng 09:00 & Tối 20:00), hẹn đăng Zernio mặc định DRY-RUN an toàn.
---

# Quy chuẩn Vận hành & Hẹn Đăng 2 Bài/Ngày cho `@znegop.studio` (`znegop-trend-auto-publish`)

> **Phiên bản:** `v1.2` (Cập nhật `2026-12-14` theo chỉ thị trực tiếp của chủ kênh *"làm tự động 100% nhé"* & *"cứ giữ tự động qua Zernio"*: ủy quyền vận hành **tự động khép kín 100% hằng ngày lúc `07:55`** qua Antigravity Scheduled Automation **`Znegop Daily 100% Google Flow Studio`** cho cả 2 slot Sáng `09:00` & Tối `20:00` — tự lấy 2 trend mới không trùng bối cảnh, tự gen Google Flow Ultra bằng `Nano Banana 3` + `Omni 1.2 Flash` / `Veo 3.1 - Lite`, tự kiểm `ffprobe` + dọn sạch Flow + ghép `stage-flow --stitch` + tự hẹn đăng `--live` qua Zernio trên duy nhất `tiktok_3`; giữ nguyên 100% hàng rào cách ly & an toàn của `v1.0`–`v1.1`)  
> **Nguyên tắc Cách ly 100% (Additive & Zero-Impact):** Rule này **CHỈ** áp dụng cho nhánh **`znegop_trend_bot/`**, thư mục `output/znegop_videos/` và kênh TikTok **`tiktok_3` (`@znegop.studio`)**. Tuyệt đối không chỉnh sửa hoặc can thiệp tới `emulator_bot/`, `custom_video_bot/`, `stickman_video_bot/`, `stickman_motion_bot/`, `dark_finance_bot/`, `cinematic_3d_story_bot/`, `uploader_bot/`, `publisher/`, `mit_family_uploader_bot/` hay `.agents/rules/tiktok-content-rules.md`.

---

## 1. Cấu hình Khóa Cứng theo Chỉ thị Chủ kênh
1. **Kênh mục tiêu duy nhất:** `tiktok_3` (**`@znegop.studio`**) qua Zernio. Mọi yêu cầu nhắm tới kênh khác bị chặn cứng trong `znegop_trend_bot/publisher_bridge.py`.
2. **Chuỗi Lịch Vận hành Tự động 100% Hằng ngày (`Asia/Ho_Chi_Minh`) — `flow_only`:**
   - **`07:30` (Windows Task `AI_Video_TikTok_TrendRadar_Daily`):** Quét báo cáo Radar Lớp 1 (`$0`).
   - **`07:45` (Windows Task `AI_Video_TikTok_ZnegopTrend_Daily`, `-Mode flow_only`):** Tự đọc Radar `07:30`, loại URL đã dùng & chọn 2 xu hướng mới khác định dạng/bối cảnh, xuất 2 bộ Prompt `flow_prompts.md` (chống lặp bối cảnh động theo từng chủ đề).
   - **`07:55` (Antigravity Scheduled Automation **`Znegop Daily 100% Google Flow Studio`** — ủy quyền tự động 100%):**
     1. Kiểm tra `doctor` & `slot-status` (nếu hôm nay đã đăng đủ `2/2` live thì dừng an toàn; nếu thiếu Radar hoặc thiếu plan thì tự chạy bổ sung).
     2. Mở `browser` subagent (`Model: "flash"`) vào `https://flow.google.com/` tạo 1 dự án mới hoàn toàn tách biệt → gen **Slot Sáng (`09:00`)** và **Slot Tối (`20:00`)** bằng **`Nano Banana 3`** (`9:16`, `x1`) + **`Omni 1.2 Flash`** (`720p`, `10s`, `x1`) / **`Veo 3.1 - Lite`** (`720p`, `8s`, `x1`).
     3. Với từng slot: tải toàn bộ ảnh keyframe + video `720p` gốc (CẤM tải `4K`), chạy `stage-flow --stitch` để copy vào `frames/` & `flow_raw/`, xác minh `ffprobe` đạt 100%, ghép Clean Master `1080×1920` `-14 LUFS` & xuất `qa_contact_sheet.png`, sau đó mới xóa sạch toàn bộ media vừa tạo của phiên đó khỏi thư viện Google Flow (`0` mục còn lại).
     4. Chạy `publish --live` hẹn đăng thật lên duy nhất **`tiktok_3` (`@znegop.studio`)** lúc **`09:00`** (hoặc tự lùi `+15` phút nếu đã qua `09:00`) và **`20:00`**, rồi commit & push thành phẩm `< 100 MB` lên Git.
3. **Khóa Model Google Flow Ultra:**
   - Ảnh / Keyframe / DNA Lock: bắt buộc **`Nano Banana 3`** / **`Nano Banana 3.0`** (cấm dùng lại `Nano Banana 2.1`).
   - Video: **`Omni 1.2 Flash`** (`720p`, `10s`) hoặc **`Veo 3.1 - Lite`** (`8s`) — **CẤM `Omni 1.1 Flash`** và **CẤM tải `4K`**.
   - Bắt buộc tuân thủ `.agents/rules/google-flow-download-cleanup.md` sau mỗi phiên gen.

---

## 2. Hàng rào An toàn Không Được Bỏ qua
1. **Ủy quyền tự động có phạm vi rõ ràng:** Chỉ tự động mở Google Flow gen video + hẹn đăng `--live` trong phiên chạy định kỳ **`07:55`** (sau khi chủ kênh bật Automation trên dashboard) hoặc khi chủ kênh ra lệnh trực tiếp. Mọi lệnh CLI thủ công không truyền `--live` vẫn giữ mặc định `DRY-RUN`.
2. **QA Gate bắt buộc `>= 80/100`, `0` lỗi tử huyệt:** Mọi video chỉ được xuất bản khi `rubric.json` đạt `passed: true`, MP4 vượt `ffprobe` (`1080×1920`, `> 0 bytes`, có audio) và `4–5` hashtag sạch (cấm `#xuhuong`, `#viral`, `#fyp`, `#hottiktok`).
3. **Trần cứng `2` bài/ngày & chống trùng 2 lớp:** Kiểm tra `znegop_trend_bot/data/state.json` (`used_source_urls`, `published_sha256`, `daily_published <= 2`) và SQLite `publisher/data/publisher.db`.
4. **Không vượt đăng nhập / CAPTCHA:** Nếu trình duyệt Google Flow yêu cầu đăng nhập lại hoặc xuất hiện CAPTCHA/kiểm tra chống bot, dừng ngay lập tức và báo chủ kênh thao tác trực tiếp.
