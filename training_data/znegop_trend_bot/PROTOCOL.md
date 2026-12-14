# Protocol: `znegop_trend_bot` (`Bot_znegop_trend_studio`) — Tự động Chọn 2 Trend từ Radar → Dựng 2 Video → Hẹn đăng `@znegop.studio` (`tiktok_3`) Sáng & Tối

Tài liệu này định nghĩa quy chuẩn vận hành cho nhánh độc lập **`znegop_trend_bot/`** (Bot Conversation #14: **`Bot_znegop_trend_studio`**) trong dự án `d:\Project\AI_video_tiktok`.

> **Cách ly 100% (Zero-Impact):**
> - Chỉ làm việc trong `znegop_trend_bot/`, `training_data/znegop_trend_bot/` và xuất thành phẩm tại `output/znegop_videos/`.
> - **Khóa cứng kênh đích:** Chỉ cho phép đăng lên **`tiktok_3` (`@znegop.studio`)** qua Zernio; chặn cứng (`ValueError`) mọi nỗ lực gửi sang `yt_main`, `yt_stickman`, `tiktok_1`, `tiktok_2` hay `@mit.family.vlog`.
> - Tuyệt đối không sửa đổi code của `emulator_bot/`, `custom_video_bot/`, `stickman_video_bot/`, `stickman_motion_bot/`, `dark_finance_bot/`, `cinematic_3d_story_bot/`, `uploader_bot/`, `publisher/`, `mit_family_uploader_bot/` hay `.agents/rules/tiktok-content-rules.md`.

---

## 1. Luồng Vận hành Hằng ngày (`07:30` → `07:45` → `09:00` & `20:00` — 100% Google Flow Ultra)

1. **`07:30` (Lịch `AI_Video_TikTok_TrendRadar_Daily`):** `Bot_tiktok_ai_trend_radar` quét Lớp 1 (`$0`) và lưu `output/tiktok_trend_radar/daily_radar_YYYY-MM-DD.json`.
2. **`07:45` (Lịch `AI_Video_TikTok_ZnegopTrend_Daily`):** `znegop_trend_bot` tự chạy `run-daily --mode flow_only`:
   - Đọc `daily_radar_YYYY-MM-DD.json`, loại các URL đã dùng trong `znegop_trend_bot/data/state.json` và đối chiếu chỉ đọc với `stickman_video_bot/data/seen_episodes.json` để tránh trùng đề tài với `@stickman.what_if`.
   - Chọn đúng **2 kịch bản dễ lên trend nhất** với 2 định dạng/kênh nguồn khác nhau (chế độ mặc định **`flow_only` — dựng 100% bằng Google Flow Ultra**, không dựng nhánh local Remotion):
     - **Slot Sáng (`09:00`, `google_flow_ultra`):** Tự xuất **Google Flow Production Kit** dùng **`Nano Banana 3.0`** + **`Omni 1.2 Flash`** (`720p`, `10s`) / **`Veo 3.1 - Lite`** (`8s`) vào `flow_prompts.md` + thư mục `flow_raw/`, chấm QA Gate `>= 80/100`.
     - **Slot Tối (`20:00`, `google_flow_ultra`):** Tự xuất **Google Flow Production Kit** cho định dạng thứ 2 (khác archetype & tác giả) dùng **`Nano Banana 3.0`** + **`Omni 1.2 Flash`** (`720p`, `10s`) / **`Veo 3.1 - Lite`** (`8s`) (cấm tuyệt đối `Omni 1.1 Flash` và `Nano Banana 2.1`).
3. **Hoàn thiện 2 Slot Google Flow Ultra (`Nano Banana 3.0`) trước giờ hẹn đăng (`09:00` & `20:00`):**
   - Mở `Bot_znegop_trend_studio` để duyệt nhanh 2 bộ kịch bản/prompt và ra lệnh gen trên `flow.google.com` qua `browser` subagent (tuân thủ nghiêm `.agents/rules/google-flow-download-cleanup.md`: tải toàn bộ ảnh keyframe + video `720p` gốc về `flow_raw/`, xác minh `ffprobe`, rồi tự động xóa sạch tài sản vừa tạo của phiên đó khỏi Google Flow).
   - Chạy `ingest-flow` cho từng slot để ghép FFmpeg `1080×1920` `H.264` `-14 LUFS` (giữ nguyên âm thanh ASMR/thoại gốc) → chạy `publish` để hẹn đăng lúc **`09:00`** & **`20:00`**.
4. **Chế độ An toàn Mặc định (`DRY-RUN`):**
   - Mọi lệnh CLI & lịch Windows ban đầu mặc định chạy **`DRY-RUN`** (`dry_run: true` trong `publish_manifest.json`) để chủ kênh kiểm tra chất lượng 2 video đầu tiên trước khi bật cờ `--live` / `-Live` hẹn đăng công khai thật lên `@znegop.studio` (`tiktok_3`).

---

## 2. Bộ Lệnh CLI Chuẩn

```powershell
# Kiểm tra sẵn sàng Radar, FFmpeg, Python venv và kênh tiktok_3 (@znegop.studio)
D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -m znegop_trend_bot.cli doctor

# Xem trạng thái 2 slot Sáng (09:00) & Tối (20:00) hôm nay
D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -m znegop_trend_bot.cli slot-status

# Lập kế hoạch 2 kịch bản hôm nay từ Radar mới nhất (mặc định flow_only: 100% Google Flow Ultra)
D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -m znegop_trend_bot.cli plan-today --mode flow_only

# Lập lại kế hoạch trong ngày (giải phóng các slot chưa đăng live của hôm nay)
D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -m znegop_trend_bot.cli plan-today --mode flow_only --replan

# Ghép clip 720p tải từ Google Flow (Nano Banana 3.0 + Omni 1.2 Flash / Veo 3.1 - Lite)
D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -m znegop_trend_bot.cli ingest-flow output/znegop_videos/YYYY-MM-DD/morning_<slug> --trim-overlap 0.3
D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -m znegop_trend_bot.cli ingest-flow output/znegop_videos/YYYY-MM-DD/evening_<slug> --trim-overlap 0.0

# Chạy mô phỏng kiểm tra payload Zernio (DRY-RUN mặc định)
D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -m znegop_trend_bot.cli publish

# Hẹn đăng thật lên tiktok_3 (@znegop.studio) sau khi đã duyệt 2 video mẫu
D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -m znegop_trend_bot.cli publish --live

# Chạy trọn chu trình 07:45 (mặc định flow_only + DRY-RUN; thêm --live khi đã duyệt)
D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -m znegop_trend_bot.cli run-daily --mode flow_only
```
