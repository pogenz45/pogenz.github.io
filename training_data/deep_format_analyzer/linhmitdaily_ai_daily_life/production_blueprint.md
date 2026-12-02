# Bản Thiết kế Kỹ thuật Sản xuất & Tự động hóa Google Flow Ultra (`production_blueprint.md`)

> **Dự án:** `Bot_ai_daily_life_studio` (Độc lập 100% — Zero-Impact với Affiliate, `emulator_bot`, `custom_video_bot`, `stickman_video_bot`, `uploader_bot` và `.agents/rules/tiktok-content-rules.md`)  
> **Kênh tham chiếu đã giải phẫu:** `@linhmitdaily` (`42/42` bài · `15.66M` views · `5/5` Winner `762.8K–3.7M` vs `3/3` Control `8.2K–12.3K` = **`125.4x`**)  
> **Nền tảng sản xuất trực tiếp:** **Google Flow Ultra (`/create-tool`)** — Tool độc lập **`Daily Life AI Studio (Auto-Gen)`**

---

## 1. Kiến trúc Khung hình Đời thường Sạch `9:16` (`1080 × 1920 px`)

Khác hoàn toàn với định dạng tin tức/explainer nhiều chữ, **định dạng AI Đời thường triệu view (`@linhmitdaily`) thắng bằng ảo giác "Camera đặt trong nhà quay trộm khoảnh khắc thật"**:

```text
┌───────────────────────────────────────────────────┐  y = 0%
│  [Vùng đệm UI TikTok trên — Không đặt mặt người]  │  0% – 14%
├───────────────────────────────────────────────────┤
│                                                   │
│  SÂN KHẤU DIỄN XUẤT SẠCH 100% (ZERO TEXT BANNER) │  15% – 76%
│  • 1 góc máy cố định trung-toàn (Static 35mm)     │
│  • Tiền cảnh (y=35%–76%): Bé gái + Ba/Mẹ + Đạo cụ │
│    màu nổi (son đỏ, bọt trắng, quạt cam, tua-vít) │
│  • Hậu cảnh (y=20%–55%): Cửa/hành lang có Mẹ hoặc │
│    Ba đứng cười mồi / bước vào rồi quay lưng chạy │
│  • Giữ khuôn mặt & bàn tay cử chỉ trong x=10%–82% │
│                                                   │
├───────────────────────────────────────────────────┤
│  [Tùy chọn cực nhẹ: Watermark mảnh góc dưới trái  │  77% – 84%
│   + chừa trống cho TikTok Auto-Caption tự nhiên]  │
├───────────────────────────────────────────────────┤
│  [Vùng UI TikTok đáy — Không đặt chi tiết chính]  │  85% – 100%
└───────────────────────────────────────────────────┘
```

### 4 Quy chuẩn Bất biến về Hình ảnh & Chữ
1. **ZERO Burnt-In Banner / ZERO Karaoke Sub:** Không dán hộp chữ vàng/đỏ to đùng hay phụ đề lòe loẹt làm lộ mùi "video AI dựng công nghiệp".
2. **Đạo cụ Màu Tương phản Cao (Thumbnail Anchor):** Mỗi tập khóa sẵn 1 đạo cụ sáng/nổi màu trên nền căn hộ kem ấm `#F5EDE2` (dấu son đỏ, bọt xà phòng trắng, cánh quạt cam + tua-vít đỏ, chiếc bánh kem, bó rau/mẹt gạo) để ngay ở khung thumbnail `0.0s` người lướt đã thấy điểm bất thường.
3. **Bố cục Chiều sâu 2 Lớp (Foreground Action + Background Laugh Cue):** Luôn bố trí nhân vật thứ 3 (thường là Mẹ hoặc Ba) ở cửa/hậu cảnh để phản ứng há hốc mồm hoặc bật cười vỡ òa ở cuối clip — khuếch đại cảm xúc mạnh gấp đôi.
4. **Cấm Tuyệt đối Cảnh Nguy hiểm & Giấu mặt 0–3s:** Không quay từ sau lưng, không để trẻ trèo tủ cao/đồ điện nóng (lỗi làm `#14` tụt đáy `8,199` views).

---

## 2. Bộ Khóa DNA Gia đình 4 Thành viên (`FAMILY_CHARACTER_DNA`)

Mọi prompt ảnh (`Nano Banana 2.1`) và prompt video (`Omni 1.2 Flash` / `Veo 3.1 - Lite`) **BẮT BUỘC kế thừa nguyên vẹn** khối DNA dưới đây (có thể đổi tên/trang phục theo bộ nhân vật riêng của chủ kênh, nhưng khóa cứng khuôn mặt & kiểu tóc xuyên suốt mọi tập):

1. **`TODDLER_GIRL_DNA` (Ngôi sao chủ lực — xuất hiện `>= 95%` số tập):**
   > `Adorable 3.5-year-old Vietnamese toddler girl with chubby rosy cheeks, big expressive dark eyes, dark hair tied in a neat high top bun secured with a tiny white pearl hair clip, wearing a cute cream-and-pastel toddler outfit; ultra-expressive natural child acting, realistic skin texture, NO glasses.`
