# 4 Khung Kịch bản Thực chiến (`script-blueprints.md`)

> **Nguồn kiểm chứng:** Rút trực tiếp từ 109 video & 9 video mổ xẻ sâu của `@muaz_emulation` (`#50` 22.6K, `#42` 20.5K, `#49` 9.0K, `#12` 5.5K, `#29` 5.4K, `#3` 2.5K, `#90` 34.8K, `#104` 23.7K, `#86` 13.9K).  
> **Nguyên tắc chung:** Mọi khung đều dựng **dọc 9:16**, dài **`35–50 giây`**, nhịp **`7–10s / beat`**, không chứa CTA `"Like & Subscribe"` / `"Sang YouTube xem"` trên bản đăng TikTok.

---

## Blueprint M1 — Breakthrough Changelog Breakdown (`36–42 giây`)
*Dùng cho bản cập nhật giả lập/app có ≥ 1 trong 5 Đòn bẩy Đột phá (hỗ trợ Mali/non-Snapdragon, 2x FPS/Frame Gen, Switch 2/AOT, tính năng mới lớn).*  
*Case Study kiểm chứng:* `#50` DroidDeck 0.7.0 (`22.6K`, `36s`, `2.16%` Save) · `#12` Lemon 1.6 (`5.5K`, `42s`, **`3.08%` Save**) · `#29` Hokkaido 0.7.0 (`5.4K`, `41s`, `2.59%` Save) · `#3` Peanuts Native 0.1.9 (`2.5K`, `36s`, `1.76%` Save).

| Mốc (s) | Vùng 2 (Headline) | Vùng 3 (Visual Component) | Vùng 4 (Bottom Caption Box) | Lời thoại Voice-over mẫu |
|---|---|---|---|---|
| **00:00 – 00:04** | `[App + Ver]` + Số đột phá vàng (`60.2 FPS` / `40+ FIXES`) | **Handheld Proof over GitHub** (tay cầm máy thật mở app trên nền trang GitHub Release) hoặc clip gameplay + nhãn `NATIVE`. | `[1 câu phá rào cản lớn nhất, vd: "Không còn độc quyền Snapdragon nữa"]` | `"[Tên App + bản] vừa ra mắt — và lần này [lợi ích lớn nhất: Frame Gen cuối cùng đã chạy trên Mali / không còn chỉ dành cho Snapdragon]."` |
| **00:04 – 00:14** | `[Tính năng 1 — 2–4 từ]` (vd: `60 FPS on S23 Ultra` / `2 Engines`) | **Magnified Telemetry HUD** (`FPS 60 · 1%L 56 · Driver`) HOẶC **Sơ đồ 2 Engine** + thẻ game gắn nhãn. | `"[Số liệu rõ ràng + gắn nhãn 'dev đo' hoặc 'mình tự test']"` | `"Theo số đo [của dev / mình test trên máy thật], [tên game] nhảy từ [X] lên [Y] FPS — giữ mượt ngay cả cảnh nặng."` |
| **00:14 – 00:25** | `[Tính năng 2 — 2–4 từ]` (vd: `Immediate GPU fences` / `Frame skip`) | **Settings Toggle Card** (vẽ lại đúng nút gạt) HOẶC **Filmstrip `[0][1][2][3]`** / UI tab kho game mới. | **`[Đường dẫn menu để kéo Save: "Settings → Advanced → Bật mục X"]`** | `"Ngoài ra bản mới thêm [tính năng 2]. Bạn chỉ cần vào đúng đường dẫn mình để ở dưới màn hình để bật — lưu clip lại kẻo quên."` |
| **00:25 – 00:35** | `[Cải tiến ngầm / The catch]` (vd: `Faster textures` / `Strip HUD`) | **Frame Time Chart (`16 ms`)** / **Thanh RAM freed** / **Strip HUD 1 dòng** + ghi chú hạn chế thực tế nếu có. | `"[Dịch thuật ngữ ra 1 câu đời thường: Giải mã texture không còn chờ GPU]"` | `"Điểm ăn tiền nữa là [giải thích cơ chế bằng 1 câu siêu dễ hiểu], nên máy đỡ khựng hẳn — [chú ý giới hạn RAM/chip nếu có]."` |
| **00:35 – 00:41** | `[Câu chốt 2 dòng]` (`Cập nhật đè — giữ nguyên save`) | **TikTok-Native Outro** (2 thẻ `LƯU LẠI 🔖` + `COMMENT CHIP MÁY 💬`) + footer thiết bị test. | `"[Câu hỏi phần cứng 1 dòng]"` | `"Cập nhật đè trực tiếp không mất save. Máy bạn đang dùng chip Snapdragon, Dimensity hay Exynos? Comment bên dưới để mình check nhé!"` |

---

