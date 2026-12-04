---
name: stickman-video-studio
description: >-
  Use this skill whenever the user asks to research, script, plan, preview (20s),
  or render an animated faceless stickman video (9:16 TikTok/Shorts, 16:9 YouTube
  long-form, or 1:1) in Vietnamese or English (YouTube View Ngoại) inspired by
  @IfverseTales, @stickknowsmedia, and kaomei/stickman-video-director (MIT) using
  the completely isolated stickman_video_bot branch (zero impact on emulator_bot).
---

# Stickman Video Director Studio (`stickman-video-studio`)

Quy trình 4 bước độc lập hoàn toàn để sản xuất **video hoạt hình người que (Stickman Animation)** chạy bằng nhánh riêng **`stickman_video_bot/`** (lấy cảm hứng trực tiếp từ kênh YouTube `@IfverseTales`, `@stickknowsmedia` và mã nguồn mở MIT `kaomei/stickman-video-director`), **cam kết 0% ảnh hưởng** tới `emulator_bot/`, `remotion_renderer/`, `custom_video_bot/` và `uploader_bot/`.

> **Tài liệu & Mã nguồn nhánh độc lập:**
> - Báo cáo nghiên cứu & phân tích giải pháp: [RESEARCH_AND_SOLUTION_ANALYSIS.md](../../../training_data/stickman_video_bot/RESEARCH_AND_SOLUTION_ANALYSIS.md)
> - Skill Kịch bản, Story Grammar & Giữ chân nâng cao (Validation-First, 8 Story Formats, Silence→Payoff): [stickman-script-story-grammar](../stickman-script-story-grammar/SKILL.md)
> - Mã nguồn CLI & Engine vẽ/âm thanh: [cli.py](../../../stickman_video_bot/cli.py), [story_engine.py](../../../stickman_video_bot/story_engine.py), [animator.py](../../../stickman_video_bot/animator.py), [audio_engine.py](../../../stickman_video_bot/audio_engine.py), [auditor.py](../../../stickman_video_bot/auditor.py)
> - Thư mục xuất riêng biệt: `output/stickman_videos/<slug>/`

---

## Nguyên tắc Bất biến của Nhánh Stickman
1. **Cách ly tuyệt đối với nhánh game giả lập:** Không chỉnh sửa hay chia sẻ trạng thái runtime với `emulator_bot/`, `remotion_renderer/`, `custom_video_bot/`, `uploader_bot/`.
2. **Song song 2 Động cơ (Dual-Engine chuẩn `kaomei` + nâng cấp `cth9191/animate` MIT):**
   - **Động cơ B — Code Engine cục bộ (`$0`):** Render trực tiếp Stickman 2D chuyển động 30fps (**8 phong cách `S1`–`S8`**, tay áo/ống quần cutout rigging xoay theo khớp, **Line Boil on 2s** cho phong cách vẽ tay, **Closed-Form Spring Physics**, **WordBoundary** karaoke khớp từng từ theo giọng `NamMinhNeural`, và **Silence → Loudest Payoff** trước cú Twist) + âm thanh 3 lớp (`Voice + Ambience + Synced SFX`) bằng Python Pillow + numpy + FFmpeg (`-14 LUFS`).
   - **Động cơ A — Model Engine Prompt Pack (`model_a_prompts.md`):** Luôn xuất kèm bộ prompt 4 khối khóa nhân vật/phong cách để dán vào **Google Flow / Kling / Veo** khi cần bản AI Video điện ảnh.
3. **Khóa giọng đọc chuẩn:**
   - **Tiếng Việt (`--lang vi`):** Khóa cứng **Nam miền Nam (`vi-VN-NamMinhNeural`, `+14%`)**, tuyệt đối cấm giọng nữ (`HoaiMy` / `gTTS`).
   - **Tiếng Anh YouTube View Ngoại (`--lang en`):** Giọng nam kể chuyện trầm sắc nét (`en-US-AndrewMultilingualNeural`, `+6%`).
4. **Cổng Xem Thử 20 Giây (`20s Preview Gate`) & Hậu Kiểm Thị Giác:** Luôn render bản xem thử `preview_20s.mp4` + ảnh `qa_preview_sheet.png` và kiểm tra trực quan trước khi xuất full video dài.

---

## 8 Phong cách Dựng Sẵn (Code Engine B)