2. **`DAD_DNA` (Đối trọng hài kịch — "Ông bố quốc dân"):**
   > `Handsome 31-year-old Vietnamese young father, neat short dark side-part hair, slim black-rimmed rectangular glasses, clean-shaven warm gentle face, wearing a tailored navy casual blazer or crisp smart-casual polo shirt and cream beige trousers; natural expressive reactions.`
3. **`MOM_DNA` (Cầu nối cảm xúc & Laugh Cue):**
   > `Pretty 29-year-old Vietnamese young mother, long dark wavy hair cascading over shoulders, natural light makeup with soft red-pink lips, warm radiant smile, slim build wearing stylish modern Vietnamese homewear or casual chic outfit.`
4. **`BABY_BOY_DNA` (Vai phụ gia vị — đi kèm Chị đại/Ba Mẹ, không đứng 1 mình giấu mặt):**
   > `Chubby adorable 14-month-old Vietnamese baby boy with round cheeks, bright curious eyes, soft knit beanie or neat short hair, wearing a soft cozy hoodie or cotton romper.`
5. **`SETTING_LIGHTING_DNA` (Bối cảnh & Ánh sáng nhất quán chống giật tông màu):**
   > `Bright warm modern Vietnamese apartment interior with soft cream plaster walls (#F5EDE2), natural wooden accents, warm daylight coming from a side window, authentic candid smartphone-tripod 35mm vertical 9:16 look, subtle natural shallow depth of field, photorealistic lifelike motion, zero text, zero subtitles, zero watermarks.`

---

## 3. Chiến lược Model Dài hạn & Tiết kiệm Tín dụng Trên Google Flow Ultra

> **QUY TẮC BẮT BUỘC VỀ MODEL:**  
> - **CẤM TUYỆT ĐỐI dùng `Omni 1.1 Flash`** (sắp ngừng hoạt động ngày `05/12`).  
> - **Tầng Khóa Nhân vật & Keyframe (`0` tín dụng):** **`Nano Banana 2.1`** (`aspectRatio: "9:16"`).  
> - **Tầng Sinh Video Mặc định (Dài hạn):** **`Omni 1.2 Flash`** (`720p`, `10s`) — tối ưu chi phí + hỗ trợ âm thanh/thoại tự nhiên + dài tới `10s`/cảnh.  
> - **Tầng Sinh Video Tùy chọn:** **`Veo 3.1 - Lite`** (`8s`) — linh hoạt khi cần chất lượng chuyển động khuôn mặt & ánh sáng siêu mịn ở các cảnh cận biểu cảm.

### Hai Chế độ Sản xuất Tự động trong Tool `Daily Life AI Studio (Auto-Gen)`

| Chế độ | Số cảnh | Tổng thời lượng | Pipeline Tự động trên Google Flow | Khi nào dùng? |
|---|---:|---:|---|---|
| **Mode A — Rapid Micro-Skit (`1` cảnh)** | `1` | `8s – 10s` | `Nano Banana 2.1` (Keyframe 0.0s kèm Reference Nhân vật, `0` cr) → `Flow.generate.video` (`Omni 1.2 Flash 720p 10s` hoặc `Veo 3.1 - Lite 8s`) → `Flow.save()` + `Flow.download()` | Gag phản ứng siêu nhanh 1 nhịp (hài không lời, thử nhanh ý tưởng mới, chi phí thấp nhất). |
| **Mode B — Sitcom 2-Shot Seamless (`2` cảnh — ĐÚNG ĐIỂM VÀNG `@linhmitdaily` `15–20s`!)** | `2` | **`16s – 20s`** | **Cảnh 1 (Hook + Setup 0–10s):** Keyframe `Nano Banana 2.1` (`0` cr) → Video 1 (`Omni 1.2 Flash 10s` / `Veo 3.1 - Lite 8s`) → **Cảnh 2 (Escalation + Twist + Laugh Payoff 10–20s):** Keyframe Cảnh 2 (khóa chung bộ ảnh nhân vật & góc máy tĩnh) → Video 2 (`10s` / `8s`) → **`FFmpeg.wasm` nối mượt giữ nguyên âm thanh gốc + thoại Việt** → `Flow.save()` + `Flow.download()` | Sản xuất hàng loạt video chuẩn điểm vàng **`15–20s`** của 5/5 Mega Outlier (`#28` `15s`, `#30` `15s`, `#6` `18s`, `#17` `20s`)! |

---

## 4. Quy chuẩn Prompts Thoại Việt & Không Lời Cho Video AI

1. **Quy tắc Thoại Việt "Ngắn — Rõ — Gọi Tên Thật" (Chống lỗi méo chữ ASR của `#12`/`#21`):**
   - Mỗi cảnh `10s` chỉ chứa **tối đa `1–2` câu thoại rất ngắn (`3–8` từ/câu)**, kèm khoảng nghỉ `2–3` giây cho biểu cảm mắt/môi/tay.
   - Ghi rõ trong prompt video: `Natural Vietnamese speech with accurate lip-sync, warm candid household acoustics, subtle room tone, NO background narration`:
     - Ví dụ chuẩn (`D2` / `D3`): `Toddler girl points innocently and says softly in cute Vietnamese child voice: "Ủa sao con không có?"` / `Dad enters surprised and asks in natural Southern Vietnamese male voice: "Ủa hai mẹ con làm gì vậy?"`
