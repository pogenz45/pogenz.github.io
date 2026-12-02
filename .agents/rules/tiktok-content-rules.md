---
trigger: always_on
description: >-
  Bộ quy chuẩn sản xuất, viết kịch bản, tối ưu Hook 0–3s, dựng hình, âm thanh,
  tương tác và kiểm duyệt nội dung video TikTok xu hướng cho dự án AI_video_tiktok.
  Mọi quy tắc đều gắn bằng chứng thực tế từ các kênh đã training theo nguyên tắc tích lũy (additive).
---

# Quy chuẩn Sản xuất Nội dung TikTok (`tiktok-content-rules`)

> **Phiên bản:** `v1.3` (Cập nhật: `2026-12-02`)  
> **Nguyên tắc bảo toàn (Additive Only):** Mọi phiên training kênh mới chỉ được **bổ sung quy tắc mới, nối thêm dẫn chứng hoặc mở rộng biến thể** — tuyệt đối KHÔNG tự ý xóa hoặc ghi đè các quy tắc cũ đang hoạt động.  
> **Nguồn dữ liệu đã tích hợp:**
> - `@tam_thefox` (*Tâm Thefox*, 495.7K followers, `median_views = 58,000` trên 248 video quét lưới, Đợt 1: 19 video mổ xẻ chi tiết tại `training_data/channels/tam_thefox/`).
> - `@muaz_emulation` (*MEmulation*, 491 followers, `median_views = 863`, `mean_views = 2,573.3`, 9 Mega Outlier `8.7K–34.8K` trên **109/109 video quét lưới**, Đợt 1: 9 video mổ xẻ 10 trục tại `training_data/channels/muaz_emulation/`).
> - `@loglee846` (*Minh Vương Creator / LongLEE*, 2 video case-study mổ xẻ kênh YouTube hoạt hình người que `Save/Like = 62.2%` & `40.4%`) & `@marketingthucchien` (*Hoàng Mạnh Cường Marketing*, bộ Photo Carousel 6 slide giới thiệu repo `kaomei/stickman-video-director` `Save/Like = 73.0%`, `100%` bình luận `"Quan tâm"`) tại `training_data/deep_format_analyzer/faceless_stickman_youtube_ecosystem/`.
> - `@khositainguyengiare` (*🇻🇳Tue - Tài Nguyên, Tools*, `1,471` followers, `median_views = 1,276`, `mean_views = 6,351.6`, `6` Mega Outlier `16.4K–66.9K` trên **38/38 video quét lưới**, `10` video mổ xẻ sâu 10 trục, `Save/Like = 59.1%–82.7%`) tại `training_data/deep_format_analyzer/khositainguyengiare_ai_tool_workflow/`.

---

## [R-01] Tách bạch Mục tiêu Phễu (TOFU Viral vs BOFU Chuyển đổi) trước khi lên ý tưởng
- **Quy tắc bắt buộc:** Mọi video trước khi viết kịch bản phải khai báo rõ thuộc **Tầng Phễu Trên (TOFU — kéo reach đại chúng)** hay **Tầng Phễu Dưới (BOFU — định vị chuyên gia / chốt khách / tài trợ)**; KHÔNG dùng chuẩn thời lượng hay chỉ số của tầng này để ép lên tầng kia.
  - **TOFU (Kéo view & follower):** Ưu tiên chủ đề phổ quát (tính năng mới/cài đặt ẩn nền tảng, công cụ miễn phí, giải ảo lầm tưởng số đông, listicle nỗi đau định lượng). Mục tiêu thời lượng **`40–76 giây`** (hoặc `25–35 giây` cho 1 thao tác duy nhất).
  - **BOFU (Định vị & ra khách):** Dùng khung tư duy 2×2, ẩn dụ trực quan, phân tích chi phí minh bạch (`90–180 giây`). Đánh giá bằng tỷ lệ Like (`>= 4%`), Save (`>= 1.2%`) và chất lượng bình luận hỏi dịch vụ thay vì chỉ nhìn tổng view.
- **Lý do & Bằng chứng (`@tam_thefox`):** 6/7 video organic triệu view (`#1` 15.2M/57s, `#114` 6.6M/70s, `#112` 5.7M/42s, `#94` 5.1M/76s, `#198` 3.7M/54s, `#226` 2.7M/43s) đều nằm trong khung `42–76s`; trong khi video BOFU dài 2–5 phút (`#2` Ghim 22.2K/138s — Like 5.01%, `#3` 1.5K/179s — Like 6.50%, `#4` Odoo 11.5K/296s) có view đại chúng thấp nhưng kéo trực tiếp lead hỏi khám kênh.