| Mã Style | Tên Phong cách | Nguồn tham chiếu | Chuyển động | Phù hợp Chủ đề |
|---|---|---|---|---|
| `S1_IFVERSE_NOIR` | Ifverse Dark "What If" Cinema | `A6 Amber Noir` / `@IfverseTales` | Smooth 1s + Spring | Giả định `"What If"` siêu năng lực, phản xạ 10x, 500 IQ, Infinite Aura |
| `S2_MINIMAL_WHITEBOARD` | Minimal Sketch Whiteboard | `B1 Minimal Line Art` | **Boil on 2s** + Spring | Giải thích khoa học, tâm lý, quy luật 4%, công cụ AI |
| `S3_RETRO_TV` | Retro CRT Broadcast Glow | `B3 Retro TV` | Smooth 1s + Scanline | Sự thật lạ, bí ẩn ngắn, hành vi con người |
| `S4_SURVIVAL_CLOCK` | Survival Thriller & Death Clock | `B4 Survival Thriller` | Smooth 1s + Spring | Đồng hồ đếm ngược tuổi thọ, sinh tồn, plot twist nghẹt thở |
| `S5_PREHISTORIC_CAVE` | Prehistoric Cave Dark Comedy | `A3 Prehistoric Cave` / `@stickknowsmedia` | **Boil on 2s** + Grain | Châm biếm công sở, lịch sử hài đen, ngụ ngôn tiền sử |
| `S6_CROSSHATCH_INK` | Crosshatch Ink Sketchbook | `cth9191/animate` Crosshatch (MIT) | **Boil on 2s** + Hatch | Explainer sâu, lịch sử, phân tích hệ thống & quy trình |
| `S7_CUT_PAPER` | Torn Cut-Paper Collage | `cth9191/animate` Cut Paper (MIT) | **Boil on 2s** + Drop Shadow | Kể chuyện ngụ ngôn, đời thường, châm biếm giàu cảm xúc |
| `S8_MATH_STAGE` | Manim Math & Data Stage | `cth9191/animate` Math / Manim (MIT) | **Smooth 1s** (0 boil, 0 grain) | Khoa học, xác suất, tài chính, số liệu & YouTube View Ngoại `16:9` |

---

## Quy trình Sản xuất 4 Bước

### Bước 0 — Kiểm tra Môi trường (Lần đầu)
```powershell
python d:/Project/AI_video_tiktok/stickman_video_bot/cli.py doctor
python d:/Project/AI_video_tiktok/stickman_video_bot/cli.py styles
```

### Bước 1 — Lập Kịch bản, Storyboard & Prompt Pack Engine A (`plan`)
```powershell
python d:/Project/AI_video_tiktok/stickman_video_bot/cli.py plan --topic "<Ý tưởng / Tiền đề>" --style S1_IFVERSE_NOIR --archetype what_if --ratio 9:16 --lang vi
```
*(Chuyển `--ratio 16:9 --lang en` nếu làm YouTube View Ngoại ngang 16:9!)*
Sinh ra tại `output/stickman_videos/<slug>/`:
- `project.json` (kịch bản & timeline có thể chỉnh sửa chi tiết từng shot)
- `model_a_prompts.md` (trọn bộ 4-Block Frozen Prompts cho Google Flow / Kling / Veo)
- `publishing_kit.md` (5 biến thể tiêu đề theo 30 khung tâm lý YouTube, mô tả, 4–5 hashtag sạch, bình luận ghim)

### Bước 2 — Chấm Điểm QA Gate 100 Điểm (`audit`)
```powershell
python d:/Project/AI_video_tiktok/stickman_video_bot/cli.py audit output/stickman_videos/<slug>/project.json
```
Bắt buộc đạt **`>= 80/100`** và **`0` lỗi tử huyệt** (khóa giọng Nam miền Nam cho `vi`, đủ glyph font tiếng Việt/Anh, Hook 0–3s mạnh, 4–5 hashtag sạch).

### Bước 3 — Render Bản Xem Thử 20 Giây Có Tiếng (`preview`)
```powershell
python d:/Project/AI_video_tiktok/stickman_video_bot/cli.py preview output/stickman_videos/<slug>/project.json
```
Xuất `preview_20s.mp4` + `qa_preview_sheet.png`. Mở ảnh QA bằng `read_file` kiểm tra chữ, bố cục Safe Zone, dáng nhân vật và độ sắc nét trước khi duyệt.

### Bước 4 — Render Full Video + Thumbnail Kit (`render`)
```powershell
python d:/Project/AI_video_tiktok/stickman_video_bot/cli.py render output/stickman_videos/<slug>/project.json
```
Xuất trọn bộ sản phẩm hoàn chỉnh tại `output/stickman_videos/<slug>/`:
- `final_video.mp4` (`H.264 + AAC 192k`, `-14 LUFS`, 30 fps)
- `thumbnail_16x9.png` (`1280×720` chuẩn chữ lớn Trắng-Vàng `@IfverseTales`) & `cover_9x16.png` (`1080×1920`)
- `qa_contact_sheet.png` (bảng ảnh giữa mỗi cảnh để hậu kiểm nhanh)
- `publishing_kit.md` & `model_a_prompts.md`

