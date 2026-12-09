---
name: cinematic-3d-story-studio
description: >-
  Standalone, zero-impact skill for scripting, QA-verifying, and rendering
  3D stylized storytelling videos (10-20 min 16:9 YouTube documentaries and 9:16
  Shorts) in the Ricks Clips / @chuyenlanhanloai style (Three.js 3D World Kits +
  2D code-drawn expressive round-head characters + WordBoundary lip-sync +
  Edge TTS vi-VN-NamMinhNeural -14 LUFS at $0 cost) using cinematic_3d_story_bot.
---

# Cinematic 3D Story Studio (`cinematic-3d-story-studio`)

Skill độc lập 100% điều khiển xưởng **`cinematic_3d_story_bot/`** để sản xuất phim kể chuyện cốt truyện rành mạch (`10–20` phút YouTube `16:9` `1920×1080` `30fps` hoặc `9:16` Shorts) kết hợp **Thế giới 3D Three.js** + **Nhân vật 2D đầu tròn biểu cảm có Lip-Sync** với chi phí **`$0`**.

> **Cách ly tuyệt đối (Zero-Impact):** Không sửa đổi hay tác động tới `emulator_bot/`, `custom_video_bot/`, `stickman_video_bot/`, `stickman_motion_bot/`, `dark_finance_bot/`, `uploader_bot/`, `publisher/`, `mit_family_uploader_bot/`, `tiktok_analyzer_bot/`, `tiktok_trend_radar_bot/` hay `.agents/rules/tiktok-content-rules.md`.

---

## Tài liệu Cốt lõi
- Protocol vận hành chi tiết: [PROTOCOL.md](../../../training_data/cinematic_3d_story_bot/PROTOCOL.md)
- Schema & cấu trúc cảnh: [schemas.py](../../../cinematic_3d_story_bot/schemas.py)
- 6 Bộ Bối cảnh 3D Three.js: [three_worlds.js](../../../cinematic_3d_story_bot/web_runtime/three_worlds.js)
- Nhân vật 2D, đạo cụ động & 3 A/B Thumbnail: [ricks_characters.js](../../../cinematic_3d_story_bot/web_runtime/ricks_characters.js)
- Kịch bản mẫu đầy đủ 8 chương: [full_eiffel_1925.py](../../../cinematic_3d_story_bot/full_eiffel_1925.py)

---

## Quy trình 6 Bước Bắt buộc

### Bước 1 — Kiểm tra Môi trường (`doctor` & `list-pilots`)
Luôn dùng Python `.venv` của dự án (trên Windows: `D:\Project\AI_video_tiktok\.venv\Scripts\python.exe`):
```powershell
D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -m cinematic_3d_story_bot.cli doctor
D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -m cinematic_3d_story_bot.cli list-pilots
```
Đảm bảo `ffmpeg`, `ffprobe`, `chrome` (WebGL headless), `three_js`, `edge_tts`, `aiohttp` đều `true`.

### Bước 2 — Chọn / Thiết kế Kịch bản 8 Chương
- Dùng tập dựng sẵn (`eiffel_1925` bản pilot 73s hoặc `eiffel_1925_full` bản đầy đủ 8 chương ~11 phút gồm 31 cảnh kèm End Screen 14s) hoặc tạo tệp JSON theo `StoryProject` (`schemas.py`) để render qua `render-json`.
- Phối hợp đủ 7 bối cảnh 3D (`street_paris_1925`, `table_map_paris_1925`, `interior_crillon_1925`, `eiffel_plaza_1925`, `train_europe_1925`, `police_office_paris_1925`, `chicago_1920s_night`), `world_extra` theo ngữ cảnh, nhân vật nữ (`is_female=true`), cắt cảnh cận mặt (`camera_beat_cuts`), Chapter Title Cards (`chapter_intro_sec`), 5 Infographic động (`timeline`, `stat_card`, `checklist`, `elimination_grid`, `three_pillars`), bàn tiền cảnh (`foreground_desk`), nhạc nền 6 tâm trạng (`mood`) + Foley (`ambience`), và End Screen 14s.
- Luôn định nghĩa `3` biến thể `thumbnail_variants` (A/B/C) để kiểm thử CTR trên YouTube (biển nền 3D tự động ẩn sạch khi chụp Thumbnail).