2. **Quy tắc Chế độ Toàn cầu Không Lời (`Silent Global Mode` — chuẩn `#28` `1.8M` `6.54%` Like/View):**
   - Ghi rõ trong prompt video: `No spoken dialogue; only subtle natural ambient home foley (gentle laughter, soft footsteps, clinking objects) and expressive pantomime facial/hand acting so the comedy is 100% understandable without sound.`

---

## 5. Kiến trúc Tool Tự động Độc lập trên Google Flow (`Daily Life AI Studio (Auto-Gen)`)

- **Tool ID:** `eba97423-478e-4a56-ba74-87e38a2305d2` *(Project ID: `0d72be6e-1624-47e7-9b05-6151613a3ae4`)*  
- **Link mở trực tiếp (Đã lưu & Ghim trên thanh Dock Google Flow):** `https://flow.google.com/project/0d72be6e-1624-47e7-9b05-6151613a3ae4/tool/eba97423-478e-4a56-ba74-87e38a2305d2`  
- **Chi phí tạo & kiểm thử:** `0` tín dụng (`23.700` tín dụng giữ nguyên `100%`).

Tool được tạo mới hoàn toàn bằng `+ Tạo công cụ` (`/create-tool`, **`0` tín dụng**) với **4 mô-đun khép kín**:
1. **Tab 1 — Hồ sơ Gia đình (`FAMILY_CHARACTER_DNA` + Studio Tạo Ảnh Khóa `0` Credit):**
   - Nạp sẵn 4 nhân vật chuẩn (Bé gái, Ba, Mẹ, Bé trai) cho phép tùy biến tên gọi/ngoại hình/trang phục + nút **Tạo Ảnh Tham Chiếu Khóa DNA (`9:16`) bằng `Nano Banana 2.1` (`0` tín dụng)** và hỗ trợ tải ảnh nhân vật có sẵn lên để cố định khuôn mặt xuyên suốt series.
2. **Tab 2 — Nhà máy Gen Kịch bản Series Hàng loạt (`Flow.generate.text`):**
   - Chọn số tập (`5` hoặc `10` tập), chọn trụ cột (`Hỗn hợp 4 công thức D1–D4`, hoặc chuyên biệt `D1 Hiểu lầm hình thể toàn cầu`, `D2 Hờn dỗi đòi công bằng`, `D3 Ba chọn ai tranh luận`, `D4 Lém lỉnh Việt Nam + Brand mềm`), chọn chế độ âm thanh (`Thoại Việt tự nhiên` / `Không lời toàn cầu`), chọn thời lượng (`10s 1 cảnh` / `20s 2 cảnh nối FFmpeg.wasm`), và tùy chọn ghi chú đạo cụ/sản phẩm mềm.
   - Sinh ra **`Bảng chọn 5–10 tập` không trùng lặp** gồm đầy đủ: Tiêu đề tập, Blueprint `D1–D4`, Caption ngắn mồi tò mò + `4–5` hashtag sạch, Prompt Keyframe Cảnh 1 (+ Cảnh 2 nếu `20s`), Prompt Video có khóa `CHARACTER_DNA` + `SETTING_LIGHTING_DNA` + chỉ dẫn thoại/âm thanh, và điểm chấm sơ bộ **Anti-Flop QA Check** (kiểm tra có Bé gái, không cảnh nguy hiểm, Hook ngay `0.0s`).
3. **Tab 3 — Hàng đợi Tự động (Auto-Pilot Queue):**
   - Chọn `1` hoặc nhiều tập từ Bảng chọn → Bấm **Chạy Hàng Đợi Tự Động (Auto-Pilot)** (chỉ chạy khi chủ kênh tự bấm!):
     1. Tự tạo Keyframe `Nano Banana 2.1` (`0` tín dụng, kèm ảnh khóa nhân vật).
     2. Tự gọi `Flow.generate.video` (`Omni 1.2 Flash` `720p` `10s` mặc định, hoặc `Veo 3.1 - Lite` `8s`).
     3. Nếu chọn `2 cảnh (16–20s)`: tự chạy tiếp Cảnh 2 rồi ghép nối liền mạch bằng **`FFmpeg.wasm` giữ nguyên âm thanh gốc**.
     4. Tự gọi `Flow.save()` lưu vào dự án Flow & `Flow.download()` tải thành phẩm MP4 (có nút Tạm dừng / Dừng khẩn cấp + hiển thị rõ dự toán tín dụng trước khi chạy).
4. **An toàn Tín dụng & Cách ly Tuyệt đối:**
   - KHÔNG tự chạy gen video khi mở/xem trước Tool (`0` tín dụng khi tạo & kiểm tra).
   - CẤM cứng `Omni 1.1 Flash` trong danh sách model.
   - Độc lập 100% với Tool `Affiliate Pro 10s (New-Style)` (`5bebd13d-620e-40e6-b503-59e19d3fa799`).
