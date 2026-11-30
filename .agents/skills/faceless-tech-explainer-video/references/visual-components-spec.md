# Quy chuẩn Thị giác, 4 Vùng An toàn & 6 Micro-Diagram (`visual-components-spec.md`)

> **Nguồn kiểm chứng:** Giải mã trực tiếp từ khung hình thực tế của `@muaz_emulation` (`#1`, `#3`, `#12`, `#29`, `#42`, `#49`, `#50`, `#90` và toàn lưới 109 cover).  
> **Tương thích trực tiếp:** Thiết kế sẵn để dựng bằng **Remotion v4 (React + Tailwind/CSS + SVG)** trong `emulator_bot/` và `custom_video_bot/`, hoặc CapCut / After Effects.

---

## 1. Hệ Màu & Nền Canvas (1 Tập = 1 Màu Chủ Đạo)

| Token | Giá trị chuẩn | Vai trò |
|---|---|---|
| `canvas.bg` | `#0A0D14` (hoặc `#0B0F19`) | Nền tối sâu tạo độ tương phản tối đa cho thẻ và chữ trắng/vàng |
| `canvas.glowTop` | `radial-gradient` tâm `(15%, 12%)`, opacity `0.22–0.30` theo `accent` | Quầng sáng ambient góc trên, giữ nền có chiều sâu không bị bệt đen |
| `canvas.glowBottom` | `radial-gradient` tâm `(85%, 78%)`, opacity `0.16–0.24` theo `accent` | Cân bằng ánh sáng nửa dưới |
| `card.surface` | `rgba(17, 24, 39, 0.88)` + `border: 1.5px solid rgba(255,255,255,0.12)` | Bề mặt hộp sơ đồ / UI card sắc nét |
| `caption.bg` | `rgba(0, 0, 0, 0.72)` + `border-radius: 18px` | Hộp phụ đề Vùng 4 sạch, dễ đọc trên mọi nền gameplay |
| `text.primary` | `#FFFFFF` | Tiêu đề mục & nội dung phụ đề chính |
| `text.metricHighlight` | `#FACC15` (vàng rực) hoặc `#4ADE80` (xanh lá giảm VRAM/tăng pin) | Con số hiệu năng gây sốc (`60.2 FPS`, `40+ FIXES`, `-55% VRAM`, `30 FPS`) |
| `stamp.warning` | `#EF4444` (đỏ viền dày, xoay `-8deg`) | Con dấu trung thực (`NOT PLAYABLE YET`, `NEEDS 12 GB RAM`) |

**Bảng màu chủ đạo (`accent`) gợi ý theo nhóm chủ đề:**
- **Switch / Switch 2 / AOT (`Hokkaido`, `Lemon`, `Banana Native`, `Peanuts Native`):** Vàng hổ phách `#F59E0B` hoặc Vàng chanh `#EAB308`.
- **PC on Android / PS5 / PS2 (`DroidDeck`, `CapyPS5`, `ARMSX2`, `Dark Souls PS2`):** Xanh Cobalt `#2563EB` / `#3B82F6`.
- **Conceptual Explainer (`Port vs Decomp vs Recomp`, `Turnip`, `x86 vs ARM`):** Tím Violet `#8B5CF6` (phối thêm Xanh `#38BDF8`, Vàng `#FACC15`, Hồng `#EC4899` cho 3 nhánh so sánh).
- **Xbox / Optimization (`Xendroid+`, giảm VRAM/Pin):** Xanh lá `#22C55E`.

---

## 2. Bản đồ Tọa độ 4 Vùng An Toàn (`1080 × 1920 px`)

```text
┌─────────────────────────────────────────────┐  y = 0% (0 px)
│   [Vùng trống an toàn trên cho UI TikTok]   │  0% – 10% (0 – 192 px)
├─────────────────────────────────────────────┤
│  VÙNG 1: Persistent Brand/Topic Pill        │  11% – 16% (210 – 307 px)
│  [Icon]  Hokkaido 0.7.0 / Lemon 1.6         │  (bo tròn full, cố định mọi beat)
├─────────────────────────────────────────────┤
│  VÙNG 2: Scene Headline (1–4 từ)            │  18% – 25% (345 – 480 px)
│  "Faster textures" / "Old games, no emu"    │  (56–76px ExtraBold, tracking -0.02em)
├─────────────────────────────────────────────┤
│                                             │
│  VÙNG 3: Center Visual Proof Stage          │  28% – 66% (537 – 1267 px)
│  (1 trong 6 Micro-Diagram / Handheld Proof) │  Chừa lề trái 6%, lề phải >= 14%
│                                             │  (khối tương tác quan trọng giữ x <= 82%)
├─────────────────────────────────────────────┤
│  VÙNG 4: Dark Editorial Caption Box         │  68% – 79% (1305 – 1516 px)
│  ┌───────────────────────────────────────┐  │  1–2 dòng chữ trắng đậm (34–40px)
│  │ "ASTC decoding no longer waits..."    │  │  Max 12–15 từ; lề phải chừa >= 18%
│  └───────────────────────────────────────┘  │
├─────────────────────────────────────────────┤
│   [Vùng UI TikTok: Caption, Âm thanh, Bar]  │  80% – 100% (1536 – 1920 px)
└─────────────────────────────────────────────┘
```

