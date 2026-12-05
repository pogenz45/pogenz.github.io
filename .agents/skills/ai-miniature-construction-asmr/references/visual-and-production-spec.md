# Quy chuẩn Kỹ thuật, Khóa DNA Sa Bàn & Sản xuất Mượt trên Google Flow Ultra (`visual-and-production-spec.md`)

> Tài liệu tham chiếu kỹ thuật cho skill độc lập **`ai-miniature-construction-asmr`**.  
> Tổng hợp từ cơ chế quan sát trực tiếp hệ sinh thái `@sano_creator_official_reels` (`4.4M` followers, `106M–163M` views) và quy trình sản xuất trên Google Flow của `@hieuanca` (`7696006347946528020` `22.4K` views · `73.9%` Save/Like · `2.12x` Outlier; đối chiếu `7684996204102503701`), nâng cấp lên bộ model dài hạn của **Google Flow Ultra (`12/2026`)**.

---

## 1. Kiến trúc Khung hình `9:16` (`1080 × 1920 px`) & Safe Zone Sa Bàn

```text
┌───────────────────────────────────────────────────┐  y = 0% (0 px)
│  [Hậu cảnh tranh vẽ làng quê / núi xa / bầu trời  │  0% – 18%
│   xóa phông nhẹ — an toàn tránh thanh điều hướng] │
├───────────────────────────────────────────────────┤
│  [Rìa trên sa bàn: Mỏ neo cố định #1 (cây xanh    │  18% – 30%
│   mini góc trái) & Mỏ neo #2 (thùng phuy/hàng     │
│   rào mini góc phải trong x = 8%–80%)]            │
├───────────────────────────────────────────────────┤
│                                                   │
│  SÂN KHẤU THI CÔNG TRUNG TÂM (VÙNG VÀNG)          │  30% – 68%
│  • Góc máy cố định: Static 45° Studio Macro       │
│  • 100% công trình chính (cầu/nhà/giếng/vòi nước) │
│    nằm gọn trong x = 10% – 82%, y = 30% – 68%     │
│  • Đôi bàn tay sạch thao tác đạo cụ mini đúng tỷ  │
│    lệ từ hai bên mép hoặc phía dưới tiến vào      │
│  • 0% chữ banner / 0% sub karaoke che chi tiết    │
│                                                   │
├───────────────────────────────────────────────────┤
│  [Tiền cảnh bãi cát mịn / khay tập kết gạch-vữa]  │  68% – 78%
├───────────────────────────────────────────────────┤
│  [Vùng UI TikTok đáy >= 22% — KHÔNG đặt công      │  78% – 100%
│   trình chính hay cú chốt nghiệm thu ở vùng này]  │
└───────────────────────────────────────────────────┘
```

### Quy chuẩn Ánh sáng, Ống kính & Bề mặt Vật liệu
| Thông số | Tiêu chuẩn bắt buộc | Lý do kỹ thuật |
|---|---|---|
| **Góc máy (`Camera`)** | `Static 45-degree high-angle studio macro shot`, đặt cố định trên tripod, **không pan, không zoom, không rung** | Giữ khung hình trước–sau ăn khớp từng pixel khi nối xích 6–8 cảnh. |
| **Ánh sáng (`Lighting`)** | `Bright crisp softbox studio daylight`, bóng đổ mềm nhẹ, không thay đổi giờ nắng giữa các cảnh | Tránh lỗi chớp màu/chuyển sáng đột ngột giữa Cảnh `N` và Cảnh `N+1`. |
| **Độ sâu trường ảnh (`DOF`)** | Công trình & đôi bàn tay nét căng (`sharp focus`), hậu cảnh tranh vẽ xóa phông dịu (`cinematic shallow depth of field`) | Tăng ảo giác tỷ lệ thu nhỏ (`tilt-shift / macro miniature feel`). |
| **Chất liệu (`Texture`)** | Hạt cát mịn nhân tạo nhìn rõ từng hạt, gạch nung đỏ có cạnh hơi nhám, vữa xi măng xám ẩm có độ sệt bóng nhẹ, gỗ mục xơ sợi | Tạo cảm giác xúc giác chân thực — yếu tố sống còn cho cảm giác ASMR. |

---

## 2. Khóa `DIORAMA_WORLD_DNA` (Chống "Nhảy Cảnh" & Chống Lỗi Tay)

Mọi prompt **Ảnh gốc (`Nano Banana 2.1`)** và **Video (`Omni 1.2 Flash`)** trong cùng 1 tập phải giữ nguyên 3 khối khóa sau:

