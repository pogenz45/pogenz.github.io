# `telegram_bridge_bot` — Bot Telegram Điều khiển Hội thoại Antigravity

Nhánh độc lập 100% (zero-impact, thuần chuẩn Python không cần cài thêm thư viện ngoài) giúp bạn điều khiển trực tiếp các cuộc hội thoại và các Bot Conversation của dự án `AI_video_tiktok` từ Telegram.

## Kiến trúc 2 chiều chính thức
1. **Telegram → Antigravity:** Chạy dạng **Antigravity Sidecar** (`~/.gemini/config/sidecars/telegram_bridge/sidecar.json`), gọi trực tiếp CLI `agentapi`:
   - `agentapi new-conversation -- <prompt>` (tạo hội thoại mới trong đúng `projectId`)
   - `agentapi send-message <conversation_id> <prompt>` (gửi tiếp vào hội thoại đang chọn)
2. **Antigravity → Telegram:** Kết hợp **Hook `Stop`** (`hook_stop.py`), **Hook `PreToolUse`** (`hook_prompt.py` cho `ask_question` & `ArtifactMetadata.RequestFeedback`) và bộ theo dõi `transcript_full.jsonl` nền, tự chống gửi trùng theo `step_index` + digest và tự định dạng sang Telegram HTML chia nhỏ `<= 3900` ký tự.
3. **Bảo mật:** Khóa cứng danh sách `TELEGRAM_ALLOWED_USER_IDS`; mọi tài khoản ngoài whitelist đều bị từ chối im lặng. Tệp `telegram_bridge_bot/.env` được khóa trong `.gitignore`.

## Các lệnh trên Telegram
- `/bots` — Chọn nhanh các Bot Conversation (`stickman`, `emulator`, `uploader`, `mit_family`, `daily`, `custom`, `analyzer`, `trend`, `3d`, `motion`, `training`)
- `/list` — Danh sách 15 cuộc hội thoại gần nhất
- `/switch <số | alias | ID>` — Chuyển sang hội thoại khác
- `/new <prompt>` — Mở cuộc hội thoại mới
- `/last` — Đọc lại câu trả lời mới nhất của hội thoại hiện tại
- `/history [N]` — Xem `N` lượt hỏi-đáp gần nhất
- `/status` — Xem trạng thái kết nối `agentapi` và hội thoại đang chọn
- `/notify on|off` — Bật/tắt tự đẩy thông báo cho mọi cuộc hội thoại chạy xong trên PC
- Nhắn chữ bình thường hoặc gửi ảnh/tệp kèm caption → gửi thẳng vào cuộc hội thoại đang chọn

## Lệnh quản trị nhanh (Windows PowerShell)
```powershell
# Kiểm tra sức khỏe cấu hình & kết nối Telegram
.\.venv\Scripts\python.exe telegram_bridge_bot/cli.py doctor

# Đồng bộ danh sách cuộc hội thoại từ Antigravity
.\.venv\Scripts\python.exe telegram_bridge_bot/cli.py sync-conversations

# Cài đặt Antigravity Sidecar + Hook Stop
.\.venv\Scripts\python.exe telegram_bridge_bot/cli.py install-sidecar

# Gửi tin nhắn test tới chủ kênh
.\.venv\Scripts\python.exe telegram_bridge_bot/cli.py test-send
```