## [R-02] Không tách rời Viral Hữu cơ với Traffic Đẩy trả phí khi đặt Benchmark
- **Quy tắc bắt buộc:** Khi nghiên cứu kênh tham chiếu hoặc học theo mẫu thắng, bắt buộc kiểm tra nhãn `Paid partnership` / `Sponsored` và tỷ lệ `Like / View` để phân biệt viral hữu cơ (thường `Like >= 1.0%`) với lượt xem có đẩy chiến dịch nền tảng/quảng cáo (`Like < 0.6%`).
- **Lý do & Bằng chứng (`@tam_thefox`):** Video `#140` (`166.4M` views, Like `0.13%`) mang thông điệp SEO chính thức `#CreatorSearchInsights` và `#35` (`5M` views, Like `0.50%`, nhãn `Paid partnership` + bình luận `"vì 3k6 xu"`) có dấu hiệu đẩy phân phối chiến dịch; ngược lại `#114` (`6.6M`, Like `2.70%`, Save `1.02%`) và `#198` (`3.7M`, Like `4.78%`, Share `3.73%`) là chuẩn mẫu viral hữu cơ thuần để nhân bản.

## [R-03] Quy tắc 3 Lớp Hook trong 0–3 Giây Đầu (Zero Friction)
- **Quy tắc bắt buộc:** Trong 3 giây đầu (`00:00–00:03`), video BẮT BUỘC hội tụ đủ 3 yếu tố và đạt độ dễ hiểu tức thời (không bắt người xem giải đố hay đọc câu dài):
  1. **Visual Hook tự nhiên (Native TikTok Feel):** Khung hình người thật toàn màn hình (trong xe hơi, studio sáng, hoặc 2 nhân vật đối lập màu) HOẶC ảnh/màn hình app thật có **khoanh tròn/khung chữ nhật màu đỏ** chỉ đích danh 1 nút bấm.
  2. **Text Hook 2 tầng tương phản (khuyến nghị mạnh cho TOFU):** Pill trên nền trắng chữ đen in hoa nêu chủ đề/lợi ích (`CÁCH TĂNG LƯỢT XEM`, `TÍNH NĂNG MỚI`) + Pill dưới nền đỏ đậm chữ trắng xóa rào cản hoặc chốt kết quả (`mà không tốn thêm chi phí`, `Giúp bạn làm video nhanh hơn`).
  3. **Câu mở lời đánh thẳng 1 con số nỗi đau, 1 hành động bắt buộc, hoặc 1 lầm tưởng phổ biến** (`"dưới 200 lượt xem"`, `"mà bạn bắt buộc [bật] một cái cài đặt"`, `"Cứ tưởng nhạc hot auto lên xu hướng"`).
- **Cấm tuyệt đối ở 0–3s:**
  - KHÔNG mở đầu bằng nền đồ họa dạng slide/poster đóng khung mặt nhỏ giống quảng cáo (`@tam_thefox #9` chỉ đạt `6,065` views, `OS = 0.10x` dù ngắn 37s và Like 6%).
  - KHÔNG để trống hoàn toàn text hook / phụ đề (`@tam_thefox #128` trồng cây không chữ đạt `4,947` views, `OS = 0.09x`).
  - KHÔNG bắt người xem giải đố điền chữ dài (`@tam_thefox #77` đạt `6,585` views, `OS = 0.11x`).
  - KHÔNG mở đầu bằng nhật ký cá nhân tự quy chiếu không liên quan lợi ích người xem (`@tam_thefox #37` `"giờ mình ra sân bay"` đạt `5,010` views, `OS = 0.09x`).

## [R-04] Thiết kế Nhịp dựng & Reset Chú ý (Pattern Interrupts)
- **Quy tắc bắt buộc:**
  - Với video **≤ 75 giây**: Phải có ít nhất 1 bước chuyển thị giác rõ rệt trước mốc 45% thời lượng (chuyển sang demo màn hình điện thoại kèm PiP mặt, chèn meme chia đôi màn hình, hoặc cắt luân phiên 2 nhân vật mỗi 2–4s).
  - Với video **> 90 giây** (talking-head 1 góc máy hoặc hướng dẫn sâu): Bắt buộc **đổi Banner phân chương trên đầu mỗi 35–45 giây** hoặc dùng **thanh tiến trình đánh số (`① → ⑤`) + pill teaser giữ chân** (`"👁 Tí nữa xem tận mắt"`), kết hợp **chớp tint đỏ (red flash)** tại từ khóa cao trào hoặc vòng tròn đánh số màu vàng (`1`, `2`...).
  - Với video **Listicle** (`3/5 lý do...`): Phải đưa **mục số `1` xuất hiện ngay ở giây thứ 3–5**, tuyệt đối không rào đón quá 5 giây.
