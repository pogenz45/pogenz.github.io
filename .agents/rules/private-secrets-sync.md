---
trigger: model_decision
description: >-
  Quy chuẩn đồng bộ 8 file cấu hình & bí mật cục bộ (publisher/.env,
  publisher/config/channels.json, publisher/.secrets/*, mit_family_uploader_bot/.env,
  telegram_bridge_bot/.env)
  qua repo Git PRIVATE riêng (https://github.com/pogenz45/ai-video-tiktok-secrets.git)
  bằng script `scripts/sync_secrets.py`. Kích hoạt khi mở dự án trên thiết bị mới,
  thiếu file .env/.secrets/channels.json, hoặc khi người dùng yêu cầu kéo/đẩy bộ
  cấu hình bí mật giữa các máy.
---

# Quy chuẩn Đồng bộ Cấu hình & Secret Qua Repo Git Private (`private-secrets-sync`)

> **Phiên bản:** `v1.1` (Cập nhật: `2026-12-10` — Bổ sung `telegram_bridge_bot/.env`, giữ nguyên 100% quy tắc `v1.0`)  
> **Nguyên tắc Bảo toàn (Additive Only):** Rule này bổ sung cơ chế đồng bộ cấu hình bí mật tách rời giữa nhiều thiết bị và **giữ nguyên 100%** mọi rule cũ (`auto-commit-push.md`, `tiktok-content-rules.md`, `auto-run-publish.md`, `stickman-auto-publish.md`, `mit-family-auto-publish.md`, `google-flow-download-cleanup.md`).

---

## 1. Kho Vault Private & 8 File Được Đồng bộ
- **Kho Private mặc định (URL sạch, KHÔNG gắn token/PAT):** `https://github.com/pogenz45/ai-video-tiktok-secrets.git` (nhánh `main`, có thể ghi đè qua biến môi trường `AI_VIDEO_TIKTOK_SECRETS_REPO` hoặc cờ `--repo`).
- **Script thực thi (thuần thư viện chuẩn Python 3, chạy được ngay cả trước khi cài venv):** `scripts/sync_secrets.py`.
- **Đúng 8 file cấu hình/bí mật bắt buộc (đều gitignored ở repo code chính):**
  1. `publisher/.env`
  2. `publisher/config/channels.json`
  3. `publisher/.secrets/youtube_client_secret.json`
  4. `publisher/.secrets/youtube_client_secret_stickman.json`
  5. `publisher/.secrets/youtube_token.json`
  6. `publisher/.secrets/youtube_token_stickman.json`
  7. `mit_family_uploader_bot/.env`
  8. `telegram_bridge_bot/.env`
- *(Tùy chọn)* Thêm cờ `--include-state` nếu người dùng muốn kéo/đẩy kèm các file trạng thái chống trùng (`upload_state.json`, `upload_history.jsonl`, `publisher.db`, `seen_updates.json`, `seen_episodes.json`).

---

## 2. Quy trình Bắt buộc Khi Thiết lập Trên Thiết bị Mới (`PULL`)
Khi mở dự án trên thiết bị mới hoặc phát hiện `doctor` báo thiếu `.env` / `.secrets/` / `channels.json`:
1. **Kiểm tra trạng thái hiện tại:**
   ```powershell
   python scripts/sync_secrets.py status
   ```
2. **Xem trước an toàn (khuyến nghị) rồi kéo bộ cấu hình về:**
   ```powershell
   python scripts/sync_secrets.py pull --dry-run
   python scripts/sync_secrets.py pull --run-doctor
   ```
   *(Nếu máy chưa có `python` trong PATH, dùng `.\.venv\Scripts\python.exe` hoặc đường dẫn Python 3 cục bộ.)*
3. **Xác nhận kết nối:** Bảo đảm `uploader_bot.bot doctor` (các kênh `yt_main`, `tiktok_1`, `tiktok_2`, `tiktok_3`, `yt_stickman`), `mit_family_uploader_bot.cli doctor` (`@mit.family.vlog`) và `telegram_bridge_bot/cli.py doctor` (`@pogenz_bot`) báo **`OK / READY`**.
4. Nếu Git trên máy mới chưa đăng nhập tài khoản có quyền truy cập repo private `ai-video-tiktok-secrets`, dừng lại và yêu cầu người dùng đăng nhập Git Credential Manager / SSH key / `gh auth login` — **TUYỆT ĐỐI KHÔNG** nhúng PAT vào URL hay file cấu hình.

---

## 3. Quy trình Cập nhật Lên Kho Private Khi Đổi Kênh / Key (`PUSH`)
Chỉ chạy `push` khi người dùng vừa thêm/cập nhật kênh TikTok/YouTube, đổi API key hoặc gia hạn OAuth token và yêu cầu đồng bộ lên kho Private:
```powershell
python scripts/sync_secrets.py push --dry-run
python scripts/sync_secrets.py push
```

---

## 4. Hàng rào Bảo mật Bắt buộc (KHÔNG Được Bỏ qua)
1. **Cấm đẩy vào repo code chính (`pogenz.github.io`):** Script khóa cứng từ chối nếu repo đích trùng `origin` của dự án hoặc chứa `pogenz.github.io`.
2. **Cấm đẩy vào repo Public:** Trước mỗi lệnh `push` lên GitHub, script tự kiểm tra API GitHub không xác thực — nếu repo đang ở chế độ `public` (`HTTP 200` + `private: false`), bắt buộc **DỪNG KHẨN CẤP**.
3. **Không bao giờ in nội dung secret:** Không `cat`/`Get-Content`/`print` nội dung `.env`, `.secrets/*` hay API key ra terminal/chat.
4. **Tự dọn thư mục tạm & bảo vệ backup:** Mọi thao tác clone vault diễn ra trong thư mục tạm của hệ điều hành và tự xóa ngay trong `finally`; file cũ khi bị ghi đè được sao lưu vào `.secrets_backup/` (đã nằm trong `.gitignore`).