### 2.1. Khóa Không Gian & Mỏ Neo (`ANCHOR_DNA`)
- Luôn định vị rõ **2–3 vật thể mỏ neo bất động** bằng màu sắc nổi bật và tọa độ tương đối cố định:
  - *Mẫu chuẩn 1 (Cầu/Suối/Cống):* `Tiền cảnh là bãi cát mịn nhân tạo sạch, góc trái phía trên có đúng 1 cây nhựa mini tán xanh lá và góc phải phía trên có đúng 1 thùng phuy nhựa mini màu xanh dương đứng yên cố định. Hậu cảnh là tranh vẽ làng quê xanh mướt, núi xa và bầu trời trong xóa phông nhẹ.`
  - *Mẫu chuẩn 2 (Vòi nước/Chuồng vịt/Nhà sân vườn):* `Tiền cảnh là nền cát vàng mịn sạch sẽ, mép trên là hàng rào gạch đỏ mini trồng 2 bụi cây xanh nhỏ và 1 vòi nước mini ống nhựa trắng có van khóa đỏ đứng yên cố định.`

### 2.2. Khóa Bàn Tay & Đạo Cụ (`HAND_PROP_DNA`)
- **Luật Zero-Face:** Luôn ghi rõ `Không quay mặt người, chỉ xuất hiện đôi bàn tay và cẳng tay người thật sạch sẽ, thao tác khéo léo chuẩn xác`.
- **Luật 1 Dụng Cụ / 1 Nhịp Giây:** Trong mỗi nhịp `1 giây`, chỉ mô tả **1 động tác vật lý rõ ràng với 1 dụng cụ chính** (vd: cầm bay phết vữa, cầm viên gạch đặt xuống, cầm cán bay gõ nhẹ, cầm ca inox rót nước). Tránh yêu cầu cả 2 tay làm 2 động tác xoắn phức tạp cùng lúc.
- **Bộ Đạo Cụ Mini Tạo Độ Thật Cao:**
  - *Dọn nền:* Cuốc/xẻng thép mini, nhíp gỗ/kim loại, chổi lông mềm mini, thanh thước gỗ gạt cát phẳng.
  - *Vật liệu:* Xe rùa mini màu xanh lá, bao xi măng giấy kraft nâu mini, pallet gạch nung đỏ mini, xô vữa inox mini, bay thợ hồ cán gỗ mini, ca/gầu kim loại mini rót nước.
  - *Nghiệm thu sống:* 2 chú vịt trắng mini, xe tải/xe buýt mô hình nhỏ, van vòi nước mở xả dòng nước trong vắt, đèn trụ LED mini ánh vàng ấm.

### 2.3. Luật Điểm Chốt Tĩnh (`00:09–00:10 Clean Exit`)
- **Bắt buộc ở mọi cảnh (`Cảnh 1` đến `Cảnh áp chót`):**
  > `00:09 - 00:10: Hai bàn tay rút hẳn ra khỏi khung hình, góc máy giữ tĩnh tuyệt đối để lộ trọn vẹn [trạng thái công trình vừa hoàn thành] sạch sẽ, sắc nét làm khung hình đầu vào cho cảnh tiếp theo.`

---

## 3. Pipeline Google Flow Ultra (Chính sách Model Dài Hạn & Bảo Toàn Tín Dụng)

| Giai đoạn | Model Google Flow Ultra | Cài đặt chuẩn | Tín dụng | Mục đích & Lưu ý |
|---|---|---|---:|---|
| **1. Tạo Ảnh Khởi Đầu (`First Frame`) & Ảnh Chốt Tùy Chọn (`End Frame`)** | **`Nano Banana 2.1`** | `Hình ảnh` · **`9:16`** · `x2` hoặc `x4` | **`0` tín dụng** | Chạy miễn phí nhiều lần tới khi ảnh sa bàn đạt 100% (đủ mỏ neo, sạch sẽ, góc `45°` đẹp, chưa có vật liệu mới, 0 chữ rác). |
| **2. Sinh Chuỗi Video `10s` Chủ Lực (Có ASMR)** | **`Omni 1.2 Flash`** | `Video` · **`720p`** · **`10 giây`** · `9:16` | Tối ưu nhất | Model dài hạn chủ lực: bám rất sát timeline `10 nhịp × 1 giây` và tạo âm thanh ASMR vật lý đồng bộ cử động tay. |
| **3. Sinh Video Tùy Chọn (Cận cảnh nước/chi tiết siêu mịn)** | **`Veo 3.1 - Lite`** | `Video` · **`8 giây`** · `9:16` | Tiết kiệm | Dùng cho cảnh nghiệm thu xả nước/động vật nếu muốn độ mịn vật lý nước tối đa (điều chỉnh timeline thành 8 nhịp × 1 giây). |
| **Model BỊ CẤM** | ~~`Omni 1.1 Flash`~~ | — | — | **CẤM TUYỆT ĐỐI** (đã ngừng hỗ trợ từ `05/12`). |

