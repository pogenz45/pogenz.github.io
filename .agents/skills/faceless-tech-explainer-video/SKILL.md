---
name: faceless-tech-explainer-video
description: >-
  Use this skill whenever the user asks to create, script, storyboard, design, or
  produce a faceless 9:16 TikTok / YouTube Shorts tech, gaming, software, or emulation
  explainer/changelog video in the editorial micro-diagram style of @muaz_emulation
  (4-zone layout, dark glow canvas, persistent version/topic pill, animated micro-diagrams,
  split VS cards, frame-time charts, cover poster thumbnail, 35-50s pacing, honest catch beat).
---

# Faceless Tech & Emulation Editorial Video Creator (`faceless-tech-explainer-video`)

Quy trình sản xuất thực chiến 7 bước để tạo video dọc `1080×1920` (`35–50 giây`, **100% Faceless**) chuyên đưa tin cập nhật phần mềm/giả lập, giải thích khái niệm kỹ thuật và so sánh phần cứng theo phong cách **Editorial Micro-Diagram** được rút ra từ phân tích toàn bộ **109 video** & **9 video mổ xẻ 10 trục** của `@muaz_emulation` (*MEmulation* — kênh `491` followers nhưng đạt `9` Mega Outlier `8.7K–34.8K`, tỷ lệ Like `3.1%–5.4%`, Save `1.8%–3.1%`).

> **Tài liệu tham chiếu (Progressive Disclosure — chỉ mở khi tới bước tương ứng):**
> - Quy chuẩn pixel, bảng màu, 4 vùng an toàn & 6 Micro-Diagram + Cover Poster: [visual-components-spec.md](./references/visual-components-spec.md)
> - 4 Khung kịch bản beat-by-beat (`M1–M4`) kèm case study thật: [script-blueprints.md](./references/script-blueprints.md)
> - Bộ quy tắc bắt buộc toàn dự án (`[R-01]`–`[R-14]`): [tiktok-content-rules.md](../../rules/tiktok-content-rules.md)
> - Dữ liệu gốc kiểm chứng 109 video: [lessons_learned.md](../../../training_data/channels/muaz_emulation/lessons_learned.md)

---

## Quy trình Sản xuất 7 Bước (Chuẩn `@muaz_emulation`)

### Bước 1 — Chọn Trụ cột Chủ đề & Chấm Điểm "Đột phá" (Breakthrough Filter)
Trước khi viết 1 dòng kịch bản nào, kiểm tra chủ đề có thuộc **4 trụ cột hiệu suất cao** và kích hoạt tối thiểu **1 trong 5 Đòn bẩy Đột phá** không:

| Ưu tiên | Trụ cột nội dung | Thời lượng mục tiêu | Dẫn chứng `@muaz_emulation` (109 video) |
|---:|---|---:|---|
| **1** | **Conceptual Tech Explainer / 1-Trick Pro-Tip** *(Phân biệt 2–3 khái niệm evergreen hoặc mẹo tối ưu phản trực giác)* | `35–50s` | **Median `7,582` (`8.79x`)** · `#42` Port/Decomp/Recomp (`20.5K`, `5.44%` Like), `#86` giảm pin còn 1/3 (`13.9K`) |
| **2** | **Head-to-Head Benchmark Comparison** *(So sánh 2 app/driver/hệ máy cùng 1 thiết bị)* | `30–45s` | **Median `1,384` (`1.60x`)** · `#104` GameNative vs GameHub (`23.7K`) |
| **3** | **Impossible Hardware Contrast / Industry Story** *(Nghịch lý phần cứng chênh lệch cực đại)* | `35–42s` | **Median `1,085` (`1.26x`)** · `#49` Dark Souls 6 GB vs PS2 32 MB (`9.0K`) |
| **4** | **Breakthrough Changelog Breakdown** *(CHỈ làm video lẻ khi bản cập nhật chạm đòn bẩy đột phá)* | `35–45s` | **Mean `2,341`, Max `34.8K`** · `#50` DroidDeck Mali (`22.6K`), `#12` Lemon 1.6 (`5.5K`, `3.08%` Save), `#29` Hokkaido (`5.4K`) |

