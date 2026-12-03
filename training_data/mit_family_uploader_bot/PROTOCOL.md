# Protocol: `Bot_mit_family_auto_publisher` — Nhánh Đăng Tự Động 4 Bài/Ngày Độc Lập cho Kênh `@mit.family.vlog`

Tài liệu này mô tả kiến trúc, quy trình vận hành và hàng rào an toàn của nhánh **`mit_family_uploader_bot/`** — hệ thống đăng bài TikTok độc lập 100% dành riêng cho kênh **`@mit.family.vlog` (*Mít Family*)**.

---

## 1. Phạm vi Cách ly Tuyệt đối (Zero-Impact)
- **Chỉ quản lý duy nhất 1 kênh khóa cứng:** `@mit.family.vlog` (`account_id = 6b10d28be67d38a932c92614`, Zernio API key riêng đặt tại `mit_family_uploader_bot/.env` — đã khóa trong `.gitignore`).
- **Không chia sẻ code, database, state, thư mục output hay lịch chạy** với `emulator_bot/`, `stickman_video_bot/`, `custom_video_bot/`, `uploader_bot/`, `publisher/`, hay `affiliate_flow_studio/`.
- **0 phụ thuộc ngoài:** Chạy trực tiếp trên Python 3.10+ chuẩn (`urllib`, `json`, `hashlib`, `zoneinfo`) + `ffprobe` (nếu có) để kiểm tra kỹ thuật video trước khi đăng.

---

## 2. Luồng Hoạt động Hằng ngày (`Google Flow -> inbox/ -> 4 bài/ngày @mit.family.vlog`)
1. **Sản xuất video trên Google Flow Ultra:** Dùng Tool **`Daily Life AI Studio (Auto-Gen)`** (`ID: eba97423-478e-4a56-ba74-87e38a2305d2`) tạo hàng loạt video `9:16` gia đình Bé Mít (`10s–20s`).
2. **Nạp video vào kho chờ:** Thả trực tiếp file `.mp4` vào `output/mit_family_videos/inbox/` (hoặc chạy `python -m mit_family_uploader_bot.cli import-downloads --pattern "Series_*.mp4"`).
   - Có thể kèm file `.json` hoặc `.txt` cùng tên để tự chọn caption/hashtag, hoặc để trống để bot tự làm sạch tên file + gắn `4–5` hashtag sạch (`#giadinhviet #doithuong #embe #haigiadinh #mitfamily`).
3. **Tự động đăng đúng `4` khung giờ vàng/ngày (Windows Task Scheduler `AI_Video_TikTok_MitFamily_4xDaily`):**
   - `07:30` · `11:45` · `18:15` · `20:45` (`Asia/Ho_Chi_Minh`).
   - Mỗi lượt tự: Kiểm tra trần `4/4` bài/ngày → kiểm tra giãn cách `>= 120` phút → quét QA `ffprobe` & chống trùng `SHA-256` → upload 2 bước Zernio (`POST /media/presign` → `PUT uploadUrl`) → `POST /posts` lên duy nhất `6b10d28be67d38a932c92614` → lưu lịch sử `upload_state.json` / `upload_history.jsonl` → di chuyển file sang `output/mit_family_videos/published/`.
   - Hoặc dùng `schedule-batch --max-videos 8 --live` để hẹn giờ trước toàn bộ video đang có trong `inbox/` lên Zernio trải đều `4 bài/ngày` cho nhiều ngày tiếp theo.

---

## 3. Lệnh Kiểm tra & Khôi phục Đa Thiết bị
- Kiểm tra sức khỏe & tồn kho:
  ```powershell
  python -m mit_family_uploader_bot.cli doctor
  python -m mit_family_uploader_bot.cli slot-status
  python -m mit_family_uploader_bot.cli queue
  ```
- Chạy kiểm thử tự động:
  ```powershell
  python -m pytest mit_family_uploader_bot/tests
  ```
- Trên thiết bị mới sau khi `git pull`:
  1. Tạo `mit_family_uploader_bot/.env` từ `.env.example` và điền `ZERNIO_MIT_FAMILY_API_KEY`.
  2. Chạy `powershell -ExecutionPolicy Bypass -File mit_family_uploader_bot/scripts/install_mit_family_schedule.ps1`.
  3. Khôi phục Bot Conversation bằng `python .agents/skills/restore-project-bots/scripts/restore_bots.py --apply --only bot_mit_family_auto_publisher`.
