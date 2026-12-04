# 8 Short-Form Story Formats & Story Grammar Reference

> Tổng hợp và Việt hóa ứng dụng trực tiếp cho `stickman_video_bot/` từ `grammar/FORMATS.md`, `grammar/STORY.md`, `grammar/FRAME.md` và `craft.md` của **`cth9191/animate`** (*Copyright (c) 2026 cth9191, MIT License*).

---

## 1. Công thức 4 Trục Thiết kế Mọi Tập Phim

Mỗi tập video ngắn là sự kết hợp nhất quán của 4 lựa chọn:
1. **Plot Engine (Động cơ cốt truyện):** Điều gì đẩy cảnh tiếp theo xảy ra? (trình tự thời gian, biến số đi qua trạm, câu hỏi → danh sách, mục tiêu + rào cản, tuyên bố → bằng chứng).
2. **Stage & Transition (Sân khấu & Nối cảnh):** Cách chuyển từ ý này sang ý khác (`match_position` giữ mỏ neo nhân vật, `morph_iris` biến hình/mở vòng tròn, `cut` cắt gọn theo nhịp, `callback` quay lại khung đầu đã biến đổi).
3. **Clock (Đồng hồ nhịp):** Với video có giọng dẫn (`vi-VN-NamMinhNeural` / `en-US-AndrewMultilingualNeural`), **giọng nói là đồng hồ chính** (`WordBoundary` sync) — đổi nhịp/cảnh ngay sau điểm nhấn câu thoại (`~0.2–0.3s`), và **cú đánh Payoff đặt trong khoảng lặng ngay trước câu chốt Twist**.
4. **Medium (Chất liệu Style `S1`–`S8`):** Tách rời hoàn toàn khỏi kịch bản — đổi `style_id` là đổi chất liệu vẽ mà giữ nguyên cấu trúc kịch bản.

---

## 2. Chi tiết 8 Short-Form Story Formats (`STORY_FORMATS`)

| Mã Format | Tên Khung | Động cơ Cốt truyện | Cách ứng dụng vào `stickman_video_bot` |
|---|---|---|---|
| `F1_MACHINE_STATIONS` | **Machine / System Stations** | Một đối tượng đi qua từng trạm xử lý theo thứ tự nhân quả | Giải thích cơ chế não bộ, dòng tiền, thuật toán, quy trình AI (`S6_CROSSHATCH_INK`, `S8_MATH_STAGE`) |
| `F2_CHRONOLOGY_MORPH` | **Chronology + Morph Chain** | Dòng thời gian kèm bộ đếm (`Ngày 1 → Tháng 6 → Năm 5`) nối cảnh mượt | Các tập giả định theo thời gian (`dừng thời gian`, `không cần ngủ`, `lịch sử phát minh`) |
| `F3_CALL_CATALOGUE` | **Call → Escalating Catalogue** | Một câu hỏi kích thích → chuỗi ví dụ tăng dần tốc độ → gom về 1 hình chốt | Listicle 3–4 cấp độ sai lầm / 3 cái bẫy tâm lý phổ biến |
| `F4_MISSION_DEADLINE` | **Mission + Countdown Deadline** | Mục tiêu + đồng hồ đếm ngược → 3 rào cản tăng dần → phanh lặng → cú ngoặt sinh tử | Trụ cột `survival_clock` (`S4_SURVIVAL_CLOCK`) |
| `F5_FIXED_HERO_JOURNEY` | **Fixed-Hero Journey** | Nhân vật giữ vị trí mỏ neo cố định trong khi thế giới & luật chơi xung quanh biến đổi | Trụ cột chủ lực `what_if` (`S1_IFVERSE_NOIR`, `S7_CUT_PAPER`) |
| `F6_PROCESS_LOOP` | **Flash-Forward Process Loop** | Mở bằng kết quả sốc → tua lại từng bước giải mã → quay lại khung đầu đã đổi trạng thái | Trụ cột `explainer` (`S8_MATH_STAGE`, `S2_MINIMAL_WHITEBOARD`) |
| `F7_VARIATION_REEL` | **Escalating Level Variations** | Cùng 1 nhân vật/chủ thể đi qua các cấp độ tương phản (Cấp 1 → Cấp 2 → Cấp 3 cực hạn) | Châm biếm so sánh thời xưa vs thời nay, người mới vs cao thủ |
| `F8_CLAIM_PROOF_TRAILER` | **Claim → Proof → Honest Catch** | Tuyên bố phản trực giác → bằng chứng trực quan → bóc trần mặt trái phũ phàng | Trụ cột `prehistoric_satire` (`S5_PREHISTORIC_CAVE`, `S7_CUT_PAPER`) và giải ảo lầm tưởng |