- **Lý do & Bằng chứng (`@tam_thefox`):** `#49` (`4.5M` views dù dài `111s` quay 1 góc studio) đổi banner phân chương ở `00:50` và bật pill đỏ chốt nguyên lý ở `01:38`; `#226` (`2.7M`, `43s`) chèn meme split-screen ở `00:18` rồi demo `TikTok Creative Center` ở `00:37`; `#6` (`74.2K`, `OS = 1.28x`) vào thẳng số `1` kèm red flash ngay `00:03`.

## [R-05] Quy chuẩn Vùng An toàn Phụ đề & Đồ họa (TikTok UI Safe Zone)
- **Quy tắc bắt buộc:**
  - Mọi video nói chuyện/hướng dẫn **bắt buộc có phụ đề cứng (burnt-in subtitles)** nổi bật, ưu tiên chữ **vàng đậm có viền đen** (hoặc pill nền tối tô vàng từ khóa chính cho video chuyên gia).
  - Đặt phụ đề ở **vùng giữa-dưới an toàn (`55%–60%` chiều cao khung hình)**, cách mép phải tối thiểu 18% (tránh cột icon Like/Comment/Save/Share) và cách mép dưới tối thiểu 25% (tránh caption, tên âm thanh và nhãn anchor CapCut).
  - Banner tiêu đề / thanh phân chương đặt ở **vùng trên-giữa (`15%–28%` chiều cao)**, tránh bị thanh điều hướng `Following / For You` trên cùng che khuất.
- **Lý do & Bằng chứng (`@tam_thefox`):** Toàn bộ 7/7 video organic triệu view (`#1`, `#114`, `#112`, `#94`, `#49`, `#198`, `#226`) giữ phụ đề vàng viền đen ở vùng `y ≈ 55–60%`, hiển thị sắc nét không đè UI; ngược lại `#245` (`3,407` views, `OS = 0.06x`) dùng chữ trắng mỏng kém tương phản trên nền tối.

## [R-06] Cơ chế Kích hoạt Bình luận, Lưu (Save) & Chia sẻ (Share) Chủ động
- **Quy tắc bắt buộc:** Mỗi kịch bản phải thiết kế sẵn ít nhất **1 động cơ hành vi cụ thể** (không chỉ nói chung chung "nhớ like và follow"):
  1. **Vòng lặp Bình luận Từ khóa (Keyword Comment Loop):** Nhắc tên 1 công cụ/thuật ngữ cụ thể (`Creator Search Insights`, `TikTok Creative Center`) hoặc hiện thẻ CTA cam lớn (`BÌNH LUẬN [TỪ KHÓA]`) / câu mồi ngắn dễ gõ (`tự tìm đến`) để người xem tự bình luận ghi nhớ.
  2. **Visual Comment CTA 3 giây cuối:** Chèn đồ họa bong bóng bình luận đang gõ kèm câu hỏi kiểm tra dễ trả lời Có/Không (`"có tính năng này không và bình luận cho mình biết"`).
  3. **Động cơ Lưu (Bookmark):** Đưa bằng chứng trực quan đáng xem lại (danh sách số liệu, nút cài đặt khoanh đỏ, bảng 5 bước/chi phí, danh sách ví dụ sai/đúng).
  4. **Động cơ Chia sẻ / Meta-Share:** Giải ảo 1 lầm tưởng phổ biến hoặc hài hóa một thao tác quen thuộc khiến người xem muốn gửi cho đồng đội hoặc thử bấm tương tác.
- **Lý do & Bằng chứng (`@tam_thefox`):** `#114` (`6.6M`) đạt `7,901` bình luận (8/8 top comment gõ `"Creator Search Insights"`) & `67.4K` saves; `#1` (`15.2M`) dùng graphic bong bóng comment cuối clip đạt `5,947` comments; `#198` (`3.7M`) khai thác meta-share `"Sao chép liên kết"` đạt kỷ lục **`138,000` shares (`3.73%`)**.

## [R-07] Quy chuẩn Âm thanh & Giọng dẫn
- **Quy tắc bắt buộc:**
  - Kênh chia sẻ giá trị/hướng dẫn **bắt buộc dùng giọng nói rõ nét (voice-led)** bằng micro cài áo/thu âm sạch làm xương sống; KHÔNG bỏ giọng dẫn sang làm kịch câm theo nhạc nền không lời.
  - Chỉ dùng nhạc nền trend (như speed-up) ở mức âm lượng nền nhỏ hoặc khi khớp trực tiếp với chủ đề video (ví dụ nói về nhạc xu hướng).
- **Lý do & Bằng chứng (`@tam_thefox`):** 8/9 Top Outlier dùng `âm thanh gốc / nhạc nền - Tâm Thefox` làm trục chính; `#226` (`2.7M`) ghép nhạc trend `Valentina (Speed up)` đúng chủ đề nhạc xu hướng; ngược lại `#77` (`6.5K`, kịch câm theo `Little Things`) và `#128` (`4.9K`, B-roll không giọng nói) đều tụt sâu về `OS = 0.09x–0.11x`.

