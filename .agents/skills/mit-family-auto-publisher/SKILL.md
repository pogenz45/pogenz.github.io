---
name: mit-family-auto-publisher
description: >-
  Standalone, zero-impact skill for operating mit_family_uploader_bot — the
  dedicated 4-posts/day TikTok auto-publisher for @mit.family.vlog (Mít Family,
  locked Zernio account_id 6b10d28be67d38a932c92614). Use whenever the user asks
  to check @mit.family.vlog channel readiness (doctor), inspect the
  output/mit_family_videos/inbox queue, import Google Flow videos, prepare
  captions, run dry-run/live publishing, schedule batches across 4 daily golden
  slots (07:30, 11:45, 18:15, 20:45), inspect history, or manage the Windows
  scheduled task AI_Video_TikTok_MitFamily_4xDaily.
---

# Mit Family Auto-Publisher (`mit-family-auto-publisher`)

> **Cách ly 100% (Zero-Impact):** Skill và nhánh `mit_family_uploader_bot/` hoạt động hoàn toàn độc lập, dùng Python chuẩn (0 phụ thuộc `publisher/.venv`), riêng file `.env`, riêng state JSON/JSONL, riêng thư mục `output/mit_family_videos/` và riêng lịch Windows Task Scheduler **`AI_Video_TikTok_MitFamily_4xDaily`**. Tuyệt đối KHÔNG đụng vào `emulator_bot/`, `stickman_video_bot/`, `custom_video_bot/`, `uploader_bot/`, `publisher/` hay `affiliate_flow_studio/`.

- **Kênh khóa cứng:** `@mit.family.vlog` (*Mít Family*) · Zernio `account_id`: `6b10d28be67d38a932c92614`
- **4 Khung giờ vàng hằng ngày (`Asia/Ho_Chi_Minh`):** `07:30`, `11:45`, `18:15`, `20:45` (trần cứng `4` bài/ngày, giãn tối thiểu `120` phút)
- **Tài liệu quy trình chi tiết:** [PROTOCOL.md](../../../training_data/mit_family_uploader_bot/PROTOCOL.md)
- **Rule độc lập đi kèm:** [mit-family-auto-publish.md](../../rules/mit-family-auto-publish.md)

---

## Quy trình Vận hành Chuẩn (CLI `mit_family_uploader_bot.cli`)

### 1. Kiểm tra Sức khỏe Kênh, Hạn mức Ngày & Hàng đợi (Chỉ đọc — An toàn 100%)
```powershell
python -m mit_family_uploader_bot.cli doctor
python -m mit_family_uploader_bot.cli slot-status
python -m mit_family_uploader_bot.cli queue
```

### 2. Nạp Video Mới từ Google Flow (`Daily Life AI Studio (Auto-Gen)`) vào `inbox/`
- **Cách 1 (Kéo thả trực tiếp):** Copy file `.mp4` `9:16` vào `d:\Project\AI_video_tiktok\output\mit_family_videos\inbox\`.
- **Cách 2 (Nạp tự động từ thư mục `Downloads`):**
  ```powershell
  python -m mit_family_uploader_bot.cli import-downloads --pattern "Series_*.mp4"
  ```
- **Tùy chọn đặt Caption/Hashtag thủ công cho 1 video** *(nếu không đặt, bot tự làm sạch tên file + gắn 5 hashtag sạch `#giadinhviet #doithuong #embe #haigiadinh #mitfamily`)*:
  ```powershell
  python -m mit_family_uploader_bot.cli prepare-caption --file "Series_Ep2_Ai_duoc_Ba_be.mp4" --caption "Ủa sao con không có ta" --hashtags "#giadinhviet #doithuong #embe #haigiadinh #mitfamily"
  ```

### 3. Mô phỏng `DRY-RUN` & Đăng Thật `--live`
- **Mô phỏng an toàn (mặc định không đăng thật):**
  ```powershell
  python -m mit_family_uploader_bot.cli run-once
  ```
- **Test đăng thật chế độ Riêng tư (`SELF_ONLY`):**
  ```powershell
  python -m mit_family_uploader_bot.cli run-once --live --privacy-override SELF_ONLY --ignore-gap
  ```
- **Đăng thật công khai 1 bài kế tiếp ngay lập tức:**
  ```powershell
  python -m mit_family_uploader_bot.cli run-once --live
  ```
- **Xếp lịch hàng loạt nhiều video lên Zernio theo đúng 4 khung giờ `07:30 / 11:45 / 18:15 / 20:45` (mặc định DRY-RUN, thêm `--live` để bắn thật):**
  ```powershell
  python -m mit_family_uploader_bot.cli schedule-batch --max-videos 4
  python -m mit_family_uploader_bot.cli schedule-batch --max-videos 4 --live
  ```

### 4. Xem Lịch sử & Quản lý Lịch Tự động Windows (`4 bài/ngày`)
```powershell
# Xem lịch sử 20 bài gần nhất đã đăng lên @mit.family.vlog
python -m mit_family_uploader_bot.cli history --limit 20

# Cài đặt lại lịch tự động 4 bài/ngày trên Windows (07:30, 11:45, 18:15, 20:45)
powershell -ExecutionPolicy Bypass -File d:\Project\AI_video_tiktok\mit_family_uploader_bot\scripts\install_mit_family_schedule.ps1

# Chạy kiểm thử unit tests
python -m pytest d:\Project\AI_video_tiktok\mit_family_uploader_bot\tests
```

### 5. Thiết lập Trên Thiết bị Mới
1. Chép `mit_family_uploader_bot/.env.example` thành `mit_family_uploader_bot/.env` và điền `ZERNIO_MIT_FAMILY_API_KEY` (không commit `.env` lên Git).
2. Chạy `python -m mit_family_uploader_bot.cli doctor` xác nhận `READY`.
3. Chạy `install_mit_family_schedule.ps1` để kích hoạt lại lịch `4 bài/ngày`.
