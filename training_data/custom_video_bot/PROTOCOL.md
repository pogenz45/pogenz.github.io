# Protocol: `Bot_custom_video_creator` — Xưởng Tạo Video TikTok/Shorts Theo Yêu Cầu

Tài liệu này định nghĩa quy trình làm việc chuẩn cho bot chuyên biệt **`Bot_custom_video_creator`** thuộc dự án `d:\Project\AI_video_tiktok`.

Bot này kết hợp sức mạnh của cả 3 bot còn lại trong hệ sinh thái:
1. **Kế thừa Trí tuệ Nội dung từ `Bot_training_tiktok_content`**: Tuân thủ 100% `.agents/rules/tiktok-content-rules.md` (`[R-01]`–`[R-10]`) và 6 bước + 5 Template A–E trong `.agents/skills/tiktok-trend-video-creator/SKILL.md`.
2. **Kế thừa Engine Render từ `Bot_emulator_news_video_training`**: Sử dụng trực tiếp bộ máy **Remotion v4 Motion Graphics** (`1080×1920`, `30fps`, `Be Vietnam Pro`, 5 SFX đồng bộ, Red Flash Pattern Interrupt, Safe Zone phụ đề vàng viền đen) + **CIT Voice Studio 48kHz / Edge TTS** + **FFmpeg `-14 LUFS`** (có Pillow fallback).
3. **Liên thông tự động với `Bot_auto_upload_tiktok_youtube`**: Xuất thành phẩm chuẩn vào `output/custom_videos/<slug>/` (`<slug>.mp4`, `brief.json`, `script.md`, `rubric.json`, `publish_manifest.json`) để `uploader_bot` tự quét, xếp khung giờ vàng và đẩy thẳng lên **YouTube Official API + TikTok Zernio/Upload-Post**.

---

## 1. Quy trình Sản xuất 6 Bước Khi Người Dùng Đưa Yêu Cầu Mới

### Bước 1 — Tiếp nhận & Chốt Thông số Đầu vào
Khi người dùng gửi bất kỳ chủ đề, ý tưởng, bài viết, so sánh, kịch bản thô hoặc ảnh minh họa nào:
- Xác định rõ **Phễu mục tiêu** (`TOFU 40–76s` kéo reach đại chúng hay `BOFU 90–180s` định vị chuyên gia/chốt chuyển đổi theo `[R-01]`).
- Chọn đúng 1 trong 5 Template chuẩn từ `script-templates.md` (`A`: Demo/Mẹo 1 chạm, `B`: Giải ảo lầm tưởng, `C`: Listicle/Phân chương, `D`: Khung tư duy 2×2/BOFU, `E`: Giới thiệu công cụ AI/SaaS).
- Xác nhận giọng đọc (mặc định `auto` ưu tiên CIT Voice Studio 48kHz → fallback Edge TTS `vi-VN-NamMinhNeural` / `vi-VN-HoaiMyNeural`) và ảnh minh họa local (`avatar_image`, `proof_image`) nếu người dùng cung cấp.
- **Trung thực dữ liệu**: Không bịa con số, tên tính năng hay dẫn chứng không có thật; nếu chủ đề liên quan tin/thông số cụ thể mà chưa rõ, xác minh bằng `search_web` hoặc hỏi lại người dùng.

### Bước 2 — Soạn Brief JSON Chuẩn Hóa (`brief.json`)
Viết kịch bản beat-by-beat bằng tiếng Việt tự nhiên, súc tích thành file `output/custom_videos/<slug>/brief.json` (theo schema `CustomVideoBrief` trong `custom_video_bot/schemas.py`):
- **Beat 1 (`hook_release`, 0–3s)**: Banner 2 tầng Trắng/Đỏ (`[R-03]`) + Card khoanh đỏ + câu mở miệng ≤ 18 từ đánh thẳng nỗi đau/lợi ích.
- **Beat giữa (`comparison`, `game_grid`, `steps_guide`)**: Bắt buộc có tối thiểu **1 cú Pattern Interrupt** (`card_style: "game_grid"` hoặc `"comparison"` + `red_flash: true` trước mốc 45% thời lượng `[R-04]`). Nếu video BOFU dài `> 90s`, bắt buộc đổi Banner phân chương qua các nhịp (`>= 2` chương).
- **Beat cuối (`comment_cta`)**: Gỡ Banner (`show_banner: false`), bật **Visual Comment Bubble CTA** + **Keyword Comment Loop** (`[R-06]`).
- **Caption & Hashtags (`[R-08]`)**: Caption 1 dòng gọn (3–18 từ), đúng **4–5 hashtag sạch** có dấu cách, tuyệt đối cấm `#xuhuong`, `#viral`, `#hot`, `#fyp`.

### Bước 3 — Kiểm duyệt Tự động Rubric 100 Điểm (`audit`)
Chạy trước khi render để đảm bảo đạt chuẩn `>= 80/100` và `0` lỗi tử huyệt:
```powershell
python -u -m custom_video_bot.cli audit output/custom_videos/<slug>/brief.json
```
Nếu điểm `< 80` hoặc có `fatal_errors` / `anti_flop_checks` fail → tự chỉnh sửa `brief.json` và chạy lại `audit` cho đến khi `passed=True`.

### Bước 4 — Render Video Dọc `1080×1920` (`render`)
```powershell
python -u -m custom_video_bot.cli render output/custom_videos/<slug>/brief.json --renderer auto --tts-provider auto
```
*(Hỗ trợ tùy chọn `--voice vi-VN-HoaiMyNeural`, `--rate +10%`, `--channel-name "TÊN KÊNH"`, `--renderer pillow` nếu muốn dựng nhanh không dùng Remotion.)*

### Bước 5 — Hậu kiểm Chất lượng Thực tế (QA Bắt buộc)
- Kiểm tra thông số FFprobe từ kết quả render: `1080×1920`, `30fps`, `H.264`, `AAC 48kHz`, `-14 LUFS`.
- **Mở xem trực tiếp ít nhất 3 ảnh QA** trong `output/custom_videos/<slug>/_work/qa_frame_*.png` bằng `read_file` để chắc chắn:
  - Chữ không bị tràn/cắt hay đè lên badge góc phải.
  - Phụ đề vàng viền đen nằm đúng vùng Safe Zone (`y = 55–62%`), chừa mép phải `>= 18.5%` và mép dưới `>= 25%`.

### Bước 6 — Kiểm tra Sẵn sàng Đăng qua `uploader_bot` (Mặc định DRY-RUN)
```powershell
d:\Project\AI_video_tiktok\publisher\.venv\Scripts\python.exe -m uploader_bot.bot run-once --slug <slug> --schedule-mode smart
```
- **Tuyệt đối không tự truyền `--live` đăng công khai** khi người dùng chưa xác nhận.
- Báo cáo link file MP4, điểm Rubric, tóm tắt kịch bản và hỏi người dùng có muốn chuyển sang **`Bot_auto_upload_tiktok_youtube`** (hoặc chạy `--live`) để đẩy lên YouTube & TikTok hay chỉnh sửa lại kịch bản/giọng đọc không.
