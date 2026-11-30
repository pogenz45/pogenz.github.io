# Protocol: `Bot_emulator_news_video_training` — Auto Update Tracker & TikTok Video Generator

Tài liệu này định nghĩa kiến trúc và quy trình training cho hội thoại chuyên biệt **`Bot_emulator_news_video_training`** thuộc dự án `d:\Project\AI_video_tiktok`.

Bot này hoạt động **độc lập** với hội thoại `Bot_training_tiktok_content` (chuyên học kênh TikTok) nhưng **kế thừa toàn bộ quy chuẩn nội dung** từ:
- Workspace Rules: [tiktok-content-rules.md](../../.agents/rules/tiktok-content-rules.md) & [AGENTS.md](../../AGENTS.md)
- Workspace Skill: [tiktok-trend-video-creator](../../.agents/skills/tiktok-trend-video-creator/SKILL.md)
- Auto-Publisher (nếu xuất bản): [publisher/README.md](../../publisher/README.md)

---

## 1. Mục tiêu Cốt lõi
Xây dựng, huấn luyện (training) và vận hành một hệ thống tự động theo dõi cập nhật mới nhất về **game mobile port, native AOT translation và giả lập game trên Android/iOS**, từ đó tự động biến mỗi bản cập nhật nóng thành **video dọc TikTok/Shorts (`1080×1920`, `9:16`)** đạt chuẩn viral (`>= 80/100` theo Rubric của `tiktok-trend-video-creator`).

### 3 Nhóm Nguồn Bắt buộc Theo dõi (xem chi tiết tại `sources_registry.json`)
1. **APKVision (`apkvision.org`)**:
   - Tập trung vào danh mục **Android Ports** (game PC/Console port sang Android), game mới phát hành, bản update lớn và lịch ra mắt game Android.
2. **Hệ sinh thái Native AOT Switch-to-Mobile**:
   - **Peanuts Native** (`igawa6/peanuts-native` — Android AOT ARM64 + Vulkan, hỗ trợ màn hình kép/handheld)
   - **nxnative** (`seedds/nxnative` — Apple Silicon / iOS / macOS Metal AOT)
   - **BananaNative** (`Raphix91/BananaNative` — Android Snapdragon/Adreno AOT)
3. **Các Trình Giả lập Game trên Android & iOS**:
   - **PC / Windows trên Android:** `Winlator` (`brunodev85/winlator` + các fork nổi bật), `GameNative`
   - **Nintendo Switch / Handheld:** `Eden`, `Citron`, `MeloNX` (iOS)
   - **Nintendo 3DS:** `Azahar` (`azahar-emu/azahar`), `Folium` (iOS)
   - **Đa hệ / Cổ điển (Android & iOS):** `Delta` (`rileytestut/Delta`), `Provenance`, `PPSSPP` (`hrydgard/ppsspp`), `Dolphin`, `RPCSX`, `Vita3K`

---

## 2. Nguyên tắc Bắt buộc (An toàn, Trung thực & Tích lũy)
1. **Trung thực dữ liệu 100% — Không bịa số version / FPS / thiết bị hỗ trợ:**
   - Mọi thông tin bản cập nhật, changelog, ngày phát hành và link nguồn phải được xác minh trực tiếp từ GitHub Releases API, web chính thức hoặc tìm kiếm web đáng tin cậy. Không tự suy diễn hiệu năng nếu changelog không ghi.
2. **Tuyệt đối không vượt CAPTCHA / Cloudflare / Anti-bot:**
   - Ưu tiên dùng **GitHub Releases API / Atom RSS feeds** công khai cho các repo giả lập và `Peanuts Native` / `nxnative` / `BananaNative`.
   - Với `apkvision.org` hoặc trang web có lớp chống bot/Cloudflare: nếu gặp CAPTCHA hoặc chặn truy cập, **dừng ngay và báo người dùng**, không cố tìm cách vượt.
3. **Chỉ làm tin tức, hướng dẫn kỹ thuật & đánh giá hợp pháp:**
   - Không chia sẻ link tải ROM game có bản quyền hay hướng dẫn bẻ khóa/vi phạm bản quyền; video tập trung vào **tin cập nhật công nghệ, changelog, cải tiến hiệu năng, tính tương thích thiết bị và hướng dẫn cấu hình hợp pháp**.