**Bộ lọc 5 Đòn bẩy Đột phá (Bắt buộc đạt ≥ 1 với tin Changelog):**
1. **Mở rộng tệp phổ thông / Non-Snapdragon Inclusion:** Hỗ trợ `Mali`, `MediaTek/Dimensity`, `Exynos/Xclipse`, `PowerVR`, máy RAM thấp (`Mean 4,138`).
2. **Bước nhảy Hiệu năng Định lượng (`2x FPS` / `Frame Gen` / `-55% VRAM`):** Có số `Before → After` rõ ràng (`Mean 5,136`).
3. **Góc `"NO EMULATOR / NATIVE AOT"` hoặc Hệ máy Đang Hype (`Switch 2`, `PS5`, `PC-on-Android`):** Median `1,887` (`2.19x`).
4. **Nghịch lý Phần cứng / Ra mắt Dự án Mã nguồn mở Mới:** `6 GB vs 32 MB`, `Open Source`, hỗ trợ thiết bị mới (`VR/XR`).
5. **Giải quyết Nỗi đau Cấp bách bằng 1 Mẹo Cụ thể:** Giảm nhiệt/pin, xóa chờ build shader, sửa crash hàng loạt.

> **Cổng chặn sớm:** Nếu chỉ là bản vá giao diện nhỏ (theme store, kéo thả menu) → **KHÔNG** làm video lẻ (chỉ đạt `220–540` views); hãy gộp vào bản tin tổng hợp tuần. **TUYỆT ĐỐI KHÔNG** làm bài cảnh báo sợ hãi/mã độc thuần túy (`Scam alert`, `#Malware`) lệch cảm xúc cốt lõi (`#17` flop `131` views, `0` likes).

---

### Bước 2 — Thiết kế Ảnh Bìa Cover (Thumbnail Poster 4 Lớp)
Mở [visual-components-spec.md](./references/visual-components-spec.md) mục **Cover Poster Spec** để lên bản thiết kế ảnh bìa cho lưới profile và khung mở đầu:
1. **Góc trên trái:** Icon app/chủ đề + Tên & phiên bản gọn (`Hokkaido 0.8.0`, `Lemon 1.6`, `Peanuts Native`).
2. **Tiêu đề Power Headline (2–3 dòng chữ nén siêu đậm):** Phối **Trắng + Vàng** (hoặc **Xanh neon** cho giảm VRAM/tăng pin), tối đa **2–4 từ/dòng** (`40+ FIXES`, `SWITCH GAMES / NO EMULATOR`, `FRAME GEN FIXED ON MALI`).
3. **Ruy-băng phụ nghiêng (Tilted Ribbon):** Nền trắng chữ đen (hoặc hồng/cam) chốt lợi ích trong 2–4 từ (`NATIVE ON ANDROID`, `+ FAST FUSION`, `3 WAYS`).
4. **Nửa dưới chứng thực:** Dải màu chủ đạo cắt chéo + ảnh chụp nghiêng trang GitHub changelog kết hợp điện thoại/gameplay thật (hoặc 3 thẻ màu như `PORT / DECOMP / RECOMP`).

---

### Bước 3 — Dựng Khung Hình Dọc 4 Vùng Cố Định (`1080×1920`, Safe Zone)
Mọi khung hình trong video **bắt buộc** giữ đúng tỷ lệ **dọc 9:16** (cấm tuyệt đối đăng video ngang 16:9 từ YouTube) và tuân thủ **kiến trúc 4 vùng cố định** (xem thông số tọa độ chi tiết trong [visual-components-spec.md](./references/visual-components-spec.md)):
- **Nền canvas:** Tối sâu (`#0A0D14`–`#0F172A`) phủ **2 vầng sáng radial glow** đồng tông với màu chủ đạo duy nhất của tập.
- **Vùng 1 (`y = 11%–16%`) — Persistent Brand/Topic Pill:** Viên thuốc bo tròn mang tên app + version (hoặc tên chủ đề), **cố định 1 vị trí từ đầu tới cuối video**.
- **Vùng 2 (`y = 18%–25%`) — Scene Headline:** Tiêu đề mục chữ trắng đậm, đúng **1–4 từ** (`Decomp`, `Strip HUD`, `Faster textures`, `The catch`).
- **Vùng 3 (`y = 28%–66%`) — Visual Proof / Micro-Diagram Stage:** Sân khấu chính thay đổi mỗi `7–10 giây` bằng **1 trong 6 Component trực quan hóa** (Bước 5).
- **Vùng 4 (`y = 68%–79%`) — Dark Editorial Caption Box:** Hộp đen bo góc (`rgba(0,0,0,0.72)`) chứa **1–2 dòng chữ trắng đậm** giải thích bằng ngôn ngữ đời thường **HOẶC** đường dẫn cài đặt cụ thể (`Graphics → Advanced → Synchronization · off by default`) để kéo lượt Lưu (Save). Luôn chừa mép phải `>= 18%` (tránh cụm nút tương tác) và mép dưới `>= 21%` (tránh caption/thanh tiến độ TikTok).

