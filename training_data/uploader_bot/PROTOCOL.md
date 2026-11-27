# Protocol: `Bot_auto_upload_tiktok_youtube` — Bot Chuyên Tự Động Up Video Lên TikTok & YouTube

Tài liệu này định nghĩa quy trình vận hành chuẩn cho bot chuyên biệt **`Bot_auto_upload_tiktok_youtube`** thuộc dự án `d:\Project\AI_video_tiktok`.

Bot này là mảnh ghép thứ 3 khép kín dây chuyền sản xuất nội dung tự động:
1. **`Bot_training_tiktok_content`** → Học quy luật viral từ kênh TikTok thật → xuất Rules & Skill (`tiktok-content-rules.md`, `tiktok-trend-video-creator`).
2. **`Bot_emulator_news_video_training`** (`emulator_bot/`) → Tự quét tin cập nhật game/giả lập → dựng video dọc `1080×1920` + `rubric.json` + `publish_manifest.json` vào `output/emulator_news/<slug>/`.
3. **`Bot_auto_upload_tiktok_youtube`** (`uploader_bot/` + `publisher/`) → Kiểm tra sức khỏe kênh, kiểm duyệt QA Gate, xếp khung giờ vàng chống trùng, đẩy video lên **YouTube (Official API v3)** & **TikTok (Zernio / Upload-Post)** và theo dõi chống đăng trùng.

---

## 1. Nguyên tắc An toàn Bắt buộc

1. **Mặc định an toàn (`DRY-RUN`)**: Không bao giờ tự ý chạy `--live` đăng công khai nếu người dùng chưa xác nhận rõ (ví dụ *"đăng thật"*, *"up lên tiktok/youtube đi"*, *"bật live"*).
2. **Cổng Kiểm duyệt Chất lượng (QA Gate)**: Chỉ chấp nhận video đạt đủ:
   - File `.mp4` tồn tại, hợp lệ qua `ffprobe` (`1080×1920`, `H.264`, `AAC`).
   - File `rubric.json` đạt `passed: true`, `total_score >= 80/100`, `fatal_errors: []`.
3. **Chống đăng trùng 2 lớp**: Đối chiếu theo cặp `(video_sha256, channel_key)` ở cả `uploader_bot/data/upload_state.json` và `publisher/data/publisher.db` — đảm bảo dù đổi khung giờ hẹn vẫn không bao giờ đăng trùng cùng 1 video trên cùng 1 kênh (trừ khi người dùng truyền `--force`).
4. **Chống spam nền tảng**:
   - Giãn cách tối thiểu **120 phút** giữa 2 video liên tiếp trên cùng 1 kênh.
   - Đẩy `tiktok_2` lệch sau `tiktok_1` **+90 phút** (khi bật kênh 2).
   - Giữ trần an toàn hằng ngày: tối đa **4 video/ngày/kênh TikTok** (dưới ngưỡng cứng 15/24h của TikTok) và **6 video/ngày/kênh YouTube**.
5. **Tách biệt sự cố từng kênh (`--skip-unready-channels`)**: Trước mỗi lượt `--live`, tự chạy `doctor`. Nếu 1 kênh chưa sẵn sàng (vd `yt_main` đang `NO_CHANNEL_YET`), báo rõ nguyên nhân và vẫn có thể đăng sang kênh sẵn sàng (`tiktok_1`) — lần sau khi `yt_main` sẵn sàng chỉ việc chạy lại, bot tự nhận diện trạng thái `PARTIAL` để đăng nốt kênh còn thiếu!
6. **Bảo mật tuyệt đối**: Không in hoặc commit `publisher/.env`, `publisher/.secrets/*`, `publisher/config/channels.json`.

---

## 2. Quy trình Vận hành 4 Bước Chuẩn

Chạy toàn bộ lệnh từ thư mục gốc `d:\Project\AI_video_tiktok` bằng Python `.venv` của `publisher/`:

```powershell
$PY = "d:\Project\AI_video_tiktok\publisher\.venv\Scripts\python.exe"
```

### Bước 1 — Kiểm tra sức khỏe kết nối kênh (`doctor`)
```powershell
& $PY -m uploader_bot.bot doctor
```
Xác nhận `yt_main` (YouTube Data API v3) và `tiktok_1` / `tiktok_2` (Zernio hoặc Upload-Post) có `Ready = YES` hay không.

### Bước 2 — Kiểm tra hàng đợi video từ `emulator_bot` (`queue`)
```powershell
& $PY -m uploader_bot.bot queue
```
Xem danh sách toàn bộ video trong `output/emulator_news/`, điểm Rubric, kích thước/thời lượng, kênh đã đăng (`Published`) và kênh còn chờ (`Pending`).

### Bước 3 — Chạy mô phỏng xếp lịch an toàn (`run-once`, mặc định DRY-RUN)
```powershell
& $PY -m uploader_bot.bot run-once --schedule-mode smart --max-videos 3 --show-payload
```
Kiểm tra chính xác khung giờ vàng VN (`11:30`, `18:30`, `20:30`), caption, hashtag và quyền riêng tư trước khi bắn thật.

### Bước 4 — Đăng thật (`--live`) hoặc chạy Watch Mode tự động
- **Test đăng thật chế độ riêng tư (khuyên chạy lần đầu cho kênh mới)**:
  ```powershell
  & $PY -m uploader_bot.bot run-once --live --slug <slug> --privacy-override private --schedule-mode now
  ```
- **Đăng thật công khai theo khung giờ vàng thông minh (`smart`)**:
  ```powershell
  & $PY -m uploader_bot.bot run-once --live --schedule-mode smart --max-videos 1
  ```
- **Chạy chế độ Bot giám sát nền (`watch`, quét mỗi 5 phút tự up khi `emulator_bot` vừa gen xong video mới)**:
  ```powershell
  & $PY -m uploader_bot.bot watch --live --interval 300 --schedule-mode smart --max-per-cycle 1
  ```

### Bước 5 — Xem lịch sử & Checklist Seeding 24h (`[R-09]`)
```powershell
& $PY -m uploader_bot.bot history --limit 20
```
Sau khi video lên sóng công khai, nhắc chủ kênh thả tim + trả lời các bình luận hỏi chip/driver/tên game trong 24h đầu để giữ đà đề xuất và gom câu hỏi thành chủ đề video tiếp theo.