4. **Không tự động đăng công khai ngoài ý muốn:**
   - Mặc định xuất video MP4 thành phẩm + kịch bản + file `manifest.json` tại `d:\Project\AI_video_tiktok\output\emulator_news\`, và chỉ chạy `publisher` ở chế độ `--dry-run` cho tới khi người dùng yêu cầu đăng thật.
5. **Nguyên tắc Additive (Không phá hủy):**
   - Mọi cập nhật vào `.agents/rules/tiktok-content-rules.md` hoặc `AGENTS.md` chỉ được **nối thêm**; tuyệt đối không xóa hay sửa các quy tắc đã học từ `@tam_thefox` và không chạm vào rule toàn cục ngoài workspace.

---

## 3. Quy trình Training & Xây dựng 6 Bước (Thực hiện ngay trên Conversation mới)

### Bước 1 — Xác minh Nguồn & Quét Bản cập nhật Thực tế Đầu tiên
- Kiểm tra và xác thực toàn bộ repo GitHub / RSS / URL trong `sources_registry.json` (loại bỏ hoặc sửa những repo đã đổi tên/di chuyển, bổ sung các repo chính chủ đang hoạt động mạnh năm 2026).
- Chạy lần quét đầu tiên để thu thập các bản cập nhật mới nhất thực tế từ cả 3 nhóm nguồn (APKVision, Peanuts Native / nxnative / BananaNative, giả lập Android/iOS).

### Bước 2 — Xây dựng Module Tự động Check Update & Chấm điểm Độ Nóng (`emulator_bot/`)
Thiết kế bộ script Python sạch tại `d:\Project\AI_video_tiktok\emulator_bot\`:
- `checker.py`: Tự động check GitHub Releases / Atom RSS / trang cập nhật mới, lưu lịch sử đã thấy vào `data/seen_updates.json` (chống trùng lặp tuyệt đối).
- `scorer.py`: Chấm điểm **Viral Potential Score (0–100)** cho mỗi bản cập nhật dựa trên:
  - Độ hot của nền tảng/dự án (Peanuts Native, Winlator, Eden, MeloNX, Azahar, Delta, APKVision Android Port lớn...)
  - Giá trị người dùng (tăng FPS, hỗ trợ chip Mali/Snapdragon/iPhone mới, hỗ trợ game AAA/Switch mới, sửa lỗi crash lớn, hỗ trợ JIT/Vulkan/AOT)
  - Độ mới (trong 24–72h gần nhất).
- `schemas.py` / `config.py`: Quản lý cấu hình nguồn, từ khóa hot và thư mục đầu ra.

### Bước 3 — Training Mô hình Kịch bản Ngách Game/Giả lập (Kế thừa Luật `@tam_thefox`)
Áp dụng toàn bộ quy tắc `[R-01]`–`[R-10]` từ `.agents/rules/tiktok-content-rules.md` vào ngách **Tin Update Game & Giả lập Android/iOS**:
- **Phễu TOFU (`40–65 giây`)** cho tin cập nhật nóng:
  - **Hook 0–3s (3 lớp, 0 ma sát):**
    - *Banner 2 tầng Trắng/Đỏ (`y = 15–26%`):* Ví dụ Pill trắng `PEANUTS NATIVE UPDATE` / Pill đỏ `Chơi game Switch mượt hơn gấp đôi?` hoặc `CẬP NHẬT MỚI [TÊN GIẢ LẬP]` / `Máy Android tầm trung cũng chiến được!`.
    - *Visual Hook:* Ảnh chụp thật màn hình GitHub Release / giao diện app / changelog **khoanh khung đỏ** vào đúng 1 dòng cải tiến sốc nhất + khung minh họa sắc nét.
    - *Audio Hook (≤ 12 từ):* Đánh thẳng lợi ích máy yếu/FPS/tên game hot ngay giây đầu.
  - **Nhịp dựng & Pattern Interrupt:** Đổi cảnh mỗi 4–7 giây (Changelog khoanh đỏ → Thẻ so sánh Trước/Sau → Danh sách máy/chip hỗ trợ → Cách cập nhật an toàn).
  - **Phụ đề cứng (Safe Zone):** Chữ **vàng đậm viền đen** ở `y = 55–62%`, tránh 18% mép phải & 25% mép dưới.
  - **Động cơ Comment/Save (Keyword Comment Loop):** Kích hoạt bình luận cấu hình máy của người xem (*"Máy bạn đang dùng chip Snapdragon, Dimensity hay iPhone? Bình luận tên máy để mình check bản phù hợp!"* hoặc *"Gõ tên [Peanuts Native / Eden / Winlator] để nhớ tên bản này"*).
  - **Hashtag chuẩn (4–5 thẻ sạch):** Không dùng `#xuhuong`, `#viral`, `#hot`; dùng thẻ ngách chuẩn như `#gialapandroid`, `#gialapios`, `#peanutsnative`, `#apkvision`, `#gamemobile`.
