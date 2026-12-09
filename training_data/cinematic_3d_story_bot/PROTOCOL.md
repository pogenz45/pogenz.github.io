# Protocol Vận hành `cinematic_3d_story_bot` (`Bot_cinematic_3d_story_studio`)

> **Phiên bản:** `v1.1` (`2026-12-09`)  
> **Phạm vi:** Nhánh sản xuất video kể chuyện cốt truyện dài (`10–20` phút YouTube `16:9` `1920×1080` `30fps` và Shorts `9:16`) theo phong cách **Thế giới 3D Stylized Three.js + Nhân vật 2D Đầu Tròn Biểu Cảm (kiểu Ricks Clips / `@chuyenlanhanloai`)** với chi phí **`$0`**, hoàn toàn tách biệt với mọi bot khác trong dự án `AI_video_tiktok`.

---

## 1. Nguyên tắc Cách ly Tuyệt đối (Zero-Impact Isolation)
- Chỉ làm việc trong:
  - Mã nguồn: `cinematic_3d_story_bot/`
  - Tài liệu & thiết kế: `training_data/cinematic_3d_story_bot/`
  - Skill riêng: `.agents/skills/cinematic-3d-story-studio/`
  - Thành phẩm đầu ra: `output/cinematic_3d_stories/<slug>/`
- **TUYỆT ĐỐI KHÔNG** chỉnh sửa, chia sẻ state hay dùng chung kênh đăng tải với `emulator_bot/`, `custom_video_bot/`, `stickman_video_bot/`, `stickman_motion_bot/`, `dark_finance_bot/`, `uploader_bot/`, `publisher/`, `mit_family_uploader_bot/`, `tiktok_analyzer_bot/`, `tiktok_trend_radar_bot/` hay `.agents/rules/tiktok-content-rules.md`.

---

## 2. Kiến trúc Đồ họa & Âm thanh `$0`

### 2.1. Lớp 1 — Thế giới 3D Three.js (`web_runtime/three_worlds.js`)
6 Bộ Bối cảnh 3D (`WorldKitName`) dựng hoàn toàn bằng mã Three.js (không tốn credit AI video, giữ nhất quán vật lý & kiến trúc 100% suốt video dài 10–20 phút):
1. `street_paris_1925`: Đại lộ Paris hai hàng nhà cổ tách trục giữa mở tầm nhìn thẳng tới Tháp Eiffel 3D, cột đèn khí, vỉa hè lát đá, ánh sáng `dusk` / `day` / `night`.
2. `table_map_paris_1925`: Căn phòng bàn kế hoạch ánh đèn vàng ấm, bản đồ Paris có kim ghim & chỉ đỏ, bản vẽ sơ đồ mặt cắt Tháp Eiffel.
3. `interior_crillon_1925`: Sảnh hội nghị sang trọng Hôtel de Crillon (tường ốp chỉ vàng, tranh khung cổ điển, cửa vòm, bàn gỗ sồi dài).
4. `eiffel_plaza_1925`: Quảng trường chân Tháp Eiffel cận cảnh với 4 chân vòm thép tán đinh khổng lồ, dải rào chắn, cờ Pháp và lối đi dạo.
5. `train_europe_1925`: Tuyến tàu tốc hành châu Âu (Orient Express hướng Vienna) chạy ngang rừng thông lướt parallax, nhún nhịp đường ray, ống khói tỏa hơi nước và bảng tuyến ga.
6. `police_office_paris_1925`: Văn phòng Thanh tra Cảnh sát Paris 1925 với bảng gỗ bần truy nã (`WANTED: VICTOR LUSTIG`), dây chỉ đỏ nối manh mối, đèn bàn cổ và hồ sơ án.