---

## 3. Bảng 6 Nhịp Chuẩn cho Short-Form `35–55s` (`Protagonist → Want → Obstacle → Turn → Coda`)

| Shot | Role | Beat Type | Mục tiêu Tâm lý | Thời lượng gợi ý | Kỹ thuật Âm thanh & Chuyển động |
|---|---|---|---|---|---|
| 1 | `hook` | `start` | Đưa ra giới hạn/con số sốc + lời hứa ngay 0–3s | `4.5–5.5s` | SFX `impact_boom` / `bullet_zip`, spring pop-in, hiện số/đạo cụ ngay frame đầu |
| 2 | `setup` | `build` | Hiện thực hóa lợi thế ban đầu ("Tuần 1: Thiên đường") | `5.0–6.0s` | SFX `ding` / `whoosh`, nhân vật biểu cảm `smug` hoặc `focused` |
| 3 | `escalation` | `journey` | Leo thang quy mô / lạm dụng / phát hiện biến số mới | `5.5–6.2s` | Nhịp hình nhanh hơn, đạo cụ tăng mức (`bar_chart`, `speed_meter`, `aura_rings`) |
| 4 | `climax` | `change` | Lộ mặt trái hoặc cái giá phũ phàng bắt đầu siết chặt | `5.5–6.2s` | `camera_motion: shake`, SFX `riser` kéo căng dây thần kinh |
| 5 | `twist` | `turn` | **Cú ngoặt bất ngờ nhất toàn tập** | `5.5–6.2s` | **Khoảng lặng `0.42s` (cắt pad xuống `-28 dB`)** → đánh **`payoff_stab` / `impact_boom` (`1.45×`)** + vòng sáng nổ ngay khi mở thoại |
| 6 | `cliffhanger` | `title_loop` | Câu hỏi chọn phe `1` hay `2` cực dễ gõ + gợi `PART 2` | `5.0–6.0s` | **Callback vòng hào quang phản chiếu Shot 1**, `cliffhanger_card`, SFX `pop` |

---

## 4. Checklist Khung Hình Bắt buộc (Mọi Style, Mọi Tỷ Lệ)

1. **The One Constant:** Luôn có nhân vật chính hoặc hệ trục cố định giữ mắt người xem xuyên suốt mọi chuyển cảnh.
2. **Color Semantics:** Mỗi style chỉ dùng **1 màu nhấn mang 1 ý nghĩa cố định** (xem `color_semantics_default` trong `config.py`).
3. **Chất liệu lộ rõ ở kích thước điện thoại:**
   - `S2`, `S5`, `S6`, `S7`: Nét vẽ có **Line Boil on 2s** (rung nhẹ 12–15fps tạo hồn vẽ tay), giấy/gạch chéo/bóng đổ cut-paper nhìn thấy ngay trên điện thoại.
   - `S8_MATH_STAGE`: **TUYỆT ĐỐI KHÔNG** dùng grain, không dùng boil, không đổ bóng — chỉ dùng nền phẳng `#0E0E10`, lưới tọa độ `#29ABCA`, màu biến số nhất quán và easing mượt `smooth` on 1s.
4. **Hành động hóa ý tưởng, không chỉ dán chữ:** Mỗi shot phải có 1 pose riêng (tối thiểu 4 pose khác nhau / 6 shot) và 1 đạo cụ trực quan (tối thiểu 3 prop khác nhau / 6 shot).
5. **Tốc độ lời đọc & Safe Zone:** Giữ `2.0–4.2` từ/giây để `WordBoundary` sync nhảy chữ rõ mắt; phụ đề tối đa 2 dòng (`<= 48` ký tự), nằm gọn trong `y = 69.5%..78%` trên `9:16` (chừa đáy `>= 21%`, mép phải `>= 18%`).
