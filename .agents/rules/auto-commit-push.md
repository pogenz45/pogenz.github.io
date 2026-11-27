---
trigger: always_on
description: >-
  Quy chuẩn mặc định tự động git commit và git push lên remote sau mỗi lần
  chỉnh sửa, thêm mới hoặc cập nhật mã nguồn/tài liệu trong workspace AI_video_tiktok.
---

# Quy chuẩn Tự động Commit & Push sau khi Sửa Code (`auto-commit-push`)

> **Phiên bản:** `v1.0` (Cập nhật: `2026-11-27`)  
> **Nguyên tắc bảo toàn (Additive Only):** Rule này hoạt động song song, độc lập và **giữ nguyên 100%** mọi rule cũ đã có trong dự án (`AGENTS.md`, `tiktok-content-rules.md` và các rule toàn cục).

---

## 1. Quy tắc Mặc định (Default Auto Commit & Push)
Sau mỗi lượt hoàn tất chỉnh sửa, thêm mới hoặc cập nhật code/cấu hình/skill/rule hợp lệ trong repository `d:\Project\AI_video_tiktok`:
1. **Kiểm tra trước khi commit:**
   - Chạy kiểm thử/xác minh liên quan (nếu có chỉnh sửa logic code) và kiểm tra `git status` + `git diff --stat`.
2. **Lọc an toàn Secret & File tạm (Bắt buộc):**
   - **TUYỆT ĐỐI KHÔNG** stage hoặc commit file chứa bí mật/token/credential (`.env`, `.secrets/`, `*client_secret*.json`, `*token*.json`, private key, API key).
   - **KHÔNG** commit file cache/tạm sinh tự động (`__pycache__/`, `*.pyc`, `.pytest_cache/`, `.venv/`, thư mục trung gian `_work/` chứa file WAV/clip tạm).
   - Stage có chọn lọc các file mã nguồn, tài liệu, rule, skill và dữ liệu sạch liên quan tới thay đổi vừa thực hiện.
3. **Tự động Commit:**
   - Tạo commit với thông điệp ngắn gọn, rõ mục đích (ví dụ: `feat: ...`, `fix: ...`, `docs: ...`, `chore: ...`).
4. **Tự động Push lên Remote:**
   - Thực hiện `git push origin <current-branch>` (ví dụ `git push origin main`) lên nhánh remote tương ứng ngay sau khi commit thành công.
   - **TUYỆT ĐỐI KHÔNG** dùng `--force` / `--force-with-lease` hoặc ghi đè lịch sử git khi chưa có yêu cầu trực tiếp từ người dùng.
5. **Báo cáo ngắn gọn:**
   - Ghi rõ mã commit hash ngắn, nhánh đã push và danh sách nhóm file đã đẩy lên remote trong phản hồi cho người dùng.

---

## 2. Ngoại lệ (Khi KHÔNG tự động Commit/Push)
- Người dùng yêu cầu rõ ràng không commit/push (ví dụ: *"chưa commit"*, *"không push"*, *"chỉ sửa local để test"*).
- Thay đổi hiện tại chưa hoàn chỉnh, test bắt buộc đang fail, hoặc có lỗi mạng/xác thực/xung đột remote (khi đó dừng bước push và báo rõ nguyên nhân cho người dùng).
