# Bản Thiết kế Kỹ thuật Sản xuất & Tự động hóa (`production_blueprint.md`)

> **Phong cách mục tiêu:** **AI Tool & Software Workflow Demo (Lead-Gen / High-Save Utility)** — Reverse-engineered từ `38/38` video của `@khositainguyengiare` (`66.9K`, `30.6K`, `22.2K`, `20.1K`, `17.9K`, `16.4K`), đã vá 4 lỗi kỹ thuật của kênh gốc (Safe Zone, màn hình đen cuối clip, âm thanh bị gỡ, thiếu Keyword CTA).  
> **Tích hợp trực tiếp vào hạ tầng dự án:** `d:\Project\AI_video_tiktok\custom_video_bot\`, `d:\Project\AI_video_tiktok\remotion_renderer\`, `d:\Project\AI_video_tiktok\emulator_bot\tts.py`, và `d:\Project\AI_video_tiktok\uploader_bot\`.

---

## 1. Kiến trúc Khung hình Chuẩn `1080 × 1920 px` (Đã vá Safe Zone 100%)

```text
┌───────────────────────────────────────────────────┐  y = 0% (0 px)
│  [Vùng an toàn trên cho UI TikTok: Following/FYP] │  0% – 10% (0 – 192 px)
├───────────────────────────────────────────────────┤
│  VÙNG 1: Top Hook / Contrast Pill                 │  11% – 18% (211 – 345 px)
│  [❌ Veo3, Grok ĐẮT  |  ✅ Workflow Tự động]      │  Nền Vàng #FACC15 / Đỏ #DC2626
├───────────────────────────────────────────────────┤
│  VÙNG 1B (Tùy chọn): Native Comment Reply Card    │  19% – 27% (365 – 518 px)
│  [Avatar] Trả lời @user: "Kênh này làm sao...?"   │  Chỉ bật khi dùng mẫu Comment-Reply
├───────────────────────────────────────────────────┤
│                                                   │
│  VÙNG 2: Live Software / Desk-POV Main Stage      │  28% – 62% (537 – 1190 px)
│  Chuyển đổi mỗi 12–25s qua 4–5 màn hình thật:     │  Chừa phải >= 16% với các nút/số
│  Tab 1: Case Study Grid (con số triệu view)       │  quan trọng; zoom phóng to 1.4x–2x
│  Tab 2: Input / Tool chuẩn bị mẫu                 │  vùng số liệu hoặc thanh tiến trình
│  Tab 3: AI Script / Prompt Table                  │  để đọc sắc nét trên điện thoại!
│  Tab 4: Batch Queue Progress Bars (xanh lá)       │
│  Tab 5: Output Folder Grid + Clip mẫu chạy thật   │
├───────────────────────────────────────────────────┤
│  VÙNG 3: Burnt-In Subtitle + Step Progress Pill   │  63% – 71% (1210 – 1363 px)
│  [Bước 3/4 · ChatGPT] "Tự đẻ 10 tập + chia cảnh"  │  KHÓA CỨNG đáy <= 71% (1363 px)
├───────────────────────────────────────────────────┤
│  [VÙNG ĐỆM CẤM ĐÈ: TikTok Auto-Caption + CapCut   │  72% – 100% (1382 – 1920 px)
│   Anchor + Tên kênh + Caption + Thanh tiến độ]    │  (Chừa trống hoàn toàn!)
└───────────────────────────────────────────────────┘
```

### Quy chuẩn Hệ màu & Typography (Tương phản cao trên nền Màn hình PC)
- **Top Hook Pill (Nền Đỏ cảnh báo / Vàng nổi bật):**
  - Biến thể A (*Cost Contrast* như `#2`): Nền Vàng ấm `#FACC15`, chữ Đen `#0B0F19`, biểu tượng `❌` đỏ `#DC2626` / `✅` xanh `#16A34A`.
  - Biến thể B (*Tutorial / Case Study* như `#6`, `#12`): Nền Đỏ đậm `#DC2626` (`border: 2px solid rgba(255,255,255,0.22)`), chữ Trắng `#FFFFFF` đậm (`ExtraBold 800`, font `Be Vietnam Pro` / `Montserrat`).
- **Step Progress Chip (`Bước 1/4 → 4/4`):** Viên thuốc nhỏ góc trên trái Vùng 2 hoặc ngay trên phụ đề, nền tối `#0F172A` opacity `0.88`, chữ xanh lá neon `#4ADE80` (đồng bộ màu thanh tiến trình batch!).
- **Phụ đề cứng (Vùng 3 — `y = 63%–71%`):** Hộp tối bo góc `rgba(10, 13, 20, 0.84)`, chữ Trắng `#FFFFFF` tô Vàng `#FACC15` từ khóa hành động/con số, kích thước `40–46px`, tối đa `2` dòng (`<= 12` từ/cụm), chừa lề phải `>= 18%` (`x <= 885px`).