*(Hoặc chạy gọn 1 lệnh từ ý tưởng tới full video bằng `cli.py quick --topic "..." --full`.)*

---

## Chế độ Bot Tự Động Độc Lập cho Kênh `tiktok_2` (`@stickman.what_if`)

Bot Stickman có sẵn **kho chủ đề riêng** (`training_data/stickman_video_bot/stickman_topics_bank.json`), **sổ chống trùng riêng** (`stickman_video_bot/data/seen_episodes.json`) và **cầu nối đăng khóa cứng kênh `tiktok_2` (`@stickman.what_if`)**:

```powershell
# 1. Xem danh sách chủ đề Stickman What-If & tập tiếp theo bot sẽ chọn
python d:/Project/AI_video_tiktok/stickman_video_bot/cli.py bank-list

# 2. Chạy tự động 1 tập mới + kiểm thử đăng DRY-RUN lên đúng tiktok_2 (@stickman.what_if)
python d:/Project/AI_video_tiktok/stickman_video_bot/cli.py run-once --commit-seen --auto-upload

# 3. Xem hàng đợi riêng trong output/stickman_videos/ hoặc đăng thật (--live) lên tiktok_2
python d:/Project/AI_video_tiktok/stickman_video_bot/cli.py upload --queue
python d:/Project/AI_video_tiktok/stickman_video_bot/cli.py upload --slug <slug> --channels tiktok_2 --live

# 4. Chạy script lịch tự động độc lập (mặc định DRY-RUN; thêm -Live khi muốn bật đăng thật)
powershell -ExecutionPolicy Bypass -File d:/Project/AI_video_tiktok/stickman_video_bot/scripts/run_stickman_bot.ps1
```

---

## Quy chuẩn 4 Bài/Ngày & Tự Động Sinh Chủ Đề Mới Mẻ (`stickman-auto-publish`)

Tuân thủ rule độc lập [.agents/rules/stickman-auto-publish.md](../../rules/stickman-auto-publish.md) cho kênh **`tiktok_2` (`@stickman.what_if`)** — **0% ảnh hưởng** tới lịch `emulator_bot`:
- **4 khung giờ cố định mỗi ngày (giờ VN):** `08:30` (`what_if`) → `12:00` (`explainer`) → `17:30` (`prehistoric_satire`) → `21:00` (`survival_clock`).
- **Tự sinh chủ đề không cạn nguồn (`idea_generator.py`):** Khi kho tuyển chọn hết tập thuộc trụ cột cần đăng (hoặc bật `--prefer-fresh`), bot tự động sinh tập mới 6 cảnh (Hook sốc 0–3s → Leo thang → Cái giá thật → Plot Twist → Poll 1/2), tự sinh `PART 2` nối tiếp và ép qua QA Gate `Rubric >= 80/100`.

```powershell
# Xem hạn mức 4 bài/ngày hôm nay & tập tiếp theo (kho tĩnh hoặc tự sinh)
python d:/Project/AI_video_tiktok/stickman_video_bot/cli.py slot-status

# Tự động sinh trước 4 chủ đề mới mẻ xoay đủ 4 trụ cột (thêm --save-to-bank để lưu vào kho)
python d:/Project/AI_video_tiktok/stickman_video_bot/cli.py gen-ideas --count 4 --pillar all

# Chạy 1 lượt chuẩn rule 4 bài/ngày (đăng song song tiktok_2 + yt_stickman đúng 4 khung giờ chạy, tự dừng nếu đã đủ 4/4)
python d:/Project/AI_video_tiktok/stickman_video_bot/cli.py run-once --daily-limit 4 --ratio 9:16 --lang vi --channels tiktok_2,yt_stickman --commit-seen --skip-preview --auto-upload --upload-live --upload-schedule now

# Xác thực lại OAuth cho kênh YouTube Stickman riêng (nếu đổi máy/tài khoản)
d:/Project/AI_video_tiktok/publisher/.venv/Scripts/python.exe -m src.cli auth-youtube --channel yt_stickman

# Đăng ký lịch Windows Task Scheduler 4 lần/ngày độc lập (AI_Video_TikTok_StickmanWhatIf_4xDaily)
powershell -ExecutionPolicy Bypass -File d:/Project/AI_video_tiktok/stickman_video_bot/scripts/install_stickman_schedule.ps1
```
