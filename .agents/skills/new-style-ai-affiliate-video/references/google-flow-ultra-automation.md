# Quy trình Tự động Chạy Google Flow Ultra (`affiliate_flow_studio/` · Độc lập 100%)

> **Phạm vi Độc lập:** Chỉ phục vụ hệ sinh thái **`new-style-ai-affiliate-video`** & **`affiliate_flow_studio/`** (`output/affiliate_flow/<job_id>/`). **TUYỆT ĐỐI KHÔNG** chạm vào `emulator_bot/`, `custom_video_bot/`, `uploader_bot/`, `remotion_renderer/` hay `.agents/rules/tiktok-content-rules.md`.

---

## 1. Kiến trúc 3 Chặng Khép kín (`Dán Ảnh + Nội dung → MP4 Affiliate 9:16`)

1. **Chặng 1 — Nhập Form Cục bộ (`http://127.0.0.1:8765`):**
   - Khởi chạy bằng `.\affiliate_flow_studio\start_studio.ps1` hoặc `python -m affiliate_flow_studio.cli serve --port 8765`.
   - Người dùng dán (`Ctrl+V`) hoặc kéo-thả **Ảnh Sản Phẩm** + **Ảnh Mẫu Model** + nhập **Nội dung Quảng cáo**, chọn Blueprint (`A1`/`A2`/`A3`) và Model Google Flow Ultra (mặc định **`Nano Banana 2.1` (`0` credit) + `Veo 3.1 - Lite` (`8s`, `x2` = `40` credit/video)**).
   - Hệ thống tự sinh `output/affiliate_flow/<job_id>/job.json` + `flow_runbook.md` đạt Rubric `>= 80/100`.

2. **Chặng 2 — Agent Điều khiển Trực tiếp Tab Google Flow Ultra Đang Đăng nhập (`flow.google.com`):**
   Khi người dùng gửi lệnh **`Chạy tự động Google Flow Ultra cho job <job_id>`** (hoặc *"chạy job mới nhất"*):
   - **Bước 2.1:** Đọc `d:\Project\AI_video_tiktok\output\affiliate_flow\<job_id>\job.json`.
   - **Bước 2.2:** Copy `inputs/product.*` và `inputs/model.*` (nếu có) vào `<Artifact Directory>/browser_sandbox/uploads/` theo đúng cơ chế upload an toàn của `browser` subagent.
   - **Bước 2.3:** Gọi `browser` subagent (`Model: "flash"`) trên tab **`https://flow.google.com/...`** người dùng đã đăng nhập:
     - **An toàn tuyệt đối:** Nếu gặp reCAPTCHA / yêu cầu đăng nhập → **DỪNG NGAY** báo người dùng xác nhận trên tab rồi tiếp tục bằng `send_message` (KHÔNG bao giờ vượt CAPTCHA!).
     - **Upload tài nguyên:** Mở `+` → `Tải nội dung nghe nhìn lên` → nạp `product` và `model` vào kho `Thành phần`.
     - **Tầng 1 (`0` tín dụng — Khóa Keyframe):** Chọn chế độ **`Hình ảnh`** → model **`Nano Banana 2.1`** → tỷ lệ **`9:16`** → gắn 2 ảnh Thành phần → chạy lần lượt `nano_banana_prompt` cho 4 cảnh `1..4` (chọn ảnh khớp sản phẩm & khuôn mặt nhất).
     - **Tầng 2 (`40` tín dụng — Gen 4 Clip Video):** Chuyển sang **`Video`** → loại **`Khung hình`** (gắn ảnh keyframe vừa tạo vào ô `Bắt đầu`) → tỷ lệ **`9:16`** → model **`Veo 3.1 - Lite`** (`8 giây`, `x2` = `10` tín dụng/cảnh; hoặc `Omni 1.2 Flash 720p` nếu job chọn) → chạy `flow_video_prompt` cho 4 cảnh → tải `4` file `.mp4` đẹp nhất.
   - **Bước 2.4:** Copy `4` file `.mp4` vừa tải từ thư mục download của `browser` subagent vào:
     - `output/affiliate_flow/<job_id>/clips/scene_01.mp4`
     - `output/affiliate_flow/<job_id>/clips/scene_02.mp4`
     - `output/affiliate_flow/<job_id>/clips/scene_03.mp4`
     - `output/affiliate_flow/<job_id>/clips/scene_04.mp4`

3. **Chặng 3 — Lắp ráp Hậu kỳ Chuẩn Affiliate TikTok Shop (`-14 LUFS`, Safe Zone `<= 71%`):**
   - Chạy lệnh độc lập:
     ```powershell
     python -m affiliate_flow_studio.cli assemble <job_id>
     ```
   - Tự động xuất:
     - `output/affiliate_flow/<job_id>/final_affiliate_9x16.mp4` (`1080×1920`, `30fps`, `H.264`, `AAC -14 LUFS`, giọng Việt Edge TTS, phụ đề khóa cứng `y <= 71%`, chừa trọn `29%` đáy cho Giỏ hàng TikTok Shop, `0` frame đen).
     - `output/affiliate_flow/<job_id>/qa_safezone_sheet.png` (ảnh 3 mốc `00:02`, `50%`, cuối clip có đường kẻ đỏ `71%` để hậu kiểm trực quan).
   - Người dùng bấm **`🔄 Quét lại`** ngay trên `http://127.0.0.1:8765` để xem video & tải MP4 về đăng TikTok gắn Giỏ hàng!
