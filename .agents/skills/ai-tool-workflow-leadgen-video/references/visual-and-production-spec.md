# Quy chuẩn Thị giác, Safe Zone `<= 71%` & Pipeline Sản xuất (`visual-and-production-spec.md`)

> **Nguồn kiểm chứng:** Giải mã trực tiếp `38/38` video & `10` video mổ xẻ khung hình của `@khositainguyengiare` (`#3` `66.9K`, `#12` `30.6K`, `#2` `22.2K`, `#8` `20.1K`, `#6` `17.9K`, `#20` `16.4K`, đối chứng `#1`, `#9`, `#10`, `#32`).  
> **Nâng cấp so với kênh gốc:** Vá triệt để 4 lỗi kỹ thuật quan sát thấy trên kênh gốc (xung đột Pill Đáy với Auto-Caption/CapCut, kết thúc màn hình đen, âm thanh bị gỡ, thiếu End Card CTA).

---

## 1. Hệ Màu & Typography Chuẩn (Tương phản Cao trên Màn hình Phần mềm)

| Token | Giá trị chuẩn | Ứng dụng cụ thể |
|---|---|---|
| `canvas.deskBg` | `#0B0F19` (hoặc cảnh quay thật màn hình PC ánh sáng ấm/tối nhẹ) | Tạo độ tương phản cao cho màn hình sáng & chữ nổi |
| `pill.contrastBg` | `#FACC15` (Vàng ấm) · chữ `#0B0F19` đậm | Top Hook Pill kiểu so sánh chi phí (`❌ Veo3, Grok / ✅ Tool X` — mẫu `#2`, `#8`) |
| `pill.tutorialBg` | `#DC2626` (Đỏ rực) · chữ `#FFFFFF` đậm · viền `2px rgba(255,255,255,0.2)` | Top Hook Pill kiểu quy trình/hướng dẫn (`✅ Cách làm phim ngắn AI...` — mẫu `#6`, `#12`) |
| `badge.stepBg` | `rgba(15, 23, 42, 0.90)` · viền `1.5px #22C55E` · chữ `#4ADE80` | Thanh nhãn bước (`BƯỚC 1/4 · CHỌN KÊNH MẪU` → `BƯỚC 4/4 · CHẠY HÀNG LOẠT`) |
| `queue.progressGreen` | `#22C55E` → `#4ADE80` (gradient) trên nền track `#1F2937` | Thanh tiến trình chạy hàng loạt — tín hiệu thị giác mạnh nhất của `#3`, `#8`, `#19`, `#20` |
| `subtitle.boxBg` | `rgba(10, 13, 20, 0.85)` · `border-radius: 16px` | Hộp phụ đề cứng Vùng 3 sạch, đọc rõ cả trên giao diện web trắng (ChatGPT/Explorer) |
| `text.highlight` | `#FACC15` (Vàng) cho con số & tên công cụ; `#FFFFFF` cho văn bản chính | Nhấn mạnh `2.1M`, `10–20 video`, `ChatGPT`, `151 file` |
| `status.negative` / `positive` | `#EF4444` (`❌`) / `#22C55E` (`✅`) | Khóa mắt so sánh chỉ trong 0.5 giây |

**Font khuyến nghị (Hỗ trợ đầy đủ dấu tiếng Việt không vỡ chữ):**
- **Tiêu đề Pill & Số lớn:** `Be Vietnam Pro ExtraBold / Black` (hoặc `Montserrat ExtraBold`), `letter-spacing: -0.02em`, không đổ bóng nhòe bẩn.
- **Phụ đề cứng (Vùng 3):** `Be Vietnam Pro Bold`, `40–46 px` trên canvas `1080×1920`, tối đa `2` dòng, mỗi dòng `<= 28` ký tự.
- **Số liệu / Log / Prompt giả lập:** `JetBrains Mono` hoặc `Consolas` (trong Mode B Remotion).

---

## 2. Bản đồ Tọa độ An toàn `1080 × 1920 px` (Khóa Cứng Đáy `y <= 71%`)

