---
name: tiktok-ai-trend-radar
description: >-
  Standalone, zero-impact skill for operating tiktok_trend_radar_bot — the $0 Free 3-Layer
  TikTok & Shorts AI Viral Trend Radar (Layer 1 zero-key YouTube RSS + Google Trends/News + HN
  and optional free YouTube API v3; Layer 2 CAPTCHA-safe TikTok browser verification; Layer 3
  5-Axis Beat-the-Original Upgrade Blueprint mapped to existing AI_video_tiktok studios).
---

# TikTok AI Trend Radar (`tiktok-ai-trend-radar`)

Kỹ năng vận hành nhánh độc lập **`tiktok_trend_radar_bot/`** để săn các định dạng content AI đang viral bằng **Combo Free 3 lớp (`$0`)**, lọc ra cơ hội **Small-Account Breakout / Outlier** thật và lập **Bản Thiết kế Nâng cấp 5 Trục** để làm phiên bản tốt hơn bản gốc.

> **Tài liệu liên kết:**
> - Protocol vận hành: [PROTOCOL.md](../../../training_data/tiktok_trend_radar_bot/PROTOCOL.md)
> - Danh sách kênh & từ khóa theo dõi: [watchlist.json](../../../training_data/tiktok_trend_radar_bot/watchlist.json)
> - Playbook YouTube Dài View Ngoại (`@anongvn` & ShopAPI): [YOUTUBE_LONGFORM_PLAYBOOK_ANONGVN.md](../../../training_data/tiktok_trend_radar_bot/YOUTUBE_LONGFORM_PLAYBOOK_ANONGVN.md)
> - Hạt giống Ma trận Cửa Mở Long-Form: [yt_niche_matrix_seeds.json](../../../training_data/tiktok_trend_radar_bot/yt_niche_matrix_seeds.json)

## Quy trình Thực thi Nhanh

1. **Kiểm tra trạng thái nguồn miễn phí:**
   ```powershell
   D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -m tiktok_trend_radar_bot.cli doctor
   ```
2. **Chạy quét Lớp 1 (`$0`, 0 CAPTCHA):**
   ```powershell
   D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -m tiktok_trend_radar_bot.cli scan --top 15 --max-per-channel 2
   ```
   *(Để gộp thêm dữ liệu kiểm chứng Lớp 2 từ TikTok, truyền `--tiktok-json output/tiktok_trend_radar/tiktok_verification_YYYY-MM-DD.json`.)*
3. **Kiểm chứng Lớp 2 trên TikTok (khi cần kiểm tra độ bão hòa VN):**
   - Dùng `browser` subagent (`Model: "flash"`) truy cập TikTok Creative Center và danh sách kênh hạt giống trong `watchlist.json`.
   - **Tuyệt đối không vượt CAPTCHA / chống bot**; chỉ ghi nhận dữ liệu quan sát trực tiếp 100%.
4. **Sinh Bản Thiết kế Nâng cấp 5 Trục (Lớp 3):**
   ```powershell
   D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -m tiktok_trend_radar_bot.cli upgrade output/tiktok_trend_radar/daily_radar_YYYY-MM-DD.json --rank 1
   ```
5. **Chuyển tiếp sản xuất:** Dựa theo `recommended_studio` & `recommended_skill` trong bản nâng cấp để chuyển sang xưởng dựng phù hợp hoặc đẩy link vào `Bot_tiktok_format_deep_analyzer` (`tiktok_analyzer_bot/cli.py`).
6. **Quét Ma trận Cửa Mở YouTube Long-Form & Chẩn đoán Thang 3 Cấp (chuẩn `@anongvn`):**
   ```powershell
   # Đo độ mở ngách dài (>=4p) theo tuổi kênh <=12th, ngưỡng view 150K-600K, >=8 vid 100K, >=2 kênh
   D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -m tiktok_trend_radar_bot.cli yt-niche-scan --cells tam_ly_nhat,tam_ly_tay_ban_nha,tam_ly_han,kinh_di_anh_control

   # Chẩn đoán 1 kênh đang chạy theo Thang 3 Cấp + Cổng 10/20 video + 3 Cổng nội dung
   D:\Project\AI_video_tiktok\.venv\Scripts\python.exe -m tiktok_trend_radar_bot.cli yt-diagnose --videos 10 --max-imp 15000 --avg-imp 8200 --subs 85 --hours 420 --ctr 5.2 --retention 34 --sub-rate 1.0
   ```
