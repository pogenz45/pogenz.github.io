from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from .bot import MitFamilyUploaderBot
from .config import load_config


def _configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="mit_family_uploader_bot",
        description="Bot đăng tự động độc lập 4 bài/ngày cho kênh TikTok @mit.family.vlog (Mít Family).",
    )
    parser.add_argument("--config", type=Path, default=None, help="Đường dẫn file channel.json tùy chọn")
    parser.add_argument("--env-file", type=Path, default=None, help="Đường dẫn file .env cục bộ tùy chọn")
    parser.add_argument("--json", action="store_true", dest="as_json", help="In đầu ra dạng JSON chuẩn")

    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("doctor", help="Kiểm tra kết nối Zernio API, khóa account_id @mit.family.vlog và ffprobe")
    sub.add_parser("queue", help="Quét thư mục inbox/ kiểm tra QA, chống trùng SHA-256 và caption dự kiến")
    sub.add_parser("slot-status", help="Xem tiến độ đăng hôm nay (X/4), khung giờ kế tiếp và tồn kho inbox")

    p_run = sub.add_parser("run-once", help="Đăng 1 bài kế tiếp (mặc định DRY-RUN; thêm --live để đăng thật)")
    p_run.add_argument("--live", action="store_true", help="Đăng thật lên TikTok @mit.family.vlog qua Zernio")
    p_run.add_argument("--file", dest="file_name", default=None, help="Chỉ định đích danh tên file video trong inbox/")
    p_run.add_argument("--privacy-override", default=None, help="Ghi đè quyền riêng tư (vd: SELF_ONLY, PUBLIC_TO_EVERYONE)")
    p_run.add_argument("--schedule-at", default=None, help="Hẹn giờ ISO địa phương (vd: 2026-12-03T18:15:00)")
    p_run.add_argument("--ignore-gap", action="store_true", help="Bỏ qua kiểm tra giãn cách 120 phút (khi test riêng)")
    p_run.add_argument("--force", action="store_true", help="Bỏ qua kiểm tra trùng & trần 4 bài/ngày (chỉ dùng khi cần)")
    p_run.add_argument("--no-move", action="store_true", help="Giữ nguyên file trong inbox/ sau khi đăng")

    p_batch = sub.add_parser("schedule-batch", help="Xếp lịch hàng loạt nhiều video vào 4 khung giờ vàng/ngày trên Zernio")
    p_batch.add_argument("--live", action="store_true", help="Gửi lịch thật lên Zernio (mặc định DRY-RUN)")
    p_batch.add_argument("--max-videos", type=int, default=4, help="Số video tối đa xếp lịch 1 lượt (mặc định 4)")
    p_batch.add_argument("--privacy-override", default=None, help="Ghi đè quyền riêng tư")
    p_batch.add_argument("--no-move", action="store_true", help="Không di chuyển file sang published/")

    p_hist = sub.add_parser("history", help="Xem lịch sử các bài đã đăng lên @mit.family.vlog")
    p_hist.add_argument("--limit", type=int, default=20, help="Số bản ghi gần nhất")

    p_imp = sub.add_parser("import-downloads", help="Nạp nhanh video MP4 mới tải từ Downloads vào inbox/")
    p_imp.add_argument("--source-dir", type=Path, default=None, help="Thư mục nguồn (mặc định ~/Downloads)")
    p_imp.add_argument("--pattern", default="Series_*.mp4", help="Mẫu tên file cần nạp (vd: Series_*.mp4 hoặc *.mp4)")
    p_imp.add_argument("--move", action="store_true", help="Di chuyển thay vì copy")

    p_cap = sub.add_parser("prepare-caption", help="Tạo file sidecar .json đặt caption/hashtag riêng cho 1 video trong inbox/")
    p_cap.add_argument("--file", dest="video_file", required=True, help="Tên file .mp4 trong inbox/")
    p_cap.add_argument("--caption", required=True, help="Câu caption ngắn 3–7 từ mồi tò mò")
    p_cap.add_argument("--hashtags", default="", help="Chuỗi hashtag cách nhau bằng dấu cách (bỏ trống dùng mặc định sạch)")
    p_cap.add_argument("--privacy", default=None, help="Quyền riêng tư riêng cho video này")
    p_cap.add_argument("--cover-ms", type=int, default=None, help="Mốc ảnh bìa TikTok (ms)")

    return parser