```text
┌────────────────────────────────────────────────────┐ y = 0% (0 px)
│  VÙNG TRỐNG TRÊN (Following / For You / Search)    │ 0% – 10% (0 – 192 px)
├────────────────────────────────────────────────────┤
│  VÙNG 1: Top Hook Pill (1–2 dòng, căn giữa)        │ 11% – 18% (211 – 345 px)
│  x = 6% – 94% (65 – 1015 px)                       │
├────────────────────────────────────────────────────┤
│  VÙNG 1B (Chỉ dùng cho W4): Comment Reply Sticker  │ 19% – 27% (365 – 518 px)
│  x = 12% – 80% (chừa cột nút phải!)                │
├────────────────────────────────────────────────────┤
│                                                    │
│  VÙNG 2: Live Software / Desk-POV Main Stage       │ 28% – 62% (537 – 1190 px)
│  - Chứa màn hình PC thật hoặc khung Monitor 3D     │
│  - Vùng số liệu quan trọng giữ trong x = 6% – 82%  │
│  - Góc trên trái Vùng 2: Step Chip (Bước 1/4...)   │
│                                                    │
├────────────────────────────────────────────────────┤
│  VÙNG 3: Burnt-In Subtitle Box (Tối đa 2 dòng)     │ 63% – 71% (1210 – 1363 px)
│  x = 6% – 82% (CHỪA PHẢI >= 18% tránh icon!)       │
├────────────────────────────────────────────────────┤
│  VÙNG ĐỆM CẤM ĐÈ TUYỆT ĐỐI (29% đáy khung hình!)   │ 72% – 100% (1382 – 1920 px)
│  Lý do kiểm chứng từ #8, #12, #2, #1, #9, #10:     │
│  • 72%–81%: TikTok Auto-Caption + CapCut Anchor    │
│  • 82%–100%: Tên kênh, Caption, Âm thanh, Seekbar  │
└────────────────────────────────────────────────────┘
```

> **Kiểm chứng thực tế:** Video `#3` (`66.9K`, cao nhất toàn kênh `@khositainguyengiare`) đặt toàn bộ text ở `y = 15%–40%` và bỏ trống hoàn toàn phần đáy; ngược lại `#8`, `#12`, `#2`, `#9`, `#10` đặt pill CTA ở `73%–85%` nên bị Auto-Caption & CapCut Anchor đè chồng chéo. Quy chuẩn `y <= 71%` giải quyết triệt để lỗi này!

---

## 3. Thư viện 5 Component Thị giác Phần mềm (Software-Workflow Stage cho Vùng 2)

Dùng trực tiếp làm danh sách cảnh quay cho **Mode A (Desk-POV / OBS)** hoặc dựng thành Scene React cho **Mode B (Remotion v4)**:

### Component 1 — `ViralChannelGridProof` *(Hook 0–3s cho `W2` & `W4` · Mẫu `#8`, `#12`, `#2`)*
- **Nội dung:** Lưới 3×2 hoặc 4×2 ô video dọc hiển thị các con số lượt xem nổi bật (`2.9M`, `4.3M`, `6M`, `8.2M`, `14M`) + thẻ header kênh mẫu (`2,1M người theo dõi`).
- **Hiệu ứng:** Pan/scroll chậm mượt từ lưới video lên header số follower, phóng to nhẹ (`scale 1.0 → 1.12`) vào mốc tăng trưởng (`1.8M → 2.1M`).
- **Quy tắc an toàn:** Nếu lấy kênh tham khảo công khai, chỉ dùng số liệu quan sát được và KHÔNG tuyên bố thu nhập bịa đặt.

### Component 2 — `CostContrastSplitCard` *(Hook 0–3s cho `W3` · Mẫu `#2`, `#19`, `#17`)*
- **Nội dung:** Chia 2 khối trên/dưới hoặc trái/phải rõ ràng:
  - Khối Trên (màu xám tối / đỏ nhẹ): **`❌ Cách cũ / Công cụ đắt`** (`Tốn 500K–2TR/tháng`, `Giới hạn credit`, `Thao tác thủ công từng clip`).
  - Khối Dưới (viền xanh lá `#22C55E` phát sáng): **`✅ Workflow / Tool tối ưu`** (`Chạy hàng loạt tự động`, `Tiết kiệm chi phí`, `Xuất 10–30s sắc nét`).
- **Kết hợp (kiểu `#2`):** Nửa trên hiển thị lưới kênh triệu view, nửa dưới chạy trực tiếp 1 clip AI mẫu sắc nét!

### Component 3 — `PromptAndEpisodeTableView` *(Bước 2–3 cho `W2` & `W4` · Mẫu `#8`, `#12`, `#6`)*
- **Nội dung:** Cửa sổ giao diện LLM (ChatGPT/Claude/Gemini) hiển thị rõ 2 khối có giá trị **kéo Save cực mạnh**:
  1. **Bảng danh sách 10 tập tự sinh** (`Tập 108` → `Tập 117`: cột `Tập` | `Tình huống` | `Cú chốt`).
  2. **Khung chia phân cảnh + Prompt mẫu** (`Cảnh 1` → `Cảnh 6` + nút `Copy Prompt`).
