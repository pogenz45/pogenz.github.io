# Báo cáo Phân tích Chuyên sâu 3 Trụ cột: Hệ sinh thái Nội dung Hoạt hình Người que AI & Xây kênh YouTube View Ngoại (@loglee846 & @marketingthucchien)

> **Mã case:** `faceless_stickman_youtube_ecosystem` · **Ngày phân tích:** `2026-12-02`  
> **Hệ sinh thái nội dung:** Faceless Stickman Animation, YouTube View Ngoại Case-Study Breakdown & Open-Source AI Video Agent Workflow  
> **Nguyên tắc trung thực:** Giữ nguyên views=null cho các bài TikTok desktop không hiển thị lượt xem; đánh giá hiệu suất bằng tỷ lệ Save/Like, Share/Like và phân loại ý định bình luận.

## 1. Bảng Tổng quan Số liệu Quan sát Trực tiếp

| # | Kênh | Loại | Thời lượng / Slide | Views | Likes | Saves (Bookmarks) | Save/Like | Shares | Comments | Archetype |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---|
| 1 | `@loglee846` (*Minh Vương Creator*) | `video` | 62s | `null` | `1,085` | `675` | `62.21%` | `131` | `18` | `faceless_youtube_case_study_video` |
| 2 | `@loglee846` (*Minh Vương Creator*) | `video` | ~66–68s (`null` chốt cuối) | `null` | `52` | `21` | `40.38%` | `4` | `5` | `faceless_youtube_case_study_video` |
| 3 | `@marketingthucchien` (*Hoàng Mạnh Cường Marketing*) | `photo_carousel` | 6 slides | `null` | `1,125` | `821` | `72.98%` | `152` | `6` | `dark_ai_tool_infographic_carousel` |

- **Tổng hợp toàn cụm (3 bài · 2 kênh · 2 định dạng):** `2,262` Likes · `1,517` Saves (**Save/Like bình quân gia quyền = `67.06%`**) · `287` Shares (`12.69%` Share/Like) · `17` bình luận gốc đã mổ xẻ.
- **Tâm lý bình luận (Comment Psychology):** **`58.8%`** là bình luận có ý định học/làm theo (`lead_learn`), tỷ lệ chủ kênh trả lời trực tiếp = `23.5%`, phân bổ ý định: `{'lead_learn': 10, 'saturation_concern': 2, 'tool_debate': 1, 'other': 1, 'praise': 2, 'strategy_question': 1}`.

## 2. Điểm Giao nhau Cốt lõi & Chiến lược Hệ sinh thái