> **Lưu ý Safe Zone TikTok (`[R-05]`):** Luôn kiểm tra ảnh xuất ở 3 mốc (`00:02`, `50%`, `last 2s`) đảm bảo không có chữ nào trôi xuống dưới `y = 80%` hoặc tràn sang phải `x > 82%` (vùng cụm nút Like / Comment / Save / Share).

---

## 3. Quy chuẩn Ảnh Bìa Cover Poster (Thumbnail System — Giai đoạn 3 `#1–#51`)

Áp dụng cho khung hình đại diện (Cover / Frame `00:00`) giúp lưới profile trông đồng bộ như một tạp chí công nghệ:
1. **Top Strip (`y = 5%–11%`):** Icon vuông nhỏ (`48×48px`) + Tên App & Phiên bản trắng đậm trên nền tối (`Peanuts Native`, `Hokkaido 0.8.0`, `CapyPS5 0.2.0`).
2. **Power Headline (`y = 13%–44%`):** Font in hoa nén siêu dày (`Impact` / `Anton` / `Oswald Bold` / `Barlow Condensed Black`), 2–3 dòng, dòng quan trọng nhất tô **Vàng `#FACC15`** (hoặc **Xanh neon `#4ADE80`** cho `-55% VRAM`), kích thước `110–150px` đọc rõ ngay cả trên ô thumbnail nhỏ 3 cột!
3. **Tilted Sub-Ribbon (`y = 46%–55%`):** Hình chữ nhật trắng chữ đen đậm xoay nhẹ `-2.5deg` (`NATIVE ON ANDROID`, `+ FAST FUSION`, `PS5 EMULATOR`, `AFTER UPDATES`).
4. **Lower Third Proof (`y = 56%–96%`):** Một dải màu chủ đạo cắt chéo góc `-6deg` ở phía sau, đè lên trên là ảnh chụp nghiêng cửa sổ GitHub release + bàn tay cầm điện thoại chạy game/app thật (hoặc 3 thẻ `PORT / DECOMP / RECOMP`).

---

## 4. Thư viện 6 Component Trực quan hóa (Micro-Diagrams cho Vùng 3)

### Component 1 — `StackedCategoryCards` *(Phân loại 2–3 khái niệm ở Hook 0–3s · Mẫu `#42`)*
- **Cấu trúc:** 3 thẻ ngang xếp dọc (`height ~ 170px`, `gap: 20px`, `border-radius: 22px`), mỗi thẻ có viền sáng `2.5px` theo mã màu riêng (`#38BDF8` xanh, `#FACC15` vàng, `#EC4899` hồng) và nền tối mờ pha ảnh game.
- **Nội dung trong thẻ:** Trái đặt ảnh bìa game quen thuộc làm mỏ neo trí nhớ (`120×140px`, bo góc); phải đặt từ khóa in hoa khổng lồ (`PORT`, `DECOMP`, `RECOMP`) đồng màu viền.
- **Animation Remotion:** 3 thẻ trượt vào lần lượt cách nhau `4–6 frames` (stagger spring) ngay trong giây `0–1.5s`.

### Component 2 — `SymmetricalCodeFlowDiagram` *(Giải thích cơ chế kỹ thuật · Mẫu `#42`, `#29`)*
- **Cấu trúc:**
  - Hàng badge nhỏ trên cùng: `[TÊN NHÁNH màu chủ đạo]` + `[Chỉ số phụ, vd: Match 0% → 100%]`.
  - Hộp trên (`Input`): Bề mặt tối `#111827`, tiêu đề nhỏ xám (`Machine code`), hiển thị 2 dòng hex monospace cyan (`27BDFFE8 AFBF0014...`).
  - Trục nối giữa: Đường dọc chấm bi + **vòng tròn icon phát sáng đường kính `100px`** (bút chì vàng = *By fans*, bánh răng hồng = *A tool*, chip xanh = *AOT Compiler*) kèm nhãn ngắn bên cạnh.
  - Hộp dưới (`Output`): Hiển thị kết quả trực quan (`Readable code` hoặc dòng code C thật `ctx->r29 = ADD32(...)`).
- **Sức mạnh sư phạm:** Khi chuyển từ Beat A (`Decomp`) sang Beat B (`Recomp`), **giữ nguyên 100% vị trí hộp trên và hộp dưới**, chỉ đổi màu + icon giữa để mắt người xem lập tức thấy điểm khác biệt cốt lõi!