---

### Bước 4 — Viết Kịch bản 4–5 Beat Siêu Cô đọng (`35–50s`) + Beat `"The Catch"` Trung thực
Mở [script-blueprints.md](./references/script-blueprints.md), chọn đúng 1 trong 4 khung (`M1`, `M2`, `M3`, `M4`) và viết kịch bản theo bảng 5 cột:
`| Mốc (s) | Beat Headline | Visual Component (Vùng 3) | Bottom Caption Box (Vùng 4) | Lời thoại Voice-over (Ngôn ngữ đời thường) |`

**4 Luật Sắt khi Viết Lời thoại & Nhịp dựng:**
1. **Nhịp cắt chặt `7–10s / beat`:** Tổng video nằm gọn trong **`35–50 giây`** (~`90–135` từ tiếng Anh hoặc `125–175` từ tiếng Việt ở tốc độ nói tự nhiên rõ chữ).
2. **Dịch thuật ngữ sang cơ chế đời thường:** KHÔNG đọc nguyên văn câu changelog kỹ thuật khô khan (*"ASTC asynchronous decode synchronization"*); dịch thẳng sang kết quả nhìn thấy được (*"Giải mã texture không còn phải đợi GPU sau từng ảnh nữa — khung hình phẳng lì 16 ms"*).
3. **Beat Trung thực (`The catch` / `My test`):** Luôn phân định rõ số liệu nhà phát triển (*"dev đo được..."*) với kết quả tự test (*"my test trên S23 Ultra"*), và thẳng thắn chỉ ra hạn chế thực tế (*"Cần 12 GB RAM"*, *"Bản thử nghiệm sớm — CHƯA CHƠI ĐƯỢC"*) để xây uy tín lâu dài.
4. **Kết Bản địa TikTok (KHÔNG để lọt CTA YouTube):**
   - Dùng **Seamless Visual Loop** (quay về đúng khung Hook `VS` như `#49` để tăng tỷ lệ xem lặp), **HOẶC**
   - Outro 3 giây gọn: 1 câu chốt + CTA bản địa TikTok (`Lưu lại để cài` / `Comment tên chip máy bạn đang dùng để mình check`) — **TUYỆT ĐỐI KHÔNG** dùng thẻ `SUBSCRIBED 🔔` hay lời kêu gọi `"Like and subscribe"` / `"Full breakdown on my YouTube"` trên TikTok (dữ liệu 109 video chứng minh nhóm nhắc YouTube/Subscribe tụt xuống **`0.61x` median**!).

---

### Bước 5 — Chọn & Lắp ráp 6 Component Trực quan hóa (Thay thế Slide Chữ Thuần)
**Quy tắc cốt lõi:** Mỗi mục kỹ thuật không quay được bằng gameplay đều **PHẢI** biến thành 1 sơ đồ động (`Micro-Diagram` — render dễ dàng bằng **Remotion v4 / React + SVG** trong `emulator_bot/` hoặc `custom_video_bot/`):
1. **Stacked Category Cards** *(Phân loại 2–3 khái niệm ở Hook 0–3s, có bìa game + mã màu riêng — mẫu `#42`)*.
2. **Symmetrical Code-Flow Diagram** *(So sánh 2 cơ chế kỹ thuật bằng chung 1 khung `Input → [Icon hành động] → Output` + bộ đếm `Match %` / mã code thật — mẫu `#42`)*.
3. **Split Contrast `VS` Card** *(Nghịch lý 2 con số đối lập cực đại ở 0–3s nối bởi huy hiệu tròn `VS` — mẫu `#49`)*.
4. **Micro-Charts & Reconstructed Settings UI** *(Biểu đồ đường `Frame time 16 ms`, thẻ nút gạt Settings, thanh `[0][1][2][3]` + dải filmstrip Frame Skip, thanh RAM giải phóng — mẫu `#12`, `#29`)*.
5. **Real Handheld Proof / Magnified Telemetry HUD** *(Ảnh/clip tay cầm điện thoại thật đặt trước trang GitHub release, HOẶC phóng to khung thông số `FPS / 1%L / GPU / TEMP / Driver` lên góc trên trái — mẫu `#90`, `#50`, `#12`, `#3`)*.
6. **Honest Catch Stamp** *(Thẻ tối màu đóng con dấu đỏ nghiêng `NOT PLAYABLE YET` / `NEEDS 12 GB RAM` — mẫu `#49`)*.

