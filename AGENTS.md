# Quy chuẩn Dự án `AI_video_tiktok` (`AGENTS.md`)

Tài liệu này định nghĩa các nguyên tắc vận hành cốt lõi ở cấp workspace cho dự án **`AI_video_tiktok`** — hệ thống tự học từ dữ liệu kênh TikTok thực tế và sản xuất nội dung/video TikTok xu hướng.

## 1. Kiến trúc Tri thức & Customizations của Dự án
- **Quy chuẩn nội dung bắt buộc (Workspace Rule):** [.agents/rules/tiktok-content-rules.md](.agents/rules/tiktok-content-rules.md) — Bộ quy tắc `[R-01]` đến `[R-14]` được kiểm chứng từ dữ liệu thực tế (đã tích hợp `@tam_thefox` v1.0 & `@muaz_emulation` v1.1).
- **Quy chuẩn Git tự động (Workspace Rule):** [.agents/rules/auto-commit-push.md](.agents/rules/auto-commit-push.md) — Mặc định sau khi hoàn tất sửa/cập nhật code trong workspace sẽ tự kiểm tra an toàn (loại trừ secret/cache), `git commit` và `git push` lên remote (trừ khi người dùng yêu cầu giữ local).
- **Quy chuẩn Chạy & Đăng Tự động Mặc định (Workspace Rule):** [.agents/rules/auto-run-publish.md](.agents/rules/auto-run-publish.md) — Ủy quyền từ chủ kênh cho phép chạy khép kín `emulator_bot` (Remotion v4, khóa cứng giọng Nam miền Nam `vi-VN-NamMinhNeural`) → `uploader_bot` (`--upload-live --upload-schedule smart`) theo luật **`1` tin mới + `3` chủ đề Editorial kiểu `@muaz_emulation` / ngày** (vẫn bắt buộc qua QA Gate `Rubric >= 80`, chống trùng 2 lớp và chống spam).
- **Kỹ năng sản xuất video xu hướng (Workspace Skill):** [.agents/skills/tiktok-trend-video-creator/SKILL.md](.agents/skills/tiktok-trend-video-creator/SKILL.md) — Quy trình 6 bước lập ý tưởng, viết Hook 0–3s, dựng kịch bản, tối ưu visual/audio và chấm điểm Rubric 100 điểm trước khi đăng, kèm kho mẫu [`hook-bank.md`](.agents/skills/tiktok-trend-video-creator/references/hook-bank.md) và [`script-templates.md`](.agents/skills/tiktok-trend-video-creator/references/script-templates.md).
- **Kỹ năng dựng video Faceless Công nghệ / Giả lập dạng Micro-Diagram (Workspace Skill):** [.agents/skills/faceless-tech-explainer-video/SKILL.md](.agents/skills/faceless-tech-explainer-video/SKILL.md) — Quy trình 7 bước theo phong cách `@muaz_emulation` (khung dọc 4 vùng `35–50s`, Cover Poster 4 lớp, 6 Micro-Diagram trực quan hóa changelog/khái niệm, beat `The catch` trung thực & vệ sinh CTA bản địa TikTok), kèm [`visual-components-spec.md`](.agents/skills/faceless-tech-explainer-video/references/visual-components-spec.md) và [`script-blueprints.md`](.agents/skills/faceless-tech-explainer-video/references/script-blueprints.md).
- **Quy trình tự học kênh mới (Training Protocol):** [training_data/TRAINING_PROTOCOL.md](training_data/TRAINING_PROTOCOL.md) — Quy trình 5 bước thu thập & mổ xẻ 10 trục cho mỗi profile TikTok mới; kho dữ liệu kênh lưu tại `training_data/channels/<handle>/`.
- **Bot phân tích chuyên sâu Nội dung — Cách làm — Cách hoạt động TikTok (`Bot_tiktok_format_deep_analyzer`):** [training_data/deep_format_analyzer/PROTOCOL.md](training_data/deep_format_analyzer/PROTOCOL.md) — Quy trình 6 bước reverse-engineering toàn diện nội dung, kỹ thuật dựng (production blueprint) và cơ chế viral từ link video/profile TikTok để đóng gói thành Workspace Skill mới chuyên biệt tại `.agents/skills/<style-skill>/`.
- **Hệ thống theo dõi cập nhật & tự động tạo video giả lập (`emulator_bot`):** [.agents/skills/emulator-news-video-generator/SKILL.md](.agents/skills/emulator-news-video-generator/SKILL.md) — Quy trình tự động quét nguồn APKVision / Native AOT (`Peanuts Native`, `nxnative`, `BananaNative`) / Giả lập Android & iOS ([sources_registry.json](training_data/emulator_news_bot/sources_registry.json)), chấm điểm độ nóng, render MP4 `1080×1920` đạt Rubric `>= 80/100` và kiểm thử `publisher --dry-run`.
- **Hệ thống tự động kiểm duyệt hàng đợi & đăng video lên TikTok/YouTube (`uploader_bot` + `publisher`):** [.agents/skills/auto-upload-tiktok-youtube/SKILL.md](.agents/skills/auto-upload-tiktok-youtube/SKILL.md) — Quy trình quét `output/emulator_news/` & `output/custom_videos/`, kiểm tra sức khỏe kênh (`doctor`), QA Gate (`Rubric >= 80`), xếp khung giờ vàng chống trùng (`SmartSchedulePlanner`), chống đăng trùng 2 lớp và xuất bản qua YouTube Official API + TikTok Zernio/Upload-Post ([PROTOCOL.md](training_data/uploader_bot/PROTOCOL.md)).
- **Xưởng tạo video TikTok/Shorts theo yêu cầu tùy chỉnh (`custom_video_bot`):** [.agents/skills/custom-tiktok-video-studio/SKILL.md](.agents/skills/custom-tiktok-video-studio/SKILL.md) — Kết hợp trọn bộ luật nội dung `[R-01]`–`[R-10]` & 5 Template A–E (`tiktok-trend-video-creator`) với engine Remotion v4 + CIT/Edge TTS + FFmpeg `-14 LUFS` của `emulator_bot/`, xuất `output/custom_videos/<slug>/` liên thông thẳng vào `uploader_bot/` ([PROTOCOL.md](training_data/custom_video_bot/PROTOCOL.md)).

