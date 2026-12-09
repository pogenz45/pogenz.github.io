# Protocol Vận hành `cinematic_3d_story_bot` (`Bot_cinematic_3d_story_studio`)

> **Phiên bản:** `v2.0` (`2026-12-09` — nâng cấp toàn diện cả 3 gói: 7 World Kits 3D kèm `chicago_1920s_night` & Tháp Eiffel lưới vòm / Limousine 1925 / Đầu tàu piston động, nhân vật nữ `is_female`, khớp tay cầm đạo cụ + auto-fit chữ, `world_extra` theo ngữ cảnh, Chapter Title Cards, 5 Infographic động, cắt cảnh Close-up `camera_beat_cuts`, bàn tiền cảnh `foreground_desk`, End Screen 14s, phụ đề phục hồi 100% dấu câu + xuất `subtitles.srt`, BGM 6 tâm trạng + Foley + 2-pass `-14.0 LUFS`, chuẩn màu `bt709` & preset `--quality youtube_master`)  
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
7 Bộ Bối cảnh 3D (`WorldKitName`) dựng hoàn toàn bằng mã Three.js (không tốn credit AI video, giữ nhất quán vật lý & kiến trúc 100% suốt video dài 10–20 phút, hỗ trợ tùy biến động qua `world_extra` và tự ẩn chữ nền khi chụp Thumbnail):
1. `street_paris_1925`: Đại lộ Paris hai hàng nhà cổ tách trục giữa mở tầm nhìn thẳng tới Tháp Eiffel 3D khung lưới vòm có đèn nền, cột đèn khí, vỉa hè lát đá, ánh sáng `dusk` / `day` / `night`.
2. `table_map_paris_1925`: Căn phòng bàn kế hoạch ánh đèn vàng ấm, bản đồ Paris có kim ghim & chỉ đỏ, bản vẽ sơ đồ Tháp Eiffel (hỗ trợ `hide_labels` cho Infographic).
3. `interior_crillon_1925`: Sảnh hội nghị sang trọng Hôtel de Crillon hỗ trợ 4 chế độ tranh tường (`eiffel_blueprint`, `eiffel_blueprint_clean`, `money_box_1920`, `crillon_crest`) và bật/tắt `show_money_tag` chống spoil.
4. `eiffel_plaza_1925`: Quảng trường chân Tháp Eiffel cận cảnh với Tháp Eiffel lưới vòm thép, xe Limousine cổ 1925 (`show_limo`), và bảng thông tin tùy biến `plaque_text`.
5. `train_europe_1925`: Tuyến tàu tốc hành châu Âu (đầu máy hơi nước có vòng đồng, buồng lái lửa lò, thanh truyền động piston xoay, khói bay tách khỏi biển tuyến `route_text` & hỗ trợ đảo chiều `reverse_direction`).
6. `police_office_paris_1925`: Văn phòng Thanh tra Cảnh sát Paris 1925 (`paris_wanted`) / Sở Mật vụ Hoa Kỳ Alcatraz 1935 (`alcatraz_file`) tùy biến qua `world_extra`.
7. `chicago_1920s_night`: Phố đêm Chicago thập niên 1920 phong cách Art Deco (tòa nhà chọc trời bậc thang, cầu tàu điện trên cao, biển đèn jazz `marquee_text`, xe sedan đen 1920s và mưa đêm).

### 2.2. Lớp 2 — Nhân vật 2D Ricks-Style, Infographic & Dựng Phim (`web_runtime/ricks_characters.js`, `stage.html`)
- Nhân vật đầu tròn có đường viền sạch, tay chân biểu cảm, nháy mắt lệch pha tự nhiên, gật đầu khi thoại và **Lip-Sync đa khẩu hình (viseme)** bám sát `WordBoundary`.
- **Nhân vật nữ (`is_female=true`):** Tóc bob uốn cổ điển 1920s, lông mi, váy dáng chữ A có cổ ren + chuỗi ngọc trai + thắt lưng (không mặc vest/cà vạt nam).
- **Khớp tay cầm đạo cụ & auto-fit chữ:** Đạo cụ luôn gắn sát bàn tay (không bao giờ bay lơ lửng khi tay làm cử chỉ khác), chữ trên báo/lệnh truy nã/hợp đồng tự co vừa khung.
- **Lớp bàn tiền cảnh (`foreground_desk`) & cắt cảnh cận mặt (`camera_beat_cuts`):** Nhân vật ngồi/đứng tự nhiên *sau* mặt bàn gỗ/bàn cảnh sát; mỗi cảnh dài có thể cắt nhiều shot Wide → Close-up → Reaction mượt mà.
- **Chapter Title Cards, 5 Infographic động & End Screen 14s:** Màn hình chuyển chương (`chapter_intro_sec`), 5 biểu mẫu đồ họa (`timeline`, `stat_card`, `checklist`, `elimination_grid`, `three_pillars`) và `end_screen` đặt đúng 2 ô video + vòng tròn Subscribe chuẩn YouTube Studio.
- **Phụ đề phục hồi 100% dấu câu + xuất `subtitles.srt`:** Tự đối chiếu dấu câu từ lời thoại gốc, ngắt cụm tự nhiên theo mệnh đề (cỡ `40px`, hỗ trợ `--no-burn-subs` nếu muốn dùng CC YouTube sạch khung hình).

