from __future__ import annotations

import json
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Literal

import typer
from rich.console import Console
from rich.json import JSON
from rich.table import Table

from uploader_bot.config import (
    DEFAULT_DAILY_CAPS,
    DEFAULT_MIN_GAP_MINUTES,
    DEFAULT_MIN_RUBRIC_SCORE,
    DEFAULT_TIKTOK2_DELAY_MINUTES,
    DEFAULT_TIMEZONE,
    DEFAULT_WATCH_DIR,
    DEFAULT_WATCH_DIRS,
    UPLOAD_HISTORY_FILE,
    UPLOAD_STATE_FILE,
    ensure_publisher_on_path,
)
from uploader_bot.health import check_all_channels
from uploader_bot.queue_manager import UploadStateStore, scan_upload_queue
from uploader_bot.schemas import QueueItem, QueueItemStatus
from uploader_bot.scheduler import ScheduleMode, SmartSchedulePlanner

ensure_publisher_on_path()

from src.adapters.base import to_aware_datetime  # noqa: E402
from src.config import AppSettings, load_channels, load_settings  # noqa: E402
from src.db import JobDatabase  # noqa: E402
from src.models import (  # noqa: E402
    ChannelConfig,
    ChannelOverride,
    JobStatus,
    Platform,
    PublishRequest,
    PublishResult,
)
from src.orchestrator import HybridOrchestrator  # noqa: E402


app = typer.Typer(
    help="Bot chuyên tự động kiểm duyệt hàng đợi video từ emulator_bot và đẩy lên YouTube + TikTok"
)
console = Console()


def _privacy_for_platform(platform: Platform, override: str | None) -> str | None:
    if not override:
        return None
    val = override.strip().lower()
    if val in ("private", "self_only"):
        return "private" if platform == Platform.YOUTUBE else "SELF_ONLY"
    if val in ("public", "public_to_everyone"):
        return "public" if platform == Platform.YOUTUBE else "PUBLIC_TO_EVERYONE"
    if val == "unlisted":
        return "unlisted" if platform == Platform.YOUTUBE else "SELF_ONLY"
    return override