## 2. Nguyên tắc Bắt buộc khi Làm việc trong Workspace
1. **Khi người dùng yêu cầu lên ý tưởng, viết kịch bản, tối ưu hook, dựng storyboard hoặc chấm điểm video TikTok:**
   - Bắt buộc tuân thủ toàn bộ quy tắc trong `.agents/rules/tiktok-content-rules.md`.
   - Kích hoạt và thực hiện theo quy trình của skill `tiktok-trend-video-creator` (`.agents/skills/tiktok-trend-video-creator/SKILL.md`), chỉ đọc thêm `references/hook-bank.md` và `references/script-templates.md` khi cần mẫu chi tiết (Progressive Disclosure).
2. **Khi người dùng cung cấp link profile/video TikTok mới để training (`Bot_training_tiktok_content`):**
   - Thực hiện đúng 5 bước trong `training_data/TRAINING_PROTOCOL.md` bằng `browser` subagent (`Model: "flash"`).
   - **Trung thực dữ liệu 100%:** Chỉ ghi nhận số liệu, hình ảnh, phụ đề và bình luận quan sát trực tiếp; không suy diễn bịa đặt; ghi rõ `null` / `"không quan sát được"` nếu thiếu.
   - **Tuyệt đối không vượt CAPTCHA / chống bot:** Nếu gặp CAPTCHA hoặc chặn đăng nhập, dừng ngay và báo người dùng thao tác trực tiếp trên trình duyệt rồi tiếp tục trên cùng tab đó.
3. **Nguyên tắc Tích lũy Không Phá hủy (Additive & Non-Destructive):**
   - Mọi cập nhật vào `.agents/rules/tiktok-content-rules.md`, `AGENTS.md` hoặc `.agents/skills/tiktok-trend-video-creator/` khi học thêm kênh mới **chỉ được nối thêm (append)** quy luật mới, bằng chứng `@handle` mới và mẫu mới; **tuyệt đối không xóa hoặc ghi đè** các quy tắc và kiến thức cũ đã kiểm chứng.
   - Không chỉnh sửa hay xóa các rule toàn cục bên ngoài workspace `d:\Project\AI_video_tiktok`.
4. **Khi người dùng yêu cầu quét tin cập nhật giả lập / port game hoặc tạo video tin tức từ `emulator_bot/`:**
   - Kích hoạt skill `emulator-news-video-generator` (`.agents/skills/emulator-news-video-generator/SKILL.md`) và tuân thủ `training_data/emulator_news_bot/PROTOCOL.md`.
   - Kế thừa toàn bộ quy chuẩn Safe Zone, Hook 0–3s, Rubric `>= 80/100` và chống flop từ `.agents/rules/tiktok-content-rules.md`.
   - Mặc định chỉ chạy `publisher` ở chế độ `--dry-run`, tôn trọng trạng thái chặn chống bot (`Anubis PoW`, `Cloudflare`, `HTTP 451`) và không tự đăng công khai khi chưa được phép.