### Bước 3 — Khóa Giọng Đọc & Kiểm tra Tổng Thời lượng (`--qa-only`)
```powershell
D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -u -m cinematic_3d_story_bot.cli render-pilot eiffel_1925_full --ratio 16:9 --lang vi --qa-only
# Hoặc từ file JSON tùy chỉnh:
D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -u -m cinematic_3d_story_bot.cli render-json path/to/project.json --qa-only
```
- Khóa cứng giọng Nam miền Nam **`vi-VN-NamMinhNeural` (`+10%`)** cho tiếng Việt (tuyệt đối không truyền `pitch`, không dùng giọng nữ hay `gTTS`).
- Kiểm tra `duration_seconds` trả về: nếu mục tiêu là video dài `10–20` phút mà dưới `600s`, bổ sung chiều sâu lời thoại/cảnh mới trước khi render MP4 (cache audio từng cảnh theo SHA-256 sẽ chỉ tổng hợp những cảnh mới thêm).

### Bước 4 — Hậu kiểm Thị giác Bắt buộc (Contact Sheet & 3 A/B Thumbnails)
Mở trực tiếp các tệp ảnh trong `output/cinematic_3d_stories/<slug>/` để kiểm tra trước khi render dài:
- `qa_contact_sheet.png` và `qa_highlights_sheet.png`: kiểm tra bố cục 3D, Chapter Cards, Infographics, Close-up cuts, nhân vật nữ, đạo cụ khớp tay cầm, phụ đề `40px` đủ dấu câu và End Screen 14s.
- `thumb_A_*.png`, `thumb_B_*.png`, `thumb_C_*.png` (và `cover_thumbnail_16x9.png`): kiểm tra tương phản, nền sạch không đè chữ và nhận diện nhân vật chính.
- `subtitles.srt` & `youtube_upload_pack.md`: kiểm tra timestamp `.srt` không chồng chéo và mốc Chapters khớp `youtube_chapters.txt`.

### Bước 5 — Render MP4 Phân mảnh Chống Tràn VRAM (Resumable & Chuẩn Màu `bt709`)
```powershell
# Bản gọn < 95 MB (lưu Git):
D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -u -m cinematic_3d_story_bot.cli render-pilot eiffel_1925_full --ratio 16:9 --lang vi --fps 30 --workers 2 --quality github_compact --no-resume
# Bản Master YouTube (CRF 18 ~6Mbps, tùy chọn --no-burn-subs nếu dùng CC từ subtitles.srt):
D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -u -m cinematic_3d_story_bot.cli render-pilot eiffel_1925_full --ratio 16:9 --lang vi --fps 30 --workers 2 --quality youtube_master
```
- Renderer tự tách thành từng chunk `<= 600` frames (`20s`), đóng/mở Chrome WebGL sạch VRAM giữa các chunk, mã hóa chuẩn màu `yuv420p` + `bt709` (`tv` range), và hỗ trợ `--no-resume` khi render lại toàn bộ sau nâng cấp hình ảnh.

### Bước 6 — Xác minh `ffprobe` & Đẩy Git Sạch
- Kiểm tra tệp MP4 bằng `ffprobe` (`h264`, `1920×1080`, `30fps`, `aac 48 kHz stereo`, dung lượng `< 100 MB`).
- Chỉ stage & push mã nguồn + thành phẩm sạch (`*.mp4`, `*.png`, `project.json`, `full_8_chapter_blueprint.md`, `youtube_chapters.txt`); tuyệt đối loại trừ `_work/`, `node_modules/`, `__pycache__/`.