### 2.2. Lớp 2 — Nhân vật 2D Ricks-Style & Đạo cụ Động (`web_runtime/ricks_characters.js`)
- Nhân vật đầu tròn có đường viền sạch, tay chân biểu cảm, nháy mắt tự nhiên và **Lip-Sync bám sát `WordBoundary`** của giọng đọc.
- **Chuyển động bước vào khung hình:** Thuộc tính `walk_from_x` và cử chỉ `gesture="walk"` tạo nhịp bước chân + nhún thân khi nhân vật đi vào hiện trường.
- **Đa dạng tạo hình & mũ (`HatStyle`):** `top_hat` (quý tộc/Lustig), `bowler` (thương nhân/Poisson), `beret` (ông trùm phế liệu), `kepi` (Thanh tra Pháp), `lady_hat` (vợ ông Poisson, kèm `is_female=true`), `fedora` (trùm Chicago Al Capone).
- **Biểu cảm (`ExpressionName`):** `neutral`, `smug`, `shocked`, `worried`, `determined`, `whisper`, `suspicious`.
- **Đạo cụ động (`PropKind`):** `newspaper` (lật góc trang báo), `decree` (sắc lệnh/hợp đồng đóng dấu đỏ), `briefcase` (va-li da), `cash_stack` (xấp tiền rung phấp phới), `wanted_poster` (lệnh truy nã), `magnifying_glass` (kính lúp soi nghiêng), `stamp` (con dấu).
- **Phụ đề 1080p sắc nét:** Cỡ chữ `40px` nổi trên thanh nền mờ ở đáy khung hình (tự động chừa khoảng an toàn cho `16:9` và `9:16`).

### 2.3. Lớp 3 — Âm thanh 3 Lớp & Giọng Đọc (`audio_engine.py`)
- **Giọng tiếng Việt (khóa cứng):** `vi-VN-NamMinhNeural` (`+10%`, **không truyền tham số `pitch`** để tránh lỗi ngắt kết nối trên `edge-tts 7.4.2`, tuyệt đối không dùng giọng nữ hay fallback `gTTS`).
- **Giọng tiếng Anh (tùy chọn View Ngoại):** `en-US-AndrewMultilingualNeural` (`+4%`).
- **Bộ nhớ đệm theo từng cảnh:** Lưu `scene_XX_<sha256>.mp3` và `.words.json` trong `_work/audio_cache/` giúp sửa 1–2 cảnh không phải tổng hợp lại toàn bộ giọng đọc của video dài.
- **Nhạc nền & SFX tự sinh (`$0`):** Nhạc nền tài liệu tối giản lặp mượt (tạo `< 0.5s` cho video 20 phút) + hiệu ứng `whoosh`, `paper`, `coins`, `knock`, `stamp`, `train_whistle`, `payoff_boom` (kết hợp khoảng lặng kịch tính `0.42s` trước cú ngoặt).
- **Chuẩn hóa đầu ra:** FFmpeg Loudnorm `-14 LUFS`, `AAC 48 kHz stereo`.

---

## 3. Cấu trúc Kịch bản Tài liệu YouTube 8 Chương (`10–20` Phút)
Mọi tập dài bắt buộc thiết kế theo **8 Chương rõ ràng** để xuất tự động `youtube_chapters.txt` và giữ chân người xem xuyên suốt:
1. **Chương 1 (`00:00`) — Mở màn Cú sốc & Câu hỏi trung tâm:** Đặt nghịch lý có thật trong 20–30 giây đầu.
2. **Chương 2 — Chân dung Nhân vật & Bối cảnh Lịch sử:** Dựng thế giới & động cơ.
3. **Chương 3 — Lỗ hổng Hệ thống / Bản kế hoạch:** Giải thích cơ chế kỹ thuật hoặc kẽ hở tâm lý khiến vụ việc khả thi.
4. **Chương 4 — Giăng bẫy & Nhập vai:** Quá trình dàn dựng chi tiết bằng các đạo cụ, thư tín, địa điểm thật.
5. **Chương 5 — Sàng lọc Con mồi & Thực địa:** Căng thẳng leo thang khi bước vào thử thách thật.
6. **Chương 6 — Cú Ngoặt Tâm Lý (`Silence 0.42s → payoff_boom`):** Khoảnh khắc lật kèo phản trực giác nhất câu chuyện.
7. **Chương 7 — Hệ quả, Truy đuổi & Lần Tái diễn / Cao trào phụ:** Tại sao nạn nhân im lặng hoặc cú lật thứ hai.
8. **Chương 8 — Kết cục Lịch sử & 3 Quy luật Tâm lý Đúc kết:** Đóng vòng lặp với mở bài và câu hỏi thảo luận cuối video.

