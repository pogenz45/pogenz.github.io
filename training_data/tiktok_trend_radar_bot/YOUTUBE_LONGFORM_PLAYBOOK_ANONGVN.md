# Playbook Xây & Nuôi Hệ thống Kênh YouTube Dài View Ngoại (Rút từ `@anongvn` & `shopapi.vn`)

> **Mục đích:** Chuẩn hóa toàn bộ bộ lọc thị trường, quy trình Thang 3 Cấp, kiến trúc cách ly `3–3–3` và 5 tiêu chí giữ chân `30` giây đầu cho Video dài (Long-form `16:9`) để chạy trực tiếp trong **`tiktok_trend_radar_bot/`** (`yt-niche-scan` & `yt-diagnose`) và làm tài liệu tham chiếu chỉ đọc cho `Bot_cinematic_3d_story_studio` / `Bot_stickman_video_studio` (0% chỉnh sửa code các bot cũ).

---

## 1. Bộ lọc "Cửa Mở & Đàn Cá" (`yt-niche-scan`)

Áp dụng cho video dài (`>= 4` phút, không dùng cho Shorts):

1. **Điều kiện 1 — `ĐỦ ĐẠN`:** Trong Top 20 video tìm kiếm bản địa năm gần nhất phải có **`>= 8` video đạt `>= 100.000` views**.
2. **Điều kiện 2 — `CỬA MỞ` (`Tuổi kênh trung vị`, `rho = -0.756`):**
   - Tỷ lệ kênh thắng lập **`<= 12` tháng tuổi** phải đạt **`>= 25%`** (lý tưởng `>= 50%` hoặc trung vị `< 6` tháng như Tâm lý Nhật `17/17` kênh dưới `5,3` tháng).
   - **Phép thử nhanh 1 giây:** Đã có kênh nào **`<= 3` tháng tuổi** có video **`>= 100.000` views** chưa?
3. **Điều kiện 3 — `DẢI VIEW TRUNG VỊ CHUẨN` (Bản sửa sai `04/08/2026`):**
   - Tối ưu trong dải **`150.000 – 600.000`** view trung vị (tương quan âm `rho = -0.472` giữa view quá lớn và cửa mở).
   - **CẢNH BÁO ĐÓNG CHẶT (Cái Bẫy Kênh Già):** Trung vị **`> 1.500.000`** view hoặc tuổi kênh trung vị **`> 48` tháng**.
4. **Điều kiện 4 — `CHỐNG TUYẾN CHẾT`:** Phải có **`>= 2` kênh khác nhau** đã vượt mốc `100.000` views (tránh bẫy *"nhãn người khác dán"* có cầu phẳng nhưng không có đỉnh).
5. **Chỉ số `View / Sub trung vị` (`rho = +0.558`):** Càng cao càng chứng tỏ thuật toán đẩy mạnh cho kênh nhỏ.
6. **Quy tắc Từ khóa Bản địa:** Dùng tối thiểu **`>= 8` cụm từ khóa bản địa thật** lấy trực tiếp từ kênh đối thủ đúng loại (kênh AI / faceless), loại bỏ sạch kênh chuyên gia lộ mặt / bác sĩ / giảng viên.

---

## 2. Thang 3 Cấp & Cổng Dừng 10 / 20 Video (`yt-diagnose`)

| Cấp / Cổng | Chỉ số kiểm tra | Đạt chuẩn (Đi tiếp) | Không đạt (Hành động cắt lỗ cứng) |
|---|---|---|---|
| **Cấp 0 — Active Mail** | Hiển thị cao nhất trong 10 video đầu | `> 500` hiển thị | Hết `10` video chưa qua → **ĐỔI MAIL** |
| **Cổng Thị trường (Video #10)** | `Impressions / video` | `>= 20.000` (đúng) · `5K–20K` (biên) | `< 5.000` → **SAI THỊ TRƯỜNG → Đổi ngôn ngữ / ngách** |
| **Cấp 1 — Vào đúng tệp** | Tổng Subs (đánh `7/10` video đầu vào 1 tiểu tuyến bé) | `>= 100` subs | Hết `10` video chưa qua → **ĐỔI TUYẾN NỘI DUNG** |
| **Cổng Dừng Cứng (Video #20)** | Video bung `> 50.000` views | Đã có video bung (kênh thắng thường bung ở video `#4–#15`) | Hết `20` video chưa bung → **DỪNG / ĐỔI HƯỚNG** |
| **3 Cổng Nội dung** | `CTR` / `% xem hết` / `Sub-rate` | `>= 6%` / `>= 45%` / `>= 1.2%` | Vùng chết: `< 3–4%` / `< 30%` / `< 0.8%` |
| **Cấp 2 → 3 (YPP & Scale)** | `1.000` subs + `4.000` giờ | Đủ YPP → **Chắc 1 kênh BKT xong mới nhân bản** (`5/7` vs `1/100`) | Gãy view sau BKT: Đăng đều + Đúng tệp gốc + Nâng chất |

---

## 3. Năm Chuẩn Biên tập Giữ Chân `30` Giây Đầu (Long-Form) & Vận hành Đa Kênh

1. **Chữ neo thị giác ngay từ giây `0`** (`21/21` đối thủ triệu view).
2. **Không cắt cảnh dồn dập làm rối mắt đầu video dài:** Giây `0–10` tối đa `1` lần đổi hình; giây `10–30` khoảng `4` lần; giây `30–60` khoảng `4` lần.
3. **Nói con số / đồ vật nào → hình hiện ĐÚNG thứ đó** (`20/21` đối thủ).
4. **Không mở bằng đoạn nhạc dạo trước giọng đọc** (`0/21` đối thủ) và **không ghép ảnh nhỏ trên nền mờ** trong 30 giây đầu; câu đầu tiên nên là 1 câu hỏi ngắn kích thích tò mò.
5. **Tải kèm file `.srt` SEO** kể cả khi đã có phụ đề cứng; dùng độ giống tiêu đề `Jaccard 0.20–0.50` với video đối thủ thắng để ăn cột đề xuất bên phải (`~18.2%`).
6. **Quy tắc Cách ly `3–3–3` & Nhân kênh:** `1` Brand Account = `3` Gmail (`1` chính + `2` backup, dùng mail VN bình thường, không cần fake IP ngoại) + `3` IPv6 riêng + `3` hồ sơ Antidetect riêng (nuôi `3–5` ngày, `10–15` phút/ngày theo sở thích riêng); mỗi kênh khóa `1` tiểu ngách + `1` giọng đọc riêng; nối **GA theo từng cụm**; đăng `1,5–4` video/tuần vào khung tối muộn giờ nước mục tiêu (không đăng 2 bài/ngày).
