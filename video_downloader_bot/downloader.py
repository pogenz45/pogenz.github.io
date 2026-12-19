from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from datetime import datetime
import json
from pathlib import Path
import threading
from typing import Any

from .config import (
    DEFAULT_ARCHIVE_FILE,
    DEFAULT_DATA_DIR,
    DEFAULT_FAILED_FILE,
    DEFAULT_OUTPUT_DIR,
    find_ffmpeg_dir,
    find_node_path,
)
from .parser import ParsedLink

_ARCHIVE_LOCK = threading.Lock()


@dataclass
class DownloadOptions:
    output_dir: Path = DEFAULT_OUTPUT_DIR
    flat: bool = False
    max_height: int | None = None
    prefer_h264: bool = False
    retries: int = 3
    workers: int = 1
    use_archive: bool = True
    archive_file: Path = DEFAULT_ARCHIVE_FILE
    allow_playlist: bool = False
    cookies_file: Path | None = None
    cookies_from_browser: str | None = None
    quiet: bool = False


@dataclass
class DownloadResult:
    url: str
    platform: str
    status: str  # "downloaded" | "skipped" | "failed"
    title: str | None = None
    video_id: str | None = None
    filepath: str | None = None
    resolution: str | None = None
    filesize_bytes: int | None = None
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "url": self.url,
            "platform": self.platform,
            "status": self.status,
            "title": self.title,
            "video_id": self.video_id,
            "filepath": self.filepath,
            "resolution": self.resolution,
            "filesize_bytes": self.filesize_bytes,
            "error": self.error,
        }


@dataclass
class BatchSummary:
    total: int
    downloaded: int
    skipped: int
    failed: int
    output_dir: str
    failed_links_file: str | None = None
    report_file: str | None = None
    results: list[DownloadResult] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "total": self.total,
            "downloaded": self.downloaded,
            "skipped": self.skipped,
            "failed": self.failed,
            "output_dir": self.output_dir,
            "failed_links_file": self.failed_links_file,
            "report_file": self.report_file,
            "results": [r.to_dict() for r in self.results],
        }


def build_format_selector(
    platform: str,
    *,
    max_height: int | None = None,
    prefer_h264: bool = False,
) -> str:
    """Build yt-dlp format selector for highest quality MP4 (+ TikTok no-watermark)."""
    height_filter = f"[height<={max_height}]" if max_height and max_height > 0 else ""

    if platform == "tiktok":
        no_wm = "[format_id!*=?_wm][format_note!*=?watermark]"
        if prefer_h264:
            return (
                f"bv*{no_wm}[vcodec^=avc1]{height_filter}+ba/"
                f"bv*{no_wm}[vcodec^=h264]{height_filter}+ba/"
                f"b{no_wm}[vcodec^=avc1]{height_filter}[ext=mp4]/"
                f"b{no_wm}[vcodec^=h264]{height_filter}[ext=mp4]/"
                f"b{no_wm}{height_filter}[ext=mp4]/"
                f"bv*{no_wm}{height_filter}+ba/"
                f"b{no_wm}{height_filter}/"
                f"b[ext=mp4]/b"
            )
        return (
            f"bv*{no_wm}{height_filter}[ext=mp4]+ba[ext=m4a]/"
            f"b{no_wm}{height_filter}[ext=mp4]/"
            f"bv*{no_wm}{height_filter}+ba/"
            f"b{no_wm}{height_filter}/"
            f"b[ext=mp4]/b"
        )

    # YouTube (and generic fallback)
    if prefer_h264:
        return (
            f"bv*[vcodec^=avc1]{height_filter}+ba[ext=m4a]/"
            f"bv*[vcodec^=avc1]{height_filter}+ba/"
            f"bv*[ext=mp4]{height_filter}+ba[ext=m4a]/"
            f"b[ext=mp4]{height_filter}/"
            f"bv*{height_filter}+ba/b{height_filter}/b"
        )
    return (
        f"bv*[ext=mp4]{height_filter}+ba[ext=m4a]/"
        f"bv*{height_filter}+ba/"
        f"b[ext=mp4]{height_filter}/"
        f"b{height_filter}/b"
    )


def _load_archive_ids(archive_file: Path) -> set[str]:
    if not archive_file.exists():
        return set()
    entries: set[str] = set()
    for line in archive_file.read_text(encoding="utf-8", errors="ignore").splitlines():
        token = line.strip()
        if token:
            entries.add(token)
    return entries


def _append_archive_id(archive_file: Path, entry: str) -> None:
    archive_file.parent.mkdir(parents=True, exist_ok=True)
    with _ARCHIVE_LOCK:
        existing = _load_archive_ids(archive_file)
        if entry not in existing:
            with archive_file.open("a", encoding="utf-8") as fh:
                fh.write(f"{entry}\n")


