---
name: restore-project-bots
description: >-
  Use this skill whenever the user opens this repository on a new device or asks
  to restore, recreate, sync, inspect, or validate the project's specialized Bot
  Conversations (Bot_stickman_video_studio, Bot_emulator_news_video_training,
  Bot_auto_upload_tiktok_youtube, Bot_custom_video_creator,
  Bot_tiktok_format_deep_analyzer, Bot_training_tiktok_content) from
  .agents/bot_roster.json using Antigravity's ConversationService API.
---

# Restore Project Bot Conversations (`restore-project-bots`)

Khôi phục nhanh toàn bộ **14 Bot Conversation chuyên biệt** của dự án `AI_video_tiktok` trên sidebar Antigravity khi mở dự án trên thiết bị mới (hoặc sau khi cài lại máy), dựa trên danh bạ phiên bản hóa trong Git tại [.agents/bot_roster.json](../../bot_roster.json).

> **Nguyên tắc an toàn & chống trùng:**
> - **Mặc định DRY-RUN:** Luôn kiểm tra danh sách conversation hiện có trước để không bao giờ tạo trùng bot đã tồn tại.
> - **Di động đa thiết bị:** Tự động thay `{WORKSPACE_ROOT}` bằng đường dẫn thư mục dự án thực tế trên máy mới (Windows / macOS / Linux).
> - **Chỉ đọc khi khởi động:** Prompt khởi động của từng bot chỉ chạy lệnh kiểm tra trạng thái (`doctor`, `slot-status`, `queue`, `list`, `list-cases`), tuyệt đối không tự render hay tự đăng bài công khai khi vừa khôi phục.
> - **Không đụng code các bot:** Chỉ đọc `.agents/bot_roster.json` và gọi `ConversationService` (`ListConversations`, `CreateConversation`, `UpdateConversation`).

---

## Danh sách 14 Bot trong `.agents/bot_roster.json`

| `bot_id` | Tên hiển thị trên Sidebar | Vai trò chính |
|---|---|---|
| `bot_training_tiktok_content` | `Bot_training_tiktok_content` | Tự học kênh TikTok 10 trục → tích lũy Rules & Skills |
| `bot_tiktok_format_deep_analyzer` | `Bot_tiktok_format_deep_analyzer` | Phân tích 3 trụ cột (`tiktok_analyzer_bot`) → rút Skill mới |
| `bot_emulator_news_video_training` | `Bot_emulator_news_video_training — Auto Check APKVision, Peanuts Native & Giả lập Android/iOS → Gen Video` | Săn tin giả lập + 3 Editorial `@muaz_emulation`/ngày (`emulator_bot`) |
| `bot_auto_upload_tiktok_youtube` | `Bot_auto_upload_tiktok_youtube` | Kiểm duyệt hàng đợi & đăng YouTube/TikTok (`uploader_bot`) |
| `bot_custom_video_creator` | `Bot_custom_video_creator` | Xưởng dựng video 9:16 tùy chỉnh (`custom_video_bot`) |
| `bot_stickman_video_studio` | `Bot_stickman_video_studio` | Bot độc lập hoạt hình Stickman cho `tiktok_2` (`@stickman.what_if`) |
| `bot_ai_daily_life_studio` | `Bot_ai_daily_life_studio` | Bot độc lập 100% phân tích & sản xuất video AI đời thường / gia đình (`@linhmitdaily`, skill `ai-daily-life-family-video`, Tool Flow `Daily Life AI Studio (Auto-Gen)`) |
| `bot_mit_family_auto_publisher` | `Bot_mit_family_auto_publisher` | Bot độc lập 100% đăng tự động 4 bài/ngày (`07:30`, `11:45`, `18:15`, `20:45`) cho kênh TikTok `@mit.family.vlog` (`mit_family_uploader_bot`) |
| `bot_dark_finance_studio` | `Bot_dark_finance_studio` | Bot độc lập 100% viết kịch bản, chấm Rubric & render video Đồ họa 2D Nền Tối Tài chính — Kinh tế `9:16` & `16:9` cho kênh Minh Dòng Tiền (`dark_finance_bot`, skill `dark-starry-finance-video`) |
| `bot_stickman_motion_studio` | `Bot_stickman_motion_studio` | Bot độc lập 100% sản xuất phim hoạt hình Stickman 60fps chuyển động mượt (Skia HTML5 Canvas + 2-Bone IK + Parallax + Lip-Sync) cho Lịch sử & Kể chuyện/Sinh tồn (`stickman_motion_bot`) |
| `bot_mini_build_asmr_studio` | `Bot_mini_build_asmr_studio` | Bot độc lập 100% sản xuất kịch bản & prompt nối xích khung hình mô hình mini ASMR trên Google Flow Ultra (`ai-miniature-construction-asmr`, Tool `Mini Build ASMR Studio`) |
| `bot_tiktok_ai_trend_radar` | `Bot_tiktok_ai_trend_radar` | Bot độc lập 100% săn xu hướng content AI viral bằng Combo Free 3 lớp (`$0`: YouTube RSS + YouTube API v3 lọc VN/EN + Google Trends/News/HN + kiểm chứng TikTok an toàn + Bản Nâng cấp 5 trục `Beat-the-Original`, `tiktok_trend_radar_bot`) |
| `bot_cinematic_3d_story_studio` | `Bot_cinematic_3d_story_studio` | Bot độc lập 100% sản xuất phim kể chuyện cốt truyện dài 10–20 phút (`16:9` YouTube & `9:16` Shorts) phong cách Thế giới 3D Three.js + Nhân vật 2D biểu cảm Lip-Sync kiểu Ricks Clips (`cinematic_3d_story_bot`, `$0`, 6 World Kits & 3 A/B Thumbnail) |
| `bot_znegop_trend_studio` | `Bot_znegop_trend_studio` | Bot độc lập 100% đọc Radar 07:30 → chọn 2 kịch bản/ngày lúc 07:45 (Remotion `$0` Sáng `09:00` + Google Flow Ultra `Nano Banana 3.0` & `Omni 1.2 Flash` / `Veo 3.1 - Lite` Tối `20:00`) → QA Gate `>= 80` → hẹn đăng duy nhất `tiktok_3` (`@znegop.studio`) qua Zernio (mặc định `DRY-RUN`) |

