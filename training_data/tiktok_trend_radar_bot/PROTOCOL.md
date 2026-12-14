# Protocol: `tiktok_trend_radar_bot` — Radar Săn Xu Hướng Content AI TikTok (`$0` Free 3-Layer Combo)

Tài liệu này định nghĩa quy trình vận hành chuẩn cho nhánh độc lập **`tiktok_trend_radar_bot/`** thuộc dự án `d:\Project\AI_video_tiktok`.

> **Cách ly 100% (Zero-Impact):** Bot này hoàn toàn độc lập, không chỉnh sửa hay tác động vào `emulator_bot/`, `custom_video_bot/`, `stickman_video_bot/`, `stickman_motion_bot/`, `dark_finance_bot/`, `uploader_bot/`, `publisher/`, `mit_family_uploader_bot/`, `affiliate_flow_studio/` hay `.agents/rules/tiktok-content-rules.md`.

---

## Kiến trúc 3 Lớp Miễn phí (`$0`)

### Lớp 1 — Quét Tự động Hằng ngày (`0` CAPTCHA, `$0`)
Chạy trực tiếp qua Python CLI (`python -m tiktok_trend_radar_bot.cli scan`):
1. **YouTube RSS Watchlist (`0` API key, `0` quota):** Quét feed Atom chính chủ (`feeds/videos.xml?channel_id=...`) của các kênh hạt giống AI/Faceless trong `training_data/tiktok_trend_radar_bot/watchlist.json`, tự tính `channel_median_views`, `outlier_ratio`, `breakout_ratio` (`views/followers`), và `views_per_hour`.
2. **YouTube Data API v3 Breakout Scanner (Tùy chọn miễn phí):** Khi người dùng thêm 1 Read-Only API Key của **Google Cloud Project riêng** vào `tiktok_trend_radar_bot/.env` (`YOUTUBE_RADAR_API_KEY=...`, tuyệt đối không dùng chung OAuth upload của `yt_main` / `yt_stickman`), bot tự quét thêm 10 từ khóa AI Shorts mỗi ngày (`~1,002 / 10,000` units miễn phí) để phát hiện các kênh nhỏ mới nổ.
3. **Google Trends RSS (`VN` + `US`), Google News RSS (AI Video VN & Global) & HackerNews Algolia API (`0` API key):** Cung cấp tín hiệu cảnh báo sớm về model AI mới, định dạng mới nổi và bối cảnh tìm kiếm theo mùa (ví dụ `#saletochotnam`).
4. **Bộ chấm điểm 100 điểm + Chống thống trị siêu kênh (`max_per_channel=2`):**
   - `Breakout / Outlier (30đ)` + `Velocity (25đ)` + `Engagement / Save-to-Like (20đ)` + `AI-Native Confidence (10đ)` + `Studio Replicability Fit (15đ)`.

### Lớp 2 — Kiểm chứng Trực tiếp trên TikTok (`browser` subagent `Model: "flash"`, `$0`)
Thực hiện 2–3 lần/tuần cho Top ứng viên từ Lớp 1 & Watchlist TikTok VN:
- Mở **TikTok Creative Center** (`ads.tiktok.com`) để bắt hashtag/âm thanh theo mùa tại VN (lưu ý chế độ khách mở Top 3, hạng 4+ cần đăng nhập).
- Mở các kênh hạt giống TikTok VN (`@linhmitdaily`, `@hieuanca`, `@house.x5`, `@loglee846`, `@marketingthucchien`...) để kiểm tra độ bão hòa tại VN và đọc lỗ hổng bản gốc / bình luận khán giả.
- **QUY TẮC TUYỆT ĐỐI:** KHÔNG vượt CAPTCHA, không giải puzzle, không cào ngầm trái phép. Gặp CAPTCHA dừng ngay và báo người dùng thao tác trực tiếp.
- Lưu kết quả quan sát thật vào `output/tiktok_trend_radar/tiktok_verification_YYYY-MM-DD.json` rồi gộp vào lệnh `scan --tiktok-json ...`.

### Lớp 3 — Động cơ "Làm Phiên Bản Tốt Hơn" (`Beat-the-Original 5-Axis Engine`)
Chạy `python -m tiktok_trend_radar_bot.cli upgrade output/tiktok_trend_radar/daily_radar_YYYY-MM-DD.json --rank <N>` để tạo:
- **Ma trận Nâng cấp 5 Trục:** Hook `0–3s` · Hình ảnh/Khóa DNA & Safe Zone · Kịch bản/Twist/Bản địa hóa chống trùng lặp · Âm thanh `-14 LUFS` · Khai thác Comment gốc thành Poll `(1) vs (2)`.
- **Chỉ định thẳng xưởng sản xuất khớp sẵn** trong dự án (Google Flow Ultra, Stickman 60 FPS, Custom Remotion v4, Dark Finance, hoặc đẩy link sang `Bot_tiktok_format_deep_analyzer` để giải phẫu sâu & ra Skill riêng).

---

### Lớp 4 (Mở rộng Long-Form YouTube View Ngoại — Chuẩn `@anongvn` & ShopAPI)
- **`yt-niche-scan`:** Quét YouTube Data API v3 (`videoDuration=medium`, `>= 4` phút, dùng riêng `YOUTUBE_RADAR_API_KEY`) theo từ khóa bản địa trong `training_data/tiktok_trend_radar_bot/yt_niche_matrix_seeds.json`, đo đủ `ĐỦ ĐẠN (>= 8 vid >= 100K)`, `CỬA MỞ (% kênh <= 12th, tuổi kênh trung vị, phép thử <= 3th)`, `Dải view chuẩn 150K–600K` (bắt bẫy kênh già `> 1.5M`), `>= 2 kênh khác nhau` (chống tuyến chết) và xuất `output/tiktok_trend_radar/yt_niche_matrix_YYYY-MM-DD.md`.
- **`yt-diagnose`:** Chẩn đoán chỉ số YouTube Studio theo **Thang 3 Cấp** (`Cấp 0 > 500 imp` · `Cấp 1 >= 100 sub` · `Cấp 2 1K sub + 4K giờ`), **Cổng Thị trường 10 video** (`< 5K imp/vid` đổi thị trường) và **Cổng Dừng 20 video** (`< 50K` max view).
- Tài liệu chi tiết: [YOUTUBE_LONGFORM_PLAYBOOK_ANONGVN.md](YOUTUBE_LONGFORM_PLAYBOOK_ANONGVN.md).