## Blueprint M2 — 3-Way Conceptual Tech Explainer (`45–50 giây` · Tỷ lệ Like & Save Cao Nhất)
*Dùng để giải thích và phân biệt 2–3 khái niệm kỹ thuật evergreen mà cộng đồng hay nhầm (`Port vs Decomp vs Recomp`, `x86 vs ARM`, `Turnip vs Driver gốc`, `Emulator vs AOT Native`, `DXVK vs VKD3D`).*  
*Case Study kiểm chứng:* `#42` Port vs Decomp vs Recomp (**`20.5K`**, `50s`, **`5.44%` Like**, **`2.47%` Save**; nhóm trụ cột có **median `7,582` = `8.79x`** toàn kênh!).

| Mốc (s) | Vùng 2 (Headline) | Vùng 3 (Visual Component) | Vùng 4 (Bottom Caption Box) | Lời thoại Voice-over mẫu |
|---|---|---|---|---|
| **00:00 – 00:04** | `Chơi game cũ, không giả lập` *(3–5 từ)* | **Stacked Category Cards:** 3 thẻ ngang mã màu riêng (`Xanh: Khái niệm 1` · `Vàng: Khái niệm 2` · `Hồng: Khái niệm 3`) kèm 3 bìa game huyền thoại. | `"3 cách chạy game cũ — nhìn giống nhau nhưng khác hoàn toàn"` | `"[A], [B] và [C] — 3 cách chơi game cũ không cần giả lập, nhưng 90% game thủ hay gọi nhầm làm một."` |
| **00:04 – 00:16** | `[Khái niệm 1]` (màu Xanh) | **Code-Flow Diagram (Biến thể Xanh):** `Source code gốc → [Hãng game / Dev] → Bản chạy thẳng`. | `"[1 câu định nghĩa ngắn gọn dưới 12 từ]"` | `"Đầu tiên là [Khái niệm 1]: làm trực tiếp từ mã nguồn gốc của hãng nên chạy nhẹ và chuẩn nhất — ví dụ [tên game nổi tiếng]."` |
| **00:16 – 00:30** | `[Khái niệm 2]` (màu Vàng) | **Code-Flow Diagram (Biến thể Vàng — giữ nguyên tọa độ!):** `Machine code (hex) → [Vòng tròn Bút chì: By fans] → Readable code` + pill `Match 0% → 100%`. | `"Cộng đồng viết lại từng hàm cho tới khi khớp từng byte gốc"` | `"Thứ hai là [Khái niệm 2]: không có mã nguồn, fan phải dịch ngược mã máy thành code đọc được, sửa tới khi khớp 100% byte gốc — tốn hàng năm nhưng mod được mọi thứ."` |
| **00:30 – 00:44** | `[Khái niệm 3]` (màu Hồng) | **Code-Flow Diagram (Biến thể Hồng — giữ nguyên tọa độ!):** `Machine code → [Vòng tròn Bánh răng: A tool] → Generated C code (ctx->r29...)`. | `"Công cụ dịch tự động mã máy sang code chạy gốc chỉ trong vài phút"` | `"Còn [Khái niệm 3] là cho công cụ tự dịch thẳng mã máy sang code gốc — nhanh gấp trăm lần, miễn bạn có file game hợp lệ của mình."` |
| **00:44 – 00:50** | `[A · B · C] / giờ bạn đã rõ` | **Outro bảng tóm tắt mini 3 màu** (đáng chụp màn hình / bấm Lưu!) + câu hỏi tranh luận. | `"Theo bạn cách nào ngon nhất về hiệu năng? Comment bên dưới 👇"` | `"Tóm gọn trong 1 bảng cho bạn lưu lại. Còn bạn, bạn thích [A], [B] hay [C] hơn — comment mình biết nhé!"` |

---

## Blueprint M3 — Impossible Hardware Contrast + Honest Catch Loop (`35–40 giây`)
*Dùng cho tin công nghệ/homebrew/port game gây sốc hoặc câu hỏi nóng (`Dark Souls 6 GB trên PS2 32 MB`, `GTA 6 có chạy được trên giả lập PS5?`, `Điện thoại có quạt tản nhiệt chất lỏng`).*  
*Case Study kiểm chứng:* `#49` Dark Souls PS2 (**`9.0K`**, `37s`, `3.14%` Like, kết Loop mượt) · `#48` Banana Native 12 GB RAM check (**`8.7K`**) · `#25` GTA 6 PS5 Emulator (`1.38K`).

