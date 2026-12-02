# Quy chuẩn Hình ảnh, `FAMILY_CHARACTER_DNA` & Sản xuất trên Google Flow Ultra (`visual-and-production-spec.md`)

> Tài liệu tham chiếu kỹ thuật cho skill độc lập **`ai-daily-life-family-video`** (`Bot_ai_daily_life_studio`).  
> Mọi thông số được đúc kết từ `42/42` bài và `8` video mổ xẻ sâu của `@linhmitdaily` (`5/5` Winner `762.8K–3.7M` vs `3/3` Control `8.2K–12.3K`).

---

## 1. Bố cục Khung hình Sạch `9:16` (`1080 × 1920 px`) & Nguyên tắc "Camera Quay Trộm Đời Thật"

```text
┌───────────────────────────────────────────────────┐  y = 0% (0 px)
│  [Vùng trống trần nhà / tường kem tránh UI trên]  │  0% – 14%
├───────────────────────────────────────────────────┤
│                                                   │
│  VÙNG SÂN KHẤU CHÍNH (100% SẠCH — 0 TEXT BANNER)  │  15% – 76%
│  • Góc máy: Static 35mm medium / medium-wide shot │
│  • Lớp Hậu cảnh (y = 20%–52%): Cửa phòng / hành   │
│    lang để Mẹ đứng cười mồi hoặc Ba bước vào/chạy │
│  • Lớp Tiền cảnh (y = 35%–76%): Bé gái + Ba/Mẹ +  │
│    Đạo cụ điểm màu (vết son đỏ, bọt trắng, quạt   │
│    cam, tua-vít đỏ, chai dầu gội, mẹt gạo)        │
│  • Khóa chiều ngang an toàn: x = 10% – 82%        │
│    (chừa >= 18% mép phải cho nút Tim/Cmt/Save)    │
│                                                   │
├───────────────────────────────────────────────────┤
│  [Tùy chọn: Watermark chữ ký mảnh góc dưới trái   │  77% – 84%
│   + không gian cho TikTok native Auto-Caption]    │
├───────────────────────────────────────────────────┤
│  [Vùng UI TikTok đáy — Không đặt tay/đạo cụ chốt] │  85% – 100%
└───────────────────────────────────────────────────┘
```

### Quy tắc Màu sắc & Ánh sáng "Warm Domestic Sitcom"
| Thành phần | Quy chuẩn kỹ thuật | Lý do thực chứng (`@linhmitdaily`) |
|---|---|---|
| **Tông nền chính** | Tường kem ấm `#F5EDE2` / `#F3ECE1`, sàn/đồ gỗ sáng tự nhiên, rèm trắng mềm | Tạo cảm giác gia đình hạnh phúc, chữa lành và làm nổi bật làn da + biểu cảm nhân vật (`#11` `3.7M`, `#28` `1.8M`, `#17` `1.2M`, `#6` `762.8K`). |
| **Ánh sáng** | `Soft natural window daylight`, không đèn neon gắt, không đổ bóng đen kịch tính | Giống 100% điện thoại quay trong nhà ban ngày; loại trừ cảm giác CGI bóng bẩy của AI. |
| **Đạo cụ Điểm màu (Color Anchor)** | Chọn đúng **1–2 vật thể màu rực** trên nền kem: đỏ son `#E63946`, cam cánh quạt `#F97316`, vàng váy `#EAB308`, bọt trắng `#FFFFFF`, xanh nắp chai `#2563EB` | Giúp thumbnail 3 cột trên lưới TikTok hút mắt ngay tức thì mà **không cần chèn chữ to**! |
| **Bối cảnh Ngoài trời (Nhánh `D4`)** | Hẻm/ngõ phố Việt Nam ban ngày dịu tự nhiên, tường vôi cũ, ghế đẩu gỗ, mẹt tre, cờ đỏ phía xa | Tạo độ chân thực văn hóa cực cao (`#30` `1.1M` views, `2,207` comments bất chấp nhãn AI). |

---

## 2. Master `FAMILY_CHARACTER_DNA` (Khóa Cứng Chống Lệch Nhân Vật Giữa Các Tập)

