# Nhật ký Training `Bot_emulator_news_video_training` (`training_log.md`)

## Phiên Training & Xây dựng Đợt 1 (`2026-11-27`)

### 1. Tổng quan Xác minh Nguồn Thực tế (20 nguồn · 3 nhóm)
Phiên kiểm tra trực tiếp đầu tiên đã cập nhật đầy đủ vào [sources_registry.json](./sources_registry.json) (`v1.1`, `2026-11-27`):

| Nhóm | Nguồn đã xác minh (`200 OK`) | Trạng thái & Tin mới nhất ghi nhận |
|---|---|---|
| **1. APKVision** | `apkvision_ports` (`https://apkvision.org/ports/` + `/feed/`) | Hoạt động sạch (`200 OK`, không dính Cloudflare challenge). Mới nhất (`26–27/11/2026`): *Mafia II Full v0.1*, *Disco Elysium – The Final Cut Full v0.10*, *Five Nights at Freddy's: Into the Pit Full v1.1*, *Nine Sols v0.0.1.0*, *Mewgenics v0.2.2*. |
| **2. Native AOT (Switch-to-Mobile)** | `peanuts_native` (`igawa6/peanuts-native`), `nxnative` (`seedds/nxnative`), `banana_native` (`git.eden-emu.dev/moceure/BananaNative`), `banana_native_unofficial` (`Raphix91/BananaNative`) | **Peanuts Native `v0.1.9-1`** phát hành hôm nay `2026-11-27T01:28:13Z` (87 game, +11 game mới). **`nxnative`** push `2026-11-27T03:22:47Z` (theo dõi qua `commits.atom` vì chưa có release). **BananaNative** chính chủ đã chuyển sang `git.eden-emu.dev/moceure/BananaNative` (`v0.3.53-preview` `2026-11-24`) do repo GitHub gốc 404. |
| **3. Giả lập Android & iOS** | `gamenative` (`utkarshdalal/GameNative` `v1.4.1`), `azahar` (`azahar-emu/azahar` `2127.0.1` & `2127.0`), `eden` / `eden_nightly` (`git.eden-emu.dev`), `provenance_ios` (`Provenance-Emu/Provenance`), `winlator`, `winlator_cmod`, `delta_ios`, `folium_ios` (`commits.atom`), `ppsspp`, `dolphin` (`tags.atom`), `rpcsx_android`, `vita3k_android` | **GameNative `v1.4.1`** (`2026-11-25`, OpenGL 4.0 Mali/PowerVR), **Azahar `2127.0.1`** (`2026-11-24`, `FastInterp` JIT-less iOS & ADPF Android), **Eden Nightly** (`2026-11-26`), **Provenance Alpha** (`2026-11-27`). |

#### Nguồn bị Chặn Chống Bot / Takedown (Đã dừng đúng quy chuẩn, không vượt)
- **`melonx` (`MeloNX`)**: Trang mã nguồn `starforgejo.dev/projects/MeloNX` (chuyển từ `git.ryujinx.app`) bị chặn bởi **Anubis Proof-of-Work (`"Making sure you're not a bot!"`)**. Bot dừng truy cập repo và chỉ giữ tham chiếu `https://melonx.org/`.
- **`citron` (`Citron NEO`)**: `github.com/citron-neo/CI` trả **HTTP 451 (DMCA)**, `citron-neo/emulator` trả **404**. Đã gắn `github_dmca_451_portal_only` với cổng thông tin `https://www.citronneo.org/`.
- **`dolphin-emu.org/download/`**: Trả **HTTP 403 (`"Establishing a secure connection ..."`)**, nên `dolphin` chuyển hoàn toàn sang `github.com/dolphin-emu/dolphin/tags.atom`.

---