*(Xem thông số thiết kế chi tiết và cấu trúc props Remotion cho từng component trong [visual-components-spec.md](./references/visual-components-spec.md).)*

---

### Bước 6 — Caption, 4–5 Hashtag Sạch & Vòng lặp Bình luận Phần cứng
- **Caption (2–3 câu siêu gọn, KHÔNG nhồi link/lời mời sang YouTube):**
  - Câu 1: Nêu thẳng kết quả đột phá hoặc nghịch lý chính + 1 emoji ngách (`🎮`, `⚡`, `🍌`).
  - Câu 2: Tóm tắt 2–3 điểm đắt nhất kèm con số cụ thể (`45.8 → 88.7 FPS`, `87 games`, `6 GB vs 32 MB`).
  - Câu 3 (tùy chọn): 1 câu hỏi phần cứng cực dễ trả lời bằng 2–3 chữ (`Máy bạn dùng Snapdragon, Dimensity hay Exynos? Comment bên dưới nhé!`).
- **Hashtag:** Đúng **`4–5` hashtag sạch** (trung vị `910` views so với `718` của nhóm spam `10+` hashtag), **không dùng `#fyp`, `#foryou`, `#viral`**, kiểm tra không tách dấu cách hỏng tag (tránh lỗi `#pc gaming` như `#50`).
- **Seeding 24h đầu:** Chủ động trả lời trực tiếp các bình luận hỏi tên app, hỏi tương thích chip (`Dimensity`, `Helio`, `Mali`, `Exynos`), hỏi cách sửa lỗi crash — và gom câu hỏi so sánh nhiều người hỏi nhất (ví dụ `"peanuts vs eden?"`) thành video Head-to-Head kế tiếp (`[R-09]`).

---

### Bước 7 — Cổng Kiểm duyệt Rubric 100 Điểm (Bắt Buộc Trước Khi Render / Đăng)
Chấm điểm kịch bản & storyboard trước khi dựng; chỉ xuất bản khi đạt **`>= 80/100`** và **`0` lỗi tử huyệt**:

| Tiêu chí | Điểm tối đa | Chuẩn đạt tối đa |
|---|---:|---|
| 1. Sức mạnh Chủ đề & Đòn bẩy Đột phá | **20 đ** | Đạt ≥ 1 trong 5 Đòn bẩy Đột phá (hoặc thuộc nhóm Conceptual Explainer / H2H / Contrast); không phải patch thẩm mỹ nhỏ hay cảnh báo sợ hãi. |
| 2. Cover Poster & Hook 0–3s (0 ma sát) | **25 đ** | Có Cover Poster 4 lớp rõ nét; 3s đầu hiện ngay con số/thẻ đối lập/cảnh máy thật — hiểu ngay trong 1s dù tắt tiếng. |
| 3. Thiết kế 4 Vùng & Mật độ Micro-Diagram | **25 đ** | Đúng 9:16 dọc; giữ cố định Pill Vùng 1; **100% beat giữa có Visual Proof/Micro-Diagram riêng** (0 slide gạch đầu dòng khô khan); Safe Zone chuẩn. |
| 4. Nhịp kịch bản (`35–50s`), Ngôn ngữ Đời thường & Trung thực | **15 đ** | Đúng khung `35–50s` (`7–10s/beat`); dịch thuật ngữ dễ hiểu; tách bạch số liệu dev vs tự test / có beat `The catch` trung thực. |
| 5. Tối ưu Bản địa TikTok (CTA, Save Trigger, 4–5 Hashtag) | **15 đ** | Có đường dẫn cài đặt / sơ đồ đáng Lưu (Save), kết Loop mượt hoặc CTA bản địa TikTok (0 chữ `Subscribe`/`YouTube`), đúng `4–5` hashtag sạch. |
| **Tổng điểm chuẩn xuất bản** | **100 đ** | **Bắt buộc `>= 80/100` và `0` lỗi tử huyệt** *(tử huyệt: video ngang 16:9, dài > 90s lê thê, chỉ đọc chữ không có micro-diagram, để lọt nút `SUBSCRIBED`/kêu sang YouTube trên TikTok, hoặc làm bài cảnh báo mã độc/scam lệch ngách)*. |
