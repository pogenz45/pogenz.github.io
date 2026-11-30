---
name: emulator-news-video-generator
description: >-
  Use this skill whenever the user asks to check updates from APKVision Android Ports,
  Peanuts Native / nxnative / BananaNative (AOT), or Android/iOS game emulators
  (Winlator, GameNative, Azahar, Eden, MeloNX, Delta, Folium, Provenance, PPSSPP, Dolphin, RPCSX, Vita3K),
  score update hotness, or generate a 1080x1920 TikTok/Shorts news video using emulator_bot.
---

# Emulator News Video Generator (`emulator-news-video-generator`)

Kỹ năng vận hành pipeline tự động quét tin cập nhật game port / AOT / giả lập Android & iOS (`emulator_bot/`) và sản xuất video dọc `1080×1920` (`9:16`) chuẩn thuật toán TikTok/Shorts (kế thừa đầy đủ quy chuẩn từ `@tam_thefox`).

> **Tài liệu liên kết:**
> - Protocol vận hành bot: [training_data/emulator_news_bot/PROTOCOL.md](../../../training_data/emulator_news_bot/PROTOCOL.md)
> - Danh sách nguồn đã xác minh: [training_data/emulator_news_bot/sources_registry.json](../../../training_data/emulator_news_bot/sources_registry.json)
> - Nhật ký training thực chiến: [training_data/emulator_news_bot/training_log.md](../../../training_data/emulator_news_bot/training_log.md)
> - Quy chuẩn nội dung bắt buộc: [tiktok-content-rules.md](../../rules/tiktok-content-rules.md) & [tiktok-trend-video-creator](../tiktok-trend-video-creator/SKILL.md)

---

## 1. Quy tắc An toàn & Trung thực Dữ liệu (Bắt buộc)
1. **Trung thực 100% changelog & thông số:** Chỉ dùng phiên bản, tên game, FPS, driver GPU (`Turnip` vs `Qualcomm`), yêu cầu Android/iOS và hash/kích thước file xuất hiện trực tiếp trong GitHub Releases / Forgejo Releases / Atom RSS / APKVision HTML chính thức. Tuyệt đối không bịa FPS hay thiết bị hỗ trợ.
2. **Tôn trọng tuyệt đối Anti-Bot / CAPTCHA:**
   - Với `MeloNX` (`starforgejo.dev` bị Anubis PoW), `dolphin-emu.org` (`403` security check), `Citron` (`451` DMCA trên GitHub) hoặc nếu `apkvision.org` bật Cloudflare/Turnstile: **DỪNG quét trang bị chặn ngay và báo rõ trạng thái** — tuyệt đối không vượt CAPTCHA/PoW.
   - Dùng Atom feeds (`releases.atom`, `commits.atom`, `tags.atom`) làm fallback khi GitHub REST API hết quota `60 req/hr`.
3. **Nội dung kỹ thuật hợp pháp:** Không chia sẻ link tải ROM game có bản quyền hay hướng dẫn crack; chỉ đưa tin cập nhật, hiệu năng, compatibility và hướng dẫn backup/rebuild an toàn.
4. **Không tự đăng công khai ngoài ý muốn:** Luôn chạy `publisher` ở chế độ `--dry-run` trừ khi người dùng chỉ thị rõ lịch đăng thật.

---

## 2. Quy trình Vận hành Chuẩn 5 Bước

### Bước 1 — Quét & Chấm điểm Độ Nóng (`scan`)
Chạy từ `d:\Project\AI_video_tiktok`:
```powershell
python -u -m emulator_bot.pipeline scan --json-out output/emulator_news/latest_scan_report.json
```
Bộ chấm điểm `scorer.py` (`0–100` điểm) ưu tiên các bản update chưa xuất hiện trong `emulator_bot/data/seen_updates.json` dựa trên:
- **Freshness (`0–25`đ):** `<= 24h` (25đ), `<= 72h` (21đ), `<= 7d` (14đ).
- **Platform Heat (`0–25`đ):** Trọng số ưu tiên `Peanuts Native`, `GameNative`, `Azahar`, `Winlator`, `nxnative`, `Eden`, `BananaNative`, `APKVision Ports`.
- **User Value (`0–35`đ):** 60 FPS / hiệu năng, thêm game mới/AAA, mở rộng Mali/Adreno/iOS JIT-less, Android 12+, sửa crash/âm thanh/shader/nhiệt độ.
- **Visual & Proof (`0–15`đ):** Changelog chi tiết, file build chính thức (`.apk`/`.ipa`), tag rõ ràng.

### Bước 2 — Sinh Kịch bản & Kiểm duyệt Rubric (`>= 80/100`)
`scriptwriter.py` áp dụng khung **TOFU (`40–66s`)** theo `tiktok-content-rules.md` (`[R-01]`–`[R-10]`):
- **Hook 0–3s (3 lớp):**
  1. Banner 2 tầng Trắng/Đỏ tại `y = 14.5%–24.5%`.
  2. Card giao diện Release / APKVision có **khung/vòng khoanh đỏ** tại `y = 26.8%–52.6%`, `x = 52–884px`.
  3. Audio Hook tiếng Việt vào thẳng con số/tên game hot.