### 2. Kết quả Chạy Thực chiến End-to-End (Đợt 1)
- **Top Candidate được chọn:** `peanuts_native:v0.1.9-1` — *Peanuts Native 0.1.9* (Điểm độ nóng: **`100/100`** khi GitHub API khả dụng, `96/100` khi chạy Atom fallback).
- **Kịch bản & Kiểm duyệt Rubric:** `97/100` (`passed=True`, `0` lỗi tử huyệt, vượt 5/5 câu hỏi cổng chống flop `[R-10]`).
- **Thông số MP4 thành phẩm** (`output/emulator_news/peanuts_native_v0_1_9_1/peanuts_native_v0_1_9_1.mp4`):
  - Độ phân giải: **`1080×1920` (`9:16`)**, **`30.0 fps`**
  - Video codec: **`h264` (`yuv420p`)** · Audio codec: **`aac` (`48000 Hz`)**
  - Thời lượng: **`65.77s`** (khớp ngưỡng TOFU `40–76s`) · Dung lượng: **`2,983,983 bytes`** (~2.85 MB)
  - Độ lớn âm thanh (`ebur128`): **`-14.9 LUFS`** (`LRA: 2.1 LU`)
  - TTS Engine: **`edge-tts (vi-VN-NamMinhNeural)`** tốc độ `+12%` kèm `WordBoundary`
- **Kiểm tra `publisher/`:**
  - `src.cli probe`: **Đủ chuẩn YouTube Shorts (`True`) & TikTok!**
  - `src.cli publish-manifest ... --dry-run`: `[SKIPPED] yt_main (youtube_official)` & `[SKIPPED] tiktok_1 (zernio)` — KHÔNG gọi API thật.
- **Trạng thái chống trùng lặp (`emulator_bot/data/seen_updates.json`):** Đã ghi nhận `peanuts_native:v0.1.9-1`.

---

### 3. Bài học Tối ưu Kỹ thuật Ghi nhận trong Phiên
1. **GitHub REST API Rate Limit (`60 req/hr`) & Atom Fallback:** Khi chạy kiểm tra nhiều repo liên tiếp không có `GITHUB_TOKEN`, REST API dễ chạm mốc `0`. Giải pháp trong `checker.py` dùng `releases.atom` / `commits.atom` / `tags.atom` làm đường dự phòng giúp giữ `0` lỗi ngay cả khi hết quota API.
2. **`edge-tts 7.3.1` Socket Hang & Timeout Control:** Lần chạy đầu `edge-tts` treo tại `beat_05` do `receive_timeout=60` mặc định. Sau khi đặt `connect_timeout=8`, `receive_timeout=15`, `asyncio.wait_for(..., timeout=20.0)` và giãn nhịp `0.35s` giữa các beat (kèm fallback `gTTS`), cả 5 beat chạy ổn định bằng `vi-VN-NamMinhNeural`.
3. **Kiểm tra Trực quan Khung hình QA phát hiện Trùng chữ Header:** Lần render đầu tiên, chữ `card_title` trên 1 hàng đụng vào pill `callout_badge` ở góc phải (`qa_frame_02_interrupt.png`, `qa_frame_03_cta.png`) và đường dẫn nguồn bị cắt giữa từ. Đã sửa dứt điểm bằng bố cục header 3 hàng tách biệt (Hàng 1: Traffic dots + Callout pill; Hàng 2: Title auto-fit; Hàng 3: Subtitle auto-fit) trong `emulator_bot/visuals.py` và xác minh lại 3 ảnh QA sạch hoàn toàn.
4. **Hành vi `ass=` filter trên Windows:** Chạy FFmpeg với `cwd=work_dir` và tham số tương đối `ass=subtitles.ass` tránh hoàn toàn lỗi escape dấu `:` trong đường dẫn Windows (`D:\...`).

---

## Phiên Nâng cấp Render Engine Đợt 2 (`2026-11-27`) — Phương án A (Remotion v4 + CIT Voice Studio)