5. **Tự động Git Commit & Push mặc định khi sửa code:**
   - Tuân thủ đầy đủ quy chuẩn tại `.agents/rules/auto-commit-push.md`: sau khi hoàn tất chỉnh sửa/cập nhật mã nguồn hợp lệ và xác minh an toàn (không chứa secret/token/cache tạm), mặc định tự động `git commit` và `git push` lên nhánh remote hiện tại (trừ khi người dùng chỉ định không commit/push).
6. **Khi người dùng yêu cầu kiểm tra hàng đợi, kiểm tra kết nối kênh hoặc up video lên TikTok & YouTube (`uploader_bot/` + `publisher/`):**
   - Kích hoạt skill `auto-upload-tiktok-youtube` (`.agents/skills/auto-upload-tiktok-youtube/SKILL.md`) và tuân thủ `training_data/uploader_bot/PROTOCOL.md`.
   - Mặc định chạy `doctor`, `queue`, và `run-once` ở chế độ `--dry-run`; chỉ truyền `--live` khi người dùng chỉ thị rõ ràng, luôn qua cổng QA (`Rubric >= 80`, file MP4 hợp lệ) và kiểm tra chống đăng trùng 2 lớp.
7. **Khi người dùng yêu cầu tạo video TikTok/Shorts theo chủ đề, ý tưởng hoặc kịch bản tùy chỉnh (`custom_video_bot/`):**
   - Kích hoạt skill `custom-tiktok-video-studio` (`.agents/skills/custom-tiktok-video-studio/SKILL.md`) và tuân thủ `training_data/custom_video_bot/PROTOCOL.md`.
   - Bắt buộc áp dụng quy chuẩn nội dung `.agents/rules/tiktok-content-rules.md`, kiểm duyệt `audit` đạt Rubric `>= 80/100` & `0` lỗi tử huyệt, hậu kiểm ảnh QA Safe Zone sau render, và mặc định chỉ kiểm thử `uploader_bot` ở chế độ `--dry-run` trừ khi người dùng yêu cầu đăng thật.
8. **Khi người dùng yêu cầu dựng video faceless công nghệ / giả lập / giải thích khái niệm theo phong cách `@muaz_emulation`:**
   - Kích hoạt skill `faceless-tech-explainer-video` (`.agents/skills/faceless-tech-explainer-video/SKILL.md`), tuân thủ `[R-11]`–`[R-14]` trong `.agents/rules/tiktok-content-rules.md` cùng trọn bộ `[R-01]`–`[R-10]` cũ.
   - Đọc thêm `references/visual-components-spec.md` và `references/script-blueprints.md` khi lên thiết kế khung 4 vùng, 6 Micro-Diagram, ảnh bìa Cover Poster và kịch bản `35–50s`.

## 3. Lịch sử Kênh đã Training
| Phiên bản | Ngày | Kênh nguồn | Quy mô dữ liệu | Tài liệu chi tiết |
|---|---|---|---|---|
| `v1.0` | `2026-11-26` | `@tam_thefox` (*Tâm Thefox*) | 248 video lưới (`median = 58K`) · Đợt 1: 19 video mổ xẻ 10 trục | `training_data/channels/tam_thefox/` |
| `v1.1` | `2026-11-27` | `Bot_emulator_news_video_training` (Đợt 1) | Xác minh 20 nguồn (APKVision, Peanuts Native/AOT, giả lập Android/iOS) · End-to-end MP4 `Peanuts Native 0.1.9` (Rubric `97/100`) | `training_data/emulator_news_bot/training_log.md` |
| `v1.2` | `2026-11-27` | `Bot_auto_upload_tiktok_youtube` | Cầu nối tự động `emulator_bot/` → `publisher/` (`uploader_bot/`): QA Gate, `doctor`, Smart Scheduler khung giờ vàng, chống trùng 2 lớp & Watch daemon | `training_data/uploader_bot/PROTOCOL.md` |
| `v1.3` | `2026-11-27` | `Bot_custom_video_creator` | Xưởng dựng video theo yêu cầu (`custom_video_bot/`): hợp nhất luật Bot Content + engine Remotion v4 / CIT-Edge TTS của Bot Emulator, liên thông thẳng vào `uploader_bot/` | `training_data/custom_video_bot/PROTOCOL.md` |
| `v1.4` | `2026-11-30` | `@muaz_emulation` (*MEmulation*) | 109/109 video lưới (`median = 863`, 9 Mega Outlier `8.7K–34.8K`) · Đợt 1: 9 video mổ xẻ 10 trục → Skill `faceless-tech-explainer-video` & Rules `[R-11]`–`[R-14]` | `training_data/channels/muaz_emulation/` |
