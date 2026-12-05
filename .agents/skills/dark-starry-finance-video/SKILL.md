---
name: dark-starry-finance-video
description: >-
  Standalone, isolated skill for scripting, auditing (Rubric 100 pts), and rendering
  Dark Starry Vector Finance & Economics videos (9:16 TikTok/Shorts & 16:9 YouTube)
  for the Minh Dòng Tiền channel using dark_finance_bot (Remotion v4 + SVG Pose-Rig +
  Edge TTS vi-VN-NamMinhNeural + pure-Python ambient piano BGM mixed to -14 LUFS).
  Completely independent with zero impact on existing bots.
---

# Dark Starry Vector Finance Video Studio (`dark-starry-finance-video`)

Skill độc lập 100% vận hành nhánh **`dark_finance_bot/`** cho kênh **Minh Dòng Tiền** (`@minhdongtien`), được xây dựng từ dữ liệu thực chiến `22/22` video (`1,538,622` views sau 13 ngày) của `@huynthanhkhoan.vtmarkets` và quy tắc **`[R-17]`**, đồng thời vá toàn bộ 5 điểm yếu chuyển đổi của kênh gốc.

> **Tài liệu gốc & kho kịch bản:**
> - Brand Bible & lộ trình 30 ngày: [BRAND_BIBLE.md](../../../training_data/dark_finance_bot/BRAND_BIBLE.md)
> - Thiết kế nâng cấp Đa dạng Hình ảnh & Animation Mượt (v2 Architecture — 4 Giải pháp): [MOTION_DIVERSITY_SOLUTIONS.md](../../../training_data/dark_finance_bot/MOTION_DIVERSITY_SOLUTIONS.md)
> - 3 kịch bản mở màn JSON sẵn chạy: [pilot_scripts/](../../../training_data/dark_finance_bot/pilot_scripts)
> - Dữ liệu phân tích gốc `@huynthanhkhoan.vtmarkets`: [lessons_learned.md](../../../training_data/channels/huynthanhkhoan_vtmarkets/lessons_learned.md)

---

## Nguyên tắc Cách ly Tuyệt đối (Zero-Impact)
- Chỉ thao tác trong `dark_finance_bot/`, `training_data/dark_finance_bot/` và xuất file tại `output/dark_finance_videos/<slug>/`.
- **KHÔNG** chỉnh sửa `emulator_bot/`, `remotion_renderer/`, `custom_video_bot/`, `stickman_video_bot/`, `stickman_motion_bot/`, `uploader_bot/`, `publisher/`, hay `mit_family_uploader_bot/`.
- Khóa cứng giọng Nam miền Nam điềm tĩnh **`vi-VN-NamMinhNeural` (`+8%`)** (hoặc nạp file thu âm thật/ElevenLabs qua `--voice-file`); cấm `vi-VN-HoaiMyNeural` và `gtts`.

---

## Quy trình Sản xuất 5 Bước

### Bước 1 — Chọn Trụ cột "Ngựa thành Troy" (`45 / 30 / 25`)
- `dark_finance` (`45%`, `70–100s`): Tài chính ngầm, lách luật hợp pháp, bí mật giới siêu giàu.
- `what_if` (`30%`, cụm 2 tập `90–130s/tập` đăng cùng ngày): Giả định tình huống tiền bạc có 3 lựa chọn & Cliffhanger.
- `macro_ai` (`25%`, series 2–3 tập `120–240s`): Dự báo vĩ mô AI, kinh tế, tài sản sống sót kéo Save/Like `25%–32%`.
- **Cấm:** Bài giảng chỉ báo kỹ thuật khô khan (*"5 tín hiệu canh bán"*) hoặc đạo lý chung chung.

### Bước 2 — Viết Kịch bản JSON Chuẩn `DarkFinanceEpisode`
- 6–10 cảnh (`scenes`), mỗi cảnh đổi `visual_type` (12 mẫu SVG: `salary_vs_wealth`, `tax_shield`, `borrow_loop`, `vs_balance`, `asset_pyramid`, `vault_lock`, `bank_phone`, `cash_stack`, `checklist_audit`, `clock_alert`, `robot_economy`, `poll_cta`) và `mascot_pose` (10 dáng Minh không cần lip-sync).
- `headline_line1` / `headline_line2` tối đa 4–5 từ/dòng (in hoa đậm, không dùng phụ đề câu dài).
- Cảnh cuối bắt buộc là `poll_cta` kèm `pinned_comment` câu hỏi chọn phe và `4–5` hashtag ngách sạch (cấm `#xuhuong`, `#fyp`, `#viral`).

### Bước 3 — Kiểm tra Môi trường & Cổng QA Gate (`Rubric >= 80/100`)
```powershell
& 'd:\Project\AI_video_tiktok\.venv\Scripts\python.exe' -m dark_finance_bot.cli doctor
& 'd:\Project\AI_video_tiktok\.venv\Scripts\python.exe' -m dark_finance_bot.cli list-pilots
& 'd:\Project\AI_video_tiktok\.venv\Scripts\python.exe' -m dark_finance_bot.cli audit ep01_billionaire_1_dollar_salary
```

### Bước 4 — Render MP4 (`9:16` TikTok/Shorts hoặc `16:9` YouTube) + Ảnh bìa + QA Sheet
```powershell
# Render dọc 9:16 (TikTok / YouTube Shorts / Reels)
& 'd:\Project\AI_video_tiktok\.venv\Scripts\python.exe' -m dark_finance_bot.cli render ep01_billionaire_1_dollar_salary

# Render ngang 16:9 (YouTube Long-form song song)
& 'd:\Project\AI_video_tiktok\.venv\Scripts\python.exe' -m dark_finance_bot.cli render ep01_billionaire_1_dollar_salary --ratio 16:9 --out-dir output/dark_finance_videos/ep01_youtube_16x9

# Hoặc chỉ xuất ảnh bìa Quote-Border để kiểm tra nhanh
& 'd:\Project\AI_video_tiktok\.venv\Scripts\python.exe' -m dark_finance_bot.cli render ep02_50_billion_bank_error_p1 --cover-only
```

### Bước 5 — Hậu kiểm Visual QA & Đăng 24h Đầu
- Mở kiểm tra `cover_poster.png` và `qa_contact_sheet.png` (đảm bảo mọi đồ họa/chữ nằm gọn bên trái vạch phải `82%` và bên trên chân trời `y = 71%`).
- Đăng kèm `caption`, `hashtags` và **ghim ngay `pinned_comment`** từ `publish_manifest.json` trong phút đầu tiên; đặt `video_cover_timestamp_ms: 60` (tương ứng 6 frame bìa Quote-Border đầu MP4).