### 1. Kiến trúc Lai Đã Triển khai (`Python Brain` + `Remotion v4 Renderer`)
- **`remotion_renderer/` (React 19 + Remotion 4.0.407 + Tailwind v4 + `Be Vietnam Pro` SIL OFL):**
  - Composition `EmulatorNewsVideo` sử dụng `calculateMetadata()` nhận toàn bộ cấu hình động từ `remotion_props.json` (không cần sinh lại code `.tsx` cho từng video; tự tương thích lịch cron 4x/ngày).
  - 5 cảnh hoạt họa `30fps` với `spring()` physics, sóng âm sống động, hiệu ứng spotlight dòng đang đọc (`ComparisonScene`), `Red Flash` Pattern Interrupt (`GameGridScene`), cuộn dọc **ảnh chụp thật trang GitHub Release** qua `chrome-headless-shell` (`StepsGuideScene`), và bong bóng bình luận có dấu chấm gõ động (`CommentCtaScene`).
  - Tích hợp 5 SFX tổng hợp thuần toán học (`mallet`, `pop`, `tick`, `ding`, `chime`) qua `SfxTrack` chống chồng tiếng `< 0.4s` & giảm `65%` khi lặp.
  - Bảo toàn 100% quy chuẩn `@tam_thefox`: Banner 2 tầng Trắng/Đỏ (`y = 13%–23.5%`), phụ đề vàng viền đen `Be Vietnam Pro` nằm gọn Safe Zone `y = 54.9%–62.7%` (`right: 196px >= 18.1%`, đáy trống `>= 25%`).
- **`emulator_bot/tts.py` (Auto-detect CIT Voice Studio → Edge TTS → gTTS):**
  - Tự dò `GET http://127.0.0.1:8001/health`: nếu mở sẵn app `CIT Voice Studio` sẽ dùng giọng phòng thu 48 kHz + `/api/tts/generate-with-subtitles`; nếu chưa mở tự fallback mượt về `edge-tts` (`vi-VN-NamMinhNeural` + `WordBoundary` + cache `.meta.json`) → `gTTS`.
- **`emulator_bot/remotion_bridge.py` & `pipeline.py`:**
  - Tự tải avatar thật (`github.com/<owner>.png`), chụp trang Release thật bằng `chrome-headless-shell` (bỏ qua mọi domain bị chống bot), render Remotion rồi chạy FFmpeg `-c:v copy` + `loudnorm=I=-14` + `+faststart`.

### 2. Kết quả Render Lại `Peanuts Native 0.1.9` Bằng Remotion v4
- **Video thành phẩm:** `output/emulator_news/peanuts_native_v0_1_9_1/peanuts_native_v0_1_9_1.mp4`
  - `1080×1920`, `30.0 fps`, `h264 (yuv420p)`, `aac (48000 Hz)`, **`67.8s`**, **`8,283,015 bytes`** (~7.9 MB), **`-14.0 LUFS`** (`LRA 2.4 LU`).
  - `publisher probe`: **Đủ chuẩn YouTube Shorts (`True`) & TikTok!**
  - `publisher --dry-run`: `[SKIPPED] yt_main` & `[SKIPPED] tiktok_1`.
  - QA trực quan 5 khung hình (`qa_frame_00_thumb.png` → `qa_frame_04_cta.png`): Frame `0` đầy đủ 4 dòng nổi bật làm thumbnail, ảnh chụp trang GitHub `v0.1.9-1` cuộn mượt đủ 3 bước không cắt chữ, phụ đề vàng sắc nét đúng Safe Zone.
  - Kiểm thử: `tsc --noEmit` (`0` lỗi) + `pytest emulator_bot/tests` (`5 passed`).

---

## Phiên Nâng cấp Trọng tâm Nguồn v1.2 & Fallback GTA 6 (`2026-11-27`)