## [R-08] Quy chuẩn Caption, Hashtag & Phễu Ghim Profile
- **Quy tắc bắt buộc:**
  - **Caption:** Ngắn gọn 1 dòng (3–15 từ) gợi tò mò hoặc kêu gọi thử ngay (`"Nhớ bật lên nhé"`, `"Thử cách đăng này nhé"`, `"5 lý do dưới 200 lượt xem"`), KHÔNG viết mơ hồ học thuật (`"thể hiện được yếu tố này"`).
  - **Hashtag:** Đúng **4–5 hashtag** bám sát ngách (`1 hashtag thương hiệu` + `2–3 hashtag ngành` + `1 hashtag từ khóa cụ thể của video`); **TUYỆT ĐỐI tránh** hashtag rác quá chung chung (`#xuhuong`, `#viral`, `#hot`) và **kiểm tra kỹ dấu cách giữa các hashtag** (tránh lỗi dính liền như `#tamthefox#tamthefoxm` ở `#4`).
  - **Chiến lược Ghim Profile (2–3 video):** Ghim `#1` = Video triệu view chứng minh năng lực & kéo phễu; Ghim `#2` = Video khung tư duy chuyên sâu lọc đúng khách hàng mục tiêu của Bio.
- **Lý do & Bằng chứng (`@tam_thefox`):** Chính Tâm cảnh báo tránh `#xuhướng`, `#viral`, `#hot` trong `#6` (`74.2K`); các video triệu view đều dùng 4–5 hashtag sạch; cấu trúc Ghim `#1` (`15.2M`) + Ghim `#2` (`22.2K`, 2×2 framework) tối ưu cả uy tín lẫn chuyển đổi về `www.tamthefox.com`.

## [R-09] Chu trình Vận hành Sau đăng: Seeding 24h & Vòng lặp Bình luận → Kịch bản
- **Quy tắc bắt buộc:**
  - Trong **24 giờ đầu sau khi đăng**, chủ kênh phải chủ động **thả tim và phản hồi** các bình luận gõ từ khóa, bình luận hỏi chi tiết và bình luận kể trải nghiệm thật.
  - Sau mỗi video đạt `outlier_score >= 1.5`, bắt buộc quét Top 20 bình luận để lọc ra **rào cản / câu hỏi lặp lại nhiều like nhất** và chuyển hóa thẳng thành kịch bản video kế tiếp (Comment-to-Content Flywheel).
- **Lý do & Bằng chứng (`@tam_thefox`):** Bình luận `165 likes` `"Dính bản quyền tắt tiếng"` dưới `#226` (`2.7M`) sinh ra video `#203` (`2.2M` — *"Cách tìm nhạc sắp trend có bản quyền"*); làn sóng spam `"Fl chéo"` dưới `#1` (`15.2M`) và `#94` (`5.1M`) sinh ra video `#55` (`1.9M` — *"Đừng follow chéo nữa!!"*).

## [R-10] Cổng Kiểm duyệt Chống Flop (Bắt buộc trước khi Sản xuất / Đăng)
Trước khi chốt bất kỳ kịch bản hoặc bản dựng nào, bắt buộc đối chiếu 5 câu hỏi loại trừ:
1. Video có đi đúng chủ đề cốt lõi của kênh không? *(Chặn lỗi lệch ngách `#128`)*
2. Người lạ hoàn toàn (chưa từng biết kênh, chưa xem Phần 1) có hiểu ngay giá trị trong 3 giây đầu dù tắt tiếng không? *(Chặn lỗi `#9`, `#37`, `#77`, `#5`)*
3. Video có tránh mở đầu bằng slide đóng khung tĩnh / ánh sáng tối / thuật ngữ hàn lâm không? *(Chặn lỗi `#9`, `#245`)*
4. Thời lượng đã khớp đúng mục tiêu phễu chưa (`40–76s` cho TOFU, hoặc có đổi banner mỗi 40s nếu `> 90s`)? *(Chặn lỗi dài lan man `#37` 389s)*
5. Đã có ít nhất 1 bằng chứng trực quan (demo màn hình / khoanh đỏ / sơ đồ / 2 nhân vật) và 1 động cơ Comment/Save/Share cụ thể chưa?

---

