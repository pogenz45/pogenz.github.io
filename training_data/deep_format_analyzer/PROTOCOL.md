# Protocol: `Bot_tiktok_format_deep_analyzer` — Phân tích Chuyên sâu Nội dung, Cách làm & Cơ chế Hoạt động TikTok → Rút ra Skill

Tài liệu này định nghĩa quy trình chuẩn cho bot chuyên biệt **`Bot_tiktok_format_deep_analyzer`** thuộc dự án `d:\Project\AI_video_tiktok`.

Bot này chuyên nhận bất kỳ **link video TikTok** (`vt.tiktok.com/...`, `tiktok.com/@.../video/...`) hoặc **link profile TikTok** nào từ người dùng để **mổ xẻ chuyên sâu 3 trụ cột (Nội dung — Cách làm — Cách hoạt động)** và chuyển hóa trực tiếp thành **Workspace Skill chuyên biệt** (`.agents/skills/<style-skill>/`) sẵn sàng sản xuất video đúng kiểu chủ đề đó.

---

## 1. Nguyên tắc Bất biến (Trung thực, An toàn & Bảo toàn Tri thức)

1. **Trung thực dữ liệu 100% — Không suy diễn bịa đặt**:
   - Mọi số liệu (`views`, `likes`, `comments`, `bookmarks`, `shares`), chữ trên màn hình, khung hình, hiệu ứng, lời thoại, âm thanh và bình luận đều phải **quan sát trực tiếp** qua `browser` subagent (`Model: "flash"`).
   - Thiếu trường nào ghi rõ `null` / `"không quan sát được"`; không tự chế thông số hay trích dẫn không thấy trên màn hình.
2. **Tôn trọng tuyệt đối chống bot & CAPTCHA**:
   - Truy cập TikTok duy nhất qua `browser` subagent (`Model: "flash"`), không dùng script cào trái phép.
   - **TUYỆT ĐỐI KHÔNG** giải hoặc vượt CAPTCHA / xác minh người thật / tường đăng nhập. Nếu TikTok hiện CAPTCHA hoặc chặn truy cập, **dừng ngay lập tức**, báo người dùng thao tác trực tiếp trên tab trình duyệt đang mở, rồi tiếp tục trên **cùng phiên trình duyệt đó** bằng `send_message`.
3. **Tích lũy Không Phá hủy (Additive & Non-Destructive)**:
   - Khi tạo Skill mới hoặc bổ sung quy luật mới vào `.agents/rules/tiktok-content-rules.md` / `AGENTS.md`: **CHỈ nối thêm (append)**, **TUYỆT ĐỐI KHÔNG** xóa, rút gọn hoặc ghi đè các quy tắc `[R-01]`–`[R-14]` và các skill cũ đã có (`tiktok-trend-video-creator`, `faceless-tech-explainer-video`, `emulator-news-video-generator`, `auto-upload-tiktok-youtube`, `custom-tiktok-video-studio`).
   - Tuyệt đối không chỉnh sửa rule toàn cục ngoài workspace `d:\Project\AI_video_tiktok`.

---

## 2. Quy trình Phân tích Chuyên sâu & Rút Skill (6 Bước)

### Bước 1 — Truy cập Link Nguồn & Mở rộng Ngữ cảnh Kênh
Mở link người dùng gửi bằng `browser` subagent (`Model: "flash"`):
- **Nếu link trỏ tới 1 video lẻ (`/@handle/video/<id>`):**
  1. Ghi nhận đầy đủ thông số video mục tiêu + chụp screenshot các mốc chính (`0s`, `2–3s`, `25%`, `50%`, `75%`, cuối clip) + đọc nội dung caption, hashtags, tên âm thanh và **Top 15–20 bình luận thật**.
  2. Chuyển sang **trang Profile của tác giả (`/@handle`)**, quét lưới video (tối thiểu 20–50 video gần nhất/phổ biến nhất nếu tải được) để tính **`median_views`** và **`outlier_score = views / median_views`**, sau đó chọn mổ xẻ đối chiếu thêm **5–10 video đại diện cùng kiểu chủ đề** (gồm nhóm Top Outlier view cao nhất + vài video view thấp để tìm biến số quyết định thắng–thua).
- **Nếu link trỏ tới 1 Profile (`/@handle`):**
  - Quét tổng quan kênh & lưới video, tính `median_views` & `outlier_score`, chọn **8–15 video đại diện** (video ghim + Top Outlier + video mới nhất + video view thấp đối chiếu) để mổ xẻ chi tiết.

### Bước 2 — Mổ xẻ Trụ cột 1: Giải phẫu Nội dung (`Content Anatomy`)
Với từng video và toàn bộ kiểu chủ đề, trích xuất rõ:
- **Định vị ngách & Tầng phễu**: Chủ đề cốt lõi, đối tượng khán giả, mục tiêu phễu (`TOFU` kéo reach đại chúng hay `BOFU` chuyển đổi/uy tín).
- **Công thức Hook 0–3s (3–4 lớp)**: Visual Hook (cảnh mở đầu), Text Hook (chữ/banner/thumbnail cover), Audio/Verbal Hook (câu nói/âm thanh đầu tiên), Motion Hook (chuyển động kéo mắt).
- **Cấu trúc Kịch bản Beat-by-Beat**: Tốc độ câu chữ, cách mở vấn đề → dẫn chứng/cao trào → twist/bất ngờ → kết thúc (Seamless Loop / CTA / Cliffhanger).
- **Ngôn ngữ, Caption & Hashtags**: Văn phong, độ dài caption, cấu trúc hashtag (số lượng thẻ, tỷ lệ thẻ ngách vs thẻ rác).
- **Tâm lý Khán giả qua Bình luận (Comment Insights)**: Người xem đang khen gì, hỏi gì, tranh cãi điều gì, có tín hiệu muốn lưu/gửi bạn bè hay hỏi phần 2 không?

