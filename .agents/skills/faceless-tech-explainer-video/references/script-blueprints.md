# Bộ 4 Khung Kịch bản Beat-by-Beat Chuẩn `@muaz_emulation` (`script-blueprints.md`)

> **Nguồn kiểm chứng:** Toàn bộ 109 video & 9 video mổ xẻ 10 trục của `@muaz_emulation` (`median_views = 863`, Top Outlier `5.4K–34.8K`).  
> **Cách dùng:** Chọn đúng 1 Blueprint (`M1`–`M4`) khớp với loại chủ đề → điền vào bảng 5 cột → đối chiếu 6 Micro-Diagram tại [visual-components-spec.md](./visual-components-spec.md) → chấm Rubric `>= 80/100`.

---

## Blueprint M1 — Breakthrough Changelog Editorial (`35–45s`, 4–5 Beat)
*Dùng cho bản cập nhật giả lập/app có ít nhất 1 Đòn bẩy Đột phá (hỗ trợ Mali/Exynos, Frame Gen, 2x FPS, 2-engine, AOT).*
- **Case Study kiểm chứng:** `#50` DroidDeck 0.7.0 (`22.6K`, `36s`, `2.16%` Save), `#12` Lemon 1.6 (`5.5K`, `42s`, **`3.08%` Save**), `#29` Hokkaido 0.7.0 (`5.4K`, `41s`, `2.59%` Save), `#3` Peanuts Native 0.1.9 (`2.5K`, `36s`, `1.76%` Save).

| Mốc (s) | Beat Headline (Vùng 2) | Visual Component (Vùng 3) | Bottom Caption Box (Vùng 4) | Nhiệm vụ Lời thoại |
|---|---|---|---|---|
| **00:00 – 00:05** | `[Tên App + Version]` + Số khủng (`60.2 FPS` / `2 ENGINES`) | `HandheldProofOverGitHub` (tay cầm điện thoại thật đặt trước trang GitHub Release) HOẶC gameplay thật gắn chữ nghiêng vàng `NATIVE`. | Câu 1 đập thẳng đột phá phá rào cản (`"Không còn độc quyền Snapdragon nữa — đã chạy trên Mali!"`). | Công bố bản cập nhật + 1 kết quả đột phá lớn nhất trong ≤ 12 từ. |
| **00:05 – 00:16** | `[Tính năng Đinh #1 — 2–4 từ]` (vd: `60 FPS on my S23 Ultra` / `Immediate GPU fences`) | `MagnifiedHUD` (bảng telemetry zoom `FPS / 1%L / Driver`) HOẶC `SettingsToggleCard` (nút gạt UI sắc nét). | Ghi rõ đường dẫn cài đặt (`Graphics → Advanced → Synchronization · off by default`) hoặc nhãn `my test` để kích Save! | Dịch tính năng #1 sang lợi ích thực tế & chỉ đúng nơi bật/tắt. |
| **00:16 – 00:28** | `[Tính năng Ngầm #2 — 2–4 từ]` (vd: `Faster textures` / `Frame skip` / `Strip HUD`) | `FrameTimeChartCard` (đường phẳng `16 ms`) HOẶC `Filmstrip` `[0][1][2][3]` HOẶC demo UI thanh Strip HUD 1 dòng. | 1 câu ngôn ngữ đời thường giải thích cơ chế (`"Giải mã texture không còn đợi GPU nên khung hình phẳng lì 16 ms"`). | Biến thay đổi kỹ thuật khó hiểu thành hình ảnh trực quan ai cũng hiểu. |
| **00:28 – 00:37** | `[Tính năng #3 / The catch]` (vd: `Memory comes back` / `Updates in place`) | Thanh RAM giải phóng / danh sách game mới hỗ trợ / lưu ý giữ nguyên save cũ hoặc điều kiện RAM. | Nêu rõ giới hạn thật nếu có (`"Bản thử nghiệm sớm"`, `"Giữ nguyên toàn bộ file save cũ"`). | Chốt thêm giá trị phụ + chứng minh sự trung thực khách quan. |
| **00:37 – 00:42** | `[Chốt gọn 2 dòng]` | Outro bản địa TikTok: thẻ `LƯU LẠI 🔖` + câu hỏi chip máy (KHÔNG dùng nút `SUBSCRIBED` của YouTube!). | Chân trang tên máy test (`Galaxy S23 Ultra · Snapdragon 8 Gen 2`). | Kêu gọi lưu video lại để cài và hỏi tên chip máy của người xem dưới bình luận. |

