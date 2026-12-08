---
trigger: always_on
description: >-
  Quy chuẩn mặc định tự động git commit và git push lên remote sau mỗi lần
  chỉnh sửa, thêm mới hoặc cập nhật mã nguồn/tài liệu trong workspace AI_video_tiktok.
---

# Quy chuẩn Tự động Commit & Push sau khi Sửa Code (`auto-commit-push`)

> **Phiên bản:** `v1.1` (Cập nhật: `2026-12-08` — bổ sung mục 3 về tự động upload video đã gen trong `output/` theo chỉ thị chủ kênh, bảo toàn 100% quy tắc `v1.0`)  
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

---

## 3. Quy chuẩn Tự động Upload Video Đã Gen (`output/`, bổ sung `2026-12-08`)
Theo chỉ thị trực tiếp của chủ kênh (`2026-12-08`: *"tất cả các video đã gen cứ upload hết lên git"*):
1. **Phạm vi tự động upload:**
   - Toàn bộ video thành phẩm (`*.mp4`) và tài sản đi kèm sạch trong `output/` (ảnh bìa `cover*.png`, thumbnail, keyframe, `qa_*.png`, `script.md`, `project.json`, `rubric.json`, `publish_manifest.json`, `publishing_kit.md`, `model_a_prompts.md`) có dung lượng **`< 100 MB`/tệp** được phép và mặc định commit + push lên remote (`origin/<current-branch>`).
2. **Vẫn bắt buộc loại trừ tuyệt đối:**
   - Thư mục trung gian `_work/`, thư mục `logs/`, các tệp tạm/runtime (`*.log`, `*.lock`, `latest_scan_report.json`), bộ nhớ đệm (`__pycache__/`, `.venv/`) và **mọi tệp bí mật/token/credential** (`.env`, `.secrets/`, `*client_secret*.json`, `*token*.json`, `publisher/config/channels.json`).
3. **Chia đợt an toàn & giới hạn dung lượng GitHub:**
   - Nếu tổng dung lượng video cần đẩy vượt `400 MB`, bắt buộc chia thành nhiều commit + push tuần tự mỗi đợt **`<= 400 MB`** (dùng `git -c http.postBuffer=524288000 push origin <branch>`) để tránh chạm trần pack `2 GB`/lần push hoặc đứt kết nối HTTPS.
   - Nếu có tệp **`>= 100 MB`** (trần cứng của GitHub), không đưa vào push Git thường mà báo ngay cho chủ kênh để nén dưới `100 MB` hoặc chuyển sang Git LFS / lưu trữ ngoài.
   - Theo dõi tổng dung lượng repo (GitHub khuyến nghị dưới `~5 GB` cho repo tiêu chuẩn) và chủ động nhắc chủ kênh khi tiến gần ngưỡng này.