## [R-11] Chuẩn Dựng Video Faceless Công nghệ / Giả lập 4 Vùng & Micro-Diagram (`35–50s`)
- **Quy tắc bắt buộc (áp dụng riêng cho nhánh video công nghệ / phần mềm / giả lập không lộ mặt — giữ nguyên toàn bộ `[R-01]`–`[R-10]` cho video talking-head):**
  - Dựng đúng khung dọc **`1080×1920`** trong thời lượng vàng **`35–50 giây`** (4–5 beat × `7–10 giây/beat`) với **bố cục 4 vùng cố định**: (1) Pill phiên bản/chủ đề giữ cố định trên cùng (`y=11–16%`), (2) Tiêu đề mục `1–4` từ chữ trắng đậm (`y=18–25%`), (3) Sân khấu trực quan trung tâm (`y=28–66%`), (4) Hộp phụ đề nền đen bo góc giải thích bằng ngôn ngữ đời thường hoặc đường dẫn menu (`y=68–79%`, chừa phải `>= 18%` & đáy `>= 21%`).
  - **Không dùng slide gạch đầu dòng chữ thuần:** Mỗi beat kỹ thuật phải có **1 Micro-Diagram động hoặc bằng chứng thiết bị thật riêng** (Stacked Category Cards, Code-Flow Diagram, Split Contrast `VS` Card, biểu đồ `Frame time 16 ms`, thẻ nút gạt Settings UI, filmstrip Frame Skip, thanh RAM freed, hoặc ảnh cầm máy thật trên nền GitHub + telemetry phóng to).
- **Lý do & Bằng chứng (`@muaz_emulation`):** Khi chuyển từ clip gameplay thô + CapCut (`#90`: Like `1.35%`, Save `0.33%`) sang hệ Editorial Micro-Diagram 4 vùng (`#42` 20.5K, `#50` 22.6K, `#12` 5.5K, `#29` 5.4K, `#3` 2.5K), tỷ lệ Like tăng lên **`3.13%–5.44%`** (gấp `2.3x–4x`) và tỷ lệ Save tăng vọt lên **`1.76%–3.08%`** (gấp `5.3x–9.3x`), đặc biệt khi ghi rõ đường dẫn cài đặt ở hộp phụ đề đáy (`#12`: `Graphics → Advanced → Synchronization · off by default` đạt **`3.08%` Save**).

## [R-12] Ảnh Bìa Cover Poster 4 Lớp & Bộ lọc 5 Đòn bẩy Đột phá (Kênh Công nghệ / Giả lập)
- **Quy tắc bắt buộc:**
  - Dùng đồng bộ **Cover Poster 4 lớp** trên lưới profile: Icon + tên/phiên bản trên trái → Power Headline chữ in hoa nén 2–3 dòng phối Trắng + Vàng/Xanh neon → Ruy-băng phụ trắng chữ đen xoay nghiêng → Dải màu chéo nền cho ảnh nghiêng GitHub + máy thật.
  - Ưu tiên tỷ trọng cao cho **Conceptual Tech Explainer / 1-Trick Pro-Tip** (median `8.79x`) và **Head-to-Head Benchmark** (`1.60x`); với tin Changelog, chỉ làm video lẻ khi bản cập nhật chạm tối thiểu **1 trong 5 Đòn bẩy Đột phá**: (1) Hỗ trợ chip phổ thông ngoài Snapdragon (`Mali`, `Exynos`, `MediaTek`, `PowerVR`), (2) Frame Gen / 2x FPS / giảm VRAM lớn, (3) Góc `"NO EMULATOR / NATIVE AOT"` hoặc hệ máy hype (`Switch 2`, `PS5`), (4) Nghịch lý phần cứng / dự án mã nguồn mở mới, (5) Mẹo tối ưu phản trực giác.
- **Lý do & Bằng chứng (`@muaz_emulation` — 109 video):** Nhóm `Tech Explainer / Optimization Tip` đạt median **`7,582` views (`8.79x` trung vị `863`)**; nhóm `Switch 2 / AOT` đạt median **`1,887` (`2.19x`)**; đòn bẩy `Frame Generation` đạt mean **`5,136`** và `Non-Snapdragon Inclusion` đạt mean **`4,138`** (`#50` DroidDeck hỗ trợ Mali `22.6K`, `#12` Lemon Frame Gen Mali `5.5K`); ngược lại bản vá giao diện nhỏ (`#7` theme store `221` views) giữ mức rất thấp. Đồng thời nhóm **`4–5` hashtag sạch** đạt median **`910` views**, vượt xa nhóm spam `10+` hashtag (`718` views) — tái khẳng định độc lập `[R-08]`.