- **Pattern Interrupt:** Đổi sang `game_grid` 2 cột + chớp tint đỏ `0.18s` (`red_flash`) ở Beat 3 (~45% thời lượng).
- **Động cơ Tương tác:** Beat cuối gỡ Banner, bật **Visual Comment Bubble CTA** + Keyword Comment Loop + đúng **4–5 hashtag sạch** (cấm `#xuhuong`, `#viral`, `#hot`).
- Kịch bản bắt buộc vượt qua `audit_script_rubric()` với `total_score >= 80` và `0` lỗi tử huyệt mới được render.

### Bước 3 — Render Video Dọc `1080×1920` (Remotion v4 + CIT Voice Studio / Edge TTS) & Chống Đè UI Safe Zone
Chạy trọn chu trình End-to-End (quét → chọn tin nóng nhất chưa seen → render MP4 Motion Graphics `30fps` bằng `remotion_renderer/` + font `Be Vietnam Pro` + 5 SFX chống chồng tiếng + ảnh chụp thật trang nguồn → chạy `publisher --dry-run` → lưu `seen_updates.json`):
```powershell
python -u d:/Project/AI_video_tiktok/emulator_bot/pipeline.py run-once --max-per-source 1 --min-score 75 --unseen-only --dry-run-publisher --commit-seen
```
*(Tùy chọn bổ sung: `--uid <source_id>:<version>` để render 1 tin cụ thể; `--renderer auto|remotion|pillow` mặc định ưu tiên `remotion`; `--tts-provider auto|cit|edge` mặc định `auto` tự dùng **CIT Voice Studio 48kHz** tại `http://127.0.0.1:8001` nếu đang mở và tự fallback sang `edge-tts` → `gTTS`.)*

**Kiểm tra bắt buộc sau render:**
- Thông số `ffprobe` / `publisher probe`: `1080×1920`, `30 fps`, `H.264 (yuv420p)`, `AAC 48kHz`, `-14 LUFS`, `+faststart`.
- Mở 5 ảnh QA trong `output/emulator_news/<slug>/_work/qa_frame_*.png` xác nhận:
  - Frame `0` (`qa_frame_00_thumb.png`) hiển thị đầy đủ tiêu đề + 4 dòng nổi bật làm thumbnail sạch, không trống.
  - Không đè chữ tiêu đề card lên badge góc phải; ảnh chụp thật trang Release/APKVision cuộn mượt và đủ 3 bước hướng dẫn.
  - Phụ đề vàng viền đen (`Be Vietnam Pro`) nằm gọn trong `y = 54.5%–62.8%`, chừa mép phải `>= 18%` (`right: 196px`) và mép dưới `>= 25%`.

### Bước 4 — Tự động Đăng qua `uploader_bot` (hoặc Kiểm tra `publisher/` Dry-Run)
- **Mặc định an toàn (Dry-Run qua `uploader_bot` ngay sau khi render xong):**
  ```powershell
  python -u d:/Project/AI_video_tiktok/emulator_bot/pipeline.py run-once --auto-upload --upload-schedule smart
  ```
- **Chế độ Khép kín Tự động Đăng Thật lên YouTube & TikTok (chỉ bật khi người dùng đã cho phép `--upload-live`, gồm lịch cron 4x/ngày):**
  ```powershell
  python -u d:/Project/AI_video_tiktok/emulator_bot/pipeline.py run-once --max-per-source 1 --min-score 75 --unseen-only --commit-seen --auto-upload --upload-live --upload-schedule smart
  ```
  *(Tự động chạy qua QA Gate `Rubric >= 80`, `doctor` kiểm tra sức khỏe kênh, chống đăng trùng 2 lớp và `SmartSchedulePlanner` khung giờ vàng `11:30 / 18:30 / 20:30`; dùng `--upload-schedule now` nếu muốn đăng ngay lập tức.)*
- **Kiểm tra thủ công bằng `publisher/` CLI:**
  ```powershell
  cd d:\Project\AI_video_tiktok\publisher
  .\.venv\Scripts\python.exe -m src.cli probe ..\output\emulator_news\<slug>\<slug>.mp4
  .\.venv\Scripts\python.exe -m src.cli publish-manifest ..\output\emulator_news\<slug>\publish_manifest.json --dry-run
  ```

### Bước 5 — Bảo toàn Dữ liệu Chống Trùng & Seeding 24h
- Đảm bảo `emulator_bot/data/seen_updates.json` đã ghi nhận `uid` vừa tạo (`--commit-seen`).
- Khi đăng thật, thực hiện checklist Seeding 24h trong `script.md` (trả lời comment hỏi chip/driver và gom câu hỏi lặp lại thành video test FPS kế tiếp theo `[R-09]`).