def _build_ydl_opts(
    link: ParsedLink,
    opts: DownloadOptions,
    *,
    target_dir: Path,
    ffmpeg_dir: Path | None,
    node_path: Path | None,
    recorded_files: list[str],
    use_native_archive: bool,
) -> dict[str, Any]:
    outtmpl = str(
        target_dir / "%(uploader,channel,creator|unknown).40B_%(id)s_%(title).60B.%(ext)s"
    )

    def _postprocessor_hook(d: dict[str, Any]) -> None:
        if d.get("status") == "finished":
            fp = d.get("info_dict", {}).get("filepath")
            if fp:
                recorded_files.append(str(fp))

    def _progress_hook(d: dict[str, Any]) -> None:
        if d.get("status") == "finished":
            fn = d.get("filename")
            if fn:
                recorded_files.append(str(fn))

    ydl_opts: dict[str, Any] = {
        "format": build_format_selector(
            link.platform,
            max_height=opts.max_height,
            prefer_h264=opts.prefer_h264,
        ),
        "outtmpl": outtmpl,
        "merge_output_format": "mp4",
        "remux_video": "mp4",
        "windowsfilenames": True,
        "restrictfilenames": False,
        "trim_file_name": 160,
        "retries": max(1, opts.retries),
        "fragment_retries": max(1, opts.retries),
        "file_access_retries": 3,
        "concurrent_fragment_downloads": 4,
        "noplaylist": not (opts.allow_playlist or link.is_playlist_url),
        "ignoreerrors": False,
        "no_warnings": opts.quiet,
        "quiet": opts.quiet,
        "noprogress": opts.quiet or opts.workers > 1,
        "progress_hooks": [_progress_hook],
        "postprocessor_hooks": [_postprocessor_hook],
    }

    if ffmpeg_dir is not None:
        ydl_opts["ffmpeg_location"] = str(ffmpeg_dir)

    if node_path is not None:
        ydl_opts["js_runtimes"] = {
            "deno": {"path": None},
            "node": {"path": str(node_path)},
        }

    if opts.use_archive and use_native_archive:
        opts.archive_file.parent.mkdir(parents=True, exist_ok=True)
        ydl_opts["download_archive"] = str(opts.archive_file)

    if opts.cookies_file is not None:
        ydl_opts["cookiefile"] = str(opts.cookies_file)
    elif opts.cookies_from_browser:
        ydl_opts["cookiesfrombrowser"] = (opts.cookies_from_browser,)

    return ydl_opts


def _extract_final_filepath(info: dict[str, Any], recorded_files: list[str]) -> str | None:
    requested = info.get("requested_downloads") or []
    for item in reversed(requested):
        fp = item.get("filepath") or item.get("_filename")
        if fp and Path(fp).exists():
            return str(fp)

    for fp in reversed(recorded_files):
        p = Path(fp)
        if p.exists():
            return str(p)
        mp4_sibling = p.with_suffix(".mp4")
        if mp4_sibling.exists():
            return str(mp4_sibling)

    fp = info.get("_filename")
    if fp and Path(fp).exists():
        return str(fp)
    return None


def _format_resolution(info: dict[str, Any]) -> str | None:
    width = info.get("width")
    height = info.get("height")
    if width and height:
        return f"{width}x{height}"
    if height:
        return f"{height}p"
    return info.get("resolution")


def download_single(
    link: ParsedLink,
    opts: DownloadOptions,
    *,
    ffmpeg_dir: Path | None = None,
    node_path: Path | None = None,
) -> DownloadResult:
    """Download a single YouTube or TikTok URL using yt-dlp."""
    try:
        import yt_dlp  # type: ignore
    except ImportError as exc:
        return DownloadResult(
            url=link.url,
            platform=link.platform,
            status="failed",
            error=f"Chưa cài yt-dlp: {exc}",
        )

    target_dir = opts.output_dir if opts.flat else (opts.output_dir / link.platform)
    target_dir.mkdir(parents=True, exist_ok=True)

    recorded_files: list[str] = []
    use_native_archive = opts.workers <= 1

    ydl_opts = _build_ydl_opts(
        link,
        opts,
        target_dir=target_dir,
        ffmpeg_dir=ffmpeg_dir,
        node_path=node_path,
        recorded_files=recorded_files,
        use_native_archive=use_native_archive,
    )

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            if opts.use_archive and not use_native_archive:
                # Thread-safe archive check before downloading (single extract, no double webpage fetch)
                probe = ydl.extract_info(link.url, download=False)
                if probe is None:
                    return DownloadResult(
                        url=link.url,
                        platform=link.platform,
                        status="skipped",
                    )
                if not probe.get("entries"):
                    archive_key = f"{str(probe.get('extractor_key', '')).lower()} {probe.get('id', '')}".strip()
                    with _ARCHIVE_LOCK:
                        archived = _load_archive_ids(opts.archive_file)
                    if archive_key and archive_key in archived:
                        return DownloadResult(
                            url=link.url,
                            platform=link.platform,
                            status="skipped",
                            title=probe.get("title"),
                            video_id=probe.get("id"),
                        )
                info = ydl.process_ie_result(probe, download=True)
            else:
                info = ydl.extract_info(link.url, download=True)

        if info is None:
            return DownloadResult(
                url=link.url,
                platform=link.platform,
                status="skipped",
            )

        # Playlist case
        if "entries" in info and isinstance(info["entries"], list):
            entries = [e for e in info["entries"] if e is not None]
            if not entries:
                return DownloadResult(
                    url=link.url,
                    platform=link.platform,
                    status="skipped",
                    title=info.get("title"),
                )
            first_entry = entries[0]
            return DownloadResult(
                url=link.url,
                platform=link.platform,
                status="downloaded" if recorded_files else "skipped",
                title=f"{info.get('title') or 'Playlist'} ({len(entries)} video)",
                video_id=info.get("id") or first_entry.get("id"),
                filepath=str(target_dir),
            )

        if not recorded_files and opts.use_archive and use_native_archive:
            return DownloadResult(
                url=link.url,
                platform=link.platform,
                status="skipped",
                title=info.get("title"),
                video_id=info.get("id"),
                resolution=_format_resolution(info),
            )

        final_path = _extract_final_filepath(info, recorded_files)
        filesize = Path(final_path).stat().st_size if final_path and Path(final_path).exists() else None

        if opts.use_archive and not use_native_archive:
            archive_key = f"{str(info.get('extractor_key', '')).lower()} {info.get('id', '')}".strip()
            if archive_key:
                _append_archive_id(opts.archive_file, archive_key)

        return DownloadResult(
            url=link.url,
            platform=link.platform,
            status="downloaded",
            title=info.get("title"),
            video_id=info.get("id"),
            filepath=final_path,
            resolution=_format_resolution(info),
            filesize_bytes=filesize,
        )
    except Exception as exc:
        msg = str(exc).strip().splitlines()[0] if str(exc).strip() else repr(exc)
        return DownloadResult(
            url=link.url,
            platform=link.platform,
            status="failed",
            error=msg,
        )