def main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    parser = build_parser()
    args = parser.parse_args(argv)

    cfg = load_config(config_path=args.config, env_path=args.env_file)
    bot = MitFamilyUploaderBot(cfg)

    if args.command == "doctor":
        data = bot.doctor()
        if args.as_json:
            print(json.dumps(data, ensure_ascii=False, indent=2))
        else:
            print("=== Mit Family Auto-Publisher Doctor ===")
            print(f"Kênh khóa cứng : {data['username']} ({data['display_name']}) | account_id={data['locked_account_id']}")
            print(f"API key ({data['api_key_env']}): {'OK' if data['api_key_configured'] else 'MISSING'}")
            print(f"Zernio kết nối : {'READY' if data['ready'] else 'NOT READY'} ({data['message']})")
            print(f"ffprobe        : {'OK' if data['ffprobe_ready'] else 'NOT FOUND'}")
            print(f"Inbox folder   : {data['inbox_dir']}")
            print(f"Lịch 4 bài/ngày: {', '.join(data['schedule_slots'])} (daily_limit={data['daily_limit']})")
        return 0 if data["ready"] else 1

    if args.command == "queue":
        entries = bot.scan_inbox()
        rows = [
            {
                "file": e.video_path.name,
                "status": e.status,
                "duration_sec": e.probe.duration_sec,
                "resolution": f"{e.probe.width}x{e.probe.height}" if e.probe.width and e.probe.height else None,
                "size_mb": round(e.probe.size_bytes / (1024 * 1024), 2),
                "caption_source": e.caption_meta.source,
                "caption": e.caption_meta.full_caption,
                "qa_errors": e.probe.qa_errors,
                "qa_warnings": e.probe.qa_warnings,
            }
            for e in entries
        ]
        if args.as_json:
            print(json.dumps({"inbox_dir": str(cfg.inbox_dir), "count": len(rows), "items": rows}, ensure_ascii=False, indent=2))
        else:
            print(f"=== Hàng đợi Inbox @mit.family.vlog ({cfg.inbox_dir}) — {len(rows)} video ===")
            if not rows:
                print("(Trống — hãy thả file .mp4 từ Google Flow 'Daily Life AI Studio (Auto-Gen)' vào thư mục inbox/)")
            for idx, r in enumerate(rows, start=1):
                print(
                    f"{idx:2d}. [{r['status']}] {r['file']} | {r['duration_sec'] or '?'}s | "
                    f"{r['resolution'] or '?'} | {r['size_mb']} MB"
                )
                print(f"    Caption ({r['caption_source']}): {r['caption']}")
                if r["qa_errors"]:
                    print(f"    QA Errors: {'; '.join(r['qa_errors'])}")
        return 0

    if args.command == "slot-status":
        data = bot.slot_status()
        if args.as_json:
            print(json.dumps(data, ensure_ascii=False, indent=2))
        else:
            print("=== Trạng thái Lịch 4 Bài/Ngày — @mit.family.vlog ===")
            print(f"Ngày hôm nay   : {data['date']} | Đã đăng: {data['published_today']}/{data['daily_limit']} (còn {data['remaining_today']} slot)")
            print(f"4 khung giờ    : {', '.join(data['schedule_slots'])} | Slot kế tiếp: {data['next_slot']}")
            print(f"Inbox sẵn sàng : {data['inbox_ready_count']} video (trùng: {data['inbox_duplicate_count']}, lỗi QA: {data['inbox_qa_failed_count']})")
            print(f"Video kế tiếp  : {data['next_video'] or '(chưa có)'}")
            if data["low_stock_warning"]:
                print(f"[Cảnh báo tồn kho] {data['low_stock_warning']}")
        return 0

    if args.command == "run-once":
        res = bot.run_once(
            live=args.live,
            file_name=args.file_name,
            privacy_override=args.privacy_override,
            schedule_at=args.schedule_at,
            ignore_gap=args.ignore_gap,
            force=args.force,
            no_move=args.no_move,
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res.get("action") != "BLOCKED_NOT_READY" else 1

    if args.command == "schedule-batch":
        res = bot.schedule_batch(
            live=args.live,
            max_videos=args.max_videos,
            privacy_override=args.privacy_override,
            no_move=args.no_move,
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    if args.command == "history":
        rows = bot.store.read_history(limit=args.limit)
        print(json.dumps({"count": len(rows), "items": rows}, ensure_ascii=False, indent=2))
        return 0

    if args.command == "import-downloads":
        res = bot.import_downloads(source_dir=args.source_dir, pattern=args.pattern, move=args.move)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    if args.command == "prepare-caption":
        tags = [t for t in args.hashtags.split() if t.strip()] if args.hashtags else None
        out = bot.prepare_caption(
            video_file=args.video_file,
            caption=args.caption,
            hashtags=tags,
            privacy=args.privacy,
            video_cover_timestamp_ms=args.cover_ms,
        )
        print(f"Đã tạo sidecar caption: {out}")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