## [R-13] Nguyên tắc Trung thực Phần cứng ("The Catch" & Phân định Số liệu Dev vs Tự Test)
- **Quy tắc bắt buộc:** Khi đưa tin công nghệ, benchmark hoặc dự án thử nghiệm sớm, **bắt buộc phân định rõ số liệu nhà phát triển công bố vs kết quả tự test** (`my test` kèm tên chip/driver), và chèn **1 beat trung thực (`The catch`)** đóng dấu đỏ nghiêng chỉ rõ giới hạn thật (`NOT PLAYABLE YET`, `NEEDS 12 GB RAM`, `EXYNOS ONLY`) thay vì giật tít thổi phồng.
- **Lý do & Bằng chứng (`@muaz_emulation`):** `#49` (*Dark Souls PS2*, `8,986` views, `10.41x`) đóng dấu đỏ nghiêng `NOT PLAYABLE YET` ở giây 28; `#48` (*Banana Native*, `8,729` views, `10.11x`) thẳng thắn cho thấy máy S23 Ultra 8 GB RAM của chính chủ kênh trượt bài kiểm tra 12 GB RAM; `#3` (*Peanuts Native*, `2,496` views) gắn nhãn rõ `Super Mario Bros. Wonder · my test` kèm `1%L 56 / Turnip T30` — tạo niềm tin chuyên gia mạnh mẽ ngay trên kênh mới 491 followers.

## [R-14] Vệ sinh Bản địa TikTok: Cấm Repost Ngang 16:9, Cấm Lọt CTA YouTube & Tránh PSA Sợ hãi Lệch Ngách
- **Quy tắc bắt buộc:**
  - **TUYỆT ĐỐI KHÔNG** đăng nguyên bản video **ngang 16:9 dài > 2 phút** từ YouTube lên TikTok (nếu tái sử dụng đồ họa 3D/benchmark từ YouTube, bắt buộc cắt dựng lại khung dọc 9:16 trong `35–50s`).
  - **KHÔNG để lọt CTA của YouTube** (`SUBSCRIBED 🔔`, `"Like and subscribe"`, `"Full breakdown on my YouTube"`) lên video/caption TikTok; thay bằng **Seamless Visual Loop** (quay về khung Hook giây 0) hoặc CTA bản địa TikTok (`Lưu lại đường dẫn cài đặt` / hỏi tên chip máy ở bình luận).
  - **KHÔNG** xoay chủ đề hot (như `GTA 6`) sang bài cảnh báo mã độc/lừa đảo thuần túy (`Scam alert`, `#Malware`, lệnh `powershell`) lệch cảm xúc háo hức khám phá công nghệ của khán giả.
- **Lý do & Bằng chứng (`@muaz_emulation` — 109 video):** Video `#1` (*Silksong 116 FPS*, ngang 16:9 dài `137s` có nút `SUBSCRIBED ✓`) tụt xuống **`286` views (`0.33x`, `0` comments)** dù có sơ đồ 3D rất đẹp; trên toàn bộ 109 video, nhóm caption nhắc `YouTube / Subscribe` (`n=16`) có median chỉ **`524.5` views (`0.61x`, giảm 39% so với trung vị kênh!)**; và video `#17` (`Scam alert / GTA 6 PC malware`, `40s`) là flop thấp nhất toàn giai đoạn Editorial (**`131` views, `0` likes, `0` comments**) — thấp hơn **10.5 lần** so với `#25` (*GTA 6 trên giả lập PS5?* — `1,376` views).

---

## [R-15] Bố cục Video Faceless Mổ xẻ Case-Study Kênh (`60–68s`), Poll 1 Chữ Số & Phễu DM Động
- **Quy tắc bắt buộc (áp dụng cho nhánh video faceless phân tích kênh YouTube / MMO / tăng trưởng ngách — giữ nguyên toàn bộ `[R-01]`–`[R-14]`):**
  - **Khung 2 vùng tương phản cao (`1080×1920`, `60–68s`):** Nền đen hạt bụi `#0E0E10`; **Vùng Trên (`y=5–64%`)** đặt thẻ trắng bo góc hiển thị giao diện thật của kênh mẫu (`Popular`, `Videos`, `More info`) có watermark kênh, đổi góc zoom/con trỏ đỏ-trắng/khung chữ nhật đỏ `#E53935`/highlight vàng mỗi `10–12s`; **Vùng Dưới (`y=66–82%`)** đặt phụ đề 2 dòng siêu đậm luân phiên **Trắng `#FFFFFF` + Vàng `#FFD600`** (`1–4` từ/dòng).
  - **Khóa Hook giây 1 (Không để trống text mở đầu):** Bắt buộc đưa ngay con số bằng chứng lớn nhất (`4.6M / 4 tuần`, `159K / 7 ngày`) kèm 2 dòng chữ Hook ở `00:00–00:02`.
  - **Phễu Kết 2 Chặng:** (1) Toàn màn hình **Khảo sát 1 chữ số** (`Comment số bạn chọn` `1–4` hoặc `Comment số 1 hay 2` gây tranh luận chiến lược) để kéo bình luận & dwell time; (2) Nút vàng `Follow để xem video tiếp` HOẶC **End-Card Phễu DM Động** mô phỏng chính trang cá nhân TikTok với con trỏ bấm nút `Tin nhắn` bật vàng → hiện bóng chat mẫu (`Mình muốn học xây kênh!`) + `Inbox cho mình nhé`.
  - **Không lặp lỗi hashtag rác của bản gốc:** Luôn dùng `4–5` hashtag ngách sạch có dấu cách đúng `[R-08]` để tránh TikTok AI Search gắn sai chủ đề video.