def execute_upload_batch(
    *,
    watch_dir: Path | list[Path] | tuple[Path, ...],
    settings: AppSettings,
    channels: list[ChannelConfig],
    state_store: UploadStateStore,
    db: JobDatabase,
    orchestrator: HybridOrchestrator | None = None,
    slug: str | None = None,
    only_channels: list[str] | None = None,
    schedule_mode: ScheduleMode = "smart",
    privacy_override: str | None = None,
    max_videos: int = 1,
    min_rubric_score: int = DEFAULT_MIN_RUBRIC_SCORE,
    min_gap_minutes: int = DEFAULT_MIN_GAP_MINUTES,
    tiktok2_delay_minutes: int = DEFAULT_TIKTOK2_DELAY_MINUTES,
    skip_unready_channels: bool = True,
    live: bool = False,
    force: bool = False,
    probe_media: bool = True,
    now_dt: datetime | None = None,
) -> list[dict[str, Any]]:
    """
    Chạy 1 lượt xử lý hàng đợi:
    1. Quét video trong `watch_dir` + QA Gate (`rubric >= min_rubric_score` + file MP4).
    2. (Nếu live) kiểm tra sức khỏe kênh thực tế; lọc bỏ kênh chưa sẵn sàng nếu `skip_unready_channels=True`.
    3. Kiểm tra trần đăng an toàn hằng ngày cho từng kênh.
    4. Dùng SmartSchedulePlanner để tránh giờ quá khứ / tránh trùng slot giữa các video.
    5. Gọi HybridOrchestrator (dry-run mặc định; chỉ gọi API thật khi `live=True`).
    """
    queue = scan_upload_queue(
        watch_dir,
        channels,
        state_store=state_store,
        publisher_db=db,
        min_rubric_score=min_rubric_score,
        probe_media=probe_media,
    )

    if slug:
        candidates = [q for q in queue if q.slug == slug]
        if not candidates:
            raise FileNotFoundError(f"Không tìm thấy thư mục video slug='{slug}' trong {watch_dir}")
    else:
        candidates = [
            q
            for q in queue
            if q.status in (QueueItemStatus.READY, QueueItemStatus.PARTIAL)
            or (force and q.status == QueueItemStatus.PUBLISHED)
        ]

    # Sắp xếp ưu tiên video cũ nhất (FIFO) hoặc theo điểm rubric cao nhất để đăng gọn gàng
    candidates.sort(key=lambda x: (-(x.rubric_score or 0), x.modified_at))
    selected = candidates[: max(1, max_videos)] if max_videos > 0 else candidates

    if not selected:
        return []

    channel_map = {ch.key: ch for ch in channels if ch.enabled}
    unready_reasons: dict[str, str] = {}
    if live:
        health_list = check_all_channels(channels, settings)
        for h in health_list:
            if h.enabled and not h.ready:
                unready_reasons[h.channel_key] = f"[{h.status_code}] {h.detail}"

    tz_name = settings.default_timezone or DEFAULT_TIMEZONE
    planner = SmartSchedulePlanner(
        timezone_name=tz_name,
        min_gap_minutes=min_gap_minutes,
        tiktok2_delay_minutes=tiktok2_delay_minutes,
        now_dt=now_dt,
        existing_reservations=state_store.get_reserved_slots(tz_name),
    )
    orch = orchestrator or HybridOrchestrator(settings, channels, db)

    aware_now = (
        to_aware_datetime(now_dt, settings.default_timezone or DEFAULT_TIMEZONE)
        if now_dt is not None
        else to_aware_datetime(datetime.now(), settings.default_timezone or DEFAULT_TIMEZONE)
    )
    today_prefix = aware_now.strftime("%Y-%m-%d")

    batch_reports: list[dict[str, Any]] = []

    for item in selected:
        if item.status == QueueItemStatus.BLOCKED_QA:
            batch_reports.append(
                {
                    "slug": item.slug,
                    "title": item.title,
                    "skipped_reason": "; ".join(item.qa_issues) or "Không đạt chuẩn QA",
                    "results": [],
                }
            )
            continue

        raw_manifest = json.loads(item.manifest_path.read_text(encoding="utf-8"))
        # Chọn kênh đích cho video này
        if only_channels:
            desired_channels = [k for k in only_channels if k in channel_map]
        elif force:
            desired_channels = list(item.target_channels)
        else:
            desired_channels = list(item.pending_channels)

        skipped_channel_notes: dict[str, str] = {}
        active_targets: list[str] = []
        for ch_key in desired_channels:
            ch_cfg = channel_map[ch_key]
            # Kiểm tra health khi chạy live
            if live and ch_key in unready_reasons:
                if skip_unready_channels:
                    skipped_channel_notes[ch_key] = f"Bỏ qua do chưa sẵn sàng: {unready_reasons[ch_key]}"
                    continue
                raise RuntimeError(f"Kênh '{ch_key}' chưa sẵn sàng: {unready_reasons[ch_key]}")

            # Kiểm tra trần đăng an toàn hằng ngày
            cap = DEFAULT_DAILY_CAPS.get(ch_cfg.platform.value, 5)
            done_today = state_store.count_published_today(ch_key, today_prefix)
            if live and not force and done_today >= cap:
                skipped_channel_notes[ch_key] = (
                    f"Đạt trần an toàn ngày ({done_today}/{cap} bài cho {ch_key}). Truyền --force để bỏ qua."
                )
                continue
            active_targets.append(ch_key)

        if not active_targets:
            batch_reports.append(
                {
                    "slug": item.slug,
                    "title": item.title,
                    "skipped_reason": "Không còn kênh hợp lệ để đăng",
                    "skipped_channels": skipped_channel_notes,
                    "results": [],
                }
            )
            continue

        raw_overrides: dict[str, Any] = raw_manifest.get("channel_overrides") or {}
        manifest_ov_sched = {
            k: str(v["scheduled_at"])
            for k, v in raw_overrides.items()
            if isinstance(v, dict) and v.get("scheduled_at")
        }

        slot_plan = planner.allocate_for_video(
            channels=active_targets,
            mode=schedule_mode,
            manifest_scheduled_at=raw_manifest.get("scheduled_at"),
            manifest_overrides_schedule=manifest_ov_sched,
        )

        # Dựng PublishRequest hoàn chỉnh dựa trên manifest gốc + lịch mới + privacy override
        merged_overrides: dict[str, ChannelOverride] = {}
        for ch_key in active_targets:
            ch_cfg = channel_map[ch_key]
            base_ov = dict(raw_overrides.get(ch_key, {})) if isinstance(raw_overrides.get(ch_key), dict) else {}
            chosen_dt, _ = slot_plan[ch_key]
            base_ov["scheduled_at"] = chosen_dt.replace(tzinfo=None) if chosen_dt is not None else None
            priv = _privacy_for_platform(ch_cfg.platform, privacy_override)
            if priv is not None:
                base_ov["privacy"] = priv
            merged_overrides[ch_key] = ChannelOverride.model_validate(base_ov)

        raw_thumb = raw_manifest.get("thumbnail_path")
        thumb_path = Path(raw_thumb) if raw_thumb and Path(raw_thumb).exists() else None
        raw_cover_ts = raw_manifest.get("video_cover_timestamp_ms")
        cover_ts = int(raw_cover_ts) if raw_cover_ts is not None else None

        # Đặt scheduled_at ở mức request bằng None để mỗi kênh lấy chính xác từ channel_overrides (kể cả mode='now')
        req = PublishRequest(
            video_path=item.video_path,
            public_video_url=raw_manifest.get("public_video_url"),
            title=str(raw_manifest.get("title") or item.title),
            description=str(raw_manifest.get("description") or ""),
            caption=raw_manifest.get("caption"),
            hashtags=list(raw_manifest.get("hashtags") or []),
            tags=list(raw_manifest.get("tags") or []),
            thumbnail_path=thumb_path,
            video_cover_timestamp_ms=cover_ts,
            scheduled_at=None,
            timezone=str(raw_manifest.get("timezone") or settings.default_timezone or DEFAULT_TIMEZONE),
            is_ai_generated=bool(raw_manifest.get("is_ai_generated", True)),
            target_channels=active_targets,
            channel_overrides=merged_overrides,
            normalize_video=bool(raw_manifest.get("normalize_video", False)),
            dry_run=not live,
            force=force,
        )

        results: list[PublishResult] = orch.run(req)
        for res in results:
            state_store.record_result(
                slug=item.slug,
                video_sha256=item.video_sha256 or "",
                video_path=item.video_path,
                result=res,
                dry_run=not live,
            )

        batch_reports.append(
            {
                "slug": item.slug,
                "title": item.title,
                "rubric_score": item.rubric_score,
                "schedule_plan": {
                    k: {"scheduled_at": dt.isoformat() if dt else "NOW", "reason": reason}
                    for k, (dt, reason) in slot_plan.items()
                },
                "skipped_channels": skipped_channel_notes,
                "results": [r.model_dump(mode="json") for r in results],
            }
        )

    return batch_reports