| Mốc (s) | Vùng 2 (Headline) | Vùng 3 (Visual Component) | Vùng 4 (Bottom Caption Box) | Lời thoại Voice-over mẫu |
|---|---|---|---|---|
| **00:00 – 00:04** | `[Câu hỏi nghịch lý 4–5 từ]` (vd: `Dark Souls trên PS2?`) | **Split Contrast `VS` Card:** Trên `[Game A + pill trắng 6 GB RAM]` ↔ vòng tròn **`VS`** ↔ Dưới viền vàng `[Máy B + pill trắng 32 MB RAM]`. | `"[Nhấn chênh lệch gấp X lần]"` | `"[Game A] đòi tận [6 GB RAM]. Còn [máy B] chỉ có [32 MB] — nhưng vẫn có người đang port nó sang thật."` |
| **00:04 – 00:14** | `[Bằng chứng thực tế]` (`Firelink Shrine, trên PS2`) | Clip gameplay chạy thật trong khung bo góc sắc nét. | `"[Mô tả rõ cảnh đang xem & môi trường chạy thật]"` | `"Cảnh bạn đang thấy chính là [tên màn game] chạy trên engine tự viết cho [máy B] trong trình giả lập."` |
| **00:14 – 00:24** | `[Cơ chế / Con số nổi bật]` + số vàng khổng lồ (`30 FPS`) | Clip gameplay cận cảnh + chữ nhấn lớn **`HAND-WRITTEN CODE`** hoặc thông số nổi bật. | `"[Tại sao làm được điều tưởng như bất khả thi này?]"` | `"Dự án đạt quanh [30 FPS] nhờ [viết lại bộ dựng hình/cơ chế nén], một bước tiến cực điên rồ cho cộng đồng homebrew."` |
| **00:24 – 00:34** | **`The catch` (Thực tế cần biết)** | **Honest Catch Stamp:** Thẻ bìa game tối màu đóng **con dấu đỏ nghiêng `CHƯA CHƠI ĐƯỢC`** / `CẦN 12 GB RAM`. | `"[Nêu thẳng 2 hạn chế thực tế: bản thử sớm / chưa test máy thật]"` | `"Nhưng thực tế cần biết: đây vẫn mới là bản thử nghiệm rất sớm, chưa chơi trọn game được và cần file game PC gốc của bạn."` |
| **00:34 – 00:37** | **Seamless Visual Loop** | Trượt mượt quay lại đúng thẻ `Split Contrast VS Card` (`6 GB RAM VS 32 MB RAM`) nối câu đầu! | `"Bạn nghĩ máy [B] thật có tải nổi không?"` | *"...nên câu hỏi vẫn còn bỏ ngỏ — vì [nối mượt thẳng về câu giây 0: Game A đòi tận 6 GB RAM...]."* |

---

## Blueprint M4 — Counter-Intuitive Pro-Tip hoặc Head-to-Head Benchmark (`28–42 giây`)
*Dùng cho mẹo tối ưu 1 bước phản trực giác (`Cap FPS trước rồi mới bật AI giảm pin còn 1/3`) HOẶC so kè 2 công cụ/driver trên cùng 1 game (`GameNative vs GameHub`, `Peanuts Native vs Eden`, `Turnip R5 vs Driver gốc`).*  
*Case Study kiểm chứng:* `#104` GameNative vs GameHub (**`23.7K`**, `27.46x`) · `#86` AI Frame Gen giảm pin còn 1/3 (**`13.9K`**, `16.11x`) · `#90` GameHub Frame Gen `36 → 72 FPS` (**`34.8K`**, `~27s`).

| Mốc (s) | Vùng 2 (Headline) | Vùng 3 (Visual Component) | Vùng 4 (Bottom Caption Box) | Lời thoại Voice-over mẫu |
|---|---|---|---|---|
| **00:00 – 00:03** | `[A] VS [B]` hoặc `Bật sai = tụt pin gấp 3` | **Split-Screen 2 nửa trên/dưới** (cùng 1 game, cùng driver) HOẶC **Magnified Telemetry Cutout** (`FPS 36 → 72` / `PWR 9W → 3W`). | `"Cùng máy, cùng driver — kết quả khác hẳn"` | `"[App A] đấu [App B] trên cùng 1 máy, cùng 1 driver — kết quả chênh nhau bất ngờ."` *(hoặc: `"Đừng bật AI Frame Gen kiểu cũ — làm ngược lại 1 bước, pin giảm còn 1/3!"`)* |
| **00:03 – 00:15** | `Cách thường / Phe A` | Khung telemetry phóng to chỉ rõ FPS, nhiệt độ (`84°C`), mức ăn pin (`PWR`), hoặc đường `Frame time` gãy khúc. | `"[Chỉ rõ điểm nghẽn / lỗi phổ biến]"` | `"Nếu để mặc định [hoặc chạy trên App A], máy kéo tối đa tải khiến [nhiệt vọt / pin tụt / FPS chỉ X]."` |
| **00:15 – 00:28** | `Mẹo đúng / Phe B` | **Settings Toggle Card** đánh dấu bước đúng (`Bước 1: Giới hạn 30 FPS → Bước 2: Bật AI Frame Gen`) + bảng telemetry sau khi đổi (`60 FPS mượt, mát hơn`). | **`"[Công thức 1 dòng đáng Lưu: Khóa FPS trước → Bật Frame Gen sau]"`** | `"Đổi lại đúng 1 thao tác: [khóa FPS trước rồi mới bật AI / chuyển sang App B] — mượt y hệt nhưng pin ăn còn đúng 1/3 và máy mát hẳn."` |
| **00:28 – 00:35** | `Bảng tổng kết Winner` | Bảng so sánh 3 dòng siêu gọn (`FPS · Nhiệt độ · Pin`) khoanh xanh phe thắng. | `"Bạn muốn mình đấu kèo nào tiếp theo? Comment nhé 👇"` | `"Lưu lại bảng thông số này để cài cho máy bạn — và comment kèo so sánh tiếp theo bạn muốn xem!"` |