- **Lưu ý độ đọc:** Luôn zoom giao diện web lên `135%–150%` (hoặc vẽ thẻ giả lập chữ `>= 28px` trong Remotion) để người xem trên màn hình 6 inch vẫn đọc rõ từng hàng trong bảng!

### Component 4 — `BatchQueueProgressMonitor` *(Cao trào quy mô cho `W1`–`W4` · Mẫu `#3`, `#8`, `#19`, `#20`, `#6`)*
- **Nội dung:** Bảng hàng đợi ứng dụng desktop gồm `8–12` dòng nhiệm vụ đang chạy song song (`Task 50`, `Task 51`, `Task 52`... kèm checkbox xanh) với **thanh tiến trình xanh lá `#22C55E` trượt đồng loạt từ `40% → 100% Completed`**, kèm **1 cửa sổ player dọc nổi (Floating Preview)** phát clip AI kết quả ngay phía trước!
- **Tâm lý thị giác:** Thanh tiến trình màu xanh chạy hàng loạt là tín hiệu "tự động hóa kiếm tiền không tốn sức" mạnh nhất toàn kênh `@khositainguyengiare`.

### Component 5 — `OutputFolderAndCleanEndCard` *(Chứng thực số lượng + Kết thúc sạch · Vá lỗi `#8`)*
- **Phần A (`Output Folder Proof` — 8–12s trước cuối):** Cửa sổ Windows File Explorer (`Large Icons`) hiển thị dòng trạng thái `151 items` (hoặc `50+ videos`) kín lưới thumbnail dọc + 1 clip đang phát ở Preview Pane bên phải.
- **Phần B (`Clean Keyword End Card` — 3 giây cuối, CẤM MÀN HÌNH ĐEN):**
  - Tóm tắt 4 bước siêu gọn trong 4 dòng checklist (nhắc người xem bấm **Lưu 🔖**).
  - Hộp CTA nổi bật ở `y = 55%–68%` (khóa an toàn `<= 71%`): **`💬 COMMENT "[TỪ KHÓA]" ĐỂ NHẬN BỘ PROMPT / HƯỚNG DẪN`**.

---

## 4. Checklist Quay & Hậu kỳ 2 Chế độ

### Mode A — Hybrid Desk-POV (Quay thật + Ghép Overlay chuẩn Safe Zone)
1. **Dọn màn hình sạch:** Đóng tab thừa/thông báo nhạy cảm; bật Dark Mode hoặc ánh sáng cân bằng để không chói lóa; phóng to trình duyệt lên `135%–150%`.
2. **Đặt sẵn 5 tab theo đúng thứ tự trái → phải** để khi quay chỉ nhấn `Ctrl+Tab` hoặc `Alt+Tab` mượt mà (không loay hoay tìm file!).
3. **Khóa sáng & nét điện thoại (`AE/AF Lock`)** trên tripod góc nghiêng nhẹ `10°–15°` lấy cả 1 mép bàn phím cơ tạo chiều sâu tự nhiên (hoặc ghi màn hình OBS `1080p60` rồi crop pan-and-scan).
4. **Hậu kỳ bằng FFmpeg / Remotion / CapCut:** Chèn giọng dẫn chuẩn `-14 LUFS`, nhạc nền sạch `-25 dB`, Top Pill (`11–18%`), Subtitle (`63–71%`) và End Card 3s; **bắt buộc tắt nút CapCut Ending & tránh gắn nhạc ngoài dễ bị xóa tiếng**.

### Mode B — Automated Remotion v4 Studio (`custom_video_bot/` + `remotion_renderer/`)
- **Voice:** `emulator_bot/tts.py` (`Edge TTS` `vi-VN-NamMinhNeural`, rate `+12%` đến `+14%`) hoặc `CIT Voice Studio`.
- **Mixing & Loudness:** `FFmpeg` chuẩn hóa `I=-14 LUFS`, `TP=-1.5 dBTP`; nhạc nền royalty-free ducking dưới voice `-25 dB`; SFX từ `remotion_renderer/src/sfx/SfxTrack.tsx` (`mouse_click` lúc chuyển tab, `whoosh` lúc chuyển Bước `1/4 → 4/4`, `success_chime` lúc thanh xanh đạt `100%`).
- **QA Hậu kiểm bắt buộc:** Xuất 3 khung hình kiểm tra (`00:02`, `50%`, `last 2s`) xác nhận `0` chữ lọt xuống dưới `y = 71%`, `0` đè cột icon phải `x > 82%`, và `0` khung hình đen cuối clip.