def _load_runtime(config_path: Path | None = None) -> tuple[AppSettings, list[ChannelConfig], JobDatabase, UploadStateStore]:
    settings = load_settings()
    cfg = config_path or settings.channels_config_path
    channels = load_channels(cfg)
    db = JobDatabase(settings.database_path)
    state_store = UploadStateStore(UPLOAD_STATE_FILE, UPLOAD_HISTORY_FILE)
    return settings, channels, db, state_store


@app.command()
def doctor(
    config: Path | None = typer.Option(None, "--config", help="Đường dẫn publisher channels.json"),
) -> None:
    """Kiểm tra sức khỏe kết nối thực tế của YouTube Official API và TikTok (Zernio / Upload-Post)."""
    settings, channels, _, _ = _load_runtime(config)
    checks = check_all_channels(channels, settings)

    table = Table(title="Uploader Bot — Channel Health Check")
    table.add_column("Channel", style="cyan")
    table.add_column("Platform")
    table.add_column("Provider")
    table.add_column("Ready", style="bold")
    table.add_column("Status")
    table.add_column("Detail")

    for c in checks:
        ready_text = "[green]YES[/green]" if c.ready else ("[dim]OFF[/dim]" if not c.enabled else "[red]NO[/red]")
        table.add_row(c.channel_key, c.platform, c.provider, ready_text, c.status_code, c.detail)

    console.print(table)