---

## 2. Hai Chế độ Sản xuất Thực tế (Production Modes)

### Mode A — Hybrid Desk-POV Thực chiến *(Giống kênh gốc 95%, tỉ lệ tin cậy & thoát nhãn AI cao nhất)*
Phù hợp khi bạn có giao diện tool / ứng dụng / trang web thật trên màn hình máy tính và muốn đạt độ chân thực kiểu *"anh em cùng nghề quay màn hình chỉ thật"*:
1. **Chuẩn bị 4–5 tab/cửa sổ sẵn trên PC trước khi bấm quay:**
   - Tab 1: Case Study chứng thực (lưới kênh/bảng số liệu thật, đã zoom browser lên `125%–150%` cho chữ rõ).
   - Tab 2: Công cụ thu thập/phân tích mẫu (hoặc tài liệu đầu vào).
   - Tab 3: ChatGPT / LLM hiển thị sẵn **bảng danh sách 10 tập + cấu trúc chia cảnh/prompt**.
   - Tab 4: Giao diện Tool chạy hàng loạt (đang chạy thanh tiến trình xanh lá thật!).
   - Tab 5: Windows File Explorer chế độ `Large Icons` / `Extra Large Icons` hiển thị hàng chục file kết quả + cửa sổ phát thử 1 clip mẫu.
2. **Ghi hình:**
   - *Cách 1 (Chân thực tối đa như `@khositainguyengiare`):* Cố định điện thoại lên tripod chĩa hơi nghiêng góc `10°–15°` vào màn hình PC + 1 phần bàn phím cơ sáng nhẹ (`1080×1920`, `30/60fps`, khóa nét & phơi sáng AE/AF Lock để màn hình không nhấp nháy).
   - *Cách 2 (Sạch nét hơn):* Quay màn hình bằng OBS (`1920×1080`), sau đó dùng **FFmpeg / Remotion** crop pan-and-scan vào đúng vùng đang thao tác và đặt trên nền khung bàn làm việc tối mờ (Desk Mockup) để chữ rõ `100%` trên màn hình điện thoại nhỏ.
3. **Thu âm & Ghép hậu kỳ (`FFmpeg` / `Remotion` / `CapCut`):**
   - Thu giọng nói thật bằng micro sạch HOẶC xuất giọng Nam miền Nam chuẩn của dự án (`vi-VN-NamMinhNeural`, tốc độ `+10%` đến `+14%`) qua `emulator_bot/tts.py`.
   - Ghép nhạc nền bản quyền sạch (lofi tech / subtle electronic beat) ở mức **`-24 dB` đến `-28 dB`** dưới giọng nói, chuẩn hóa tổng đầu ra **`-14 LUFS`** bằng `FFmpeg loudnorm` (tránh tuyệt đối nhạc TikTok ngoài có nguy cơ bị gỡ tiếng như `#10`).
   - Đặt Top Hook Pill (`y = 11%–18%`), Sticker Reply (`y = 19%–27%` nếu có) và Phụ đề cứng (`y = 63%–71%`); kết thúc bằng **End Card CTA 3 giây** (không bao giờ để màn hình đen!).

---

### Mode B — Automated Remotion v4 Software-Workflow Studio *(Tự động hóa `85–95%` bằng code ngay trong `d:\Project\AI_video_tiktok`)*
Phù hợp để sản xuất quy mô lớn ngay trong pipeline `custom_video_bot/` + `remotion_renderer/` + `uploader_bot/` của dự án:

