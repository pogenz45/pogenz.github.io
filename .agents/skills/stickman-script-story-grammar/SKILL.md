---
name: stickman-script-story-grammar
description: >-
  Isolated scripting, Story Grammar, Validation-First planning, and retention
  architecture skill exclusively for stickman_video_bot (tiktok_2 @stickman.what_if
  & yt_stickman / YouTube View Ngoai 16:9). Synthesizes cth9191/animate (MIT)
  8 Short-Form Story Formats & Craft Rules with YouTube Machine Validation-First
  and long-form retention choreography. Zero impact on emulator_bot or other bots.
---

# Stickman Script & Story Grammar Director (`stickman-script-story-grammar`)

Skill chuyên sâu về **chiến lược phân tích kịch bản, ngữ pháp kể chuyện (`Story Grammar`), kiến trúc giữ chân (`Retention Architecture`) và kiểm toán nghệ thuật định lượng** dành riêng cho nhánh độc lập **`stickman_video_bot/`** (`tiktok_2 @stickman.what_if` & `yt_stickman`).

> **Tài liệu chuyên sâu đi kèm (Progressive Disclosure):**
> - 8 Khung truyện chuẩn & Luật Ngữ pháp Thị giác: [story-formats-and-grammar.md](references/story-formats-and-grammar.md)
> - Playbook Validation-First, Giữ chân 0–3s / 30s / 45s & Chia đoạn YouTube Dài: [retention-and-validation-playbook.md](references/retention-and-validation-playbook.md)
> - Nguồn cảm hứng mã nguồn mở: `cth9191/animate` (Copyright (c) 2026 cth9191, MIT License) & kiến trúc quy trình YouTube Long-Form (`@ngoc.agi`).

---

## Nguyên tắc Cách ly & Khóa Chuẩn Bắt buộc
1. **Cách ly 100%:** Chỉ phục vụ `stickman_video_bot/`, `training_data/stickman_video_bot/`, `output/stickman_videos/`, `tiktok_2` và `yt_stickman`. Không sửa hay đụng chạm tới `emulator_bot/`, `custom_video_bot/`, `uploader_bot/`, `yt_main`, `tiktok_1`.
2. **Khóa giọng đọc chuẩn:** Tiếng Việt bắt buộc **`vi-VN-NamMinhNeural` (`+14%`)** (cấm tuyệt đối giọng nữ/`gTTS`); Tiếng Anh YouTube View Ngoại dùng **`en-US-AndrewMultilingualNeural` (`+6%`)**.
3. **Đồng bộ theo từ (`WordBoundary`) & Âm thanh `-14 LUFS`:** Luôn kích hoạt `WordBoundary` sync và `Silence -> Loudest Payoff` trước cảnh Twist.

---

## Quy trình 4 Cổng Rẻ Trước Khi Render Đắt (Validation-First + 3 Check-ins)

Không bao giờ viết kịch bản cảm tính rồi mới nghĩ tiêu đề hoặc render thẳng ra video dài. Mọi tập mới phải đi qua đúng 4 cổng:

### Cổng 0 — Validation-First (Chốt TRƯỚC khi viết 1 chữ kịch bản)
Khóa đủ 4 trường trong `validation_brief` của `project.json`:
1. **Title + Thumbnail Promise:** Chốt cặp **Thumbnail 2–4 từ cực đậm** (`"QUÁ CHẬM."`, `"BẪY DOPAMINE."`) + **Tiêu đề chính** gợi khoảng trống tò mò mạnh nhất.
2. **Demand / Outlier Angle:** Xác định video thuộc trụ cột nào (`what_if`, `explainer`, `prehistoric_satire`, `survival_clock`) và góc tương phản/cái giá đánh đổi nào khiến người lạ phải dừng lướt.
3. **Fact-Check Gate:** Bắt buộc kiểm chứng số liệu/ngày tháng thực tế nếu là `explainer` hoặc lịch sử/khoa học (`S8_MATH_STAGE` chỉ có uy tín khi con số trên màn hình đúng thật!).
4. **Open Loops:** Liệt kê ít nhất 1–2 câu hỏi mở gieo ở `0–3s` và chỉ giải đáp ở cú `twist` (hoặc mở sang `PART 2`).

### Cổng 1 — Story Check (Chọn 1 trong 8 Story Formats)
Chọn khung phù hợp trong `STORY_FORMATS` (`--story-format`):
- `F1_MACHINE_STATIONS` · `F2_CHRONOLOGY_MORPH` · `F3_CALL_CATALOGUE` · `F4_MISSION_DEADLINE`
- `F5_FIXED_HERO_JOURNEY` *(mặc định What-If)* · `F6_PROCESS_LOOP` *(mặc định Explainer)* · `F7_VARIATION_REEL` · `F8_CLAIM_PROOF_TRAILER` *(mặc định Satire)*