@app.command()
def queue(
    watch_dir: Path | None = typer.Option(
        None,
        "--watch-dir",
        help="Thư mục output cụ thể (bỏ trống = tự quét cả output/emulator_news và output/custom_videos)",
    ),
    min_rubric: int = typer.Option(DEFAULT_MIN_RUBRIC_SCORE, "--min-rubric", help="Ngưỡng điểm Rubric tối thiểu"),
    no_probe: bool = typer.Option(False, "--no-probe", help="Bỏ qua kiểm tra ffprobe để quét nhanh hơn"),
    config: Path | None = typer.Option(None, "--config", help="Đường dẫn publisher channels.json"),
) -> None:
    """Hiển thị hàng đợi video do emulator_bot và custom_video_bot tạo ra, điểm QA và trạng thái đăng."""
    _, channels, db, state_store = _load_runtime(config)
    target_dirs: Path | tuple[Path, ...] = watch_dir if watch_dir is not None else DEFAULT_WATCH_DIRS
    items = scan_upload_queue(
        target_dirs,
        channels,
        state_store=state_store,
        publisher_db=db,
        min_rubric_score=min_rubric,
        probe_media=not no_probe,
    )

    display_dir = str(watch_dir) if watch_dir is not None else "output/{emulator_news,custom_videos}"
    if not items:
        console.print(f"[yellow]Không tìm thấy video nào trong {display_dir}.[/yellow]")
        return

    table = Table(title=f"Upload Queue ({display_dir})")
    table.add_column("Slug", style="cyan")
    table.add_column("Status", style="bold")
    table.add_column("Rubric")
    table.add_column("Media")
    table.add_column("Published")
    table.add_column("Pending")
    table.add_column("Manifest Schedule")

    for it in items:
        media_str = f"{it.video_resolution or '?'} / {it.video_duration_s or '?'}s"
        rubric_str = f"{it.rubric_score}/100" if it.rubric_score is not None else "N/A"
        table.add_row(
            it.slug,
            it.status.value,
            rubric_str,
            media_str,
            ", ".join(it.published_channels) or "-",
            ", ".join(it.pending_channels) or "-",
            it.manifest_scheduled_at or "NOW",
        )

    console.print(table)
    for it in items:
        if it.qa_issues:
            console.print(f"[yellow]Lưu ý QA ({it.slug}):[/yellow] " + " | ".join(it.qa_issues))