---

## Blueprint M2 — 3-Way Conceptual Tech Explainer (`42–50s`, Kéo Like `> 5%` & Save `> 2.4%`)
*Dùng cho chủ đề evergreen phân biệt 2–3 khái niệm công nghệ/giả lập hay bị nhầm lẫn (`Port vs Decomp vs Recomp`, `x86 vs ARM`, `Turnip vs System Driver`, `JIT vs AOT`).*
- **Case Study kiểm chứng:** `#42` Port vs Decomp vs Recomp (`20.5K`, `50s`, **`5.44%` Like**, **`2.47%` Save**), `#18` Turnip Driver (`1.26K`).

| Mốc (s) | Beat Headline (Vùng 2) | Visual Component (Vùng 3) | Bottom Caption Box (Vùng 4) | Nhiệm vụ Lời thoại |
|---|---|---|---|---|
| **00:00 – 00:05** | `[Lợi ích tổng — 3–4 từ]` (`Old games, no emulator`) | `StackedCategoryCards`: 3 thẻ màu xếp chồng (`Xanh / Vàng / Hồng`), mỗi thẻ gắn bìa 1 game huyền thoại + từ khóa in hoa khổng lồ. | `"3 cách chạy game cũ không cần giả lập — và chúng hoàn toàn khác nhau."` | Nêu ngay 3 khái niệm và phá lầm tưởng rằng chúng giống nhau. |
| **00:05 – 00:16** | `[Khái niệm 1 — 1 từ]` (`Port`) | `SymmetricalCodeFlowDiagram` tông **Xanh**: `Source code gốc → [Compiler] → App mới`. | `"Port bắt đầu từ chính mã nguồn gốc của hãng làm game."` | Giải thích nhanh khái niệm 1 trong 1–2 câu đời thường. |
| **00:16 – 00:30** | `[Khái niệm 2 — 1 từ]` (`Decomp`) | **Cùng khung sơ đồ** đổi sang tông **Vàng** + bộ đếm `Match 0%`: `Machine code (hex) → [Bút chì: By fans] → Readable code`. | `"Fan viết lại từng hàm cho tới khi biên dịch khớp từng byte y hệt bản gốc."` | So sánh trực quan nhờ giữ nguyên hộp đầu vào/ra, chỉ đổi icon giữa. |
| **00:30 – 00:44** | `[Khái niệm 3 — 1 từ]` (`Recomp`) | **Cùng khung sơ đồ** đổi sang tông **Hồng**: `Machine code (hex) → [Bánh răng: A tool] → Generated C code (ctx->r29...)`. | `"Công cụ dịch tự động thẳng sang mã native không cần người viết tay."` | Đẩy cao trào Aha-moment khi người xem thấy rõ khác biệt `By fans` vs `A tool`. |
| **00:44 – 00:50** | `[A · B · C / giờ bạn đã rõ]` | Thẻ tóm tắt 3 màu + CTA bản địa TikTok (`Lưu lại bảng này 🔖` / `"Theo bạn cách nào chạy mượt nhất?"`). | Câu hỏi tranh luận kỹ thuật nhẹ (`"Cách nào hiệu năng cao nhất — Port, Decomp hay Recomp?"`). | Kích hoạt bình luận tranh luận kiến thức tự nhiên như comment 20 likes dưới `#42`. |

---

## Blueprint M3 — Impossible Hardware Contrast + Honest Catch Loop (`35–40s`)
*Dùng cho dự án homebrew/port "không tưởng", kỷ lục phần cứng, hoặc tin đồn công nghệ cần xác minh thực hư.*
- **Case Study kiểm chứng:** `#49` Dark Souls Remastered `6 GB RAM` vs PS2 `32 MB RAM` (`8,986` views, `37s`, `10.41x`, Seamless Loop), `#48` Banana Native 12 GB RAM check (`8,729` views, `10.11x`).

