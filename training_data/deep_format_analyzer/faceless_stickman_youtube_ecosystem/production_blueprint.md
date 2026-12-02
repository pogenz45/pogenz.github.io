# Bản Thiết kế Kỹ thuật Sản xuất (`production_blueprint.md`): Hệ sinh thái Nội dung Hoạt hình Người que AI & Xây kênh YouTube View Ngoại (@loglee846 & @marketingthucchien)

> **Chuẩn giọng đọc mặc định dự án (nếu là video có voice-over):** `edge` · `vi-VN-NamMinhNeural` (`+14%`) — khóa cứng giọng Nam miền Nam, không fallback giọng nữ.
> **Chuẩn Safe Zone chống đè UI TikTok:** chừa mép phải `>= 18%`, mép dưới video `>= 21%`, mép dưới Photo Carousel `>= 22%` (tránh cả author overlay lẫn dải chấm slide).

## Blueprint `faceless_youtube_case_study_video` (video)

- **Tỷ lệ khung hình:** `9:16` (`1080×1920`)
- **Nền & Canvas:** Nền đen than #0E0E10 có hiệu ứng hạt bụi/tuyết bay chéo nhẹ toàn khung tạo chiều sâu điện ảnh.
- **Bảng màu chuẩn:** #0E0E10 (Dark particle canvas), #FFFFFF (Rounded YouTube mockup card & primary caption), #FFD600 (Highlight text, poll badges, CTA button), #E53935 (Red highlight box & pointer accent), #1F1F23 (Dark poll option pills), #FFFFFF (Rounded YouTube card & primary text), #FFD600 (Key numbers, highlight text, active DM button, speech bubble, CTA pill), #E53935 (Red highlight box around 159K, Follow button & pointer), #1B1B1F (Mockup TikTok profile card at end)
- **Typography:** Geometric sans-serif siêu đậm bo góc (phong cách Montserrat/TikTok Sans Bold), căn giữa 2 dòng, 1–4 từ/dòng, luân phiên Trắng và Vàng, chuyển mượt bằng fade opacity theo nhịp câu.
- **Phân vùng bố cục:**
  - Vùng Trên (y=5%–65%): Thẻ trắng bo góc lớn chứa ảnh chụp màn hình/cuộn trang YouTube độ phân giải cao, zoom/pan mượt, gắn watermark góc dưới phải thẻ 'TikTok @longlee'.
  - Vùng Dưới (y=66%–84%): Sân khấu nền tối hiển thị phụ đề 2 dòng cỡ lớn căn giữa, nằm gọn trên vùng caption UI TikTok.
  - End-Card (2 giây cuối): Gỡ thẻ trắng, chiếm toàn màn hình nền hạt bụi tối cho bảng khảo sát 4 lựa chọn + nút pill vàng rộng toàn khung.
  - Vùng Trên (y=5%–65%): Thẻ trắng bo góc hiển thị lần lượt tab Videos → More info modal (@stickknowsmedia) → tab Popular; gắn watermark 'TikTok @longlee846'.
  - Vùng Dưới (y=66%–84%): Phụ đề 2 dòng Trắng/Vàng căn giữa sạch Safe Zone.
  - End-Card 2 chặng (10–12 giây cuối): Chặng 1 (00:55) Poll 2 lựa chọn đối lập; Chặng 2 (01:05–cuối) Thẻ mô phỏng giao diện Profile TikTok + con trỏ tự bấm nút 'Tin nhắn' bật vàng.