### 1. Thu gọn Trọng tâm Nguồn Quét Chính (`sources_registry.json` v1.2)
- **Tập trung 100% vào 3 mảng cốt lõi (`15` nguồn `enabled: true`):**
  - **Giả lập Nintendo Switch & Switch AOT (`10` nguồn):** `peanuts_native`, `nxnative`, `banana_native`, `banana_native_unofficial`, `nx2android` (`shirai91/nx2android`, 2K+ stars), `nx2android_x` (`zFitness/nx2androidX`), `eden`, `eden_nightly`, `melonx` (báo chặn Anubis PoW), `citron` (báo 451 DMCA).
  - **Android Ports (`2` nguồn):** `apkvision_ports` (`apkvision.org/ports/` + `/feed/`) & `android_ports_news` (Google News RSS có bộ lọc từ khóa loại trừ nhiễu phần cứng).
  - **iOS Ports (`3` nguồn):** `ios_ports_news`, `toucharcade_ios_ports`, `pocketgamer_ios_ports` (`rss_filtered` lọc đúng tin game port PC/Console lên iOS/iPadOS).
- **Bảo toàn phi phá hủy (`enabled: false`):** 11 nguồn giả lập không thuộc trọng tâm (Winlator, GameNative, Azahar, Delta, Folium, Provenance, PPSSPP, Dolphin, RPCSX, Vita3K) được giữ lại trong file để dễ bật lại khi cần.

### 2. Xây dựng Bộ Fallback GTA 6 Easter Eggs & Tính năng Hay (`emulator_bot/gta6_fallback.py`)
- **Phân tích nguồn YouTube & Facebook hợp lệ (tuyệt đối không vượt login wall / CAPTCHA):**
  - **YouTube:** Gọi trực tiếp **YouTube Data API v3 (`youtube.readonly`)** từ `publisher/.secrets/youtube_token.json` (`search.list` + `videos.list`, fallback public Atom RSS), thu thập thực tế `10` video GTA 6 nổi bật (VD: *T5G* `2.08M` views, *IceManIsaac* `1.64M` views, *Gaming with Griff Griffin* `1.12M` views, *JorRaptor* `312K` views có full timestamps).
  - **Facebook & Breakdown cộng đồng:** Đọc nguồn công khai được lập chỉ mục hợp lệ (`site:facebook.com "GTA 6"` RSS + breakdown Red Bull / Creative Bloq / IGN / Beebom; hỗ trợ tùy chọn Meta Graph API qua `META_ACCESS_TOKEN`).
- **Tự biên tập lại thành video gốc tiếng Việt (`1080×1920`, Remotion v4):**
  - Kết hợp phân tích live YouTube/Facebook với ngân hàng `gta6_topics_bank.json` (7 chủ đề Easter Egg & tính năng ẩn kiểm chứng + chế độ dynamic YouTube khi đã dùng hết ngân hàng).
  - Tải thumbnail YouTube hợp lệ làm thẻ preview trong Scene 4 (`remotion_bridge.py`), ghi rõ nguồn tham khảo trong mô tả, không re-upload clip bản quyền thô.
- **Kết quả chạy mẫu End-to-End (`--force-gta6-fallback --dry-run-publisher`):**
  - Chủ đề: `gta6_fallback:vice_city_time_portal` — *Cổng dịch chuyển về GTA Vice City PS2 ẩn trong GTA 6* (`98/100`, Script Rubric **`97/100`**).
  - Thành phẩm: `output/emulator_news/gta6_fallback_vice_city_time_portal/gta6_fallback_vice_city_time_portal.mp4` (`1080×1920`, `30fps`, `h264/aac`, `74.3s`, `9,454,260 bytes`, `edge-tts vi-VN-NamMinhNeural + Remotion v4`, đã QA trực quan đủ 5 khung hình bao gồm thẻ preview thumbnail YouTube ở Cảnh 4).
  - Sửa đồng thời bug `SmartSchedulePlanner` nạp trước slot đã hẹn từ `upload_state.json` (tránh hẹn trùng mốc `18:30` giữa các lượt chạy khác nhau) và chuẩn hóa log UTF-8 trong `run_scheduled_pipeline.ps1`.
  - Unit tests: `8/8` (`emulator_bot`) + `4/4` (`uploader_bot`) = **`12/12` passed**.