- Chấm điểm mọi kịch bản bằng **Rubric 100 điểm** (bắt buộc `>= 80/100`).

### Bước 4 — Xây dựng Pipeline Tự động Gen Video (`1080×1920` MP4)
Xây dựng pipeline tự động tại `d:\Project\AI_video_tiktok\emulator_bot\video_gen.py`:
1. **Script & Storyboard JSON**: Sinh tự động từ dữ liệu update đã kiểm chứng.
2. **Voiceover tiếng Việt tự động**: Dùng `edge-tts` (giọng Việt tự nhiên tốc độ ~1.08x–1.15x, miễn phí \$0) kèm file timing từ/câu để đồng bộ phụ đề chính xác từng nhịp.
3. **Tạo Visual & Slide/Overlay chuẩn Native TikTok**:
   - Nền/hình minh họa sạch (Pillow/HTML-to-image/ảnh chụp nguồn thật + ảnh AI khi cần) — tuyệt đối KHÔNG làm kiểu slide quảng cáo đóng khung mặt nhỏ nhàm chán; luôn có khoanh đỏ changelog, thẻ so sánh, badge số phiên bản.
   - Chèn **Banner 2 tầng Trắng/Đỏ** (`y = 15–26%`) và **phụ đề `.ass` vàng đậm viền đen** (`y = 55–62%`).
4. **Render FFmpeg (`D:\App\ffmpeg\ffmpeg-8.0.1-essentials_build\bin\ffmpeg.exe`)**:
   - Xuất `1080×1920`, `H.264 (yuv420p)`, `30fps`, `AAC 48kHz`, chuẩn âm lượng `-14 LUFS`, `+faststart` (khớp 100% chuẩn `publisher/`).
5. **Xuất Manifest cho `publisher/`**: Tạo sẵn file `publish_manifest.json` và chạy kiểm tra `publisher` ở chế độ `--dry-run`.

### Bước 5 — Chạy 1 Vòng Training & Test End-to-End Thực tế
- Chạy thực tế: **Check update thật → Chọn 1 tin nóng nhất → Viết kịch bản & chấm Rubric ≥ 80/100 → Render 1 video MP4 mẫu hoàn chỉnh → Verify video (ffprobe + kiểm tra khung hình safe-zone) → Dry-run manifest với `publisher/`**.
- Ghi lại bài học tối ưu (lỗi TTS, căn lề phụ đề, nhịp cắt, độ chính xác nguồn) vào `training_data/emulator_news_bot/training_log.md`.

### Bước 6 — Đóng gói Workspace Skill & Sẵn sàng Lập lịch Tự động (Automation)
- Tạo Workspace Skill chuyên biệt: `d:\Project\AI_video_tiktok\.agents\skills\emulator-news-video-generator\SKILL.md` (cùng `references/` nếu cần).
- Bổ sung (additive) tham chiếu ngắn vào `AGENTS.md` (giữ nguyên 100% nội dung cũ).
- Sau khi vòng test đầu tiên chạy ngon lành, hỏi người dùng có muốn gắn **Scheduled Automation** (kiểm tra tự động mỗi 6h / 12h / hằng ngày theo giờ `Asia/Ho_Chi_Minh`) bằng skill `automation` hay không.

---

## 4. Cập nhật Luật Phân bổ Ngày (`1 Tin Mới + 3 Chủ đề Kiểu @muaz_emulation` · `2026-11-30`)
- Với lịch chạy 4 lần/ngày (`02:00`, `08:00`, `14:00`, `20:00` giờ `Asia/Ho_Chi_Minh`):
  - **Tối đa đúng `1` video tin cập nhật mới / ngày** (`--news-daily-limit 1`, ưu tiên khung `08:00` sáng). Khi `seen_updates.json` đã ghi nhận `>= 1` tin mới trong ngày hiện tại, mọi lượt chạy còn lại tự động khóa nhánh tin mới.
  - **`3` lượt còn lại / ngày** (`--editorial-daily-limit 3`, gồm `02:00`, `14:00`, `20:00`) tự động chạy chuỗi chủ đề tương tự `@muaz_emulation` từ `training_data/emulator_news_bot/muaz_editorial_topics_bank.json`, xoay vòng 3 trụ cột `explainer_tip` → `head_to_head` → `impossible_story`, dựng bằng Remotion v4 **Template `F` 4-Zone Editorial Micro-Diagram** + **Cover Poster 4 lớp**.
  - **Khóa cứng 1 giọng duy nhất:** Giọng Nam miền Nam `vi-VN-NamMinhNeural` (`+14%`), không dùng giọng nữ và không fallback sang `gTTS`.