def download_batch(links: list[ParsedLink], opts: DownloadOptions) -> BatchSummary:
    """Download a batch of parsed YouTube/TikTok links and save a summary report."""
    ffmpeg_dir = find_ffmpeg_dir()
    node_path = find_node_path()
    opts.output_dir.mkdir(parents=True, exist_ok=True)
    DEFAULT_DATA_DIR.mkdir(parents=True, exist_ok=True)

    results_by_idx: dict[int, DownloadResult] = {}
    workers = max(1, min(opts.workers, len(links) or 1))

    if workers == 1:
        for idx, link in enumerate(links):
            if not opts.quiet:
                print(f"\n[{idx + 1}/{len(links)}] ({link.platform.upper()}) {link.url}")
            res = download_single(link, opts, ffmpeg_dir=ffmpeg_dir, node_path=node_path)
            results_by_idx[idx] = res
            if not opts.quiet:
                _print_result_line(idx + 1, len(links), res)
    else:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            future_map = {
                pool.submit(
                    download_single,
                    link,
                    opts,
                    ffmpeg_dir=ffmpeg_dir,
                    node_path=node_path,
                ): idx
                for idx, link in enumerate(links)
            }
            for fut in as_completed(future_map):
                idx = future_map[fut]
                res = fut.result()
                results_by_idx[idx] = res
                if not opts.quiet:
                    _print_result_line(idx + 1, len(links), res)

    ordered = [results_by_idx[i] for i in range(len(links))]
    downloaded = sum(1 for r in ordered if r.status == "downloaded")
    skipped = sum(1 for r in ordered if r.status == "skipped")
    failed_items = [r for r in ordered if r.status == "failed"]

    failed_file_path: str | None = None
    if failed_items:
        DEFAULT_FAILED_FILE.write_text(
            "\n".join(r.url for r in failed_items) + "\n",
            encoding="utf-8",
        )
        failed_file_path = str(DEFAULT_FAILED_FILE)
    elif DEFAULT_FAILED_FILE.exists():
        DEFAULT_FAILED_FILE.unlink()

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = DEFAULT_DATA_DIR / f"last_batch_report_{stamp}.json"
    summary = BatchSummary(
        total=len(ordered),
        downloaded=downloaded,
        skipped=skipped,
        failed=len(failed_items),
        output_dir=str(opts.output_dir),
        failed_links_file=failed_file_path,
        report_file=str(report_path),
        results=ordered,
    )
    report_path.write_text(
        json.dumps(summary.to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return summary


def _print_result_line(index: int, total: int, res: DownloadResult) -> None:
    if res.status == "downloaded":
        size_mb = f"{res.filesize_bytes / (1024 * 1024):.1f} MB" if res.filesize_bytes else "?"
        res_label = res.resolution or "?"
        print(f"  [OK     ] ({index}/{total}) {res.title or res.video_id} | {res_label} | {size_mb}")
        if res.filepath:
            print(f"            -> {res.filepath}")
    elif res.status == "skipped":
        print(f"  [SKIPPED] ({index}/{total}) Đã tải trước đó: {res.title or res.url}")
    else:
        print(f"  [FAILED ] ({index}/{total}) {res.url}")
        print(f"            Lý do: {res.error}")
