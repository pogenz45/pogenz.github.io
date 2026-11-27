---
name: custom-tiktok-video-studio
description: >-
  Use this skill whenever the user asks to create, script, audit, or render a custom
  1080x1920 TikTok / YouTube Shorts video from their own topic, idea, brief, script,
  comparison, listicle, or screenshots using custom_video_bot (combining Bot Content rules
  and Bot Emulator Remotion v4 + CIT/Edge TTS engine).
---

# Custom TikTok & Shorts Video Studio (`custom-tiktok-video-studio`)

Kỹ năng vận hành **`custom_video_bot/`** — xưởng dựng video dọc `1080×1920` theo bất kỳ yêu cầu nào của người dùng, kế thừa 100% quy chuẩn viral từ `tiktok-content-rules.md` (`[R-01]`–`[R-10]`) + `tiktok-trend-video-creator`, chạy trên engine **Remotion v4 Motion Graphics + CIT Voice Studio / Edge TTS + FFmpeg `-14 LUFS`** của `emulator_bot/`, và tự động đẩy hàng đợi sang `uploader_bot/`.

> **Tài liệu liên kết:**
> - Protocol vận hành bot: [training_data/custom_video_bot/PROTOCOL.md](../../../training_data/custom_video_bot/PROTOCOL.md)
> - Quy chuẩn nội dung bắt buộc: [tiktok-content-rules.md](../../rules/tiktok-content-rules.md)
> - 5 Khung kịch bản & mẫu Hook: [tiktok-trend-video-creator](../tiktok-trend-video-creator/SKILL.md)
> - Bot tự động đăng TikTok/YouTube: [auto-upload-tiktok-youtube](../auto-upload-tiktok-youtube/SKILL.md)

---

## 1. Quy trình Thực thi Chuẩn
1. **Phân tích yêu cầu người dùng**: Chốt `funnel` (`TOFU 40–76s` hay `BOFU 90–180s`), chọn Template `A/B/C/D/E`, giọng đọc, ảnh local (`avatar_image`/`proof_image` nếu có), và từ khóa Comment Loop.
2. **Soạn `brief.json` tại `output/custom_videos/<slug>/brief.json`** (hoặc dùng `init-brief` làm khung khởi đầu) theo đúng 5 layout Remotion (`hook_release`, `comparison`, `game_grid`, `steps_guide`, `comment_cta`), đảm bảo Hook 3 lớp 0–3s, có Pattern Interrupt (`red_flash: true` + `game_grid`/`comparison`), và 4–5 hashtag sạch.
3. **Chấm điểm Rubric bắt buộc (`>= 80/100`, `0` lỗi tử huyệt)** trước khi render:
   ```powershell
   python -u -m custom_video_bot.cli audit output/custom_videos/<slug>/brief.json
   ```
4. **Render MP4 `1080×1920` chuẩn Safe Zone**:
   ```powershell
   python -u -m custom_video_bot.cli render output/custom_videos/<slug>/brief.json --renderer auto --tts-provider auto
   ```
   *(Hoặc dựng siêu nhanh từ dòng lệnh không cần tạo JSON trước: `python -u -m custom_video_bot.cli quick --slug ... --topic ... --hook-top ... --hook-bottom ... --points "ý 1|ý 2|ý 3"`.)*
5. **Mở kiểm tra trực tiếp ảnh QA** trong `output/custom_videos/<slug>/_work/qa_frame_*.png` bằng `read_file` để đảm bảo không lỗi font, không đè chữ, phụ đề vàng nằm đúng Safe Zone.
6. **Chạy `uploader_bot` ở chế độ DRY-RUN mặc định** để xác nhận video đã vào hàng đợi YouTube + TikTok:
   ```powershell
   d:\Project\AI_video_tiktok\publisher\.venv\Scripts\python.exe -m uploader_bot.bot run-once --slug <slug> --schedule-mode smart
   ```
   *(Chỉ truyền `--live` khi người dùng chỉ thị rõ ràng.)*
