from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tiktok_trend_radar_bot.schemas import DailyRadarReport

from znegop_trend_bot.config import (
    DAILY_AUTO_RUN_TIME,
    DAILY_LIMIT,
    DEFAULT_SELECTION_MODE,
    DEFAULT_TTS_RATE,
    DEFAULT_TTS_VOICE,
    FLOW_IMAGE_MODEL,
    FLOW_VIDEO_FALLBACK_MODEL,
    FLOW_VIDEO_PRIMARY_MODEL,
    FORBIDDEN_FLOW_MODELS,
    OUTPUT_ROOT,
    RADAR_OUTPUT_ROOT,
    SLOT_SCHEDULE_TIMES,
    TIMEZONE,
    ZNEGOP_CHANNEL_KEY,
    ZNEGOP_HANDLE,
    find_ffmpeg,
    find_ffprobe,
    find_project_python,
    find_publisher_python,
)
from znegop_trend_bot.production import ingest_flow_clips, render_local_episode, stage_flow_assets
from znegop_trend_bot.publisher_bridge import check_tiktok3_ready, publish_znegop_episode
from znegop_trend_bot.schemas import DailyZnegopPlan, ZnegopEpisodePlan
from znegop_trend_bot.script_studio import build_episode_plan, render_daily_plan_markdown
from znegop_trend_bot.selector import find_radar_json, select_daily_two_trends
from znegop_trend_bot.state import ZnegopStateStore, now_local, today_str


def _configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def _daily_plan_paths(run_date: str, out_root: Path = OUTPUT_ROOT) -> tuple[Path, Path, Path]:
    day_dir = out_root / run_date
    return day_dir, day_dir / "daily_plan.json", day_dir / "daily_plan.md"


