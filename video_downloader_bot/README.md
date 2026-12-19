# Video Downloader Bot (YouTube & TikTok CLI)

Tool CLI **độc lập 100%** (không ảnh hưởng tới các bot khác trong dự án) dùng để tải hàng loạt video **YouTube** & **TikTok** ở định dạng **MP4 chất lượng cao nhất** (ưu tiên bản **không watermark** cho TikTok), lưu vào `output/downloaded_videos/`.

## 1. Kiểm tra môi trường
```bash
./video_downloader_bot/download.sh doctor
```

## 2. Cách dùng nhanh

### Cách A — Đọc từ file `links.txt` (khuyên dùng khi có nhiều link)
1. Dán danh sách link YouTube & TikTok (mỗi link 1 dòng) vào `video_downloader_bot/links.txt`.
2. Chạy lệnh:
```bash
./video_downloader_bot/download.sh
```
Hoặc truyền file bất kỳ:
```bash
./video_downloader_bot/download.sh -f /duong/dan/toi/danh_sach.txt
```

### Cách B — Truyền trực tiếp 1 hoặc nhiều link
```bash
./video_downloader_bot/download.sh \
  "https://www.youtube.com/watch?v=..." \
  "https://www.tiktok.com/@user/video/..."
```

## 3. Các tùy chọn hữu ích
- `--dry-run` — Kiểm tra và phân loại danh sách link trước, chưa tải file.
- `--h264` — Ưu tiên codec H.264 (mở mượt trực tiếp trên QuickTime / CapCut / TikTok).
- `--max-height 1080` — Giới hạn độ phân giải tối đa (vd: `1080`, `1440`, `2160`).
- `--workers 2` — Tải song song 2 video cùng lúc (mặc định `1`).
- `--force` — Tải lại cả các link đã có trong lịch sử `data/download_archive.txt`.
- `--flat` — Lưu chung tất cả vào 1 thư mục (mặc định tách `youtube/` và `tiktok/`).
- `-o /duong/dan/khac` — Chọn thư mục lưu tùy chỉnh.
- `--cookies-from-browser chrome` — Dùng cookie trình duyệt nếu video yêu cầu đăng nhập / giới hạn tuổi.
- Nếu có link lỗi mạng, tool tự lưu vào `video_downloader_bot/data/failed_links.txt` để bạn chạy lại riêng các link đó:
  ```bash
  ./video_downloader_bot/download.sh -f video_downloader_bot/data/failed_links.txt
  ```

## 4. Cài đặt trên máy mới
```bash
uv venv --python 3.12 --seed video_downloader_bot/.venv
uv pip install --python video_downloader_bot/.venv/bin/python -r video_downloader_bot/requirements.txt
```
