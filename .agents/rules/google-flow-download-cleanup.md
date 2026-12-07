---
trigger: model_decision
description: >-
  Quy chuẩn bắt buộc khi tạo ảnh hoặc video trên Google Flow Ultra
  (flow.google.com): ngay khi gen xong phải tự động tải toàn bộ ảnh keyframe
  và video MP4 (720p gốc) của phiên về máy cục bộ, xác minh toàn vẹn tệp trên
  ổ đĩa (> 0 bytes / ffprobe pass), sau đó tự động xóa sạch các ảnh và video
  vừa tạo của phiên đó khỏi thư viện dự án Google Flow để giữ project gọn sạch.
---

# Quy chuẩn Tự động Tải Ảnh/Video & Dọn Sạch Trên Google Flow (`google-flow-download-cleanup`)

> **Phiên bản:** `v1.0` (Cập nhật: `2026-12-07` — Theo chỉ thị trực tiếp của chủ kênh)  
> **Nguyên tắc Bảo toàn & Tích lũy (Additive Only):** Rule này hoạt động song song khi làm việc với **Google Flow Ultra (`flow.google.com`)** và **giữ nguyên 100%** mọi rule, skill và bot cũ (`tiktok-content-rules.md`, `auto-commit-push.md`, `auto-run-publish.md`, `stickman-auto-publish.md`, `mit-family-auto-publish.md`).

---

## 1. Quy trình 3 Bước Bắt buộc Sau Mỗi Phiên Gen Trên Google Flow

Mỗi khi hoàn tất tạo **ảnh Keyframe (`Nano Banana 2.1`)** và/hoặc **video (`Veo 3.1 - Lite`, `Omni 1.2 Flash`)** trên `https://flow.google.com/project/<project_id>`:

### Bước 1 — Tự động Tải Đầy đủ Ảnh & Video Về Máy Cục bộ
1. **Ảnh Keyframe & Ảnh tách khung hình:**
   - Tự động tải xuống **toàn bộ các ảnh đã chốt/đã tạo trong phiên** (vd: bộ ảnh đi ngược `A, B, C, D` hoặc ảnh Khởi Đầu `First Frame`) về máy cục bộ.
   - Lưu gọn vào thư mục `output/<nhanh_du_an>/<ten_tap>/frames/` (ví dụ `frame_A_before.png`, `frame_B_mid1.png`, `frame_C_mid2.png`, `frame_D_after.png`).
2. **Video MP4 (`720p Kích thước gốc` — `0` tín dụng tải):**
   - Tự động tải xuống **toàn bộ các clip `.mp4` đã tạo trong phiên** ở chất lượng **`720p (Kích thước gốc)`** (**TUYỆT ĐỐI KHÔNG** bấm `4K` tốn thêm `50` tín dụng).
   - Lưu gọn vào `output/<nhanh_du_an>/<ten_tap>/clips/`.

### Bước 2 — Cổng Xác minh Toàn vẹn Tệp Cục bộ (Bắt buộc TRƯỚC KHI XÓA Trên Flow)
Tuyệt đối **KHÔNG xóa bất kỳ ảnh hay video nào trên Google Flow** khi chưa hoàn tất cả 2 kiểm tra sau trên máy cục bộ:
- **Với Ảnh (`PNG/JPG/WEBP`):** Đã copy từ thư mục download trình duyệt vào thư mục đích trong workspace, xác nhận `Test-Path == True` và dung lượng `> 0 bytes`.
- **Với Video (`MP4`):** Đã copy vào thư mục đích, dung lượng `> 0 bytes`, và đã xác minh bằng `ffprobe` (có stream video `h264` hợp lệ, thời lượng đúng thực tế).
- Nếu có bất kỳ tệp nào tải lỗi hoặc thiếu → **dừng xóa tệp đó trên Flow** và tải lại cho tới khi đủ 100%.

### Bước 3 — Tự động Xóa Các Ảnh & Video Vừa Tạo Khỏi Thư Viện Google Flow
Ngay sau khi Bước 2 đạt 100%:
1. Xóa (`Xóa` / `Chuyển vào thùng rác`) trên giao diện dự án `flow.google.com/project/<project_id>` **toàn bộ tài nguyên media phát sinh trong phiên vừa chạy**, bao gồm:
   - Toàn bộ ảnh Keyframe vừa tạo trong phiên (kể cả biến thể `x2`/`x4` không chọn).
   - Toàn bộ khung hình tách trung gian (`Khung hình đã lưu từ ...`) của phiên.
   - Toàn bộ clip video vừa tạo trong phiên.
2. Ghi rõ trong báo cáo kết quả cho chủ kênh:
   - Danh sách đường dẫn cục bộ của toàn bộ ảnh & video đã tải về máy.
   - Số lượng ảnh & video của phiên đã được dọn sạch khỏi thư viện Google Flow.

---

## 2. Hàng rào An toàn Chống Xóa Nhầm (Không Ngoại lệ)
1. **KHÔNG xóa tài sản cũ ngoài phiên:** Chỉ xóa đúng các ảnh và video sinh ra trong phiên làm việc hiện tại. **TUYỆT ĐỐI KHÔNG** xóa ảnh mẫu, ảnh sản phẩm, ảnh nhân vật khóa DNA hoặc video cũ của chủ kênh đã tồn tại trên dự án trước khi phiên bắt đầu.
2. **KHÔNG chạm vào Công cụ (`Tools`):** Tuyệt đối không xóa, sửa hay bỏ ghim bất kỳ công cụ nào trên thanh Dock (`House X5 Timelapse Studio`, `Affiliate Pro 10s (New-Style)`, `KidFashion Studio AI`, `Daily Life AI Studio (Auto-Gen)`).
3. **Trên các Custom Tool trong Google Flow (như `House X5 Timelapse Studio`):**
   - Mặc định bật chế độ **tự động tải ảnh & video (`Flow.download`)** ngay khi tạo xong.
   - Nếu Google Flow Tool SDK hỗ trợ xóa media theo `mediaId` thì chỉ xóa đúng danh sách `mediaId` sinh ra trong phiên hiện tại sau khi đã tải xong; nếu SDK không hỗ trợ API xóa trực tiếp từ iframe thì xóa sạch trạng thái phiên trong Tool và thực hiện xóa media trên giao diện thư viện gốc `flow.google.com` (qua agent hoặc hướng dẫn trực tiếp).

---

## 3. Ngoại lệ
- Khi chủ kênh chỉ thị rõ ràng **"giữ lại trên Flow"** hoặc **"không xóa trên Flow"** cho một phiên cụ thể → chỉ chạy Bước 1 & Bước 2 (tải về máy và kiểm tra toàn vẹn), bỏ qua Bước 3.