### Component 3 — `SplitContrastVSCard` *(Nghịch lý định lượng 0–3s · Mẫu `#49`)*
- **Cấu trúc:** 2 khung bo góc chồng dọc ngăn bởi 1 huy hiệu tròn đen viền trắng chữ **`VS`** ở chính giữa (`84×84px`).
  - Khung trên: Ảnh game/thiết bị A + nhãn góc trên trái (`Dark Souls Remastered`) + **pill trắng chữ đen cực đậm ở góc dưới phải (`6 GB RAM`)**.
  - Khung dưới (viền vàng sáng nhấn mạnh phe yếu thế): Ảnh thiết bị B (`PlayStation 2`) + **pill trắng chữ đen cực đậm (`32 MB RAM`)**.
- **Ứng dụng:** So sánh cấu hình yêu cầu vs phần cứng thật, FPS trước vs sau, dung lượng app cũ vs mới, App A vs App B.

### Component 4 — `MicroChartAndSettingsUI` *(Biểu đồ khung hình, Settings UI & Filmstrip · Mẫu `#12`, `#29`)*
Dùng khi changelog nói về cải tiến "ngầm" không nhìn rõ qua gameplay thường:
- **Biến thể 4A — `FrameTimeChartCard`:** Thẻ tối có tiêu đề `Frame time`, kẻ đường đứt ngang mốc chuẩn (`16 ms` = 60 FPS), vẽ đường SVG phát sáng chạy từ trái sang phải (từ nhấp nhô đỏ/vàng → phẳng mượt màu cam/xanh ở `16 ms`).
- **Biến thể 4B — `SettingsToggleCard`:** Dựng lại đúng 3–4 dòng menu cài đặt sạch sẽ (tên mục + công tắc bật/tắt trượt sang màu sáng ở mục chính), kết hợp Vùng 4 ghi chính xác đường dẫn `Menu → Submenu → Toggle` để kéo lượt Save!
- **Biến thể 4C — `FilmstripOrMemoryBar`:** Thanh chọn mức `[0] [1] [2] [3]` nối xuống dải khung hình xanh/đỏ minh họa `Frame skip`, hoặc thanh ngang chia khối `[Game] stops → RAM freed` minh họa dọn bộ nhớ.

### Component 5 — `HandheldProofAndMagnifiedHUD` *(Chứng thực máy thật & Telemetry Zoom · Mẫu `#90`, `#50`, `#12`, `#3`)*
- **Biến thể 5A — Handheld over GitHub (`#12`, `#50`):** Ảnh/clip quay thật bàn tay cầm điện thoại (hoặc kẹp tay cầm telescopic) mở app/game đặt trực tiếp phía trước màn hình mở trang GitHub Release — phá tan cảm giác "video AI đọc tin suông".
- **Biến thể 5B — Magnified DXVK Telemetry Cutout (`#90`, `#3`):** Cắt vùng thông số `FPS / 1%L / FT / GPU / CPU / TEMP / Driver` từ clip test thật, **phóng to `2.2x–2.8x`** viền sáng đặt gọn ở góc an toàn (hoặc thành 1 thẻ telemetry bên cạnh gameplay) kèm nhãn `my test` để đọc rõ ngay trên màn hình điện thoại.
- **Biến thể 5C — 3D Isometric Architecture Stack *(cải biên từ `#1` sang 9:16)*:** 3–5 lớp thẻ nghiêng xếp tầng giải thích luồng dịch (`Game x86-64 → Wine/Proton → FEXCore + DXVK → Vulkan GPU`) — nhớ dựng theo chiều **dọc 9:16**, KHÔNG để ngang 16:9!

### Component 6 — `HonestCatchStamp` & Kết Video (`#49`, `#42`, `#12`, `#3`)
- **Thẻ `The catch` (`#49`):** Hộp bìa game tối màu kèm điều kiện/hạn chế thực tế + **con dấu chữ nhật viền đỏ dày xoay `-8deg`** (`NOT PLAYABLE YET` / `NEEDS 12 GB RAM` / `EXYNOS ONLY`).
- **2 Kiểu Kết tối ưu cho TikTok (Thay thế nút `SUBSCRIBED` của YouTube):**
  1. **Seamless Visual Loop (`#49`):** Giây cuối trượt mượt quay về đúng khung `SplitContrastVSCard` của giây 0 — tăng `Avg Watch Time` & tỷ lệ xem lại.
  2. **TikTok-Native Outro (3 giây cuối):** Giữ Pill Vùng 1 → 2 dòng đúc kết (`Port · Decomp · Recomp / giờ bạn đã rõ`) → 2 thẻ tương tác bản địa (`LƯU LẠI 🔖` / `COMMENT CHIP MÁY 💬`) + pill vàng thân thiện (`Hẹn gặp ở bản test tiếp theo 👋`) + chân trang ghi rõ thiết bị test.