Mọi kịch bản phải đi qua xương sống có biến chuyển (không liệt kê slide khô):
`Hook (Start)` → `Setup (Build)` → `Escalation (Journey)` → `Climax (Change / Cái giá thật)` → `Twist (Silence -> Turn)` → `Cliffhanger (Callback + Poll 1/2)`.

### Cổng 2 — Look Check (Chọn 1 trong 8 Style `S1`–`S8` & Khóa 4 Bất biến)
Khóa ngay từ `project.json` 4 quy luật bất biến (học từ `cth9191/animate`):
1. **The One Constant:** Giữ 1 mỏ neo thị giác cố định xuyên suốt các cú chuyển cảnh (nhân vật chính `Kai / Nova / Ink / Spark / Pi` hoặc hệ trục).
2. **Color Semantics:** Màu nhấn chính chỉ đại diện cho **1 ý nghĩa duy nhất** suốt tập (không tô màu trang trí bừa bãi).
3. **Silence → Loudest Payoff:** Tạo khoảng lặng **`0.42s`** (cắt lớp nền ambience xuống `-28 dB`) ngay trước Shot `twist`, rồi đánh cú SFX `payoff_stab` / `impact_boom` lớn nhất (`1.45×`) ngay khi vừa mở Twist trước lúc giọng nói vào.
4. **The End Is The Start Changed:** Khung kết (`cliffhanger`) phản chiếu lại hình ảnh/mô-típ của khung mở đầu nhưng ở trạng thái đã biến đổi để tạo dư âm & kéo vòng lặp xem lại.

### Cổng 3 — Quantitative QA & 20s Visual Preview
```powershell
# 1. Lập kế hoạch kịch bản + Validation Brief + Prompt Pack
C:\Users\anhvt\AppData\Local\Programs\Python\Python311\python.exe d:/Project/AI_video_tiktok/stickman_video_bot/cli.py plan --topic "<Ý tưởng>" --style S8_MATH_STAGE --archetype explainer --story-format F6_PROCESS_LOOP --ratio 9:16 --lang vi

# 2. Chấm điểm Rubric 100 điểm + kiểm toán định lượng (Narration Pace, Silence->Payoff, Story Format, Safe Zone)
C:\Users\anhvt\AppData\Local\Programs\Python\Python311\python.exe d:/Project/AI_video_tiktok/stickman_video_bot/cli.py audit output/stickman_videos/<slug>/project.json

# 3. Render bản xem thử 20s + mở qa_preview_sheet.png hậu kiểm thị giác
C:\Users\anhvt\AppData\Local\Programs\Python\Python311\python.exe d:/Project/AI_video_tiktok/stickman_video_bot/cli.py preview output/stickman_videos/<slug>/project.json
```

---

## Bảng Chọn Nhanh Style (`S1`–`S8`) theo Mục tiêu Nội dung

| Style | Chuyển động & Chất liệu | Phù hợp nhất cho |
|---|---|---|
| `S1_IFVERSE_NOIR` | Smooth 1s · Hoodie cam cutout · Ánh sáng tối | `what_if` siêu năng lực, phản xạ 10x, Infinite Aura |
| `S2_MINIMAL_WHITEBOARD` | Boil on 2s · Giấy trắng ngà · Mực đen + Đỏ son | `explainer` quy luật 4%, thói quen, công cụ AI |
| `S3_RETRO_TV` | Smooth 1s · Scanline CRT · Xanh lam phát sáng | Sự thật lạ, tâm lý học, bẫy Dopamine |
| `S4_SURVIVAL_CLOCK` | Smooth 1s · Hoàng hôn đỏ · Găng trắng & đồng hồ | `survival_clock` sinh tồn, đếm ngược tuổi thọ |
| `S5_PREHISTORIC_CAVE` | Boil on 2s · Tường đá đất son · Gậy tiền sử | `prehistoric_satire` châm biếm công sở, lịch sử hài đen |
| `S6_CROSSHATCH_INK` | **Boil on 2s** · Giấy kem `#F4ECD9` · Gạch chéo mực + áo đất nung | Explainer sâu, lịch sử, phân tích hệ thống & tư duy |
| `S7_CUT_PAPER` | **Boil on 2s** · Giấy xé chồng lớp có bóng đổ · Áo cam `#EC7A4F` | Kể chuyện ngụ ngôn, giả định đời thường, châm biếm duyên |
| `S8_MATH_STAGE` | **Smooth 1s (0 grain, 0 boil)** · Sân khấu đen `#0E0E10` + trục tọa độ Manim | Khoa học, xác suất, tài chính, quy luật số học & YouTube View Ngoại `16:9` |
