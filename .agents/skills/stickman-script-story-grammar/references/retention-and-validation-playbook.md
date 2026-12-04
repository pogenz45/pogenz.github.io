# Validation-First, Retention Architecture & Long-Form Chunking Playbook

> Đúc kết từ kiến trúc 27 Skill `YouTube Machine` (`@ngoc.agi` — quy trình sản xuất hoạt hình AI dài 30 phút bằng Code/Rigging không dùng AI Video model) kết hợp `craft.md` của `cth9191/animate` (MIT), tinh chỉnh riêng cho `stickman_video_bot/`.

---

## 1. Quy trình Validation-First (Ngăn Chặn "Làm Xong Không Ai Xem")

Trước khi sinh kịch bản, luôn kiểm duyệt 4 câu hỏi bắt buộc:
1. **Cặp Title + Thumbnail có tạo Curiosity Gap tức thì không?**
   - Thumbnail chỉ **2–4 từ cực đậm** (`"TOO SLOW."`, `"NGỪNG THỜI GIAN."`, `"BẪY DOPAMINE."`) tạo cảm giác tò mò ngay cả khi chưa đọc tiêu đề.
   - Tiêu đề mở rộng câu hỏi theo 5 góc tâm lý (Giả định cực hạn · Sự thật rợn người · 3 cấp độ · Nỗi hối hận · Câu hỏi chọn phe).
2. **Có con số hoặc giới hạn cụ thể ngay 0–3 giây đầu không?**
   - Ví dụ đạt chuẩn: `24 giờ`, `25 mili giây`, `4%`, `10 mét`, `1 triệu/bước`, `7 giờ tối`.
   - Loại bỏ hoàn toàn câu rào đón chung chung (*"Hôm nay chúng ta cùng tìm hiểu..."*).
3. **Fact-Check (với `explainer` / `S8_MATH_STAGE`):**
   - Mọi tỷ lệ phần trăm, quy luật tâm lý, con số khoa học hay phép tính hiển thị trên màn hình phải đúng sự thật và khớp nhau giữa lời đọc – nhãn đạo cụ – phụ đề.
4. **Cú ngoặt (`Twist`) có thật sự bất ngờ không?**
   - Tránh kể 1 chiều từ đầu đến cuối; Shot 4 phải chỉ ra **cái giá thật / ngoại lệ phũ phàng**, Shot 5 tung **cú đảo ngược hoàn toàn tình thế**.

---

## 2. Kiến trúc Giữ chân theo Thời lượng (Short-Form vs Long-Form)

### A. Short-Form `35–55s` (`9:16` cho `tiktok_2` & `yt_stickman` Shorts)
- **0–3s (Zero Friction Hook):** Khung hình mở bằng `0.20s` Cover Poster (`video_cover_timestamp_ms: 60`) → nhảy thẳng vào Shot 1 có đạo cụ + SFX mạnh + phụ đề đồng bộ từng từ (`WordBoundary`).
- **Mỗi 4–6s đổi cảnh & đổi dáng:** Không giữ 1 dáng nhân vật đứng im quá 6.5 giây; dùng **closed-form spring physics** để đạo cụ và tiêu đề bật lên có độ đàn hồi.
- **Chia mốc theo miệng (`WordBoundary` Sync):** Từ khóa/con số trong câu thoại được đánh dấu sáng trực tiếp trên dòng phụ đề và kích nhịp phản hồi nhẹ trên nhân vật/đạo cụ đúng thời điểm `vi-VN-NamMinhNeural` đọc tới.
- **Khoảnh lặng trước Cao trào (`Silence → Loudest Payoff`):**
  - Ngay trước Shot `twist`, chèn `0.42s` khoảng lặng, **cắt lớp ambience pad xuống `-28 dB`** (`0.04` linear gain), làm tối nhẹ viền khung hình tạo nhịp nín thở.
  - Đúng `0.05s` trước lúc giọng đọc mở câu Twist, tung **cú đánh SFX lớn nhất (`payoff_stab` / `impact_boom` × `1.45`)** + vòng xung kích ánh sáng.
- **Kết thúc kích Bình luận & Xem lại:** Khung `cliffhanger` giữ câu hỏi chọn **`1` hay `2`** cực dễ gõ + vòng callback phản chiếu Shot 1.

### B. Long-Form `8–30 phút` (`16:9 --lang en` hoặc `vi` cho YouTube View Ngoại RPM cao)
Áp dụng trực tiếp bài học quản trị dự án dài từ Video 1 (`@ngoc.agi`):
1. **30 giây đầu (Promise Confirmation):** Khẳng định ngay trong 15–30s rằng video sẽ giải đáp đúng câu hỏi trên Thumbnail + gieo **Open Loop #1** kéo tới giữa video.
2. **Nhịp Reset mỗi 45 giây:** Mỗi `45s` bắt buộc đổi cấp độ phân tích, bối cảnh hoặc chèn 1 micro-diagram/đếm số mới để kéo lại đường cong retention.
3. **Chia đoạn song song (`Segment Chunking` + `progress.md`):**
   - Chia video 15–30 phút thành các đoạn `1.5–2.5 phút` (`segment_01` … `segment_10`).
   - Khóa **mốc đầu/cuối khớp từng frame** (`frame-exact boundary`) giữa 2 đoạn kế tiếp.
   - Xuất **bản duyệt nhẹ 720p** cho từng đoạn (hoặc `preview_20s.mp4` + `qa_preview_sheet.png`) trước khi xuất full 1080p để tránh render tốn thời gian rồi mới phát hiện lỗi.
   - **Khóa thư viện vẽ chung (`animator.py` / `config.py`):** Khi dựng nhiều đoạn song song, không để các tác vụ con tự ý sửa lõi thư viện vẽ chung làm lệch nhân vật giữa các đoạn.

---

## 3. Bí kíp Mỹ thuật Chuyển động "Đắt tiền" với Chi phí `$0`

| Kỹ thuật | Nguồn học hỏi | Triển khai trong `stickman_video_bot/` |
|---|---|---|
| **Cutout Articulated Sleeves & Trousers** | Rigging mảnh rời nhân vật Pops (`@ngoc.agi`) | Tách tay áo hoodie & ống quần xoay theo góc khớp vai/khuỷu tay & hông/gối trong `animator.py` |
| **Line Boil on 2s (12–15fps)** | `cth9191/animate` (`craft.md`, `crosshatch`, `cut-paper`) | Nhiễu tọa độ nét vẽ tất định đổi mỗi 2 frame cho `S2`, `S5`, `S6`, `S7` (tắt hoàn toàn ở `S8_MATH_STAGE`) |
| **Closed-Form Damped Spring** | `cth9191/animate` (`springMove`) | Phương trình lò xo tắt dần khép kín cho pop-in đạo cụ & tiêu đề thay cho cubic ease cứng |
| **Sustained Pad Ducking + Payoff Stab** | `cth9191/animate` (`craft.md` Sound) | Cắt pad nền trong cửa sổ `0.42s` trước Twist rồi đánh `payoff_stab` (chord stab + sub thump) trước khi voice vào |
| **WordBoundary Mouth-Sync** | `faster-whisper` (`animate`) + SRT sync (`YouTube Machine`) | Trích thẳng mốc `WordBoundary` từ `edge-tts` (`vi-VN-NamMinhNeural`) không cần model ASR nặng, cache vào `.words.json` |