---

## 4. Quy trình Sản xuất 5 Bước Bắt buộc (QA-First)

### Bước 1 — Kiểm tra Môi trường
```powershell
D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -m cinematic_3d_story_bot.cli doctor
D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -m cinematic_3d_story_bot.cli list-pilots
```

### Bước 2 — Chạy Chế độ `--qa-only` Trước Khi Render MP4
```powershell
D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -u -m cinematic_3d_story_bot.cli render-pilot eiffel_1925_full --ratio 16:9 --lang vi --qa-only
```
- Tổng hợp giọng đọc & đo **tổng thời lượng thật** (video dài YouTube bắt buộc **`>= 600s` / `10:00`**).
- Xuất **`qa_contact_sheet.png`** (lưới 4 cột khi `> 12` cảnh) và **3 ảnh A/B Thumbnail (`thumb_A`, `thumb_B`, `thumb_C`)** + `cover_thumbnail_16x9.png`.
- **Cổng duyệt hình ảnh bắt buộc:** Mở trực tiếp `qa_contact_sheet.png` và các ảnh thumbnail kiểm tra không bị đè chữ, lệch nhân vật, rớt đạo cụ hay che mất công trình chính rồi mới bấm render MP4.

### Bước 3 — Render Full MP4 Phân mảnh Chống Tràn VRAM (Resumable)
```powershell
D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -u -m cinematic_3d_story_bot.cli render-pilot eiffel_1925_full --ratio 16:9 --lang vi --fps 30 --workers 2
```
- Mỗi chunk render tối đa **`600` frame (`20s`)** bằng tiến trình Chrome headless WebGL độc lập rồi đóng sạch VRAM (`Intel UHD 630` chạy ổn định 100% không crash CDP).
- Mặc định bật `--resume` (`resume_chunks=True`): nếu gián đoạn giữa chừng, chạy lại đúng lệnh trên sẽ bỏ qua các `chunk_XXX.mp4` hợp lệ đã có trong `_work/chunks/`.
- Video dài `>= 180s` tự động áp dụng mã hóa thông minh (`crf=22`, `maxrate=950k`, `bufsize=1900k`, `audio=128k`) để giữ hình ảnh `1920×1080` sắc nét đồng thời đảm bảo dung lượng tệp MP4 `< 100 MB` tương thích giới hạn GitHub.

### Bước 4 — Xác minh Thành phẩm Bằng `ffprobe`
Xác nhận `codec_name=h264`, `1920x1080` (hoặc `1080x1920`), `30 fps`, `aac 48000 Hz stereo`, tổng thời lượng khớp mục tiêu và dung lượng tệp `< 100 MB`.

### Bước 5 — Bàn giao & Lưu trữ Git Sạch
- Các tệp sạch trong `output/cinematic_3d_stories/<slug>/`:
  - `<slug>.mp4`
  - `cover_thumbnail_16x9.png` + `thumb_A_*.png`, `thumb_B_*.png`, `thumb_C_*.png`
  - `qa_contact_sheet.png`
  - `project.json`, `full_8_chapter_blueprint.md`, `youtube_chapters.txt`
- **TUYỆT ĐỐI KHÔNG** commit `_work/` hay `cinematic_3d_story_bot/web_runtime/node_modules/`.