@app.command("run-once")
def run_once(
    watch_dir: Path | None = typer.Option(
        None,
        "--watch-dir",
        help="Thư mục output cụ thể (bỏ trống = quét cả output/emulator_news và output/custom_videos)",
    ),
    slug: str | None = typer.Option(None, "--slug", help="Chỉ xử lý đúng 1 thư mục video cụ thể"),
    channels_opt: str | None = typer.Option(None, "--channels", help="Chỉ định kênh đích, vd: yt_main,tiktok_1"),
    schedule_mode: Literal["smart", "manifest", "now"] = typer.Option(
        "smart",
        "--schedule-mode",
        help="smart (xếp khung giờ vàng VN) | manifest (giữ giờ manifest nếu còn tương lai) | now (đăng ngay)",
    ),
    privacy_override: str | None = typer.Option(
        None,
        "--privacy-override",
        help="Ghi đè quyền riêng tư: private (YouTube private / TikTok SELF_ONLY) hoặc public",
    ),
    max_videos: int = typer.Option(1, "--max-videos", help="Số video tối đa xử lý mỗi lượt (0 = tất cả)"),
    min_rubric: int = typer.Option(DEFAULT_MIN_RUBRIC_SCORE, "--min-rubric", help="Ngưỡng điểm Rubric tối thiểu"),
    min_gap_min: int = typer.Option(DEFAULT_MIN_GAP_MINUTES, "--min-gap-min", help="Giãn cách tối thiểu giữa 2 bài (phút)"),
    live: bool = typer.Option(False, "--live", help="Bật đăng thật lên API (mặc định tắt = DRY-RUN an toàn)"),
    strict_health: bool = typer.Option(
        False,
        "--strict-health",
        help="Nếu bật, dừng toàn bộ nếu có bất kỳ kênh đích nào chưa sẵn sàng (mặc định bỏ qua kênh lỗi và đăng kênh OK)",
    ),
    force: bool = typer.Option(False, "--force", help="Bỏ qua kiểm tra chống trùng và trần đăng ngày"),
    show_payload: bool = typer.Option(False, "--show-payload", help="In chi tiết JSON payload mô phỏng khi dry-run"),
    config: Path | None = typer.Option(None, "--config", help="Đường dẫn publisher channels.json"),
) -> None:
    """Quét hàng đợi và đăng (hoặc dry-run) các video mới lên YouTube & TikTok."""
    settings, channels, db, state_store = _load_runtime(config)
    only_channels = [x.strip() for x in channels_opt.split(",") if x.strip()] if channels_opt else None

    mode_banner = "[bold red]LIVE MODE (ĐĂNG THẬT)[/bold red]" if live else "[bold green]DRY-RUN MODE (AN TOÀN — KHÔNG GỌI API THẬT)[/bold green]"
    console.print(f"Chế độ thực thi: {mode_banner} | Schedule: [cyan]{schedule_mode}[/cyan]")

    target_dirs: Path | tuple[Path, ...] = watch_dir if watch_dir is not None else DEFAULT_WATCH_DIRS
    reports = execute_upload_batch(
        watch_dir=target_dirs,
        settings=settings,
        channels=channels,
        state_store=state_store,
        db=db,
        slug=slug,
        only_channels=only_channels,
        schedule_mode=schedule_mode,
        privacy_override=privacy_override,
        max_videos=max_videos,
        min_rubric_score=min_rubric,
        min_gap_minutes=min_gap_min,
        skip_unready_channels=not strict_health,
        live=live,
        force=force,
    )

    if not reports:
        console.print("[yellow]Không có video mới đủ chuẩn cần đăng trong hàng đợi.[/yellow]")
        return

    for rep in reports:
        console.print(f"\n[bold cyan]=== {rep['slug']} ===[/bold cyan] ({rep.get('title', '')})")
        if rep.get("skipped_reason"):
            console.print(f"[yellow]Bỏ qua:[/yellow] {rep['skipped_reason']}")
        for ch_k, note in (rep.get("skipped_channels") or {}).items():
            console.print(f"[yellow] - Kênh {ch_k}:[/yellow] {note}")

        plan = rep.get("schedule_plan") or {}
        if plan:
            for ch_k, pinfo in plan.items():
                console.print(f"   Lịch [magenta]{ch_k}[/magenta]: {pinfo['scheduled_at']} ({pinfo['reason']})")

        results = rep.get("results") or []
        if results:
            tbl = Table()
            tbl.add_column("Channel", style="cyan")
            tbl.add_column("Provider")
            tbl.add_column("Status", style="bold")
            tbl.add_column("Scheduled For")
            tbl.add_column("Post ID / URL")
            tbl.add_column("Message")
            for r in results:
                tbl.add_row(
                    str(r["channel_key"]),
                    str(r["provider"]),
                    str(r["status"]),
                    str(r.get("scheduled_for") or "NOW"),
                    str(r.get("remote_url") or r.get("remote_post_id") or "-"),
                    str(r.get("message") or ""),
                )
            console.print(tbl)

            if show_payload and not live:
                for r in results:
                    console.print(f"[dim]Payload {r['channel_key']}:[/dim]")
                    console.print(JSON.from_data(r.get("raw_response") or {}))

    if live:
        console.print(
            "\n[bold green]Checklist Seeding 24h ([R-09]):[/bold green] "
            "Thả tim + phản hồi các bình luận hỏi chip/driver/tên game trong 24h đầu, "
            "và gom câu hỏi lặp lại nhiều like nhất thành chủ đề video kế tiếp!"
        )


