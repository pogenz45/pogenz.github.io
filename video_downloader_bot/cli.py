from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from video_downloader_bot.config import (
    DEFAULT_ARCHIVE_FILE,
    DEFAULT_LINKS_FILE,
    DEFAULT_OUTPUT_DIR,
    find_ffmpeg_dir,
    find_node_path,
)
from video_downloader_bot.downloader import DownloadOptions, download_batch
from video_downloader_bot.parser import collect_links


def _configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def _cmd_doctor(as_json: bool) -> int:
    try:
        import yt_dlp  # type: ignore

        yt_dlp_version = yt_dlp.version.__version__
    except Exception:
        yt_dlp_version = None

    ffmpeg_dir = find_ffmpeg_dir()
    node_path = find_node_path()

    payload = {
        "ok": bool(yt_dlp_version and ffmpeg_dir),
        "python": sys.version.split()[0],
        "python_executable": sys.executable,
        "yt_dlp_version": yt_dlp_version,
        "ffmpeg_dir": str(ffmpeg_dir) if ffmpeg_dir else None,
        "node_runtime": str(node_path) if node_path else None,
        "default_links_file": str(DEFAULT_LINKS_FILE),
        "default_links_exists": DEFAULT_LINKS_FILE.exists(),
        "default_output_dir": str(DEFAULT_OUTPUT_DIR),
        "archive_file": str(DEFAULT_ARCHIVE_FILE),
    }

    if as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print("=== Video Downloader Bot — Doctor ===")
        print(f"Python       : {payload['python']} ({payload['python_executable']})")
        print(f"yt-dlp       : {yt_dlp_version or 'MISSING (cần cài yt-dlp)'}")
        print(f"FFmpeg/Probe : {payload['ffmpeg_dir'] or 'NOT FOUND (chỉ tải được progressive MP4)'}")
        print(f"Node runtime : {payload['node_runtime'] or 'NOT FOUND (YouTube có thể cần Node/Deno)'}")
        print(f"Links file   : {payload['default_links_file']} (exists={payload['default_links_exists']})")
        print(f"Output dir   : {payload['default_output_dir']}")
        print(f"Status       : {'READY' if payload['ok'] else 'INCOMPLETE'}")

    return 0 if payload["ok"] else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="video_downloader_bot",
        description=(
            "Tool CLI tải hàng loạt video YouTube & TikTok (MP4 chất lượng cao nhất, "
            "ưu tiên không watermark cho TikTok) — lưu vào output/downloaded_videos/."
        ),
    )
    parser.add_argument(
        "urls",
        nargs="*",
        help="Danh sách URL trực tiếp, hoặc gõ 'doctor' để kiểm tra môi trường.",
    )
    parser.add_argument(
        "-f",
        "--file",
        type=Path,
        default=None,
        help=f"Đường dẫn file chứa danh sách link (mặc định: {DEFAULT_LINKS_FILE.name} khi không truyền URL).",
    )
    parser.add_argument(
        "-o",
        "--out-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help=f"Thư mục lưu video tải về (mặc định: {DEFAULT_OUTPUT_DIR}).",
    )
    parser.add_argument(
        "--flat",
        action="store_true",
        help="Lưu chung vào 1 thư mục (không tách thư mục con youtube/ và tiktok/).",
    )
    parser.add_argument(
        "--max-height",
        type=int,
        default=None,
        help="Giới hạn độ phân giải tối đa (vd: 1080, 1440, 2160). Mặc định: cao nhất có thể.",
    )
    parser.add_argument(
        "--h264",
        action="store_true",
        help="Ưu tiên codec H.264 (avc1) để mở trực tiếp mượt trên QuickTime / CapCut.",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=1,
        help="Số video tải song song (mặc định: 1; nên để 1–3 để tránh bị TikTok/YouTube giới hạn).",
    )
    parser.add_argument(
        "--retries",
        type=int,
        default=3,
        help="Số lần thử lại nếu lỗi mạng (mặc định: 3).",
    )
    parser.add_argument(
        "--force",
        "--no-archive",
        dest="no_archive",
        action="store_true",
        help="Tải lại cả những video đã có trong lịch sử download_archive.txt.",
    )
    parser.add_argument(
        "--playlist",
        action="store_true",
        help="Cho phép tải toàn bộ playlist khi link có tham số &list=...",
    )
    parser.add_argument(
        "--allow-other",
        action="store_true",
        help="Cho phép tải cả link ngoài YouTube/TikTok mà yt-dlp hỗ trợ.",
    )
    parser.add_argument(
        "--cookies",
        type=Path,
        default=None,
        help="Đường dẫn file cookies.txt (dùng khi video yêu cầu đăng nhập / giới hạn tuổi).",
    )
    parser.add_argument(
        "--cookies-from-browser",
        type=str,
        default=None,
        help="Đọc cookie trực tiếp từ trình duyệt (vd: chrome, safari, edge, firefox).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Chỉ phân tích và hiển thị danh sách link hợp lệ, chưa tải file.",
    )
    parser.add_argument(
        "--json",
        dest="as_json",
        action="store_true",
        help="Xuất kết quả dạng JSON.",
    )
    parser.add_argument(
        "--doctor",
        action="store_true",
        help="Kiểm tra môi trường (Python, yt-dlp, FFmpeg, Node.js).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    parser = build_parser()
    args = parser.parse_args(argv)

    # Support both `--doctor` and positional `doctor`
    if args.doctor or (len(args.urls) == 1 and args.urls[0].lower() == "doctor"):
        return _cmd_doctor(as_json=args.as_json)

    # Allow optional leading `download` subcommand word for familiarity
    direct_urls = list(args.urls)
    if direct_urls and direct_urls[0].lower() == "download":
        direct_urls = direct_urls[1:]

    links_file = args.file
    if not direct_urls and links_file is None:
        if DEFAULT_LINKS_FILE.exists():
            links_file = DEFAULT_LINKS_FILE
        else:
            parser.print_help()
            print(
                f"\nMẹo: Dán link vào {DEFAULT_LINKS_FILE} rồi chạy lại, hoặc truyền link trực tiếp.",
                file=sys.stderr,
            )
            return 2

    try:
        links, rejected = collect_links(
            direct_urls=direct_urls,
            links_file=links_file,
            allow_other_platforms=args.allow_other,
        )
    except FileNotFoundError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 2

    if rejected and not args.as_json:
        print(f"[WARN] Bỏ qua {len(rejected)} dòng/URL không thuộc YouTube/TikTok (dùng --allow-other để tải):")
        for bad in rejected:
            print(f"  - {bad}")

    if not links:
        msg = "Không tìm thấy link YouTube/TikTok hợp lệ nào để tải."
        if args.as_json:
            print(json.dumps({"total": 0, "message": msg, "rejected": rejected}, ensure_ascii=False, indent=2))
        else:
            print(f"[INFO] {msg}")
        return 0

    if args.dry_run:
        payload = {
            "mode": "dry_run",
            "total": len(links),
            "output_dir": str(args.out_dir),
            "links": [
                {"index": i + 1, "platform": item.platform, "url": item.url, "playlist": item.is_playlist_url}
                for i, item in enumerate(links)
            ],
            "rejected": rejected,
        }
        if args.as_json:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            yt_count = sum(1 for x in links if x.platform == "youtube")
            tt_count = sum(1 for x in links if x.platform == "tiktok")
            other_count = len(links) - yt_count - tt_count
            print(f"=== DRY-RUN: {len(links)} link hợp lệ (YouTube={yt_count}, TikTok={tt_count}, Other={other_count}) ===")
            print(f"Thư mục lưu: {args.out_dir}")
            for i, item in enumerate(links, start=1):
                print(f"  {i:>2}. [{item.platform.upper():<7}] {item.url}")
        return 0

    dl_opts = DownloadOptions(
        output_dir=args.out_dir,
        flat=args.flat,
        max_height=args.max_height,
        prefer_h264=args.h264,
        retries=args.retries,
        workers=args.workers,
        use_archive=not args.no_archive,
        allow_playlist=args.playlist,
        cookies_file=args.cookies,
        cookies_from_browser=args.cookies_from_browser,
        quiet=args.as_json,
    )

    summary = download_batch(links, dl_opts)

    if args.as_json:
        print(json.dumps(summary.to_dict(), ensure_ascii=False, indent=2))
    else:
        print("\n=== TỔNG KẾT TẢI VIDEO ===")
        print(
            f"Tổng: {summary.total} | Thành công: {summary.downloaded} | "
            f"Bỏ qua (đã tải): {summary.skipped} | Lỗi: {summary.failed}"
        )
        print(f"Thư mục lưu: {summary.output_dir}")
        if summary.failed_links_file:
            print(f"Danh sách link lỗi (để chạy lại): {summary.failed_links_file}")

    return 0 if summary.failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