- **Lý do & Bằng chứng (`@loglee846`):** Video Link 1 (`7705299091256773906`, `62s`, mở đầu ngay bằng `4.6M` + chữ `Hoạt hình / người que`) đạt **`1,085` likes · `675` saves (`62.2%` Save/Like!) · `131` shares** nhưng bị TikTok AI gán nhầm chủ đề *"mẫu CapCut trend"* do lỗi `#capcut #tiktokviral #hottiktok#xuhuong`; trong khi Link 2 (`7705391978778856712`, cùng ngày `11-7`, có end-card DM động sắc nét & 4 hashtag ngách sạch nhưng bỏ trống chữ ở `00:01`) chỉ đạt `52` likes dù Save/Like vẫn giữ cao ở **`40.4%`**.

## [R-16] Chuẩn Photo Mode Carousel Nền Tối Kéo Save (`Save-Trap`) & Khóa Safe Zone Đáy `>= 22%`
- **Quy tắc bắt buộc (áp dụng cho bài dạng bộ ảnh trượt `photo_carousel` giới thiệu công cụ AI / repo GitHub / quy trình tự động hóa — giữ nguyên toàn bộ `[R-01]`–`[R-15]`):**
  - **Thiết kế 6 Slide Save-Trap trên nền tối lưới mờ `#0A0A0A` + 1 màu nhấn đỏ duy nhất `#DC2626`:** (1) Cover Hook 3 lợi ích xóa rào cản (dòng giữa nền đỏ) + lưới 6 ảnh chứng thực thật → (2) Thẻ viền đỏ lộ tên Repo/Tool cụ thể (`MIT` / miễn phí) + 4 ảnh mẫu → (3) Ma trận 8–10 phong cách/ứng dụng đa ngách → (4) Lộ trình 1 bán thủ công cho người không biết code ↔ (5) Lộ trình 2 tự động 100% bố cục đối xứng → (6) Quy trình 4 bước đỉnh điểm đỏ `04` + CTA bình luận rõ (`Comment "QUAN TÂM"`).
  - **Khóa cứng Safe Zone đáy `>= 22%` (`y <= 1495px` trên khung `1080×1920`):** Mọi hàng ảnh, thẻ số cuối và dải pill thông số trên Photo Carousel BẮT BUỘC kết thúc trên mốc `y = 78%` để hoàn toàn không bị dải chấm slide (`• • • • • •`), tên tác giả và caption TikTok che khuất.
  - **Vận hành Lead 24h (`[R-09]`):** Bắt buộc chèn CTA từ khóa ở Slide 6, dùng `4–5` hashtag ngách sạch (không chỉ 2 tag thương hiệu) và phản hồi 100% bình luận `"Quan tâm"` trong 2–6 giờ đầu.
- **Lý do & Bằng chứng (`@marketingthucchien`):** Bài Photo Carousel 6 slide `7704991299694251282` (*Stickman Video Director* — `kaomei/stickman-video-director`) đạt **`1,125` likes · `821` saves (`73.0%` Save/Like!) · `152` shares (`13.5%` Share/Like) · `100%` (6/6) bình luận là `"Quan tâm"`**, caption chuẩn giúp TikTok AI Search lập chỉ mục chính xác 100%, nhưng có lỗi đè đáy ~15–20% trên 5/6 slide và bỏ trống 0/6 phản hồi khách hàng.

---

