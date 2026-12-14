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
3. **`07:55` (Antigravity Scheduled Automation **`Znegop Daily 100% Google Flow Studio`** — Tự động khép kín 100%):**
   - Tự kiểm tra `slot-status` (bỏ qua an toàn nếu hôm nay đã đăng đủ `2/2` bài live), tự chạy bổ sung Radar/Plan nếu cần.
   - Mở `browser` subagent (`Model: "flash"`) vào `flow.google.com` tạo 1 dự án sạch tách biệt → gen **Slot Sáng (`09:00`)** + **Slot Tối (`20:00`)** bằng **`Nano Banana 3`** (`9:16`, `x1`) + **`Omni 1.2 Flash`** (`720p`, `10s`) / **`Veo 3.1 - Lite`** (`8s`) (cấm `4K`, cấm `Nano Banana 2.1` & `Omni 1.1 Flash`).
   - Chạy `stage-flow --stitch` để copy & kiểm tra `ffprobe` toàn bộ ảnh keyframe + video `720p`, ghép Clean Master `1080×1920` `-14 LUFS` & xuất `qa_contact_sheet.png`, sau đó xóa sạch 100% tài sản phiên khỏi Google Flow (`0` mục còn lại).
   - Chạy `publish --live` hẹn đăng thật lên duy nhất **`tiktok_3` (`@znegop.studio`)** lúc `09:00` (tự lùi `+15` phút nếu đã quá `09:00`) & `20:00` qua Zernio, rồi commit & push thành phẩm `< 100 MB` lên Git.
4. **An toàn chống lặp & chống vượt CAPTCHA:**
   - Bộ sinh kịch bản trong `script_studio.py` tự động đổi bối cảnh theo chủ đề Radar & URL hash (Hồ cá Koi mini, Nhà đá ven biển, Làng tuyết trong lọ thủy tinh, Nhà tre giữa ruộng lúa, Trà thất Zen, Cabin rừng thông, POV Sài Gòn 1960 / Hội An thế kỷ 17 / Huế thế kỷ 19 / Thăng Long 1010, Micro-Story mèo con / gia đình Việt) — không lặp khung cảnh cũ giữa các ngày.
   - Nếu Google Flow yêu cầu đăng nhập lại hoặc gặp CAPTCHA, bot dừng ngay lập tức và báo chủ kênh thao tác trực tiếp.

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