### Hai Chế Độ Nối Khung Hình Siêu Mượt Trên Google Flow
1. **Chế độ Chuẩn (`Start Frame Only` — 80% các cảnh):**
   - Dùng cho cảnh tháo dỡ, trộn vữa, xếp từng hàng gạch, quét dọn, nghiệm thu.
   - Sau khi Cảnh `N` gen xong → mở trình phát video → kéo tới **`00:10`** (hoặc lùi `00:09` nếu giây cuối bị dính tay mờ) → bấm biểu tượng **`Lưu khung hình`** (góc trên phải khung xem trước) → đưa vào ô **`Bắt đầu`** của Cảnh `N+1`.
2. **Chế độ Khóa Hai Đầu (`Start ⇄ End Frame` — 20% cảnh kết cấu lớn/khó):**
   - Dùng khi cần xây 1 kết cấu đối xứng lớn (đổ mặt cầu phẳng, lắp khung mái vòm, dựng lan can 2 bên) mà gen 1 chiều dễ bị cong/lệch.
   - **Thao tác `0` tín dụng cho ảnh đích:** Đưa frame cuối Cảnh `N` vào **`Nano Banana 2.1`**, prompt: *"Giữ nguyên 100% góc máy tĩnh 45 độ, ánh sáng studio, bãi cát, cây nhựa xanh, thùng phuy xanh dương và vị trí hai mố cầu như ảnh tham chiếu; chỉ cập nhật thêm mặt cầu bê tông xám phẳng mịn và 2 dãy lan can mini hoàn chỉnh, không có bàn tay, không có chữ."*
   - Gắn ảnh đầu vào **`Bắt đầu`** và ảnh vừa tạo vào **`Kết thúc`** → chạy `Omni 1.2 Flash` (`10s`) với timeline thao tác tay thi công → chuyển động nội suy sẽ cực kỳ chuẩn hình khối!

---

## 4. Quy chuẩn Thiết Kế Âm Thanh ASMR Theo Timeline

- Luôn đặt khối **`[Prompt âm thanh ASMR theo timeline]`** ở cuối mỗi prompt video `Omni 1.2 Flash`.
- **Cấu trúc chuẩn:**
  ```text
  Prompt âm thanh ASMR theo timeline: [00:00-00:02: <tiếng động cụ thể #1> / 00:02-00:05: <tiếng động cụ thể #2> / 00:05-00:08: <tiếng động cụ thể #3> / 00:08-00:10: <tiếng động chốt nhẹ, khoảng lặng sạch>. Không nhạc nền, không giọng nói].
  ```
- **Ngân hàng từ khóa ASMR giòn và chân thực:**
  - *Tháo dỡ/Dọn nền:* tiếng gỗ mục gãy răng rắc, tiếng nhấc thanh gỗ đặt xuống khay, tiếng chổi lông quét cát sột soạt, tiếng thước gỗ gạt cát rào rào.
  - *Vật liệu & Vữa:* tiếng bánh xe rùa lăn trên cát, tiếng xé bao giấy xi măng xoẹt giòn, tiếng bột xi măng đổ rào nhẹ, tiếng nước rót róc rách vào hố cát, tiếng bay đảo vữa quánh lẹt xẹt.
  - *Xếp gạch & Hoàn thiện:* tiếng gạch nung mini chạm nhau cạch cạch giòn giã, tiếng cán gỗ gõ nhẹ cốc cốc lên gạch, tiếng lưỡi bay miết vữa thừa sột soạt sạch sẽ.
  - *Nghiệm thu:* tiếng vặn van nước cạch nhỏ, tiếng dòng nước trong chảy róc rách, tiếng nước vỗ lách tách quanh chú vịt mini, tiếng bánh xe đồ chơi lăn êm rì rì qua mặt cầu.

---

## 5. Công thức Hậu Kỳ Xóa Khựng & Speed-Ramp (`CapCut` / `FFmpeg`)

Tải toàn bộ 6–8 clip ở chất lượng **`720p (Kích thước gốc)`** hoặc **`1080p (Đã nâng độ phân giải)`** trên Google Flow, sau đó xử lý theo 4 bước:

1. **Cắt `0.30s` vùng trùng lặp ở điểm nối:**
   - Cảnh 1: giữ `00:00.0 – 00:09.7` (cắt `0.3s` đuôi tĩnh).
   - Cảnh 2 → Áp chót: giữ `00:00.2 – 00:09.7` (cắt `0.2s` đầu + `0.3s` đuôi).
   - Cảnh cuối (Nghiệm thu): giữ `00:00.2 – 00:10.0` (giữ trọn vẹn 1–2 giây thành phẩm sống động cuối clip!).
   - *Hiệu quả:* Triệt tiêu hoàn toàn cảm giác "đứng hình 1 nhịp" mỗi khi qua đoạn 10 giây mới.