| Mốc (s) | Beat Headline (Vùng 2) | Visual Component (Vùng 3) | Bottom Caption Box (Vùng 4) | Nhiệm vụ Lời thoại |
|---|---|---|---|---|
| **00:00 – 00:04** | `[Câu hỏi nghịch lý 4–5 từ]` (`Dark Souls on a PS2?`) | `SplitContrastVSCard`: Nửa trên game + pill trắng **`6 GB RAM`** ↔ nút **`VS`** ↔ nửa dưới viền vàng + pill trắng **`32 MB RAM`**. | `"Một game đòi 6 GB RAM chạy trên máy chỉ có 32 MB RAM?"` | Đập thẳng nghịch lý chênh lệch phần cứng hàng trăm lần trong 3 giây. |
| **00:04 – 00:13** | `[Bằng chứng thực tế #1]` (`Firelink Shrine, on PS2`) | Clip chạy thật màn đầu tiên ngay trên giả lập / thiết bị thử nghiệm. | `"Đây là cảnh thật đang chạy trên engine homebrew tự viết cho PS2."` | Dập tắt nghi ngờ "clickbait" bằng hình ảnh chuyển động thật ngay giây 5. |
| **00:13 – 00:24** | `[Con số ấn tượng #2]` (`Early build, same scene` + **`30 FPS`** vàng lớn) | Cảnh gameplay thứ 2 + chữ nhấn nổi bật cơ chế cốt lõi (`HAND-WRITTEN CODE` / `26,503 SHADERS TRANSLATED`). | Giải thích ngắn lý do tại sao nó chạy được (cắt giảm tài nguyên / viết lại engine / dịch shader). | Cung cấp chiều sâu kỹ thuật kích thích game thủ tranh luận ở bình luận. |
| **00:24 – 00:34** | **`The catch`** *(Bắt buộc)* | `HonestCatchStamp`: Bìa game tối + **con dấu đỏ nghiêng `NOT PLAYABLE YET`** (hoặc `NEEDS 12 GB RAM`). | `"Vẫn chỉ là bản thử nghiệm rất sớm, chưa chơi trọn vẹn được và chưa test trên máy PS2 thật."` | Trung thực 100% — biến người xem hoài nghi thành fan tin tưởng tuyệt đối. |
| **00:34 – 00:38** | *(Seamless Visual Loop)* | Trượt mượt quay lại đúng khung `SplitContrastVSCard` (`6 GB RAM` vs `32 MB RAM`) của giây 0! | Không hiện thẻ Subscribe — câu nói cuối nối vần vào câu mở đầu. | Tối đa hóa tỷ lệ xem lặp (Loop Retention) trên FYP TikTok. |

---

## Blueprint M4 — Counter-Intuitive Pro-Tip & Head-to-Head Benchmark (`28–45s`)
*Dùng cho mẹo tối ưu ngược trực giác hoặc bài test đối đầu 2 app / 2 driver trên cùng 1 máy thật.*
- **Case Study kiểm chứng:** `#104` GameNative vs GameHub DMC4 (`23.7K`, `27.46x`), `#86` AI Frame Gen giảm pin còn 1/3 (`13.9K`, `16.11x`), `#90` GameHub v6.0.1 Beta `36 → 72 FPS` (`34.8K`, `40.32x`, `~27s`).