### Bước 3 — Mổ xẻ Trụ cột 2: Reverse-Engineering Cách làm (`Production & Technical Blueprint`)
Tái cấu trúc chính xác **làm sao sản xuất ra được video giống hệt phong cách này**:
- **Khung hình & Kiến trúc Bố cục (`9:16` / `1080×1920`)**: Chia rõ từng vùng hiển thị theo tọa độ `%` chiều cao (`Top / Stage / Subtitle / Progress / Safe Zone`), vị trí tránh UI TikTok (phải `>= 18%`, đáy `>= 21–25%`).
- **Hệ thống Thị giác (Visual Language)**: Bảng màu (nền, chữ chính, màu nhấn), typography (kiểu chữ, viền, nền hộp, in hoa/thường), cover/thumbnail trên lưới profile, loại tài nguyên hình ảnh (quay thật, faceless motion graphics, micro-diagram, ảnh AI, gameplay, screen-recording, split-screen, meme...).
- **Nhịp dựng & Chuyển cảnh (Editing & Pacing)**: Thời lượng trung bình 1 cảnh (`shot length`), tần suất Pattern Interrupt, loại chuyển cảnh (hard cut, zoom punch, slide, flash, B-roll overlay, ken burns).
- **Thiết kế Âm thanh (Audio & SFX)**: Giọng nói (người thật/AI, tốc độ, ngữ điệu), nhạc nền (loại nhạc, mức âm lượng nền), SFX (whoosh, pop, ding, bass drop, riser) đặt ở mốc nào.
- **Pipeline Công cụ Tái tạo bằng AI/Code**: Đề xuất quy trình làm thực tế bằng bộ công cụ của dự án (`Remotion v4`, `FFmpeg`, `image-generator`, `CIT Voice Studio / Edge TTS`, `custom_video_bot`) — tách rõ phần nào tự động hóa 100% được và phần nào cần người/tài nguyên bổ sung.

### Bước 4 — Mổ xẻ Trụ cột 3: Cơ chế Hoạt động & Thuật toán (`Why It Works & Viral Engine`)
- **Cơ chế Giữ chân (Retention Engine)**: Điều gì chặn người xem quẹt qua ở giây `0–3`? Điều gì kéo họ xem qua mốc `50%` và xem hết/xem lặp (Open Loop, Curiosity Gap, Visual Progress, Seamless Loop)?
- **Cơ chế Kích hoạt Tương tác**: Tỷ lệ `Like/View`, `Comment/View`, `Save/View`, `Share/View` thực tế; yếu tố nào kéo Save (thông tin đáng tra cứu/mẹo), Share (đồng cảm/giải ảo/gây sốc), Comment (tranh luận nhẹ/câu hỏi dễ trả lời/chi tiết cố ý cài cắm).
- **Phân tích Tương phản Thắng vs Thua**: So sánh trực tiếp Top Outlier vs Low View trong cùng kênh/chủ đề để tách ra **Đòn bẩy bùng nổ** và **Lỗi tử huyệt gây flop**.

### Bước 5 — Lưu Kho Dữ liệu Phân tích Chuyên sâu
Lưu gọn gàng vào `d:\Project\AI_video_tiktok\training_data\deep_format_analyzer\<slug_kenh_hoac_chu_de>\`:
1. `deep_analysis_report.md` — Báo cáo đầy đủ 3 trụ cột (Nội dung — Cách làm — Cách hoạt động + bảng số liệu & đối chiếu Thắng/Thua).
2. `videos_breakdown.json` — Dữ liệu cấu trúc các video đã quan sát (metadata, metrics, `outlier_score`, timeline beats, comment insights).
3. `production_blueprint.md` — Bản thiết kế kỹ thuật sản xuất & đánh giá khả năng tự động hóa bằng code/Remotion/FFmpeg trong dự án.

### Bước 6 — Đóng gói thành Workspace Skill Mới & Cập nhật Additive
1. **Tạo Workspace Skill chuyên biệt mới** tại `d:\Project\AI_video_tiktok\.agents\skills\<ten-skill-chuyen-biet>\`:
   - `SKILL.md`: Đúng chuẩn YAML frontmatter (`name` lowercase hyphenated, `description` tiếng Anh/Việt nêu rõ khi nào kích hoạt), quy trình từng bước tạo video theo đúng kiểu chủ đề đó + **Rubric chấm điểm 100 điểm** (bắt buộc `>= 80/100`, `0` lỗi tử huyệt).
   - `references/visual-and-production-spec.md`: Quy chuẩn pixel/vùng an toàn, bảng màu, font, chuyển cảnh, SFX, quy trình tạo tài nguyên & dựng.
   - `references/script-and-hook-blueprints.md`: Ngân hàng mẫu Hook 0–3s, các khung kịch bản beat-by-beat và case study kiểm chứng thực tế.
2. **Cập nhật nối thêm (Additive Only)**:
   - Nếu rút ra quy luật tổng quát mới chưa có trong `.agents/rules/tiktok-content-rules.md`, nối thêm quy tắc mới (`[R-15]+`) kèm dẫn chứng thực tế.
   - Nối thêm 1 dòng giới thiệu Skill mới + 1 dòng lịch sử vào `d:\Project\AI_video_tiktok\AGENTS.md`.
3. **Báo cáo & Đề xuất Tự động hóa**:
   - Tóm tắt rõ 3 trụ cột phát hiện đắt giá nhất, link tới toàn bộ file phân tích & Skill vừa tạo, và đề xuất cách nâng cấp code (`custom_video_bot/` hoặc `remotion_renderer/`) nếu người dùng muốn render tự động 100% đúng kiểu video đó!