- Cả 3 link thuộc cùng 1 hệ sinh thái đang bùng nổ tại Việt Nam: làm kênh YouTube/Shorts không lộ mặt dạng hoạt hình người que (Stickman / What If / Tiền sử) bằng AI — 2 bài của @loglee846 giải phẫu 'cách kênh khác kiếm triệu view' (Case-Study Video), còn bài 3 của @marketingthucchien giới thiệu 'công cụ mã nguồn mở làm ra chính dạng video đó' (Dark-Mode Infographic Carousel).
- Cả 2 định dạng đều đạt tỷ lệ Lưu/Thích (Save-to-Like) cực cao — 62.2% (Link 1), 40.4% (Link 2) và 73.0% (Link 3) — vượt xa bài giải trí thông thường vì người xem lưu lại làm tài liệu tham khảo (công thức ngách, tên kênh mẫu, tên repo GitHub) để về tự triển khai.
- Nhu cầu chuyển đổi sang học/nhận hướng dẫn áp đảo trong bình luận: 100% bình luận Link 3 là 'Quan tâm / em quan tâm', còn Link 1 tràn ngập 'em muốn học làm ạ', 'Dạy mình với ạ', 'Bạn có tool hay hướng dẫn mình làm dạng này với nha'.
- Phát hiện 2 lỗi thực tế trên bài mẫu gốc cần sửa triệt để khi đóng gói Skill: (1) Link 1 vi phạm [R-08] khi dán liền hashtag '#hottiktok#xuhuong' và dùng nhóm tag rác (#tiktokviral, #hottiktok, #xuhuong) khiến TikTok AI gán nhầm chủ đề thành 'mẫu CapCut trend'; (2) Link 3 vi phạm [R-05] Safe Zone khi để phần đáy ~15–20% của Slide 1, 3, 4, 5, 6 bị chồng lên tên tác giả và chấm trượt carousel.

## 3. Phân tích Chuyên sâu 3 Trụ cột theo Từng Định dạng (Archetypes)

### Định dạng `faceless_youtube_case_study_video` (2 bài · Kênh: @loglee846)

- **Chỉ số nổi bật:** Save/Like trung bình **`51.3%`** (min `40.38%` – max `62.21%`), Share/Like trung bình **`9.88%`**.
- **Trụ cột 1 — Cấu trúc Nội dung (Story Arcs):** Formula Dissection (Bằng chứng Triệu View → Công thức 2 từ 'What If' → Thủ thuật Series PART 2/FINAL PART → Luật Thumbnail → Chứng minh Tần suất → Khảo sát 4 lựa chọn + Follow/DM), Pivot & Pareto Contrast (Chuỗi video lẹt đẹt <1K → Quy luật 4% số video kéo 2/3 tổng view kênh → Cú bẻ lái bùng nổ 159K/7 ngày → Poll lưỡng nan 1 hay 2 → End-card mô phỏng bấm nút Tin nhắn kéo DM)
- **Trụ cột 2 — Bảng màu & Hệ thị giác:** #0E0E10 (Dark particle canvas), #FFFFFF (Rounded YouTube mockup card & primary caption), #FFD600 (Highlight text, poll badges, CTA button), #E53935 (Red highlight box & pointer accent), #1F1F23 (Dark poll option pills), #FFFFFF (Rounded YouTube card & primary text), #FFD600 (Key numbers, highlight text, active DM button, speech bubble, CTA pill), #E53935 (Red highlight box around 159K, Follow button & pointer), #1B1B1F (Mockup TikTok profile card at end)
- **Trụ cột 2 — Bố cục vùng màn hình:** Vùng Trên (y=5%–65%): Thẻ trắng bo góc lớn chứa ảnh chụp màn hình/cuộn trang YouTube độ phân giải cao, zoom/pan mượt, gắn watermark góc dưới phải thẻ 'TikTok @longlee'. | Vùng Dưới (y=66%–84%): Sân khấu nền tối hiển thị phụ đề 2 dòng cỡ lớn căn giữa, nằm gọn trên vùng caption UI TikTok. | End-Card (2 giây cuối): Gỡ thẻ trắng, chiếm toàn màn hình nền hạt bụi tối cho bảng khảo sát 4 lựa chọn + nút pill vàng rộng toàn khung. | Vùng Trên (y=5%–65%): Thẻ trắng bo góc hiển thị lần lượt tab Videos → More info modal (@stickknowsmedia) → tab Popular; gắn watermark 'TikTok @longlee846'. | Vùng Dưới (y=66%–84%): Phụ đề 2 dòng Trắng/Vàng căn giữa sạch Safe Zone. | End-Card 2 chặng (10–12 giây cuối): Chặng 1 (00:55) Poll 2 lựa chọn đối lập; Chặng 2 (01:05–cuối) Thẻ mô phỏng giao diện Profile TikTok + con trỏ tự bấm nút 'Tin nhắn' bật vàng.
- **Trụ cột 3 — Cơ chế Giữ chân (Retention):** Đập ngay bằng chứng cực mạnh (4.6M & 1.4M views trong 3–4 tuần trên nét vẽ người que đơn giản) ở 00:01.; Mỗi 10–12 giây đổi góc zoom/thao tác trên thẻ YouTube (Popular → 3x3 Highlight → Sequel Badges → Thumbnail Red Box → Scroll Grid → Full-screen Poll).; Kết bằng bảng khảo sát 4 mục khiến người xem dừng đọc hết 4 dòng trong 2 giây cuối, đẩy tỷ lệ xem hết và xem lặp (rewatch).; Tạo kịch tính tương phản sâu (Contrast Gap): <1.000 views ở 96% video cũ đối đầu 159.000 views trong 7 ngày sau khi đổi chủ đề.; Dẫn chứng toán học Pareto cụ thể ('4 video = 4% số video dài' kéo gần 2/3 tổng 403K views) giữ chân người xem muốn xem bí quyết ở đoạn giữa.
- **Trụ cột 3 — Cơ chế Kéo Lưu (Save Triggers):** Save/Like đạt 62.2% (675 saves / 1,085 likes) vì công thức 4 bước ('What if' + PART 2/FINAL PART + chữ to trắng-vàng + thử nhiều) đóng vai trò như checklist làm kênh để lưu về áp dụng.; Save/Like đạt 40.4% (21 saves / 52 likes) — vẫn giữ mức High-Save nhờ tư duy bẻ lái chủ đề kèm kênh mẫu @stickknowsmedia để tự vào tra cứu.
- **Trụ cột 3 — Cơ chế Bình luận & Phễu Chuyển đổi:** Poll 1 chữ số siêu ít ma sát: 'Điều nào khó nhất? Comment số bạn chọn (1–4)'.; Khơi gợi chủ đề tranh luận nóng trong cộng đồng MMO: 'Key này nát chưa?' và 'Dùng Gemini code canvas hay dùng tool?' — chủ kênh trả lời trực diện để kéo dài chuỗi reply.; Poll nhị phân gây tranh luận chiến lược: 'Nếu là bạn, bạn sẽ chọn? Comment số 1 hay 2 (1 Giữ chủ đề cũ / 2 Đổi theo chủ đề hot)' — kích hoạt bình luận hỏi sâu về thuật toán (ví dụ Gờ ráp ke hỏi 'đổi chủ đề trên kênh hiện tại có bị bóp view không'). → Phễu kép: Nút vàng cuối clip 'Follow để xem video tiếp' + Caption 'anh em nào muốn làm dạng này Ib mình nhé' chuyển thẳng người muốn học sang nhắn tin riêng (DM). / Phễu DM trực quan (Visual DM Instruction): Không chỉ nói suông 'inbox mình', mà mô phỏng từng bước bấm nút 'Tin nhắn' trên chính profile @longlee846 và gõ sẵn mẫu câu 'Mình muốn học xây kênh!' → xóa sạch ma sát tâm lý cho người mới.
- **Điểm yếu cần khắc phục khi áp dụng:** Caption mắc 2 lỗi [R-08]: dán dính liền '#hottiktok#xuhuong' và dùng toàn tag rác (#capcut #tiktokviral #hottiktok #xuhuong) khiến TikTok AI Search gắn sai hoàn toàn chủ đề thành 'mẫu CapCut trend' thay vì 'xây kênh YouTube hoạt hình người que'.; Giây 00:01 chưa hiện chữ Hook ở vùng dưới (chỉ cuộn hình) khiến cú dừng lướt 0–2s yếu hơn Link 1 (vốn hiện ngay 4.6M + chữ 'Hoạt hình người que' ở giây 1) — lý giải phần nào việc Link 2 chỉ đạt 52 likes so với 1,085 likes của Link 1 dù đăng cùng ngày 11-7!; Caption 'Share cho nát thị trường thì thôi 🤣' mang tính trêu đùa cá nhân, ít từ khóa tìm kiếm cụ thể về lợi ích video.

### Định dạng `dark_ai_tool_infographic_carousel` (1 bài · Kênh: @marketingthucchien)

- **Chỉ số nổi bật:** Save/Like trung bình **`72.98%`** (min `72.98%` – max `72.98%`), Share/Like trung bình **`13.51%`**.
- **Trụ cột 1 — Cấu trúc Nội dung (Story Arcs):** 6-Slide Save-Trap Deck (Slide 1 Hook 3 Lợi ích + Proof → Slide 2 Lộ Repo GitHub Miễn phí → Slide 3 Ma trận 10 Phong cách → Slide 4 Cách 1 Bán thủ công cho người không biết code → Slide 5 Cách 2 Tự động 100% → Slide 6 Quy trình 4 bước đỉnh điểm đỏ)
- **Trụ cột 2 — Bảng màu & Hệ thị giác:** #0A0A0A (Matte dark grid canvas), #161616–#1E1E1E (Dark rounded feature cards with subtle border), #FFFFFF (Bold sans-serif headings), #9CA3AF–#D1D5DB (Secondary explanatory gray text), #DC2626 (Single crimson red accent: headline highlight bar, repo border, style badges, climax step 04 card)
- **Trụ cột 2 — Bố cục vùng màn hình:** Vùng Đầu Slide (y=6%–24%): Badge/Tiêu đề lớn + phụ đề 1 dòng chốt ý nghĩa slide. | Vùng Trung tâm (y=25%–76%): Thẻ Repo nổi bật, ma trận ảnh mẫu 2 cột, hoặc khung ảnh hero 16:9 + 2 thẻ tính năng xếp chồng + thẻ quy trình 01–04. | Vùng Đáy (y=77%–90% trên bản gốc — BỊ ĐÈ UI): Dải pill thông số nhỏ. KHI DỰNG LẠI BẮT BUỘC nâng toàn bộ nội dung lên trên y=78% (chừa đáy >= 22% cho author overlay + dấu chấm slide).
- **Trụ cột 3 — Cơ chế Giữ chân (Retention):** Slide 1 dùng công thức Hook 3 lớp lợi ích ('Mã Nguồn Mở' + 'Biến Kịch Bản Thành Video Người Que' + 'Không Cần Lộ Mặt') kèm 6 khung hình minh chứng chất lượng thật.; Cấu trúc so sánh đối xứng giữa Slide 4 ('Cách 1: Tự làm đạo diễn' cho người thường) và Slide 5 ('Cách 2: Tự động hoàn toàn' bằng Claude Code/Codex) giữ chân cả người không biết code lẫn dân kỹ thuật.
- **Trụ cột 3 — Cơ chế Kéo Lưu (Save Triggers):** Kỷ lục Save/Like = 73.0% (821 saves / 1,125 likes) — Slide 2 đưa thẳng tên repo cụ thể 'kaomei / stickman-video-director' + Slide 3 liệt kê 10 mã phong cách A1–B4 + Slide 6 tóm gọn 4 bước triển khai tạo hiệu ứng 'tài liệu phải lưu ngay kẻo trôi'.
- **Trụ cột 3 — Cơ chế Bình luận & Phễu Chuyển đổi:** Dù Slide 6 chưa đặt câu CTA 'Comment Quan tâm', nhưng sự kết hợp giữa giá trị công cụ cực cao + rào cản kỹ thuật cài đặt Claude Code/Codex tự nhiên khiến 100% bình luận (6/6) là 'Quan tâm / em quan tâm / em nữa' để xin hướng dẫn. → Organic Lead Capture qua bình luận 'Quan tâm' — hiện chủ kênh đang bỏ lỡ bước chốt cuối vì chưa đặt CTA bình luận rõ trên Slide 6 và chưa reply/auto-DM 6 lead đã bình luận.
- **Điểm yếu cần khắc phục khi áp dụng:** Vi phạm Safe Zone đáy trên 5/6 slide (phần đáy ~15–20% bị tên tác giả & dải chấm slide che một phần).; Chỉ dùng 2 hashtag thương hiệu (#10XBusiness, #hoangmanhcuongtopmax), thiếu 2–3 hashtag ngách (ví dụ #videoai #hoathinhnguoique #claudecode) so với mức tối ưu 4–5 hashtag của [R-08].; Thiếu CTA bình luận/lưu rõ ràng ở cuối Slide 6 và bỏ ngỏ 0/6 phản hồi cho các bình luận 'Quan tâm' trong 24h đầu (lệch [R-09]).

## 4. Mổ xẻ Chi tiết Từng Link Nguồn

### Link #1: `@loglee846` — `7705299091256773906` (video)

- **Link gốc:** https://vt.tiktok.com/ZSsxuepQa/ → https://www.tiktok.com/@loglee846/video/7705299091256773906?_r=1&_t=ZS-9BsZwoVHDuL
- **Caption gốc:** `Dạng đang rất trend gần đây, anh em nào muốn làm dạng này Ib mình nhé #capcut #tiktokviral #hottiktok#xuhuong`
- **Hashtags:** `#capcut, #tiktokviral, #hottiktok, #xuhuong` · **Âm thanh:** `MAFIA - Soothewave` · **Nhãn/Anchor:** `None`
- **Ngách & Phễu:** MMO / Xây kênh YouTube View Ngoại không lộ mặt / Phân tích công thức kênh hoạt hình người que 'What If' (Ifverse / @IfverseTales) (`HYBRID_TOFU_BOFU`) — Đối tượng: Người mới làm MMO, YouTube Automation, creator muốn xây kênh view ngoại không lộ mặt.
- **Hook 3 lớp:** Visual: *Thẻ trắng bo góc trên nền tối hiển thị ngay tab Popular của kênh @IfverseTales (60.4K subs, 32 videos) với video 'TOO SLOW.' đạt 4.6M views trong 4 tuần và con trỏ đỏ-trắng chỉ sát tiêu đề.* | Text: *Hoạt hình (Trắng) / người que (Vàng đậm #FFD600)* | Audio: *Nhạc nền điện tử nhịp tối MAFIA - Soothewave kết hợp nhịp dẫn lời ngắn đồng bộ phụ đề 2 dòng.*

| Mốc / Slide | Vai trò | Bố cục Thị giác & Overlay | Chữ trên màn hình (Nguyên văn) | Cơ chế hoạt động |
|---|---|---|---|---|
| `00:01` | Hook — Bằng chứng Triệu View | Thẻ trắng trên nền tối hiển thị tab Popular của @IfverseTales: video 'What If Your Reaction Time Was 10x Faster?' (7:13, 4.6M 4w ago, thumbnail 'TOO SLOW.') và 'What If You Had 500 IQ?' (1.4M 3w ago). · Overlay: Con trỏ đỏ-trắng chỉ sát video 4.6M, Watermark TikTok @longlee | Hoạt hình / người que | Bằng chứng 4.6M view bằng nét vẽ người que đơn giản tạo hiệu ứng 'dễ làm mà ăn lớn', chặn lướt tức thì. |
| `00:11` | Công thức Tiêu đề Cốt lõi | Thu phóng nhẹ toàn bộ banner + lưới 3x3 Popular của @IfverseTales (4.6M đến 116K), mọi tiêu đề đều được tô vàng cụm từ 'What If'. · Overlay: Highlight vàng đồng loạt trên cụm 'What If' | Xây trên hai chữ / "What if" | Rút gọn chiến lược nội dung thành quy tắc 2 từ cực dễ nhớ để khán giả thấy có thể nhân bản. |
| `00:22` | Thủ thuật Chuỗi Series giữ chân | Zoom vào cặp video nối tiếp 'What If One Second Felt Like Ten?' (690K, nhãn đỏ PART 2) và 'What If One Second Felt Like Forever?' (387K, nhãn đỏ FINAL PART). · Overlay: Con trỏ đỏ-trắng chỉ thẳng vào badge FINAL PART | Phần 2 / và phần cuối | Chỉ ra kỹ thuật đóng gói nhiều phần giúp kéo chuỗi lượt xem nối tiếp (binge-watching). |
| `00:34` | Quy luật Thiết kế Ảnh bìa (Thumbnail) | Zoom cận cảnh thẻ video 4.6M 'TOO SLOW.', vẽ khung chữ nhật viền đỏ ôm sát phần chữ lớn trên ảnh bìa. · Overlay: Khung chữ nhật đỏ (#E53935) quanh 'TOO SLOW.', Hiệu ứng fade opacity trên phụ đề | Vài chữ to / trắng và vàng | Biến nghệ thuật làm thumbnail thành 1 luật thị giác siêu đơn giản (2–3 chữ lớn trắng-vàng). |
| `00:47` | Chứng minh Tần suất & Thử nghiệm | Cuộn dọc tốc độ cao qua toàn bộ lưới video Ifverse (247K xuống 33K) thể hiện sự đồng bộ nhân vật người que áo hoodie cam/xanh. · Overlay: Hiệu ứng cuộn màn hình mượt | Họ / thử nhiều | Chốt tư duy thực thi (đăng đều, thử nhiều) tạo nền cho câu hỏi khảo sát ngay sau đó. |
| `01:00` | End-Card Khảo sát 4 Lựa chọn + CTA Follow | Toàn màn hình nền tối hạt bụi, 4 thẻ pill xám đậm #1F1F23 gắn số tròn vàng 1–4, dưới cùng là nút pill vàng rộng toàn màn hình. · Overlay: 4 thẻ khảo sát đánh số tròn vàng, Nút CTA vàng nền #FFD600 chữ đen | Điều nào khó nhất? / Comment số bạn chọn / 1 Ý tưởng trong 1 câu / 2 Làm tiếp thứ đã thắng / 3 Ảnh bìa dễ hiểu / 4 Đăng thật đều / Follow để xem video tiếp | Kéo dwell time (đọc 4 lựa chọn), kéo bình luận 1 chữ số cực dễ gõ và chuyển đổi Follow. |

**Bình luận quan sát trực tiếp:**
- **Quốc Anh** (`lead_learn`, 0 likes): `"Mình người mới đang tìm hiểu, bạn có thể hướng dẫn mình được k"`
- **Việt An** (`saturation_concern`, 0 likes): `"Key này nát chưa b"` → *Creator trả lời:* `"chưa b ơi, 1 năm nữa mới nát nha b"`
- **Mon Phán Xét** (`tool_debate`, 0 likes): `"Cái này giờ còn ai nào mà ko làm đc. code tí xong, quan trọng Yt nó có độ cho ko thôi 😂"` → *Creator trả lời:* `"Mình chưa biết làm b dạy mình được k 😅"`
- **The Yên - Cuộc sống An Yên** (`lead_learn`, 0 likes): `"Bạn có tool hay hướng dẫn mình làm dạng này với nha, thank bạn"` → *Creator trả lời:* `"Mình làm k mất 1 xu nào cho tool 😁"`
- **Mũ đi chơi ở đây nè ☘️** (`lead_learn`, 0 likes): `"em muốn học làm ạ"`
- **Tuan** (`lead_learn`, 0 likes): `"Dạy mình với ạ"`
- **Phong** (`other`, 0 likes): `"Ib mình dạy nhé"`
- **TàixếSiêutốc** (`praise`, 0 likes): `"🥰🥰🥰"`

### Link #2: `@loglee846` — `7705391978778856712` (video)

- **Link gốc:** https://vt.tiktok.com/ZSsxm7n7R/ → https://www.tiktok.com/@loglee846/video/7705391978778856712?_r=1&_t=ZS-9BsZyOvpRbj
- **Caption gốc:** `Share cho nát thị trường thì thôi 🤣 #longlee #ytb #youtubeviewngoai #tiktok`
- **Hashtags:** `#longlee, #ytb, #youtubeviewngoai, #tiktok` · **Âm thanh:** `âm thanh gốc - LongLEE - Minh Vương Creator` · **Nhãn/Anchor:** `None`
- **Ngách & Phễu:** MMO / Xây kênh YouTube View Ngoại không lộ mặt / Phân tích cú bẻ lái ngách (Pivot) & quy luật Pareto trên kênh @stickknowsmedia (`BOFU`) — Đối tượng: Chủ kênh YouTube nhỏ đang bị kẹt dưới 1.000 view phân vân giữa giữ ngách cũ hay xoay trục chủ đề.
- **Hook 3 lớp:** Visual: *Cuộn mượt lưới video hoạt hình người que tiền sử ('TWO IS TOO MANY', 'THEY ATE BEARS', 'BORN TO KILL?') rồi phơi bày loạt video chỉ lẹt đẹt 74–125 views.* | Text: *Đa số (Trắng) / dưới 1.000 lượt xem (Vàng) → bẻ ngoặt sang 159.000 (Vàng) / lượt xem trong 7 ngày (Trắng)* | Audio: *Giọng đọc thuyết minh gốc của chủ kênh (âm thanh gốc - LongLEE - Minh Vương Creator).*

| Mốc / Slide | Vai trò | Bố cục Thị giác & Overlay | Chữ trên màn hình (Nguyên văn) | Cơ chế hoạt động |
|---|---|---|---|---|
| `00:01` | Mở đầu — Cuộn lưới kênh tiền sử | Cuộn dọc lưới video người que tiền sử ('TWO IS TOO MANY', 'THEY ATE BEARS', 'BORN TO KILL?') trong thẻ trắng bo góc. · Overlay: Watermark TikTok @longlee846 | *(không có chữ đáy)* | Tạo chuyển động thị giác mở đầu nhưng thiếu chữ Hook ngay giây 1 nên lực chặn lướt yếu hơn Link 1. |
| `00:14` | Nỗi đau Nền tảng (<1.000 views) | Cuộn xuống loạt video lẹt đẹt 74, 125, 102, 120, 112 lượt xem cách đây 2 tháng. · Overlay: Watermark TikTok @longlee846 | Đa số / dưới 1.000 lượt xem | Chạm đúng nỗi đau phổ biến nhất của chủ kênh mới đăng đều nhưng không có view. |
| `00:27` | Bùng nổ Tương phản (159K/7 ngày) | Chuyển tab Popular: video 'What If You Have Infinite Aura?' (12:36, người que áo hoodie vàng phát sáng) nổi bật với khung chữ nhật đỏ + con trỏ đỏ-trắng chỉ thẳng vào '159K (7d ago)'. · Overlay: Khung chữ nhật đỏ quanh 159K, Con trỏ đỏ-trắng chỉ trực tiếp | 159.000 / lượt xem trong 7 ngày | Tạo cú bẻ ngoặt đối lập gấp >150 lần so với nền 100 views trước đó. |
| `00:35` | Chứng minh Toán học Pareto (More Info) | Hiển thị hộp thoại More info của youtube.com/@stickknowsmedia (India, Mar 23 2026, 2.97K subs, 107 videos, 403,102 views). · Overlay: Hộp More info YouTube xác thực nguồn thật | 4 video / = 4% số video dài | Khẳng định 4% video đổi chủ đề đã gánh gần 2/3 tổng 403K lượt xem của cả kênh. |
| `00:55` | Khảo sát Nhị phân Gây tranh luận | Toàn màn hình tối hạt bụi với câu hỏi lưỡng nan 2 lựa chọn đánh số 1 và 2. · Overlay: Thẻ poll 2 lựa chọn số tròn vàng | Nếu là bạn, bạn sẽ chọn? / Comment số 1 hay 2 / 1 Giữ chủ đề cũ / 2 Đổi theo chủ đề hot | Chia đôi quan điểm người xem thành 2 phe để kích bình luận 1 chữ số hoặc hỏi sâu chiến lược. |
| `01:05–End` | End-Card Phễu DM Động | Thẻ tối mô phỏng trang cá nhân LongLEE (@longlee846 · 🚀 Hành trình kiếm tiền YTB) có nút Follow đỏ và nút Tin nhắn; con trỏ bấm Tin nhắn bật vàng và hiện bóng chat mẫu. · Overlay: Animation con trỏ bấm nút Tin nhắn bật vàng, Bóng chat mẫu màu vàng 'Mình muốn học xây kênh!', Nút pill vàng 'Inbox cho mình nhé' | LongLEE / @longlee846 / 🚀 Hành trình kiếm tiền YTB / Follow | Tin nhắn / Mình muốn học xây kênh! / Inbox cho mình nhé / TikTok @longlee846 | Hướng dẫn trực quan hành động DM và viết sẵn câu mở lời giúp xóa rào cản ngại nhắn tin. |

**Bình luận quan sát trực tiếp:**
- **dtraixautinh** (`saturation_concern`, 0 likes): `"giờ thì key này nát rồi"`
- **Hiếu đang học tiếng Anh** (`praise`, 0 likes): `"Hay"`
- **Gờ ráp ke** (`strategy_question`, 0 likes): `"đổi chủ đề ngay trên kênh hiện tại được lun à bạn , không bị bóp tương tác lượt hiển thị hay view lun hả"` → *Creator trả lời:* `"tùy bạn, tùy mình đổi sang chủ đề nào có đang hot k"`

### Link #3: `@marketingthucchien` — `7704991299694251282` (photo_carousel)

- **Link gốc:** https://vt.tiktok.com/ZSsxm7dLC/ → https://www.tiktok.com/@marketingthucchien/photo/7704991299694251282?_r=1&_t=ZS-9Bsa2Ev2EEi
- **Caption gốc:** `🔥 Không Cần Biết Dựng Video, Vẫn Có Thể Làm Hoạt Hình Người Que!

Stickman Video Director – Repo hỗ trợ biến kịch bản thành video hoạt hình người que bằng AI.
#10XBusiness

#hoangmanhcuongtopmax`
- **Hashtags:** `#10XBusiness, #hoangmanhcuongtopmax` · **Âm thanh:** `оригинальный звук - rvshishkin` · **Nhãn/Anchor:** `None`
- **Ngách & Phễu:** AI Automation / Marketing Thực chiến / Công cụ Tạo Video Không Lộ Mặt / Giới thiệu Repo GitHub & AI Agent Skill mã nguồn mở (kaomei / stickman-video-director) (`HYBRID_TOFU_BOFU`) — Đối tượng: Người làm marketing, xây kênh faceless, chủ doanh nghiệp và creator không biết dựng phim hoặc muốn tự động hóa sản xuất bằng AI.
- **Hook 3 lớp:** Visual: *Slide 1 nền tối lưới kỹ thuật + thanh tiêu đề đỏ nổi bật đặt trên lưới 2x3 gồm 6 khung hình hoạt hình người que đa phong cách làm bằng chứng trực quan ngay lập tức.* | Text: *[Badge] Mã Nguồn Mở · Video Hoạt Hình | Biến Kịch Bản / [Red Block] Thành Video Người Que / Không Cần Lộ Mặt* | Audio: *Không cần lời thoại — dùng nhạc nền khí chất 'оригинальный звук - rvshishkin' để người xem tự vuốt đọc ở tốc độ cá nhân.*

| Mốc / Slide | Vai trò | Bố cục Thị giác & Overlay | Chữ trên màn hình (Nguyên văn) | Cơ chế hoạt động |
|---|---|---|---|---|
| `Slide 1` | Cover Hook — 3 Lợi ích + 6 Ảnh Chứng thực | Badge đỏ đậm trên cùng, tiêu đề trắng 3 dòng với khối nền đỏ đậm nổi bật ở dòng giữa, dưới là lưới 2x3 gồm 6 khung hình hoạt hình người que 16:9. · Overlay: Khối nền đỏ #DC2626 sau dòng giữa, Lưới 6 khung hình mẫu đa phong cách ⚠️ *Hàng ảnh thứ 3 phía dưới bị thanh tác giả và caption TikTok che một phần.* | Mã Nguồn Mở · Video Hoạt Hình / Biến Kịch Bản / Thành Video Người Que / Không Cần Lộ Mặt | Đánh trúng 3 khát khao (miễn phí/mã nguồn mở, không cần kỹ năng dựng, không lộ mặt) kèm bằng chứng đẹp ngay giây đầu. |
| `Slide 2` | Lộ diện Công cụ / Repo GitHub (Save Trigger chính) | Tiêu đề trắng căn trái, thẻ GitHub viền đỏ nổi bật chứa tên repo + mô tả + 3 tag nhỏ, bên dưới là lưới 2x2 ảnh mẫu do chính skill tạo ra. · Overlay: Thẻ GitHub viền đỏ #DC2626, 3 pill tags (Skill miễn phí / Giấy phép MIT / Claude Code · Codex) | Stickman Video Director / kaomei / stickman-video-director / Một skill cho AI: đưa chủ đề, bài viết hoặc kịch bản, nhận về video hoạt hình người que có hình, giọng đọc, phụ đề và âm thanh. / Skill miễn phí · Giấy phép MIT · Claude Code · Codex / Video mẫu làm bằng chính skill này | Cung cấp đúng tên tài nguyên miễn phí mở khóa hành vi Lưu (Bookmark) tức thì. |
| `Slide 3` | Ma trận 10 Phong cách (Đa ngách) | Tiêu đề + phụ đề xám trên danh mục 2 cột × 5 hàng gồm 10 ảnh 16:9 có mã đỏ (A1–A6, B1–B4) và tên tiếng Việt. · Overlay: Badge mã phong cách đỏ (A1–B4) ⚠️ *Hàng thứ 5 (A5, A6) bị lớp phủ đáy TikTok che một phần.* | 10 phong cách hình có sẵn / Hợp đủ kiểu kênh: khoa học, tâm lý, kể chuyện / A1 Đen trắng cổ điển | A2 Pop hiện đại | A3 Hang động tiền sử | A4 Kể chuyện ấm áp | A5 Hoạt hình lịch sử / B1 Nét vẽ tối giản | B2 Vẽ tay nhiều màu | B3 TV cổ điển | B4 Sinh tồn ly kỳ | A6 Phố đêm ánh cam | Cho thấy công cụ dùng được cho mọi ngách (khoa học, tâm lý, lịch sử, kể chuyện), giữ người xem vuốt tiếp. |
| `Slide 4` | Lộ trình 1 — Bán thủ công cho người không biết code | Tiêu đề + ảnh hero 16:9 người que mũ len đỏ trên hẻm núi + 2 thẻ tính năng nền tối có icon vuông đỏ + 2 pill đáy. · Overlay: Hero 16:9 frame, 2 thẻ tính năng icon đỏ, 2 bottom pills ⚠️ *Thẻ 2 và 2 pill đáy bị dải chấm slide + overlay đè lên.* | Cách 1: Tự làm đạo diễn / AI lo kịch bản, bạn lo phần dựng / AI viết kịch bản, prompt từng cảnh / Kèm lời thoại, góc máy, âm thanh / Bạn tạo clip trên Google Flow, Kling... / Rồi ghép lại trong CapCut / Video ngắn 30 giây – 3 phút | Chạy trong mọi AI chat | Hạ rào cản cho người mới chỉ quen dùng AI chat, Kling, Google Flow và CapCut. |
| `Slide 5` | Lộ trình 2 — Tự động hóa 100% (Đối xứng Slide 4) | Bố cục đối xứng hoàn hảo với Slide 4: ảnh hero 16:9 thành phố hoàng hôn có đồng hồ đếm ngược đỏ '42Y 08:21:13' + 2 thẻ tính năng + 2 pill đáy. · Overlay: Hero 16:9 frame kèm đồng hồ đếm ngược đỏ, 2 thẻ tính năng đối xứng Slide 4 ⚠️ *Thẻ 2 và 2 pill đáy bị dải chấm slide + overlay đè lên.* | Cách 2: Tự động hoàn toàn / Đưa chủ đề, nhận về file video hoàn chỉnh / AI tự làm hình, giọng đọc, phụ đề / Thêm cả hiệu ứng âm thanh / Chạy trong Claude Code, Codex / Không cần tự ghép từng cảnh / Hợp video dài từ 10 phút | Có thể làm video ngắn | Tạo bước nhảy 'wow' khi so sánh ghép tay vs tự động ra cả video YouTube dài 10+ phút. |
| `Slide 6` | Chốt Quy trình 4 Bước & Thông số Đầu ra | Tiêu đề + danh sách 4 thẻ dọc đánh số đỏ 01–04, riêng thẻ 04 phủ nền đỏ rực #DC2626 tạo đỉnh điểm thị giác + 4 pill đầu ra phía dưới. · Overlay: Thẻ cao trào 04 nền đỏ đậm #DC2626, 4 pill thông số định dạng ⚠️ *Mô tả thẻ 04 và hàng pill định dạng bị chồng lên vùng tác giả TikTok.* | 4 bước ra video hoàn chỉnh / 01 Gửi chủ đề cho AI / Một câu, một đường link hay cả kịch bản đều được / 02 Duyệt kịch bản / Sửa đoạn nào chưa ưng trước khi làm hình / 03 Xem thử 20 giây có tiếng / Kiểm tra hình, giọng đọc, nhịp video / 04 Nhận video hoàn chỉnh / Tự động làm hết cảnh, phụ đề, hiệu ứng âm thanh / 9:16 | 16:9 | 1:1 | Đổi ngôn ngữ giọng đọc | Biến công cụ kỹ thuật thành 4 bước đơn giản ai cũng muốn sở hữu, thúc đẩy Lưu (821) và bình luận 'Quan tâm'. |

**Bình luận quan sát trực tiếp:**
- **Rùa con** (`lead_learn`, 0 likes): `"Quan tâm"`
- **Do Le** (`lead_learn`, 0 likes): `"em quan tâm"`
- **Truong :)** (`lead_learn`, 0 likes): `"em nữa"`
- **kakashi1231** (`lead_learn`, 0 likes): `"em quan tân ạ"`
- **Kể Sử Nghe Chơi** (`lead_learn`, 0 likes): `"em quan tâm ạa"`
- **gà no cheese** (`lead_learn`, 0 likes): `"em nữa"`

## 5. Kiểm toán Chuẩn Quy tắc Dự án (`[R-01]`–`[R-14]`) & Điểm Cải tiến

- **`7705299091256773906` (`@loglee846`):**
  - Hashtag: Hashtag dính liền thiếu dấu cách trong caption: #hottiktok#xuhuong
  - Hashtag: Chứa hashtag chung chung bị cấm theo [R-08]: #tiktokviral, #hottiktok, #xuhuong
- **`7704991299694251282` (`@marketingthucchien`):**
  - Hashtag: Số lượng hashtag (2) ngoài khung tối ưu 4–5 theo [R-08]/[R-12]
  - Safe Zone: Bản gốc đặt hàng ảnh dưới cùng (Slide 1, Slide 3) và thẻ số 2 / thẻ 04 / pill đáy (Slide 4, 5, 6) thấp hơn mốc y=80%, bị phủ bởi tên tác giả, caption và thanh chấm carousel của TikTok.
  - Safe Zone: [Slide 1] Hàng ảnh thứ 3 phía dưới bị thanh tác giả và caption TikTok che một phần.
  - Safe Zone: [Slide 3] Hàng thứ 5 (A5, A6) bị lớp phủ đáy TikTok che một phần.
  - Safe Zone: [Slide 4] Thẻ 2 và 2 pill đáy bị dải chấm slide + overlay đè lên.
  - Safe Zone: [Slide 5] Thẻ 2 và 2 pill đáy bị dải chấm slide + overlay đè lên.
  - Safe Zone: [Slide 6] Mô tả thẻ 04 và hàng pill định dạng bị chồng lên vùng tác giả TikTok.

## 6. Skill Tạo Nội dung Đã Rút ra từ Case Study

- **`youtube-niche-case-study-video`** (faceless_youtube_case_study_video): Skill dựng video dọc 9:16 (60–68s) mổ xẻ case-study kênh YouTube view ngoại theo phong cách @loglee846: nền tối hạt bụi #0E0E10, thẻ trắng bo góc hiển thị giao diện YouTube có khung đỏ + con trỏ đỏ-trắng, phụ đề 2 dòng Trắng/Vàng, khảo sát 1 chữ số và end-card phễu DM động.
- **`ai-tool-dark-carousel-deck`** (dark_ai_tool_infographic_carousel): Skill thiết kế bộ ảnh trượt Photo Mode 6 slide (9:16) nền tối lưới mờ #0A0A0A + màu nhấn đỏ #DC2626 giới thiệu công cụ AI / repo GitHub mã nguồn mở theo cấu trúc Save-Trap 73% của @marketingthucchien (đã vá triệt để lỗi đè đáy 22% Safe Zone).
