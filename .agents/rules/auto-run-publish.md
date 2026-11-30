---
trigger: always_on
description: >-
  Ủy quyền mặc định từ chủ kênh cho phép tự động chạy khép kín toàn bộ quy trình
  quét tin giả lập/APKVision -> dựng video Remotion v4 -> đăng thật lên YouTube & TikTok
  không cần hỏi xác nhận lại từng lần (vẫn giữ nguyên các cổng an toàn QA, chống trùng và chống bot).
---

# Quy chuẩn Chạy & Đăng Video Tự động Mặc định (`auto-run-publish`)

> **Phiên bản:** `v1.1` (Cập nhật: `2026-11-30`)  
> **Nguyên tắc bảo toàn (Additive Only):** Rule này bổ sung ủy quyền vận hành tự động từ chủ kênh và **giữ nguyên 100%** mọi rule trước đó (`tiktok-content-rules.md`, `auto-commit-push.md`, nguyên tắc trung thực dữ liệu và tôn trọng chống bot).

---

## 1. Ủy quyền Tự động Mặc định (Standing Live Authorization)
Theo chỉ thị trực tiếp của chủ kênh (`2026-11-27`, cập nhật phân bổ ngày `2026-11-30`):
- Khi chạy theo lịch định kỳ 4 lần/ngày (`02:00`, `08:00`, `14:00`, `20:00` giờ `Asia/Ho_Chi_Minh`) hoặc khi hoàn tất render một video bằng `emulator_bot/`:
  - **Mặc định tự động chạy khép kín tới bước đăng/hẹn giờ thật lên YouTube (`yt_main`) và TikTok (`tiktok_1` / các kênh `enabled=true`)** mà **không cần dừng hỏi xác nhận lại** từng video.
  - Lệnh chuẩn mặc định (đã tích hợp luật **1 Tin Mới + 3 Chủ đề Editorial kiểu `@muaz_emulation` / ngày** & khóa cứng giọng Nam miền Nam `vi-VN-NamMinhNeural`):
    ```powershell
    python -u d:/Project/AI_video_tiktok/emulator_bot/pipeline.py run-once --daily-policy 1news_3editorial --news-daily-limit 1 --editorial-daily-limit 3 --max-per-source 1 --min-score 75 --unseen-only --commit-seen --tts-provider edge --voice vi-VN-NamMinhNeural --rate +14% --auto-upload --upload-live --upload-schedule smart
    ```

---

## 2. Quy chuẩn Phân bổ 4 Video/Ngày (`1 Tin Mới + 3 Chủ đề Kiểu @muaz_emulation`)
Theo chỉ thị trực tiếp của chủ kênh (`2026-11-30`), `emulator_bot` **CHỈ đăng tối đa 1 video tin cập nhật mới mỗi ngày**, 3 lượt còn lại sản xuất nội dung chuyên sâu theo phong cách Editorial Micro-Diagram của `@muaz_emulation` (`Template F`, 4 vùng dọc `35–50s`, kèm `cover_poster.png`):
1. **Trần cứng Tin Mới (`news_daily_limit = 1` / ngày theo giờ `Asia/Ho_Chi_Minh`):**
   - Ưu tiên khung **`08:00` sáng** để bắt bản cập nhật Switch/AOT/Port nóng nhất trong ngày (`score >= 75`, chưa có trong `seen_updates.json`).
   - Sau khi ngày hôm đó đã có đủ `1` video tin mới (`news_count >= 1` trong `seen_updates.json`), **toàn bộ các lượt chạy còn lại trong ngày tự động khóa nhánh săn tin mới** và chuyển sang nhánh Editorial.
   - Nếu ngay cả ở lượt săn tin mới cũng không có bản cập nhật đạt ngưỡng `>= 75`, tự động chuyển sang chủ đề Editorial (không bỏ trống lịch).
2. **3 lượt Chủ đề Editorial kiểu `@muaz_emulation` (`editorial_daily_limit = 3` / ngày):**
   - Khung dự kiến: **`02:00`** (Editorial #1 — giữ suất tin mới cho `08:00`), **`14:00`** (Editorial #2), **`20:00`** (Editorial #3).
   - Tự động xoay vòng đủ **3 trụ cột nội dung hiệu suất cao** từ ngân hàng `training_data/emulator_news_bot/muaz_editorial_topics_bank.json`:
     1. `explainer_tip` — Giải thích khái niệm công nghệ & Mẹo tối ưu (`Port/Decomp/Recomp`, `Turnip`, `ARM vs x86`, `AI Frame Gen`, `Shader Cache`, `8 GB RAM`).
     2. `head_to_head` — So sánh đối đầu (`Peanuts Native vs Eden`, `GameNative vs GameHub vs Winlator`, `Snapdragon vs Mali`, `Banana Native vs Hokkaido`, `PS2`, `PS4/PS5`).
     3. `impossible_story` — Công nghệ bất khả thi & góc nhìn thực chiến (`Dark Souls PS2 32 MB`, `GTA 6 & Leonida Recomp`, `Android thành Steam Deck/XR`, `AI Decomp`, `Tản nhiệt sò lạnh`).
3. **Khóa cứng 1 Giọng nói Duy nhất:** Mọi video bắt buộc dùng duy nhất **giọng Nam miền Nam (`vi-VN-NamMinhNeural`, `+14%`)**; **TUYỆT ĐỐI KHÔNG** dùng giọng nữ (`vi-VN-HoaiMyNeural`) hay fallback sang `gTTS` giọng nữ chậm.

---

## 3. Hàng rào An toàn Không Được Bỏ qua
Mọi lượt chạy tự động vẫn **bắt buộc** đi qua đầy đủ 5 chốt chặn sau:
1. **QA Gate bắt buộc:** Video chỉ được đăng khi MP4 hợp lệ (`1080×1920`, `H.264`, `AAC`, `-14 LUFS`) và `rubric.json` đạt `passed: true`, `total_score >= 80/100`, `0` lỗi tử huyệt.
2. **Chống trùng lặp 2 lớp:** `emulator_bot/data/seen_updates.json` + `(video_sha256, channel_key)` trong `uploader_bot/data/upload_state.json` & `publisher/data/publisher.db`.
3. **Chống spam khung giờ vàng:** Dùng `--upload-schedule smart` (`11:30`, `18:30`, `20:30`, giãn tối thiểu 120 phút/kênh, giữ trần tối đa 4 bài/ngày TikTok & 6 bài/ngày YouTube).
4. **Tôn trọng chống bot & bản quyền:** Dừng ngay với nguồn bị CAPTCHA / Cloudflare / Anubis PoW / HTTP 451; không chia sẻ ROM bản quyền.
5. **Ngoại lệ:** Nếu người dùng chỉ thị rõ *"chỉ test"*, *"dry-run"* hoặc *"chưa đăng"*, tạm tắt `--upload-live` cho phiên đó.