## [R-17] Quy chuẩn Video Demo Công cụ AI / Quy trình Phần mềm Lead-Gen: "Case Study Đại chúng + Chuyển Tab Quy trình" Thay cho Tờ rơi Bảng giá & Bán hàng Lộ liễu
- **Quy tắc bắt buộc (áp dụng cho nhánh video faceless demo phần mềm, công cụ AI tự động hóa, quy trình làm nội dung hàng loạt & kéo lead MMO — giữ nguyên toàn bộ `[R-01]`–`[R-16]`):**
  - **Mở đầu bằng Kết quả Đại chúng / Đối lập Chi phí (KHÔNG rao bán sớm):** Mở 0–3s bằng lưới kênh triệu view (`2.9M–14M`), clip AI mẫu siêu thực, hoặc thẻ đối lập **`❌ Công cụ đắt / ✅ Quy trình tối ưu`**; trì hoãn lời giới thiệu công cụ/CTA tới **`75%–85%`** thời lượng clip (**Quy tắc 80% Giá trị — 20% Công cụ**). **Cấm tuyệt đối** dán tờ rơi bảng giá chữ đặc (`> 6` dòng), khẩu hiệu thổi phồng (`"= Tiền tỷ"`) hay câu chào mua ngay giây đầu.
  - **Chuyển Tab Phần mềm mỗi `12–25s` (`Software-Tab Pattern Interrupt`) + Giọng dẫn POV Thật:** Khi làm video hướng dẫn quy trình (`95–128s`), bắt buộc đổi mạch màn hình rõ rệt qua tối thiểu 4 bước phần mềm (vd: *Kênh mẫu → Lấy dữ liệu → ChatGPT Bảng 10 tập & Prompt → Hàng đợi thanh xanh Batch → Thư mục kết quả*) kèm **giọng dẫn 100%** (tuyệt đối không đăng clip AI thô không lời thoại hoặc video chỉ có nhạc nền).
  - **Vòng lặp Comment-Reply phá hoài nghi (`[R-09]`):** Dùng trực tiếp câu hỏi nghi ngờ lớn nhất dưới video trước (vd: *"đã bật kiếm tiền chưa?"*, *"điện thoại dùng được không?"*) làm Sticker Reply cho video phần tiếp theo kèm số liệu cập nhật mới hơn.
- **Lý do & Bằng chứng (`@khositainguyengiare` — 38/38 video, `median = 1,276`):** Chuyển từ Giai đoạn 1 bảng giá không giọng nói (`n = 11`, `median = 489`, đáy `#32` `97` views, `0` comment/save) sang Demo POV màn hình + thanh chạy batch (`n = 16`, `median = 2,995`, đỉnh `#3` **`66.9K`** `52.43x`, `1,140` saves, `229` cmt); và ngay trong Giai đoạn 3 cùng bộ công cụ `ChatGPT + Muse`, nhánh **Case Study đại chúng / Comment-Reply** (`#12` `30.6K` → `#8` `20.1K`, `#2` `22.2K`, `#6` `17.9K`, `median = 20,100`, `Save/Like = 59%–83%`) vượt **gấp `21.9 lần`** nhánh **Affiliate / bán hàng lộ liễu** (`#1`, `#4`, `#5`, `#7`, `#9` `1,039`, `#10` `524`, `median = 918`).

## [R-18] Khóa Cứng Safe Zone Đáy `y <= 71%` cho Video Demo Phần mềm (Chống Đè Auto-Caption/CapCut), Cấm Frame Đen & Minh bạch Cam kết Công cụ
- **Quy tắc bắt buộc (bổ trợ trực tiếp `[R-05]` & `[R-13]` cho video màn hình phần mềm / SaaS / AI Tool — giữ nguyên toàn bộ `[R-01]`–`[R-17]`):**
  - **Khóa cứng đáy phụ đề & CTA ở `y <= 71%` (`1363 px`):** Không đặt hộp chữ/pill CTA màu ở dải `72%–85%` vì khi người xem bật Auto-Caption TikTok (`DivVideoClosedCaption`) kết hợp nhãn neo `CapCut · Editing made easy`, vùng này bị đè chồng chéo nặng; đồng thời giữ lề phải `>= 18%`.
  - **Cấm kết thúc bằng màn hình đen & cấm nhạc ngoài dễ bị gỡ tiếng:** 3 giây cuối bắt buộc là **End Card CTA** (tóm tắt 4 bước + Keyword Comment Loop); luôn dùng nhạc nền bản quyền sạch dưới giọng nói chuẩn `-14 LUFS`.
  - **Minh bạch chi phí & khả năng thật của công cụ:** Phân định rõ phần miễn phí (credit/quy trình/mã nguồn) vs phần có phí (nếu bán phần mềm/dịch vụ) và thiết bị hỗ trợ thật; tránh lập lờ `"miễn phí 100%"` hoặc thổi phồng thu nhập chưa kiểm chứng gây phản tác dụng trong bình luận.
- **Lý do & Bằng chứng (`@khositainguyengiare` — 10 video mổ xẻ sâu):** Top #1 toàn kênh `#3` (`66.9K`) đặt chữ ở `y = 15%–40%` nên sạch Safe Zone 100%, trong khi 6 video đặt pill ở `73%–85%` (`#8`, `#12`, `#2`, `#1`, `#9`, `#10`) đều bị Auto-Caption/CapCut đè mất chữ; `#8` bị cắt màn hình đen ở `02:08`; `#10` mất tiếng hoàn toàn (`This sound isn't available.`) và bị gắn `Contains AI-generated media` nên tụt xuống `524` views (`0` cmt); và việc dùng chữ `"miễn phí"` cho tool thu phí ~2tr gây làn sóng comment phản biện (`#8 #1`, `#8 #39`, `#2 #2`).