Để tránh hoàn toàn lỗi AI biến dạng (như ở bài flop `#12` Bé gái bỗng mọc thêm kính tròn và cupcake tự biến ra trên tay Mẹ), **mọi prompt Keyframe (`Nano Banana 2.1`) và Video (`Omni 1.2 Flash` / `Veo 3.1 - Lite`)** phải dán nguyên khối DNA cố định của từng thành viên xuất hiện:

### 2.1. Ngôi sao Chủ lực — `TODDLER_GIRL_DNA` *(Bắt buộc có trong >= 95% số tập)*
- **Tên mặc định (tùy biến theo kênh):** `Bé Mít` (3.5 tuổi)
- **Prompt Khóa DNA (Tiếng Anh):**
  ```text
  Adorable 3.5-year-old Vietnamese toddler girl with chubby rosy cheeks, big bright dark expressive eyes, neat dark hair tied in a high top bun with a tiny white pearl hair clip, wearing a cute cream-and-pastel Peter Pan collar toddler dress, barefoot indoors, NO glasses, ultra-expressive natural child acting with clear hand gestures and realistic skin texture
  ```
- **Lưu ý quan trọng:** Luôn ghi **`NO glasses`** (tránh AI lây kính từ Ba sang Bé như lỗi `#12`!).

### 2.2. Đối trọng Hài kịch — `DAD_DNA` *(Xuất hiện ở 4/5 Winner)*
- **Tên mặc định:** `Ba Trung` (31 tuổi)
- **Prompt Khóa DNA (Tiếng Anh):**
  ```text
  Handsome 31-year-old Vietnamese young father, neat short dark side-part hair, slim black-rimmed rectangular glasses, clean-shaven warm gentle face, wearing a tailored casual navy blazer over light cream tee (or crisp smart-casual polo shirt) and beige trousers, natural expressive surprised and affectionate reactions
  ```

### 2.3. Cầu nối Cảm xúc & Laugh Cue — `MOM_DNA` *(Xuất hiện ở 5/5 Winner)*
- **Tên mặc định:** `Mẹ Linh` (29 tuổi)
- **Prompt Khóa DNA (Tiếng Anh):**
  ```text
  Pretty 29-year-old Vietnamese young mother, long dark wavy hair cascading over shoulders, light natural makeup with soft rosy-red lips, warm radiant smile, slim build wearing stylish modern Vietnamese homewear or casual cream blouse, expressive authentic laughter
  ```

### 2.4. Vai phụ Gia vị — `BABY_BOY_DNA` *(Đi kèm Chị đại / Ba Mẹ, KHÔNG đứng 1 mình giấu mặt)*
- **Tên mặc định:** `Bé Bắp` (14 tháng)
- **Prompt Khóa DNA (Tiếng Anh):**
  ```text
  Chubby adorable 14-month-old Vietnamese baby boy with round cheeks, curious dark eyes, wearing a soft heather-grey zip hoodie and cozy knit beanie (or burgundy cotton tee and khaki shorts), sitting safely on the floor or held by parent
  ```

### 2.5. Bối cảnh & Máy quay — `SETTING_LIGHTING_DNA`
```text
Bright warm modern Vietnamese apartment interior with soft cream walls, wooden door frame and hallway depth in background, soft natural daylight from side window, candid static 35mm smartphone-on-tripod vertical 9:16 cinematography, gentle natural shallow depth of field, lifelike natural motion, NO text, NO captions, NO banners, NO watermarks
```

---

## 3. Pipeline Tự động Trên Google Flow Ultra (Chính sách Model Dài hạn & Tiết kiệm Tín dụng)