2. **Speed-Ramp tạo nhịp Timelapse cuốn hút (`45–55s` tổng):**
   - Đoạn thao tác lặp lại (dọn mảnh vụn, trộn vữa, xếp gạch liên tiếp): tăng nhẹ **`1.20x – 1.35x`** (giữ tùy chọn **Keep Pitch / Giữ cao độ âm thanh** để tiếng ASMR vẫn giòn, không bị chói).
   - Đoạn "phê" nhất (xé bao xi măng, gõ cán bay, miết vữa phẳng, xả nước & vịt bơi/xe chạy thử ở Cảnh cuối): giữ nguyên **`1.0x`** để khán giả tận hưởng trọn vẹn ASMR.
3. **Hook Đảo Cảnh Tùy Chọn (`0.0s – 1.2s`):**
   - Nếu đăng TikTok cần chặn tay lướt thật gắt: chép `1.2s` khoảnh khắc đẹp nhất ở Cảnh cuối (nước chảy qua cầu mới + vịt bơi) đặt làm nhịp chớp đầu tiên (hoặc cắt thẳng vào Cảnh 1 cảnh cầu sập ngay giây `0.0` không chần chừ).
4. **Lệnh `FFmpeg` mẫu ghép nhanh 6 clip có cắt `0.3s` overlap & giữ nguyên 100% âm thanh ASMR:**
   *(Chạy trong PowerShell tại thư mục chứa `s1.mp4` .. `s6.mp4`)*
   ```powershell
   ffmpeg -i s1.mp4 -i s2.mp4 -i s3.mp4 -i s4.mp4 -i s5.mp4 -i s6.mp4 `
     -filter_complex `
     "[0:v]trim=0:9.7,setpts=PTS-STARTPTS[v0];[0:a]atrim=0:9.7,asetpts=PTS-STARTPTS[a0]; `
      [1:v]trim=0.2:9.7,setpts=PTS-STARTPTS[v1];[1:a]atrim=0.2:9.7,asetpts=PTS-STARTPTS[a1]; `
      [2:v]trim=0.2:9.7,setpts=PTS-STARTPTS[v2];[2:a]atrim=0.2:9.7,asetpts=PTS-STARTPTS[a2]; `
      [3:v]trim=0.2:9.7,setpts=PTS-STARTPTS[v3];[3:a]atrim=0.2:9.7,asetpts=PTS-STARTPTS[a3]; `
      [4:v]trim=0.2:9.7,setpts=PTS-STARTPTS[v4];[4:a]atrim=0.2:9.7,asetpts=PTS-STARTPTS[a4]; `
      [5:v]trim=0.2:10.0,setpts=PTS-STARTPTS[v5];[5:a]atrim=0.2:10.0,asetpts=PTS-STARTPTS[a5]; `
      [v0][a0][v1][a1][v2][a2][v3][a3][v4][a4][v5][a5]concat=n=6:v=1:a=1[outv][outa]" `
     -map "[outv]" -map "[outa]" -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 192k final_mini_build.mp4
   ```

---

## 6. Bảng Xử Lý Nhanh 5 Lỗi Khiến Video Bị "Giả / Nhão / Giật"

| Dấu hiệu lỗi khi preview | Nguyên nhân gốc | Cách sửa ngay |
|---|---|---|
| Gạch/tường tự mọc ra từ không khí không có tay đặt | Nhồi quá nhiều bước xây vào 1 clip `10s` | Tách thành 2 cảnh `10s`; chỉ xây 1 hàng/1 lớp mỗi cảnh. |
| Sang Cảnh `N+1` bàn tay mọc 6–7 ngón hoặc biến dạng | Ảnh tách từ Cảnh `N` còn dính bàn tay đang chuyển động | Kéo lùi về frame không có tay để `Lưu khung hình`, hoặc viết lại giây `00:09–00:10` rút tay sớm hơn (`00:08.5`). |
| Góc máy tự zoom vào công trình làm mất mỏ neo | Thiếu lệnh khóa cứng camera tĩnh | Thêm cụm `Góc máy tĩnh tuyệt đối trên tripod, không zoom, không lia máy, giữ nguyên vị trí cây xanh và thùng phuy xanh` ở đầu prompt. |
| Công trình xây xong bị méo/lệch trục so với tưởng tượng | Để AI tự suy diễn hình khối phức tạp | Dùng chế độ **`Bắt đầu ⇄ Kết thúc`** (`Nano Banana 2.1` vẽ sẵn ảnh đích `0` tín dụng). |
| Clip xem hơi chậm/lê thê ở đoạn giữa | Giữ nguyên `1.0x` cho 80 giây liền | Áp dụng Speed-Ramp `1.25x` ở Cảnh 2–5, chỉ giữ `1.0x` ở Cảnh 1 (tháo sập) và Cảnh cuối (nghiệm thu nước/vịt/xe). |