- **Chuyển động, Con trỏ & Micro-Animation:**
  - Con trỏ chuột tam giác viền trắng lõi đỏ di chuyển chỉ thẳng vào video 4.6M và nhãn FINAL PART.
  - Tô nền vàng highlight chữ 'What If' đồng loạt trên lưới 3x3 video.
  - Vẽ khung chữ nhật viền đỏ (#E53935) khoanh sát chữ 'TOO SLOW.' trên ảnh bìa.
  - Cuộn dọc nhanh toàn bộ lưới video chứng minh tần suất thử nghiệm dày.
- **Thiết kế Âm thanh:** Nhạc nền điện tử tối màu MAFIA - Soothewave + lời dẫn thuyết minh ngắn gọn (không có thẻ <track> phụ đề rời, dùng phụ đề cứng 2 dòng). Khi tái tạo trong dự án AI_video_tiktok: khóa cứng Edge TTS Nam miền Nam vi-VN-NamMinhNeural (+14%).
- **Watermark định vị thương hiệu:** TikTok @longlee (góc dưới bên phải thẻ YouTube trắng)
- **Pipeline Tự động hóa trong `AI_video_tiktok`:** Tự động hóa 90% bằng Remotion v4 + React/SVG (nền particle, thẻ YouTube mockup/screenshot pan-zoom, khung đỏ SVG vẽ động, con trỏ chuột nội suy spring, phụ đề 2 dòng Trắng/Vàng, end-card poll + DM card) kết hợp Edge TTS vi-VN-NamMinhNeural.
- **Bắt buộc nâng cấp so với bản mẫu gốc:**
  - Caption mắc 2 lỗi [R-08]: dán dính liền '#hottiktok#xuhuong' và dùng toàn tag rác (#capcut #tiktokviral #hottiktok #xuhuong) khiến TikTok AI Search gắn sai hoàn toàn chủ đề thành 'mẫu CapCut trend' thay vì 'xây kênh YouTube hoạt hình người que'.
  - Giây 00:01 chưa hiện chữ Hook ở vùng dưới (chỉ cuộn hình) khiến cú dừng lướt 0–2s yếu hơn Link 1 (vốn hiện ngay 4.6M + chữ 'Hoạt hình người que' ở giây 1) — lý giải phần nào việc Link 2 chỉ đạt 52 likes so với 1,085 likes của Link 1 dù đăng cùng ngày 11-7!
  - Caption 'Share cho nát thị trường thì thôi 🤣' mang tính trêu đùa cá nhân, ít từ khóa tìm kiếm cụ thể về lợi ích video.

## Blueprint `dark_ai_tool_infographic_carousel` (photo_carousel)

- **Tỷ lệ khung hình:** `9:16` (`1080×1920`)
- **Nền & Canvas:** Nền đen lì #0A0A0A–#111111 phủ lưới ô vuông kỹ thuật siêu mờ (subtle grid) tạo cảm giác công nghệ/developer cao cấp.
- **Bảng màu chuẩn:** #0A0A0A (Matte dark grid canvas), #161616–#1E1E1E (Dark rounded feature cards with subtle border), #FFFFFF (Bold sans-serif headings), #9CA3AF–#D1D5DB (Secondary explanatory gray text), #DC2626 (Single crimson red accent: headline highlight bar, repo border, style badges, climax step 04 card)
- **Typography:** Sans-serif hiện đại sắc nét chuẩn UI/Figma, phân cấp rõ 3 tầng (Tiêu đề lớn trắng đậm → Phụ đề xám sáng → Thẻ nội dung + Pill tags nhỏ gọn).
- **Phân vùng bố cục:**
  - Vùng Đầu Slide (y=6%–24%): Badge/Tiêu đề lớn + phụ đề 1 dòng chốt ý nghĩa slide.
  - Vùng Trung tâm (y=25%–76%): Thẻ Repo nổi bật, ma trận ảnh mẫu 2 cột, hoặc khung ảnh hero 16:9 + 2 thẻ tính năng xếp chồng + thẻ quy trình 01–04.
  - Vùng Đáy (y=77%–90% trên bản gốc — BỊ ĐÈ UI): Dải pill thông số nhỏ. KHI DỰNG LẠI BẮT BUỘC nâng toàn bộ nội dung lên trên y=78% (chừa đáy >= 22% cho author overlay + dấu chấm slide).
- **Chuyển động, Con trỏ & Micro-Animation:**
  - Photo Mode vuốt ngang / tự chuyển slide — tốc độ đọc do chính người xem điều khiển, kéo dwell time rất sâu.
- **Thiết kế Âm thanh:** Nhạc nền không lời/moody trending 'оригинальный звук - rvshishkin' giúp tập trung đọc chữ mà không gây nhiễu.
- **Pipeline Tự động hóa trong `AI_video_tiktok`:** Tự động hóa 100% bằng HTML/CSS template + Playwright/Chromium chụp 6 ảnh PNG 1080×1920 sắc nét (hoặc Remotion <Still>), tự động khóa padding-bottom >= 425px (22.1%) để đảm bảo 0 lỗi Safe Zone.
- **Bắt buộc nâng cấp so với bản mẫu gốc:**
  - Vi phạm Safe Zone đáy trên 5/6 slide (phần đáy ~15–20% bị tên tác giả & dải chấm slide che một phần).
  - Chỉ dùng 2 hashtag thương hiệu (#10XBusiness, #hoangmanhcuongtopmax), thiếu 2–3 hashtag ngách (ví dụ #videoai #hoathinhnguoique #claudecode) so với mức tối ưu 4–5 hashtag của [R-08].
  - Thiếu CTA bình luận/lưu rõ ràng ở cuối Slide 6 và bỏ ngỏ 0/6 phản hồi cho các bình luận 'Quan tâm' trong 24h đầu (lệch [R-09]).