@app.command()
def watch(
    watch_dir: Path | None = typer.Option(
        None,
        "--watch-dir",
        help="Thư mục output cần giám sát (bỏ trống = cả output/emulator_news và output/custom_videos)",
    ),
    interval: int = typer.Option(300, "--interval", help="Chu kỳ quét lại (giây), mặc định 300s (5 phút)"),
    schedule_mode: Literal["smart", "manifest", "now"] = typer.Option("smart", "--schedule-mode"),
    privacy_override: str | None = typer.Option(None, "--privacy-override"),
    max_per_cycle: int = typer.Option(1, "--max-per-cycle", help="Số video tối đa xử lý mỗi chu kỳ"),
    live: bool = typer.Option(False, "--live", help="Bật đăng thật (mặc định DRY-RUN)"),
    cycles: int = typer.Option(0, "--cycles", help="Số vòng lặp tối đa (0 = chạy vô hạn tới khi Ctrl+C)"),
    config: Path | None = typer.Option(None, "--config", help="Đường dẫn publisher channels.json"),
) -> None:
    """Chế độ bot giám sát liên tục: tự phát hiện video mới từ emulator_bot & custom_video_bot và xếp lịch đăng."""
    settings, channels, db, state_store = _load_runtime(config)
    target_dirs: Path | tuple[Path, ...] = watch_dir if watch_dir is not None else DEFAULT_WATCH_DIRS
    display_dir = str(watch_dir) if watch_dir is not None else "output/{emulator_news,custom_videos}"
    console.print(
        f"[bold cyan]Bot Watch Mode started[/bold cyan] | dir={display_dir} | interval={interval}s | live={live}"
    )
    loop_count = 0
    try:
        while True:
            loop_count += 1
            now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            console.print(f"\n[dim][{now_str}] Quét vòng #{loop_count}...[/dim]")
            reports = execute_upload_batch(
                watch_dir=target_dirs,
                settings=settings,
                channels=channels,
                state_store=state_store,
                db=db,
                schedule_mode=schedule_mode,
                privacy_override=privacy_override,
                max_videos=max_per_cycle,
                skip_unready_channels=True,
                live=live,
            )
            if not reports:
                console.print("[dim]Chưa có video mới cần xử lý.[/dim]")
            else:
                for rep in reports:
                    console.print(
                        f"Đã xử lý [cyan]{rep['slug']}[/cyan] -> {len(rep.get('results') or [])} kết quả"
                    )

            if cycles > 0 and loop_count >= cycles:
                break
            time.sleep(max(5, interval))
    except KeyboardInterrupt:
        console.print("\n[yellow]Đã dừng Watch Mode an toàn.[/yellow]")


@app.command()
def history(
    limit: int = typer.Option(20, "--limit", "-n", help="Số bản ghi gần nhất"),
) -> None:
    """Xem nhật ký upload thật đã chạy qua uploader_bot."""
    store = UploadStateStore(UPLOAD_STATE_FILE, UPLOAD_HISTORY_FILE)
    rows = store.list_recent_history(limit=limit)
    if not rows:
        console.print("[yellow]Chưa có lịch sử đăng thật nào trong uploader_bot.[/yellow]")
        return

    tbl = Table(title=f"Uploader Bot History (last {limit})")
    tbl.add_column("Timestamp")
    tbl.add_column("Slug", style="cyan")
    tbl.add_column("Channel")
    tbl.add_column("Status", style="bold")
    tbl.add_column("Scheduled")
    tbl.add_column("URL / ID")
    for r in rows:
        tbl.add_row(
            str(r.get("timestamp", ""))[:19],
            str(r.get("slug", "")),
            str(r.get("channel_key", "")),
            str(r.get("status", "")),
            str(r.get("scheduled_for") or "NOW"),
            str(r.get("remote_url") or r.get("remote_post_id") or r.get("message") or "-"),
        )
    console.print(tbl)


if __name__ == "__main__":
    app()