---

## Quy trình Khôi phục 4 Bước (Trên Máy Mới)

### Bước 1 — Kiểm tra danh bạ & mô phỏng chống trùng (`DRY-RUN`)
Chạy script [restore_bots.py](./scripts/restore_bots.py):

```powershell
python .agents/skills/restore-project-bots/scripts/restore_bots.py --validate-roster
python .agents/skills/restore-project-bots/scripts/restore_bots.py --dry-run
```

> **Lưu ý mạng cục bộ:** Script gọi `http://$ANTIGRAVITY_LS_ADDRESS/product.v1.ConversationService/*` bằng `ANTIGRAVITY_CSRF_TOKEN` và `ANTIGRAVITY_PROJECT_ID` sẵn có trong shell của agent. Nếu terminal sandbox chặn kết nối localhost (`HTTP 403` / `connection refused`), hãy chạy lại lệnh đó ngoài sandbox theo hướng dẫn của skill `conversations`.

### Bước 2 — Xác định chế độ khôi phục
- **Đầy đủ (mặc định khi dùng `--apply`):** Tạo từng bot còn thiếu kèm prompt khởi động để mỗi bot tự chạy kiểm tra sẵn sàng (`doctor` / `slot-status` / `queue`) và hiện menu thao tác.
- **Siêu nhẹ, 0 token khởi động (`--apply --no-prompt`):** Chỉ tạo ngay 6 tab Bot Conversation rỗng trên sidebar (đủ `title` + `tags`), chưa gửi prompt mở đầu.
- **Chọn lẻ 1 hoặc vài bot (`--apply --only bot_stickman_video_studio,bot_custom_video_creator`):** Chỉ khôi phục các bot được chỉ định.
- **Ghim sẵn lên đầu sidebar:** Thêm cờ `--pin`.
- **Đổi model mặc định:** Thêm `--model pro` (hoặc `flash`, `flash_lite`, hay model ID cụ thể).

### Bước 3 — Khôi phục các Bot còn thiếu (`--apply`)
```powershell
# Khôi phục đủ các bot còn thiếu kèm prompt khởi động kiểm tra sẵn sàng
python .agents/skills/restore-project-bots/scripts/restore_bots.py --apply

# Hoặc tạo tab nhẹ không chạy prompt khởi động ngay
python .agents/skills/restore-project-bots/scripts/restore_bots.py --apply --no-prompt
```

### Bước 4 — Xác minh kết quả & báo cáo
```powershell
python .agents/skills/restore-project-bots/scripts/restore_bots.py --list-current
```
Trả về bảng gồm tên bot, trạng thái (`CREATED` / `ALREADY_EXISTS`), và link mở nhanh dạng `[<title>](conversation://<id>)`.

---

## Cập nhật Danh bạ Khi Có Bot Mới
Khi dự án bổ sung thêm Bot Conversation mới trong tương lai:
1. Thêm mục mới vào mảng `bots` trong [.agents/bot_roster.json](../../bot_roster.json) (dùng `{WORKSPACE_ROOT}` thay cho đường dẫn tuyệt đối của máy cá nhân, không đưa secret/token).
2. Chạy kiểm tra:
   ```powershell
   python .agents/skills/restore-project-bots/scripts/restore_bots.py --validate-roster
   python .agents/skills/restore-project-bots/scripts/restore_bots.py --dry-run
   ```
3. Commit & push `.agents/bot_roster.json` lên Git để mọi thiết bị sau này tự đồng bộ danh bạ bot mới nhất.