| Mốc (s) | Beat Headline (Vùng 2) | Visual Component (Vùng 3) | Bottom Caption Box (Vùng 4) | Nhiệm vụ Lời thoại |
|---|---|---|---|---|
| **00:00 – 00:04** | `[Mệnh đề đối đầu / Mẹo sốc]` (`GameNative vs GameHub` / `Pin tụt còn 1/3!`) | Split màn hình 2 bên (trên/dưới) cùng 1 cảnh game + **2 khung Telemetry HUD phóng to** (hoặc `Before 36 FPS → After 72 FPS`). | `"Cùng máy, cùng driver, cùng thiết lập — nhưng kết quả khác một trời một vực."` | Khóa người xem bằng lời hứa so sánh công bằng hoặc mẹo tiết kiệm pin/tăng FPS ngay lập tức. |
| **00:04 – 00:20** | `[Thử nghiệm thực tế / Quy trình 2 bước]` | Chạy đồng thời 2 khung đối chiếu (hoặc quay trực tiếp thao tác: *Bước 1 Khóa 30 FPS → Bước 2 Mới bật Frame Gen*). | Ghi thông số phần cứng & phiên bản rõ ràng (`S23 Ultra · Turnip R5 · DXVK 2.7.1`). | Trình bày bằng chứng số liệu mắt thấy tai nghe — tránh dùng nhạc game dính bản quyền. |
| **00:20 – 00:35** | `[Bảng tổng kết Người thắng]` | Bảng so sánh 2 cột sạch (`Avg FPS`, `1% Low`, `Nhiệt độ °C`, `Công suất W`) tô xanh/vàng bên thắng. | Chốt 1 quy tắc dễ áp dụng ngay (`"Khóa FPS trước, bật Frame Gen sau — mượt y hệt mà mát hơn hẳn"`). | Đẩy tỷ lệ Bookmark (`Save`) nhờ bảng thông số & công thức cài đặt rõ ràng. |
| **00:35 – 00:42** | `[CTA Chọn trận đấu tiếp theo]` | Thẻ kết gọn hiển thị 2 app/game kế tiếp. | `"Bạn muốn mình test kèo nào tiếp theo (vd: Peanuts vs Eden)? Comment nhé!"` | Kích hoạt Comment-to-Content Flywheel (`[R-09]`) ngay trên kênh. |

---

## Bảng Đối chiếu Thực chiến: Cùng Chủ đề, Tại sao Bản Thắng gấp 10x–20x Bản Thua? (`@muaz_emulation`)

| Cặp đối chiếu | Bản Thắng | Bản Thua | Bài học Cốt lõi |
|---|---|---|---|
| **Cùng tin `GTA 6` (40s dọc)** | `#25` *GTA 6 trên giả lập PS5?* (`1,376` views) & `#13` *Leonida Xbox Recomp* (`1,327` views) | `#17` *GTA 6 PC là mã độc / Scam alert* (`131` views, **`0` likes**) | **Gấp 10.5x:** Khán giả công nghệ muốn **tiến độ giả lập/cơ chế kỹ thuật thật**, KHÔNG muốn bài PSA cảnh báo virus/PowerShell lệch cảm xúc. |
| **Cùng đăng đợt mới nhất** | `#3` *Peanuts Native 0.1.9* (`2,496` views, **dọc 9:16 `36s`**) | `#1` *Silksong 116 FPS* (`286` views, **ngang 16:9 `137s`** + nút `SUBSCRIBED ✓`) | **Gấp 8.7x:** Dù `#1` có đồ họa 3D cực đẹp, việc repost nguyên bản **16:9 dài >2 phút từ YouTube** giết chết phân phối trên TikTok. |
| **Cùng giai đoạn Editorial 4 vùng** | `#50` *DroidDeck 0.7.0 hỗ trợ Mali* (`22.6K`, `2.16%` Save) & `#12` *Lemon 1.6 Frame Gen Mali* (`5.5K`, `3.08%` Save) | `#7` *EmuCoreX 0.6.3 thêm kho theme* (`221` views) | **Gấp 25x–102x:** Đột phá mở rộng phần cứng/hiệu năng (`Mali`, `Frame Gen`) ăn đứt cập nhật giao diện thẩm mỹ nhỏ. |
| **Raw CapCut vs Editorial 4 vùng** | `#42` (`5.44%` Like, `2.47%` Save), `#12` (`4.87%` Like, `3.08%` Save) | `#90` (`1.35%` Like, `0.33%` Save — dù view 34.8K) | **Save gấp 7x–9x:** Micro-Diagram + hộp phụ đề đường dẫn cài đặt biến người xem lướt qua thành người bấm Lưu & Follow trung thành. |