### 2.3. Lớp 3 — Âm thanh Đa Tâm Trạng, Foley & 2-Pass `-14.0 LUFS` (`audio_engine.py`)
- **Giọng tiếng Việt (khóa cứng):** `vi-VN-NamMinhNeural` (`+10%`, không truyền `pitch`, không dùng giọng nữ hay `gTTS`); tiếng Anh: `en-US-AndrewMultilingualNeural` (`+5%`).
- **Nhạc nền 6 tâm trạng (`mood`):** `mystery`, `story` (nhịp waltz Paris 3/4), `tension` (đồng hồ tích tắc + drone trầm), `climax`, `chase` (ostinato truy đuổi), `resolution` — lọc ấm low-pass, crossfade mượt giữa các chương và tự giảm nhẹ dưới giọng đọc.
- **Ambience & Foley (`ambience` + tự động):** Tiếng tàu chạy xình xịch (`train_ride`), nhịp tim căng thẳng (`tension_heartbeat`), gió đêm (`paris_night`/`chicago_night`), tự động thêm tiếng bước chân khi `walk_from_x` và tiếng chuông mở chương khi `chapter_intro_sec > 0`.
- **Chuẩn hóa 2-pass linear Loudnorm:** Đạt chính xác **`-14.0 LUFS`**, `AAC 48 kHz stereo`.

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

### Bước 3 — Render Full MP4 Phân mảnh Chống Tràn VRAM (Resumable & Chuẩn Màu `bt709`)
```powershell
# Bản gọn < 95 MB (lưu Git + xem nhanh):
D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -u -m cinematic_3d_story_bot.cli render-pilot eiffel_1925_full --ratio 16:9 --lang vi --fps 30 --workers 2 --quality github_compact --no-resume
# Bản Master YouTube (CRF 18, maxrate 6000k, audio 192k, xuất <slug>_youtube_master.mp4):
D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -u -m cinematic_3d_story_bot.cli render-pilot eiffel_1925_full --ratio 16:9 --lang vi --fps 30 --workers 2 --quality youtube_master
```
- Mọi chunk đều mã hóa chuẩn màu YouTube **`yuv420p` + `bt709` (`tv` range)**, đóng/mở Chrome WebGL sạch VRAM mỗi `<= 600` frames (`20s`), và tự xuất kèm `subtitles.srt`, `qa_highlights_sheet.png`, `youtube_chapters.txt`, `youtube_upload_pack.md`.

### Bước 4 — Xác minh Thành phẩm Bằng `ffprobe`
Xác nhận `codec_name=h264`, `1920x1080` (hoặc `1080x1920`), `30 fps`, `aac 48000 Hz stereo`, tổng thời lượng khớp mục tiêu và dung lượng tệp `< 100 MB`.

### Bước 5 — Bàn giao & Lưu trữ Git Sạch
- Các tệp sạch trong `output/cinematic_3d_stories/<slug>/`:
  - `<slug>.mp4`
  - `cover_thumbnail_16x9.png` + `thumb_A_*.png`, `thumb_B_*.png`, `thumb_C_*.png`
  - `qa_contact_sheet.png`, `qa_highlights_sheet.png`
  - `project.json`, `full_8_chapter_blueprint.md`, `youtube_chapters.txt`, `subtitles.srt`, `youtube_upload_pack.md`
- **TUYỆT ĐỐI KHÔNG** commit `_work/` hay `cinematic_3d_story_bot/web_runtime/node_modules/`.
