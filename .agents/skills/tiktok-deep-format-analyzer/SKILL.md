---
name: tiktok-deep-format-analyzer
description: >-
  Use this skill whenever the user sends one or more TikTok video, photo carousel,
  or profile URLs and asks to deeply reverse-engineer their content anatomy,
  production/editing techniques ("cách làm"), and viral/retention/conversion
  mechanics ("cách hoạt động") to extract reusable video-making Workspace Skills
  using tiktok_analyzer_bot.
---

# TikTok Deep Format Analyzer Bot (`tiktok-deep-format-analyzer`)

Quy trình 6 bước vận hành **`tiktok_analyzer_bot/`** kết hợp `browser` subagent (`Model: "flash"`) để giải phẫu chuyên sâu bất kỳ link video/carousel/profile TikTok nào theo **3 trụ cột (Nội dung — Cách làm — Cách hoạt động)** và đóng gói trực tiếp thành **Workspace Skill chuyên biệt** tại `.agents/skills/<ten-skill>/`.

> **Tài liệu & Mã nguồn liên quan:**
> - Giao thức phân tích chuẩn 6 bước: [PROTOCOL.md](../../../training_data/deep_format_analyzer/PROTOCOL.md)
> - Mã nguồn CLI & Engine phân tích: [cli.py](../../../tiktok_analyzer_bot/cli.py), [analyzer.py](../../../tiktok_analyzer_bot/analyzer.py), [synthesizer.py](../../../tiktok_analyzer_bot/synthesizer.py)
> - Case study chuẩn mẫu đầu tiên (3 link hệ sinh thái Người que AI & YouTube View Ngoại): [deep_analysis_report.md](../../../training_data/deep_format_analyzer/faceless_stickman_youtube_ecosystem/deep_analysis_report.md)

---

## Nguyên tắc Bắt buộc (Không Ngoại lệ)
1. **Trung thực dữ liệu 100%:** Chỉ ghi nhận số liệu, khung hình, chữ trên màn hình, hiệu ứng và bình luận quan sát trực tiếp qua `browser` subagent (`Model: "flash"`). Nếu TikTok không hiển thị `views` hoặc một trường bị ẩn, **bắt buộc ghi `null`** — tuyệt đối không tự ước lượng hay bịa số.
2. **Tôn trọng chống bot & CAPTCHA:** Không dùng script cào trái phép (`curl`, `yt-dlp`, scraping API). Nếu gặp CAPTCHA / `BOT_CHECK_DETECTED`, dừng ngay lập tức, để nguyên tab trình duyệt cho người dùng xác minh trực tiếp, rồi tiếp tục trên **cùng subagent** qua `send_message`.
3. **Tích lũy Không Phá hủy (Additive Only):** Mọi cập nhật vào `.agents/rules/tiktok-content-rules.md`, `.agents/skills/tiktok-trend-video-creator/` và `AGENTS.md` chỉ được nối thêm, giữ nguyên 100% rule và skill cũ.

---

## Quy trình Vận hành 6 Bước

### Bước 1 — Khởi tạo Case Study
Tạo thư mục lưu dữ liệu và khung JSON chuẩn cho danh sách URL TikTok người dùng gửi:
```powershell
python d:/Project/AI_video_tiktok/tiktok_analyzer_bot/cli.py init-case --slug <case_slug> --title "<Tiêu đề case>" --theme "<Chủ đề hệ sinh thái>" --urls <url1> <url2> ...
```