def _cmd_doctor(_args: argparse.Namespace) -> int:
    latest_radar: str | None = None
    try:
        latest_radar = str(find_radar_json())
    except FileNotFoundError:
        latest_radar = None

    t3_health = check_tiktok3_ready()
    state = ZnegopStateStore()
    today = today_str()

    report = {
        "ok": bool(latest_radar and find_ffmpeg() and find_ffprobe() and t3_health.get("ready")),
        "bot": "znegop_trend_bot (Bot_znegop_trend_studio)",
        "target_channel": f"{ZNEGOP_CHANNEL_KEY} ({ZNEGOP_HANDLE})",
        "timezone": TIMEZONE,
        "daily_schedule": {
            "auto_run_time": DAILY_AUTO_RUN_TIME,
            "default_mode": DEFAULT_SELECTION_MODE,
            "daily_limit": DAILY_LIMIT,
            "slots": SLOT_SCHEDULE_TIMES,
            "published_live_today": state.published_count_for_date(today),
            "remaining_live_today": state.remaining_live_quota(today, DAILY_LIMIT),
        },
        "models": {
            "production_mode": "100% Google Flow Ultra (cả 2 slot Sáng 09:00 & Tối 20:00 — không dựng local)",
            "google_flow_image": FLOW_IMAGE_MODEL,
            "google_flow_video_primary": f"{FLOW_VIDEO_PRIMARY_MODEL} (720p, 10s)",
            "google_flow_video_fallback": f"{FLOW_VIDEO_FALLBACK_MODEL} (8s)",
            "forbidden_flow_models": sorted(FORBIDDEN_FLOW_MODELS),
        },
        "checks": {
            "latest_radar_json": latest_radar,
            "ffmpeg": find_ffmpeg(),
            "ffprobe": find_ffprobe(),
            "project_python": str(find_project_python()),
            "publisher_python": str(find_publisher_python()),
            "tiktok_3_zernio": t3_health,
        },
        "output_root": str(OUTPUT_ROOT),
        "isolation_note": "Cách ly 100% — khóa cứng kênh tiktok_3 (@znegop.studio), mặc định DRY-RUN, 0% can thiệp code các bot cũ.",
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


def _cmd_slot_status(args: argparse.Namespace) -> int:
    run_date = args.date or today_str()
    state = ZnegopStateStore()
    _, plan_json, _ = _daily_plan_paths(run_date, Path(args.out_root))
    slots_info: list[dict[str, Any]] = []
    if plan_json.exists():
        plan = DailyZnegopPlan.load_json(plan_json)
        for ep in plan.episodes:
            # Refresh individual episode_plan.json if updated
            ep_path = Path(ep.output_dir) / "episode_plan.json"
            cur = ZnegopEpisodePlan.load_json(ep_path) if ep_path.exists() else ep
            slots_info.append(
                {
                    "slot": cur.slot,
                    "scheduled_time": cur.scheduled_time,
                    "engine_track": cur.engine_track,
                    "status": cur.status,
                    "slug": cur.slug,
                    "title_vi": cur.title_vi,
                    "radar_score": cur.radar_score,
                    "rubric_score": cur.rubric.total_score if cur.rubric else None,
                    "rubric_passed": cur.rubric.passed if cur.rubric else False,
                    "has_mp4": bool(cur.video_path and Path(cur.video_path).exists()),
                    "output_dir": cur.output_dir,
                }
            )
    payload = {
        "date": run_date,
        "channel": f"{ZNEGOP_CHANNEL_KEY} ({ZNEGOP_HANDLE})",
        "daily_limit": DAILY_LIMIT,
        "published_live_today": state.published_count_for_date(run_date),
        "remaining_live_today": state.remaining_live_quota(run_date, DAILY_LIMIT),
        "plan_exists": plan_json.exists(),
        "plan_path": str(plan_json),
        "slots": slots_info,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


def _parse_focus_archetypes(raw: str) -> frozenset[str] | None:
    items = [x.strip() for x in (raw or "").split(",") if x.strip()]
    return frozenset(items) if items else None


def _execute_plan_today(
    *,
    run_date: str,
    mode: str,
    radar_json_arg: str,
    out_root: Path,
    ignore_used: bool = False,
    replan: bool = False,
    focus_archetypes: frozenset[str] | None = None,
) -> DailyZnegopPlan:
    radar_path = Path(radar_json_arg) if radar_json_arg else find_radar_json(run_date, RADAR_OUTPUT_ROOT)
    report = DailyRadarReport.load_json(radar_path)
    state = ZnegopStateStore()
    if replan:
        state.release_unpublished_planned_for_date(run_date)
    selected = select_daily_two_trends(
        report,
        state,
        mode=mode,  # type: ignore[arg-type]
        ignore_used=ignore_used,
        focus_archetypes=focus_archetypes,
    )
    day_dir, plan_json_path, plan_md_path = _daily_plan_paths(run_date, out_root)
    day_dir.mkdir(parents=True, exist_ok=True)

    episodes: list[ZnegopEpisodePlan] = []
    for cand in selected:
        ep = build_episode_plan(cand, run_date=run_date, date_output_dir=day_dir)
        state.mark_planned(run_date, ep.slot, ep.slug, ep.source_url, ep.engine_track)
        episodes.append(ep)

    plan = DailyZnegopPlan(
        run_date=run_date,
        generated_at=now_local().strftime("%Y-%m-%d %H:%M:%S"),
        radar_source_path=str(radar_path),
        mode=mode,  # type: ignore[arg-type]
        channel_key=ZNEGOP_CHANNEL_KEY,
        channel_handle=ZNEGOP_HANDLE,
        daily_limit=DAILY_LIMIT,
        episodes=episodes,
    )
    plan.save_json(plan_json_path)
    plan_md_path.write_text(render_daily_plan_markdown(plan), encoding="utf-8")
    return plan


def _refresh_daily_plan_from_slots(run_date: str, out_root: Path) -> DailyZnegopPlan:
    _, plan_json_path, plan_md_path = _daily_plan_paths(run_date, out_root)
    if not plan_json_path.exists():
        raise FileNotFoundError(f"Chưa có kế hoạch ngày {run_date} tại {plan_json_path}. Chạy plan-today trước.")
    plan = DailyZnegopPlan.load_json(plan_json_path)
    refreshed: list[ZnegopEpisodePlan] = []
    for ep in plan.episodes:
        ep_path = Path(ep.output_dir) / "episode_plan.json"
        refreshed.append(ZnegopEpisodePlan.load_json(ep_path) if ep_path.exists() else ep)
    plan.episodes = refreshed
    plan.save_json(plan_json_path)
    plan_md_path.write_text(render_daily_plan_markdown(plan), encoding="utf-8")
    return plan


def _cmd_plan_today(args: argparse.Namespace) -> int:
    run_date = args.date or today_str()
    out_root = Path(args.out_root)
    plan = _execute_plan_today(
        run_date=run_date,
        mode=args.mode,
        radar_json_arg=args.radar_json,
        out_root=out_root,
        ignore_used=args.ignore_used,
        replan=args.replan,
        focus_archetypes=_parse_focus_archetypes(getattr(args, "focus_archetypes", "")),
    )
    _, plan_json_path, plan_md_path = _daily_plan_paths(run_date, out_root)
    print(f"Saved Daily Plan JSON: {plan_json_path}")
    print(f"Saved Daily Plan MD  : {plan_md_path}")
    for ep in plan.episodes:
        r_str = f"{ep.rubric.total_score}/100" if ep.rubric else "-"
        print(
            f"  [{ep.slot.upper()} {ep.scheduled_time}] ({ep.engine_track}) "
            f"Radar={ep.radar_score:.1f} | Rubric={r_str} | Status={ep.status} | {ep.title_vi}"
        )
    return 0


def _cmd_render_local(args: argparse.Namespace) -> int:
    run_date = args.date or today_str()
    out_root = Path(args.out_root)
    plan = _refresh_daily_plan_from_slots(run_date, out_root)
    results: list[dict[str, Any]] = []
    for ep in plan.episodes:
        if args.slot != "all" and ep.slot != args.slot:
            continue
        if ep.engine_track != "local_remotion":
            results.append(
                {
                    "slot": ep.slot,
                    "slug": ep.slug,
                    "skipped": True,
                    "reason": f"Nhánh Google Flow Ultra ({FLOW_IMAGE_MODEL}) — dùng flow_prompts.md và ingest-flow.",
                }
            )
            continue
        results.append(render_local_episode(ep))
    _refresh_daily_plan_from_slots(run_date, out_root)
    print(json.dumps({"date": run_date, "rendered": results}, ensure_ascii=False, indent=2))
    return 0


def _cmd_stage_flow(args: argparse.Namespace) -> int:
    ep_dir = Path(args.slot_dir)
    frames = [Path(f) for f in args.frames]
    clips = [Path(c) for c in args.clips]
    res = stage_flow_assets(
        ep_dir,
        frame_paths=frames,
        clip_paths=clips,
        trim_overlap_sec=args.trim_overlap,
        stitch=args.stitch,
    )
    date_dir = ep_dir.parent
    if args.stitch and (date_dir / "daily_plan.json").exists():
        _refresh_daily_plan_from_slots(date_dir.name, date_dir.parent)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_ingest_flow(args: argparse.Namespace) -> int:
    ep_dir = Path(args.slot_dir)
    clips = [Path(c) for c in args.clips] if args.clips else None
    res = ingest_flow_clips(ep_dir, clips, trim_overlap_sec=args.trim_overlap)
    # Refresh parent date daily_plan if present
    date_dir = ep_dir.parent
    if (date_dir / "daily_plan.json").exists():
        _refresh_daily_plan_from_slots(date_dir.name, date_dir.parent)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_publish(args: argparse.Namespace) -> int:
    run_date = args.date or today_str()
    out_root = Path(args.out_root)
    plan = _refresh_daily_plan_from_slots(run_date, out_root)
    state = ZnegopStateStore()
    results: list[dict[str, Any]] = []
    for ep in plan.episodes:
        if args.slot != "all" and ep.slot != args.slot:
            continue
        if not ep.video_path or not Path(ep.video_path).exists():
            results.append(
                {
                    "slot": ep.slot,
                    "slug": ep.slug,
                    "status": "SKIPPED_NO_MP4",
                    "engine_track": ep.engine_track,
                    "detail": (
                        f"Slot {ep.slot} đang chờ gen video trên Google Flow ({FLOW_IMAGE_MODEL} + {FLOW_VIDEO_PRIMARY_MODEL}) "
                        f"và chạy ingest-flow."
                        if ep.engine_track == "google_flow_ultra"
                        else "Slot cục bộ chưa render MP4 — chạy render-local trước."
                    ),
                }
            )
            continue
        results.append(
            publish_znegop_episode(
                ep,
                state,
                run_date=run_date,
                live=args.live,
                force=args.force,
            )
        )
    _refresh_daily_plan_from_slots(run_date, out_root)
    print(json.dumps({"date": run_date, "live": args.live, "results": results}, ensure_ascii=False, indent=2))
    return 0


def _cmd_run_daily(args: argparse.Namespace) -> int:
    run_date = args.date or today_str()
    out_root = Path(args.out_root)
    _, plan_json_path, _ = _daily_plan_paths(run_date, out_root)

    if plan_json_path.exists() and not args.replan:
        plan = _refresh_daily_plan_from_slots(run_date, out_root)
    else:
        plan = _execute_plan_today(
            run_date=run_date,
            mode=args.mode,
            radar_json_arg=args.radar_json,
            out_root=out_root,
            ignore_used=args.ignore_used,
            replan=args.replan,
            focus_archetypes=_parse_focus_archetypes(getattr(args, "focus_archetypes", "")),
        )

    render_results: list[dict[str, Any]] = []
    publish_results: list[dict[str, Any]] = []
    state = ZnegopStateStore()

    for ep in plan.episodes:
        if ep.engine_track == "local_remotion" and (not ep.video_path or not Path(ep.video_path).exists()):
            if not args.skip_render:
                render_results.append(render_local_episode(ep))
        elif ep.engine_track == "google_flow_ultra":
            render_results.append(
                {
                    "slot": ep.slot,
                    "slug": ep.slug,
                    "status": ep.status,
                    "note": f"Đã xuất bộ Prompt {FLOW_IMAGE_MODEL} + {FLOW_VIDEO_PRIMARY_MODEL} tại {ep.flow_prompts_md_path}",
                }
            )

    plan = _refresh_daily_plan_from_slots(run_date, out_root)
    for ep in plan.episodes:
        if ep.video_path and Path(ep.video_path).exists():
            publish_results.append(
                publish_znegop_episode(
                    ep,
                    state,
                    run_date=run_date,
                    live=args.live,
                    force=args.force,
                )
            )
        else:
            publish_results.append(
                {
                    "slot": ep.slot,
                    "slug": ep.slug,
                    "status": "WAITING_FOR_FLOW_VIDEO",
                    "scheduled_time": ep.scheduled_time,
                    "flow_prompts_md": ep.flow_prompts_md_path,
                }
            )

    plan = _refresh_daily_plan_from_slots(run_date, out_root)
    summary = {
        "date": run_date,
        "mode": plan.mode,
        "channel": f"{ZNEGOP_CHANNEL_KEY} ({ZNEGOP_HANDLE})",
        "live": args.live,
        "daily_plan_md": str(_daily_plan_paths(run_date, out_root)[2]),
        "render_results": render_results,
        "publish_results": publish_results,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


def _cmd_history(args: argparse.Namespace) -> int:
    state = ZnegopStateStore()
    rows = state.read_recent_history(limit=args.limit)
    print(json.dumps({"count": len(rows), "history": rows}, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="znegop_trend_bot",
        description="Bot độc lập đọc Radar -> chọn 2 kịch bản/ngày 100% Google Flow Ultra (Nano Banana 3.0 + Omni 1.2 Flash / Veo 3.1 - Lite) -> hẹn đăng @znegop.studio (tiktok_3) Sáng 09:00 & Tối 20:00",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_doc = sub.add_parser("doctor", help="Kiểm tra Radar, FFmpeg, Python venv, và kết nối tiktok_3 (@znegop.studio)")
    p_doc.set_defaults(func=_cmd_doctor)

    p_st = sub.add_parser("slot-status", help="Xem trạng thái 2 slot Sáng (09:00) & Tối (20:00) của ngày")
    p_st.add_argument("--date", default="", help="YYYY-MM-DD (mặc định hôm nay)")
    p_st.add_argument("--out-root", default=str(OUTPUT_ROOT))
    p_st.set_defaults(func=_cmd_slot_status)

    p_plan = sub.add_parser("plan-today", help="Đọc Radar mới nhất -> chọn 2 trend & xuất 2 bộ Prompt Google Flow Ultra (Nano Banana 3.0)")
    p_plan.add_argument("--date", default="", help="YYYY-MM-DD (mặc định hôm nay)")
    p_plan.add_argument("--mode", choices=["flow_only", "hybrid", "local_only"], default=DEFAULT_SELECTION_MODE)
    p_plan.add_argument("--radar-json", default="", help="Đường dẫn file daily_radar_YYYY-MM-DD.json cụ thể")
    p_plan.add_argument("--out-root", default=str(OUTPUT_ROOT))
    p_plan.add_argument("--replan", action="store_true", help="Giải phóng kế hoạch chưa đăng live trong ngày để lập lại kế hoạch mới")
    p_plan.add_argument("--ignore-used", action="store_true", help="Bỏ qua lịch sử URL đã dùng (chỉ dùng để test)")
    p_plan.add_argument(
        "--focus-archetypes",
        default="",
        help="Khóa ngách theo danh sách archetype cách nhau dấu phẩy (vd: miniature_asmr_timelapse,impossible_asmr_visual) để tránh loãng tệp @znegop.studio",
    )
    p_plan.set_defaults(func=_cmd_plan_today)

    p_ren = sub.add_parser("render-local", help="[Legacy tùy chọn] Render slot cục bộ Remotion v4 (mặc định bot dựng 100% bằng Google Flow)")
    p_ren.add_argument("--date", default="")
    p_ren.add_argument("--slot", choices=["morning", "evening", "all"], default="all")
    p_ren.add_argument("--out-root", default=str(OUTPUT_ROOT))
    p_ren.set_defaults(func=_cmd_render_local)

    p_stg = sub.add_parser(
        "stage-flow",
        help="Copy & xác minh ffprobe ảnh keyframe + clip 720p tải từ Google Flow (tùy chọn --stitch ghép Clean Master + QA sheet)",
    )
    p_stg.add_argument("slot_dir", help="Thư mục slot, vd: output/znegop_videos/2026-12-15/morning_...")
    p_stg.add_argument("--frames", nargs="*", default=[], help="Danh sách đường dẫn ảnh keyframe đã tải")
    p_stg.add_argument("--clips", nargs="+", required=True, help="Danh sách đường dẫn clip MP4 720p theo đúng thứ tự cảnh")
    p_stg.add_argument("--trim-overlap", type=float, default=0.3, help="Cắt overlap đầu clip 2+ (0.3s cho timelapse, 0.0 cho POV/story)")
    p_stg.add_argument("--stitch", action="store_true", help="Ghép ngay thành Clean Master 1080x1920 -14 LUFS và xuất qa_contact_sheet.png")
    p_stg.set_defaults(func=_cmd_stage_flow)

    p_ing = sub.add_parser("ingest-flow", help="Ghép các clip 720p từ Google Flow Ultra (Nano Banana 3.0) thành Clean Master 1080x1920 -14 LUFS")
    p_ing.add_argument("slot_dir", help="Thư mục slot, vd: output/znegop_videos/2026-12-14/morning_...")
    p_ing.add_argument("--clips", nargs="*", default=[], help="Danh sách file MP4 (bỏ trống sẽ tự quét flow_raw/*.mp4)")
    p_ing.add_argument("--trim-overlap", type=float, default=0.3, help="Cắt overlap đầu clip 2+ (0.3s cho timelapse, 0.0 cho hội thoại)")
    p_ing.set_defaults(func=_cmd_ingest_flow)

    p_pub = sub.add_parser("publish", help="Đăng/hẹn giờ lên duy nhất tiktok_3 (@znegop.studio) — MẶC ĐỊNH DRY-RUN")
    p_pub.add_argument("--date", default="")
    p_pub.add_argument("--slot", choices=["morning", "evening", "all"], default="all")
    p_pub.add_argument("--out-root", default=str(OUTPUT_ROOT))
    p_pub.add_argument("--live", action="store_true", help="Gửi thật qua Zernio (bỏ trống = DRY-RUN an toàn)")
    p_pub.add_argument("--force", action="store_true")
    p_pub.set_defaults(func=_cmd_publish)

    p_run = sub.add_parser("run-daily", help="Chạy trọn chu trình 07:45 (mặc định flow_only: xuất 2 Prompt Kit Nano Banana 3.0 -> publish DRY-RUN khi đã có MP4)")
    p_run.add_argument("--date", default="")
    p_run.add_argument("--mode", choices=["flow_only", "hybrid", "local_only"], default=DEFAULT_SELECTION_MODE)
    p_run.add_argument("--radar-json", default="")
    p_run.add_argument("--out-root", default=str(OUTPUT_ROOT))
    p_run.add_argument("--replan", action="store_true", help="Lập lại kế hoạch dù đã có daily_plan.json hôm nay")
    p_run.add_argument("--ignore-used", action="store_true")
    p_run.add_argument(
        "--focus-archetypes",
        default="",
        help="Khóa ngách theo danh sách archetype cách nhau dấu phẩy (vd: miniature_asmr_timelapse,impossible_asmr_visual)",
    )
    p_run.add_argument("--skip-render", action="store_true")
    p_run.add_argument("--live", action="store_true", help="Đăng/hẹn lịch thật trên Zernio (mặc định DRY-RUN)")
    p_run.add_argument("--force", action="store_true")
    p_run.set_defaults(func=_cmd_run_daily)

    p_hist = sub.add_parser("history", help="Xem lịch sử lập kế hoạch & xuất bản của @znegop.studio")
    p_hist.add_argument("--limit", type=int, default=20)
    p_hist.set_defaults(func=_cmd_history)

    return parser


def main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