---

## 3. Cập nhật Trọng tâm Nguồn v1.2 & Chế độ Fallback GTA 6 (`2026-11-27`)
- **Nhóm nguồn ưu tiên (`enabled: true` trong `sources_registry.json`):**
  1. **Giả lập Nintendo Switch & Switch AOT:** `Peanuts Native`, `nxnative`, `BananaNative` (Official + Fork), `nx2android`, `nx2androidX`, `Eden` (Stable + Nightly), `MeloNX` (báo chặn Anubis PoW), `Citron NEO` (báo 451 DMCA).
  2. **Android Ports:** `APKVision Ports` (`apkvision.org/ports/`) & `Android Game Ports News` (Google News RSS có bộ lọc loại trừ nhiễu phần cứng).
  3. **iOS Ports:** `iOS / iPhone Game Ports News`, `TouchArcade iOS Ports`, `PocketGamer iOS/Android Ports`.
  *(Các giả lập khác như Winlator, GameNative, Azahar, PPSSPP, Dolphin, RPCSX, Vita3K vẫn được bảo toàn trong registry với `"enabled": false`.)*
- **Chế độ Fallback tự động — GTA 6 Easter Eggs & Tính năng hay (`emulator_bot/gta6_fallback.py`):**
  - Khi `run-once` không tìm thấy tin Switch / Android Port / iOS Port mới đạt ngưỡng `--min-score`, hệ thống **tự động chuyển sang phân tích nguồn YouTube** (YouTube Data API v3 `youtube.readonly` + fallback Atom RSS) **và Facebook / breakdown cộng đồng** (Google News RSS công khai `site:facebook.com` + tùy chọn Meta Graph API nếu có `META_ACCESS_TOKEN`, tuyệt đối không vượt login wall/CAPTCHA).
  - Tự chọn 1 chủ đề GTA 6 chưa có trong `seen_updates.json` (từ `training_data/emulator_news_bot/gta6_topics_bank.json` hoặc dynamic YouTube trend), biên tập kịch bản gốc tiếng Việt đạt Rubric `>= 80/100`, gắn nguồn tham khảo minh bạch, tải thumbnail YouTube làm thẻ preview trong Remotion v4 và render MP4 `1080×1920` chuẩn Safe Zone.
  - Lệnh kiểm tra nhanh nguồn GTA 6:
    ```powershell
    python -u d:/Project/AI_video_tiktok/emulator_bot/pipeline.py gta6-scan
    ```
  - Lệnh dựng thử trực tiếp 1 video GTA 6 (không tự đăng thật):
    ```powershell
    python -u d:/Project/AI_video_tiktok/emulator_bot/pipeline.py run-once --force-gta6-fallback --dry-run-publisher
    ```

---

## 4. Luật Phân bổ 4 Lượt/Ngày v1.3 (`1 Tin Mới + 3 Chủ đề Kiểu @muaz_emulation` · `2026-11-30`)
- **Luật bắt buộc mới (`--daily-policy 1news_3editorial` — mặc định trong `pipeline.py` & `run_scheduled_pipeline.ps1`):**
  - Mỗi ngày theo giờ `Asia/Ho_Chi_Minh` chỉ đăng **tối đa `1` video tin cập nhật mới (`--news-daily-limit 1`)**, ưu tiên khung **`08:00` sáng**.
  - **3 lượt còn lại (`02:00`, `14:00`, `20:00`, `--editorial-daily-limit 3`)** tự động lấy chủ đề chưa đăng từ ngân hàng [muaz_editorial_topics_bank.json](../../../training_data/emulator_news_bot/muaz_editorial_topics_bank.json) qua `emulator_bot/editorial_bank.py`, xoay vòng đều **3 trụ cột**: `explainer_tip` (Giải thích & Mẹo tối ưu) → `head_to_head` (So sánh đối đầu) → `impossible_story` (Công nghệ bất khả thi & Thực chiến).
  - Toàn bộ 3 video Editorial được dựng bằng **Remotion v4 Template `F`** (4 vùng an toàn + 7 Micro-Diagram + `cover_poster.png` 4 lớp + beat `The catch` trung thực + CTA bản địa TikTok).
  - **Khóa cứng 1 giọng duy nhất:** Giọng Nam miền Nam `vi-VN-NamMinhNeural` (`+14%`), cấm hoàn toàn giọng nữ và bỏ fallback `gTTS`.
- **Lệnh kiểm tra hạn mức ngày hiện tại (`slot-status`):**
  ```powershell
  python -u d:/Project/AI_video_tiktok/emulator_bot/pipeline.py slot-status
  ```
- **Lệnh chạy thử 1 video Editorial (DRY-RUN, không đăng thật):**
  ```powershell
  python -u d:/Project/AI_video_tiktok/emulator_bot/pipeline.py run-once --slot-mode editorial --ignore-daily-quota --dry-run-publisher
  ```