### Bước 2 — Quan sát Trực tiếp qua `browser` Subagent (`Model: "flash"`)
Mở từng URL tuần tự với nhịp tự nhiên (dừng 2–3 giây giữa các link):
- Thu thập đầy đủ: `resolved_url`, `author_handle`, `author_display_name`, `posted_date`, `media_type` (`video` hoặc `photo_carousel`), `duration_sec` / `slide_count`, `views` (hoặc `null`), `likes`, `comments_count`, `bookmarks`, `shares`, `sound_name`, `labels_or_anchors`, caption mở rộng (`more`) và danh sách hashtag nguyên văn.
- **Nếu là Video:** Tua/quan sát **6–8 mốc thời gian** (`00:01`, `~18%`, `~35%`, `~55%`, `~75%`, `~90%`, `~97%–End`) để ghi nhận nguyên văn chữ trên màn hình, bố cục, hiệu ứng con trỏ/khung đỏ/highlight, chuyển cảnh và end-card.
- **Nếu là Photo Carousel:** Quan sát từng slide từ Slide 1 đến Slide cuối, kiểm tra rõ phần đáy/mép phải có bị lớp phủ UI TikTok che hay không.
- **Bình luận:** Mở bảng bình luận đọc 6–15 bình luận hàng đầu + phản hồi của chủ kênh, gắn nhãn ý định (`lead_learn`, `saturation_concern`, `tool_debate`, `strategy_question`, `praise`, `other`).

### Bước 3 — Điền Dữ liệu 3 Trụ cột vào `videos_breakdown.json` & Kiểm toán
Ghi toàn bộ dữ liệu quan sát được vào `training_data/deep_format_analyzer/<case_slug>/videos_breakdown.json` theo schema tại [schemas.py](../../../tiktok_analyzer_bot/schemas.py), rồi chạy kiểm toán tự động:
```powershell
python d:/Project/AI_video_tiktok/tiktok_analyzer_bot/cli.py audit-case training_data/deep_format_analyzer/<case_slug>/videos_breakdown.json
```
Bộ kiểm toán sẽ tự bắt:
- Lỗi dính liền hashtag (`#tag1#tag2`), hashtag rác bị cấm theo `[R-08]` (`#xuhuong`, `#viral`, `#hottiktok`, `#tiktokviral`), số lượng hashtag lệch khung `4–5`.
- Lỗi đè UI Safe Zone (`[R-05]`).
- Lỗi lọt CTA YouTube sang TikTok (`[R-14]`).

### Bước 4 — Chạy Động cơ Phân tích 3 Trụ cột (`analyze`)
```powershell
python d:/Project/AI_video_tiktok/tiktok_analyzer_bot/cli.py analyze training_data/deep_format_analyzer/<case_slug>/videos_breakdown.json
```
Lệnh này tự động phân cụm theo định dạng (`archetype_key`), tính tỷ lệ **Save/Like**, **Share/Like**, tỷ lệ bình luận **ý định mua/học (`lead_learn`)**, và sinh trọn bộ 3 tệp phân tích:
1. `analysis_summary.json`
2. `deep_analysis_report.md`
3. `production_blueprint.md`

### Bước 5 — Rút ra Workspace Skill Chuyên biệt (`extract-skill` + Tinh chỉnh Chuyên sâu)
Sinh bộ khung Skill ban đầu cho từng định dạng nổi bật:
```powershell
python d:/Project/AI_video_tiktok/tiktok_analyzer_bot/cli.py extract-skill training_data/deep_format_analyzer/<case_slug>/videos_breakdown.json --skill-name <ten-skill> --archetype <archetype_key>
```
Sau đó tinh chỉnh kỹ 3 file trong `.agents/skills/<ten-skill>/` (`SKILL.md`, `references/visual-and-production-spec.md`, `references/script-and-hook-blueprints.md`) để:
- Đạt chuẩn Progressive Disclosure + **Rubric 100 điểm** (`>= 80/100`, `0` lỗi tử huyệt).
- Khắc phục toàn bộ lỗi phát hiện trên bài mẫu gốc (ví dụ lỗi dính hashtag hoặc đè Safe Zone đáy).
- Khóa cứng giọng đọc video dự án là **Nam miền Nam (`vi-VN-NamMinhNeural`, `+14%`)**.

### Bước 6 — Cập nhật Tích lũy (Additive) & Kiểm thử
- Nối thêm quy luật mới đã kiểm chứng vào `.agents/rules/tiktok-content-rules.md`, nối mẫu Hook/Template vào `.agents/skills/tiktok-trend-video-creator/` và cập nhật lịch sử tại `AGENTS.md`.
- Chạy `python -m pytest tiktok_analyzer_bot/tests` để xác nhận 100% xanh trước khi commit.