| Tầng xử lý | Model Google Flow | Thông số Khóa | Tín dụng | Lưu ý An toàn |
|---|---|---|---:|---|
| **1. Ảnh Khóa Nhân vật & Keyframe Cảnh 1/2** | **`Nano Banana 2.1`** | `9:16`, gắn ảnh tham chiếu khuôn mặt nhân vật | **`0` tín dụng** | Chạy thỏa mái tới khi Keyframe hoàn hảo (đủ mặt, đúng đạo cụ, 0 chữ rác, 0 lỗi tay/kính) mới chuyển qua gen video! |
| **2. Sinh Video Mặc định (Dài hạn)** | **`Omni 1.2 Flash`** | **`720p`**, **`10s`**, `9:16`, gắn Keyframe làm khung đầu | Tối ưu nhất | Hỗ trợ đồng thời thoại Việt tự nhiên + âm thanh môi trường + dài tới `10s`/cảnh. |
| **3. Sinh Video Tùy chọn (Cận mặt siêu mịn)** | **`Veo 3.1 - Lite`** | **`8s`**, `9:16`, gắn Keyframe làm khung đầu | Tiết kiệm | Phù hợp cho cảnh cận biểu cảm tinh tế hoặc khi muốn thử chất hình khác. |
| **Model BỊ CẤM** | ~~`Omni 1.1 Flash`~~ | — | — | **CẤM TUYỆT ĐỐI** (sắp ngừng hoạt động `05/12`). |

### Quy trình Ghép 2 Cảnh Thành Sitcom `16–20s` Chuẩn Điểm Vàng `@linhmitdaily`
1. **Cảnh 1 (`0–10s`):** `Nano Banana 2.1` tạo Keyframe 1 (Hook `0.0s` có sẵn tình huống & đạo cụ màu nổi) → `Omni 1.2 Flash` (`720p`, `10s`) sinh clip 1 (có thoại ngắn/biểu cảm bậc 1).
2. **Cảnh 2 (`10–20s`):** `Nano Banana 2.1` tạo Keyframe 2 khóa **cùng 1 căn phòng, cùng 1 góc máy tĩnh, cùng trang phục & ánh sáng** (tiếp nối trạng thái cuối Cảnh 1 sang nhịp hiểu lầm bậc 2 / cú chốt / Mẹ cười vỡ òa) → `Omni 1.2 Flash` (`720p`, `10s`) sinh clip 2.
3. **Nối Liền Mạch Bằng `FFmpeg.wasm` (Giữ 100% Âm thanh Gốc):**
   - Trong Tool **`Daily Life AI Studio (Auto-Gen)`**, `FFmpeg.wasm` nối `scene1.mp4` + `scene2.mp4` bằng filter `concat=n=2:v=1:a=1` (hoặc chuẩn hóa cùng sample rate/fps để tuyệt đối không mất tiếng hay lệch hình–tiếng!).
   - Nếu trình duyệt sandbox chặn tải CDN `FFmpeg.wasm`, Tool tự động fallback an toàn: lưu (`Flow.save()`) và tải (`Flow.download()`) đủ cả 2 clip tách rời kèm thông báo tiếng Việt rõ ràng để ghép nhanh 1 chạm trên CapCut (tắt CapCut Outro!).

---

## 4. Danh mục Chống Lỗi Tử Huyệt Thị giác & Âm thanh (Pre-Flight Checklist)
- [ ] **Check #1 — Không mở bằng cảnh trống/đi bộ chậm:** Frame `0.0s` đã có mặt Bé gái + Ba/Mẹ và đạo cụ/tình huống chưa?
- [ ] **Check #2 — Không quay từ sau lưng giấu mặt:** Cả 2–3 nhân vật đều nhìn rõ mặt/góc nghiêng 3/4 từ giây `0.0`?
- [ ] **Check #3 — An toàn Trẻ nhỏ 100%:** Bé đứng/ngồi vững trên sàn, thảm hoặc ghế thấp an toàn — tuyệt đối KHÔNG trèo kệ bếp, KHÔNG sờ nồi cơm điện/bếp ga/dao kéo?
- [ ] **Check #4 — Độ rõ Lời thoại Việt (`<= 8` từ/câu):** Nếu dùng thoại Việt, mỗi câu chỉ `3–8` từ cực tự nhiên, chừa khoảng nghỉ `2–3s` để AI phát âm tròn dấu, không bị lỗi ASR méo chữ?
- [ ] **Check #5 — Khung hình Sạch & Không chữ AI rác:** `0` text banner, `0` dòng chữ lạ AI tự bịa trên tường/áo?