#### Ánh xạ trực tiếp sang hạ tầng code hiện có trong dự án:
| Tầng sản xuất | Công cụ / Module có sẵn trong Repo | Mức độ Tự động hóa | Vai trò trong Format này |
|---|---|---:|---|
| **1. Lập kịch bản & Audit Rubric** | `custom_video_bot/builder.py` + `custom_video_bot/auditor.py` | **100%** | Sinh kịch bản 5–6 beat (`49–75s` TOFU hoặc `95–125s` Workflow Tutorial), tự kiểm duyệt Rubric `>= 80/100` & chặn 5 lỗi tử huyệt (`[R-03]`, `[R-05]`, `[R-07]`, `[R-17]`, `[R-18]`). |
| **2. Giọng đọc Voice-over** | `emulator_bot/tts.py` (`Edge TTS` `vi-VN-NamMinhNeural` hoặc `CIT Voice Studio`) | **100%** | Khóa giọng nam tiếng Việt tự nhiên, rõ chữ, đo chính xác thời lượng từng beat theo frame (`30fps`). |
| **3. Sân khấu Phần mềm & Motion UI** | `remotion_renderer/src/scenes/` (`SceneCards.tsx`, `EditorialDiagrams.tsx` + đề xuất thêm `WorkflowStudioScenes.tsx`) | **85–90%** | Dựng khung giả lập **Monitor Bezel / Dual-Window Desktop** nghiêng nhẹ `perspective(1200px) rotateY(-4deg)` với 5 cảnh chuyển tab tự động: *(1) Viral Grid Proof, (2) Cost-Contrast Card `❌ vs ✅`, (3) ChatGPT Prompt Table Typing, (4) Animated Green Batch Progress Queue, (5) File Explorer Result Grid + Embedded Video Preview*. |
| **4. Ảnh chứng thực / Clip mẫu thật** | `custom_video_bot/renderer.py` (`proof_image`) + `image-generator` / clip MP4 thật từ thư mục local | **70–85%** | Nhúng ảnh chụp thật giao diện app/kênh hoặc clip AI mẫu vào cửa sổ preview nổi (floating player) trong Remotion `<Img>` / `<OffthreadVideo>`. |
| **5. SFX & Mixing `-14 LUFS`** | `remotion_renderer/src/sfx/SfxTrack.tsx` + `FFmpeg` (`loudnorm`) | **100%** | Tự động chèn SFX chuột `click` khi chuyển tab, `typing` nhẹ lúc hiện prompt, `whoosh` khi đổi bước `1/4 → 4/4`, `chime` khi thanh tiến trình chạm `100%`. |
| **6. QA Safe Zone & Auto-Upload** | `custom_video_bot/renderer.py` + `uploader_bot/` | **100%** | Xuất MP4 `1080×1920`, kiểm ảnh chụp 3 mốc Safe Zone, tạo `publish_manifest.json` đẩy thẳng qua `uploader_bot` lên TikTok & YouTube Shorts. |

---

## 3. Đề xuất Mở rộng Code Remotion v4 (Nếu người dùng muốn Code Tự động 100%)
Để biến format `@khositainguyengiare` thành **Template `G` (`workflow_demo`)** chạy 1 lệnh trong `custom_video_bot`, chỉ cần mở rộng **4 điểm tối thiểu (Additive Only, không chạm template `A–F` cũ)**:
1. **`custom_video_bot/schemas.py`:** Thêm `TemplateCode = "G"` và `CardStyle` mới:
   - `"workflow_viral_grid"` *(Lưới 3×3 / 3×2 kênh mẫu với badge triệu view + optional Comment Reply Sticker)*
   - `"workflow_cost_contrast"` *(Thẻ đối chiếu `❌ Công cụ cũ ĐẮT` vs `✅ Workflow/Tool mới`)*
   - `"workflow_prompt_table"` *(Cửa sổ ChatGPT hiển thị bảng 10 tập / chia phân cảnh + hiệu ứng cuộn mượt)*
   - `"workflow_batch_queue"` *(Bảng hàng đợi `10–50` task với thanh tiến trình xanh lá `#22C55E` chạy đồng loạt lên `100%` + cửa sổ video mẫu nổi)*
   - `"workflow_explorer_outro"` *(Lưới Windows File Explorer `150+ items` + thẻ kết Keyword Comment Loop, xóa hoàn toàn lỗi màn hình đen)*
2. **`remotion_renderer/src/scenes/WorkflowStudioScenes.tsx`:** Component bọc ngoài `<DesktopMonitorFrame>` có viền màn hình mảnh, thanh tiêu đề cửa sổ, thanh tiến trình `Bước 1/4 → 4/4`, và 5 scene trên.
3. **`remotion_renderer/src/components/SafeSubtitleBox.tsx`:** Thêm preset vị trí `bottomPct: 29%` (khóa cứng đáy phụ đề tại `y <= 71%`) cho theme `workflow_demo` để chống đè Auto-Caption & Anchor CapCut (`[R-18]`).
4. **`custom_video_bot/auditor.py`:** Thêm kiểm tra `[R-17]` & `[R-18]` (cấm mật độ chữ tường giá > 6 dòng không voiceover, cấm đặt overlay đáy > `72%`, cảnh báo từ khóa quá đà như `"tiền tỷ"` khi thiếu số liệu chứng thực).

---

## 4. Điểm Đánh giá Khả năng Tự động hóa Tổng thể
- **Tự động hóa bằng Remotion v4 + Edge TTS + FFmpeg (Mode B):** **`~88%`** *(chỉ cần cung cấp 1–2 ảnh chụp màn hình/clip mẫu thật của công cụ đang giới thiệu để tăng độ tin cậy thị giác; toàn bộ kịch bản, giọng đọc, hiệu ứng chuyển tab, thanh chạy batch, phụ đề an toàn Safe Zone và xuất bản tự động 100%)*.
- **Tự động hóa với Hybrid Desk-POV (Mode A):** **`~65%`** *(người vận hành quay 60–120s màn hình PC/OBS theo bảng chuyển tab có sẵn → script FFmpeg/Remotion tự ghép voiceover, nhạc sạch, Top Pill, Reply Sticker, phụ đề an toàn Safe Zone và End Card CTA)*.
