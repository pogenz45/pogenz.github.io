from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from emulator_bot.checker import (
    BotProtectionDetected,
    SeenUpdatesStore,
    SourceChecker,
    load_registry,
)
from emulator_bot.config import (
    DEFAULT_DAILY_TOTAL_CAP,
    DEFAULT_EDITORIAL_DAILY_LIMIT,
    DEFAULT_MAJOR_NEWS_MIN_SCORE,
    DEFAULT_NEWS_DAILY_LIMIT,
    DEFAULT_TTS_PROVIDER,
    DEFAULT_TTS_RATE,
    DEFAULT_TTS_VOICE,
    OUTPUT_ROOT,
    PROJECT_ROOT,
    PUBLISHER_DIR,
    find_publisher_python,
    is_remotion_ready,
)
from emulator_bot.editorial_bank import (
    build_editorial_video_script,
    count_today_slots,
    decide_daily_slot,
    select_editorial_topic_candidate,
)
from emulator_bot.gta6_fallback import select_gta6_fallback_candidate
from emulator_bot.remotion_bridge import render_remotion_video
from emulator_bot.schemas import CheckReport, ScoredUpdate, UpdateItem
from emulator_bot.scorer import rank_updates
from emulator_bot.scriptwriter import build_video_script
from emulator_bot.video_gen import render_tiktok_video


def run_scan(
    *,
    max_per_source: int = 2,
    commit_seen: bool = False,
) -> tuple[CheckReport, SeenUpdatesStore]:
    """Scan all verified sources in sources_registry.json and score updates."""
    sources = load_registry()
    store = SeenUpdatesStore()
    checker = SourceChecker()

    all_updates: list[UpdateItem] = []
    blocked: list[dict[str, str]] = []
    errors: list[dict[str, str]] = []

    for src in sources:
        try:
            items = checker.fetch_source(src, max_items=max_per_source)
            all_updates.extend(items)
        except BotProtectionDetected as exc:
            blocked.append({"source_id": src.id, "name": src.name, "reason": str(exc)})
        except Exception as exc:
            errors.append({"source_id": src.id, "name": src.name, "error": f"{type(exc).__name__}: {exc}"})

    seen_keys = set(store.data.get("seen", {}).keys())
    ranked = rank_updates(all_updates, seen_uids=seen_keys)

    if commit_seen:
        for su in ranked:
            if not su.is_seen:
                store.mark_seen(su.item, extra={"score": su.score.total})
        store.save()

    report = CheckReport(
        checked_at=datetime.now(timezone.utc),
        sources_checked=len(sources),
        sources_blocked=blocked,
        sources_errors=errors,
        updates=ranked,
    )
    return report, store


def run_publisher_dry_run(manifest_path: Path) -> str:
    """Invoke existing publisher/ CLI in strict --dry-run mode."""
    py_exe = find_publisher_python()
    cmd = [
        str(py_exe),
        "-m",
        "src.cli",
        "publish-manifest",
        str(manifest_path.resolve()),
        "--dry-run",
    ]
    proc = subprocess.run(cmd, cwd=str(PUBLISHER_DIR), capture_output=True, text=True, check=True)
    return proc.stdout


def build_uploader_bot_cmd(
    *,
    slug: str,
    live: bool = False,
    schedule_mode: str = "smart",
    privacy_override: str | None = None,
) -> list[str]:
    """Build exact command to trigger uploader_bot for a freshly rendered video."""
    py_exe = find_publisher_python()
    cmd = [
        str(py_exe),
        "-m",
        "uploader_bot.bot",
        "run-once",
        "--slug",
        slug,
        "--schedule-mode",
        schedule_mode,
    ]
    if live:
        cmd.append("--live")
    if privacy_override:
        cmd.extend(["--privacy-override", privacy_override])
    return cmd


def run_uploader_bot(
    *,
    slug: str,
    live: bool = False,
    schedule_mode: str = "smart",
    privacy_override: str | None = None,
) -> str:
    """Trigger uploader_bot (QA Gate + Health Check + Smart Scheduler + 2-layer dedupe)."""
    cmd = build_uploader_bot_cmd(
        slug=slug,
        live=live,
        schedule_mode=schedule_mode,
        privacy_override=privacy_override,
    )
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    proc = subprocess.run(
        cmd,
        cwd=str(PROJECT_ROOT),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=True,
    )
    return proc.stdout


def pick_best_candidate(
    ranked: list[ScoredUpdate],
    target_uid: str | None = None,
    *,
    min_score: int = 0,
    unseen_only: bool = False,
) -> ScoredUpdate | None:
    if not ranked:
        if unseen_only:
            return None
        raise RuntimeError("Không thu thập được bản cập nhật nào từ các nguồn.")
    if target_uid:
        for su in ranked:
            if su.item.uid == target_uid:
                return su
        raise RuntimeError(f"Không tìm thấy bản cập nhật với uid='{target_uid}'.")
    unseen = [su for su in ranked if not su.is_seen and su.score.total >= min_score]
    if unseen:
        return unseen[0]
    if unseen_only:
        return None
    eligible = [su for su in ranked if su.score.total >= min_score]
    return eligible[0] if eligible else None


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Bot theo dõi cập nhật giả lập & tự động render video TikTok/Shorts")
    sub = parser.add_subparsers(dest="command", required=True)

    p_scan = sub.add_parser("scan", help="Quét nguồn Switch / Android Port / iOS Port và chấm điểm độ nóng (0-100)")
    p_scan.add_argument("--max-per-source", type=int, default=1)
    p_scan.add_argument("--commit-seen", action="store_true", help="Lưu các update mới vào seen_updates.json")
    p_scan.add_argument("--json-out", type=Path, default=None)

    sub.add_parser("gta6-scan", help="Phân tích trực tiếp nguồn YouTube & Facebook về GTA 6 Easter Eggs / Tính năng hay")

    p_slot = sub.add_parser("slot-status", help="Xem hạn mức ngày (2 bài/ngày chất lượng cao: ưu tiên Hướng dẫn/So sánh + tối đa 1 Tin Lớn >=85)")
    p_slot.add_argument("--total-daily-limit", type=int, default=DEFAULT_DAILY_TOTAL_CAP)
    p_slot.add_argument("--news-daily-limit", type=int, default=DEFAULT_NEWS_DAILY_LIMIT)
    p_slot.add_argument("--editorial-daily-limit", type=int, default=DEFAULT_EDITORIAL_DAILY_LIMIT)

    p_run = sub.add_parser("run-once", help="Chạy 1 lượt theo luật 2 bài/ngày chất lượng cao (Hướng dẫn/So sánh @muaz_emulation + tối đa 1 Tin Lớn >=85)")
    p_run.add_argument("--uid", type=str, default=None, help="Chọn cụ thể 1 uid thay vì lấy theo lịch ngày")
    p_run.add_argument("--daily-policy", choices=["2x_quality", "1news_3editorial", "legacy_news_only"], default="2x_quality", help="Chính sách phân bổ trong ngày (mặc định: 2x_quality — 2 bài/ngày, 70-80%% Hướng dẫn/So sánh + tối đa 1 Tin Lớn >=85)")
    p_run.add_argument("--slot-mode", choices=["auto", "news", "editorial"], default="auto", help="Chọn chế độ slot: auto (theo luật ngày) | news (ép săn tin lớn) | editorial (ép chủ đề @muaz_emulation)")
    p_run.add_argument("--total-daily-limit", type=int, default=DEFAULT_DAILY_TOTAL_CAP, help="Tổng số video tối đa/ngày (mặc định: 2)")
    p_run.add_argument("--news-daily-limit", type=int, default=DEFAULT_NEWS_DAILY_LIMIT, help="Số video tin lớn tối đa/ngày (mặc định: 1)")
    p_run.add_argument("--editorial-daily-limit", type=int, default=DEFAULT_EDITORIAL_DAILY_LIMIT, help="Số video chủ đề Hướng dẫn/So sánh @muaz_emulation tối đa/ngày (mặc định: 2)")
    p_run.add_argument("--ignore-daily-quota", action="store_true", help="Bỏ qua trần video/ngày (chỉ dùng khi test thủ công)")
    p_run.add_argument("--max-per-source", type=int, default=1, help="Số bản phát hành mới nhất đọc mỗi nguồn")
    p_run.add_argument("--min-score", type=int, default=DEFAULT_MAJOR_NEWS_MIN_SCORE, help="Ngưỡng điểm tối thiểu để dựng video tin mới (mặc định: 85 để lọc bỏ alpha/beta/vá nhỏ)")
    p_run.add_argument("--unseen-only", action="store_true", help="Chỉ dựng video nếu có tin mới chưa từng xử lý")
    p_run.add_argument("--no-gta6-fallback", action="store_true", help="Tắt chế độ tự chuyển sang GTA 6 Easter Eggs khi không có tin Switch/Port mới")
    p_run.add_argument("--force-gta6-fallback", action="store_true", help="Chạy thẳng chế độ GTA 6 Easter Eggs & Tính năng hay từ YouTube + Facebook")
    p_run.add_argument("--commit-seen", action="store_true", help="Đánh dấu đã xử lý vào seen_updates.json")
    p_run.add_argument("--dry-run-publisher", action="store_true", help="Kiểm tra manifest qua publisher --dry-run")
    p_run.add_argument("--auto-upload", action="store_true", help="Tự động gọi uploader_bot sau khi render xong video")
    p_run.add_argument("--upload-live", action="store_true", help="Cho phép uploader_bot đăng thật lên YouTube & TikTok (mặc định DRY-RUN)")
    p_run.add_argument("--upload-schedule", choices=["smart", "manifest", "now"], default="smart", help="Chế độ lịch đăng cho uploader_bot (mặc định smart khung giờ vàng VN)")
    p_run.add_argument("--upload-privacy", choices=["public", "private", "unlisted"], default=None, help="Ghi đè quyền riêng tư khi gọi uploader_bot")
    p_run.add_argument("--renderer", choices=["auto", "remotion", "pillow"], default="auto", help="Engine dựng hình (auto ưu tiên Remotion v4)")
    p_run.add_argument("--tts-provider", choices=["auto", "cit", "edge"], default=DEFAULT_TTS_PROVIDER, help="Bộ máy giọng nói (mặc định edge khóa cứng giọng Nam miền Nam)")
    p_run.add_argument("--voice", type=str, default=DEFAULT_TTS_VOICE)
    p_run.add_argument("--rate", type=str, default=DEFAULT_TTS_RATE)

    args = parser.parse_args(argv)

    if args.command == "scan":
        report, _ = run_scan(max_per_source=args.max_per_source, commit_seen=args.commit_seen)
        if args.json_out:
            args.json_out.parent.mkdir(parents=True, exist_ok=True)
            args.json_out.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        print(
            f"Checked {report.sources_checked} sources | Updates: {len(report.updates)} | Blocked: {len(report.sources_blocked)} | Errors: {len(report.sources_errors)}",
            flush=True,
        )
        for idx, su in enumerate(report.updates[:12], start=1):
            seen_tag = "SEEN" if su.is_seen else "NEW"
            print(f"{idx:2d}. [{su.score.total:3d}/100] [{seen_tag}] {su.item.uid} — {su.item.title}", flush=True)
        return 0

    if args.command == "gta6-scan":
        store = SeenUpdatesStore()
        seen_keys = set(store.data.get("seen", {}).keys())
        cand = select_gta6_fallback_candidate(seen_uids=seen_keys, save_snapshot=True)
        if cand is None:
            print("Không tìm thấy chủ đề GTA 6 fallback chưa xử lý.", flush=True)
            return 0
        print(
            f"GTA 6 Fallback Candidate [{cand.score.total}/100]: {cand.item.uid} — {cand.item.title}",
            flush=True,
        )
        print(
            f"Analyzed live sources: YouTube={cand.item.extra.get('youtube_analyzed_count', 0)} | "
            f"Facebook/Breakdown={cand.item.extra.get('facebook_analyzed_count', 0)}",
            flush=True,
        )
        for s in cand.item.extra.get("analyzed_sources", []):
            print(
                f"  - [{str(s.get('platform', '')).upper()}] {s.get('channel')} "
                f"({s.get('views', 0):,} views): {str(s.get('title', ''))[:90]}",
                flush=True,
            )
        return 0

    if args.command == "slot-status":
        store = SeenUpdatesStore()
        decision = decide_daily_slot(
            store,
            news_daily_limit=args.news_daily_limit,
            editorial_daily_limit=args.editorial_daily_limit,
            total_daily_limit=args.total_daily_limit,
            slot_mode="auto",
        )
        c = decision.counts
        print(
            f"Daily Policy (2x Quality: Max {args.total_daily_limit}/day | Guide/Editorial priority + Max {args.news_daily_limit} Major News >= {DEFAULT_MAJOR_NEWS_MIN_SCORE}) | Date (VN): {c.local_date}\n"
            f"  - Total today    : {c.total_count}/{args.total_daily_limit}\n"
            f"  - News today     : {c.news_count}/{args.news_daily_limit} {c.news_uids_today}\n"
            f"  - Editorial today: {c.editorial_count}/{args.editorial_daily_limit} {c.editorial_uids_today}\n"
            f"  - Pillars done   : {c.editorial_pillars_today}\n"
            f"  - Next slot      : {decision.slot_type.upper()} (preferred_pillar={decision.preferred_pillar})\n"
            f"  - Reason         : {decision.reason}",
            flush=True,
        )
        seen_keys = set(store.data.get("seen", {}).keys())
        next_ed = select_editorial_topic_candidate(seen_uids=seen_keys, preferred_pillar=decision.preferred_pillar)
        if next_ed:
            print(f"  - Next editorial : {next_ed.item.uid} — {next_ed.item.title}", flush=True)
        return 0

    if args.command == "run-once":
        store = SeenUpdatesStore()
        chosen: ScoredUpdate | None = None
        selected_slot_type = "news"

        if args.force_gta6_fallback:
            seen_keys = set(store.data.get("seen", {}).keys())
            chosen = select_gta6_fallback_candidate(seen_uids=seen_keys, save_snapshot=True)
            selected_slot_type = "gta6_fallback"
            if chosen is None:
                print("No unseen GTA 6 fallback topic available. Skipping video render.", flush=True)
                return 0
            print(
                f"[GTA6-FALLBACK] Forced mode selected [{chosen.score.total}/100]: "
                f"{chosen.item.uid} — {chosen.item.title}",
                flush=True,
            )
        elif args.uid is None and args.daily_policy in ("2x_quality", "1news_3editorial"):
            effective_total_cap = (
                args.total_daily_limit
                if args.daily_policy == "2x_quality"
                else (args.news_daily_limit + args.editorial_daily_limit)
            )
            decision = decide_daily_slot(
                store,
                news_daily_limit=args.news_daily_limit,
                editorial_daily_limit=args.editorial_daily_limit,
                total_daily_limit=effective_total_cap,
                slot_mode=args.slot_mode,
                ignore_daily_quota=args.ignore_daily_quota,
            )
            print(f"[DAILY-POLICY] {decision.reason}", flush=True)
            if decision.slot_type == "quota_reached":
                print("Daily quota reached. Skipping video render.", flush=True)
                return 0

            seen_keys = set(store.data.get("seen", {}).keys())
            if decision.slot_type == "editorial":
                chosen = select_editorial_topic_candidate(
                    seen_uids=seen_keys,
                    preferred_pillar=decision.preferred_pillar,
                )
                selected_slot_type = "editorial"
                if chosen is None and not args.no_gta6_fallback:
                    print("[EDITORIAL] Hết chủ đề chưa đăng trong bank -> chuyển sang GTA 6 fallback...", flush=True)
                    chosen = select_gta6_fallback_candidate(seen_uids=seen_keys, save_snapshot=True)
                    selected_slot_type = "gta6_fallback"
                if chosen is None:
                    print("No unseen editorial topic available. Skipping video render.", flush=True)
                    return 0
                print(
                    f"[MUAZ-EDITORIAL] Selected [{chosen.score.total}/100] pillar={chosen.item.extra.get('pillar')}: "
                    f"{chosen.item.uid} — {chosen.item.title}",
                    flush=True,
                )
            else:
                # Single daily News slot (max 1/day)
                report, store = run_scan(max_per_source=args.max_per_source, commit_seen=False)
                OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
                scan_snapshot = OUTPUT_ROOT / "latest_scan_report.json"
                scan_snapshot.write_text(report.model_dump_json(indent=2), encoding="utf-8")

                chosen = pick_best_candidate(
                    report.updates,
                    target_uid=None,
                    min_score=args.min_score,
                    unseen_only=args.unseen_only,
                )
                selected_slot_type = "news"
                if chosen is None:
                    print(
                        f"No new Switch/Port update >= {args.min_score} for today's 1 news slot -> "
                        f"switching to @muaz_emulation Editorial topic ({decision.preferred_pillar})...",
                        flush=True,
                    )
                    seen_keys = set(store.data.get("seen", {}).keys())
                    chosen = select_editorial_topic_candidate(
                        seen_uids=seen_keys,
                        preferred_pillar=decision.preferred_pillar,
                    )
                    selected_slot_type = "editorial"
                if chosen is None and not args.no_gta6_fallback:
                    chosen = select_gta6_fallback_candidate(seen_uids=seen_keys, save_snapshot=True)
                    selected_slot_type = "gta6_fallback"
                if chosen is None:
                    print(
                        f"No eligible unseen update or editorial topic found (min_score={args.min_score}). Skipping.",
                        flush=True,
                    )
                    return 0
                print(f"Selected [{chosen.score.total}/100] ({selected_slot_type}): {chosen.item.uid} — {chosen.item.title}", flush=True)
        else:
            report, store = run_scan(max_per_source=args.max_per_source, commit_seen=False)
            OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
            scan_snapshot = OUTPUT_ROOT / "latest_scan_report.json"
            scan_snapshot.write_text(report.model_dump_json(indent=2), encoding="utf-8")

            chosen = pick_best_candidate(
                report.updates,
                target_uid=args.uid,
                min_score=args.min_score,
                unseen_only=args.unseen_only,
            )
            if chosen is None and not args.no_gta6_fallback:
                print(
                    f"No new Switch/Android-Port/iOS-Port update >= {args.min_score}. "
                    f"Activating GTA 6 Easter Eggs & Cool Features fallback (YouTube + Facebook)...",
                    flush=True,
                )
                seen_keys = set(store.data.get("seen", {}).keys())
                chosen = select_gta6_fallback_candidate(seen_uids=seen_keys, save_snapshot=True)
                selected_slot_type = "gta6_fallback"
                if chosen is not None:
                    print(
                        f"[GTA6-FALLBACK] Analyzed YouTube={chosen.item.extra.get('youtube_analyzed_count', 0)}, "
                        f"Facebook/Web={chosen.item.extra.get('facebook_analyzed_count', 0)}",
                        flush=True,
                    )
            if chosen is None:
                print(
                    f"No eligible unseen update or GTA 6 fallback found (min_score={args.min_score}, total_scanned={len(report.updates)}). Skipping video render.",
                    flush=True,
                )
                return 0
            print(f"Selected [{chosen.score.total}/100]: {chosen.item.uid} — {chosen.item.title}", flush=True)

        if chosen.item.source_id == "muaz_editorial":
            script = build_editorial_video_script(chosen)
        else:
            script = build_video_script(chosen)
        print(f"Script Rubric: {script.rubric.total_score}/100 (passed={script.rubric.passed})", flush=True)

        use_remotion = args.renderer == "remotion" or (args.renderer == "auto" and is_remotion_ready())
        if use_remotion:
            print("Renderer: Remotion v4 Motion Graphics (30fps + Be Vietnam Pro + 5-SFX)", flush=True)
            render_res = render_remotion_video(
                script,
                tts_provider=args.tts_provider,
                voice=args.voice,
                rate=args.rate,
            )
        else:
            print("Renderer: Pillow + FFmpeg fallback", flush=True)
            render_res = render_tiktok_video(script, voice=args.voice, rate=args.rate)
        print("Rendered MP4:", render_res.video_path, flush=True)
        print(json.dumps(render_res.model_dump(), ensure_ascii=False, indent=2), flush=True)

        if args.commit_seen:
            extra_meta = {
                "score": chosen.score.total,
                "video_path": render_res.video_path,
                "rubric_score": script.rubric.total_score,
                "slot_type": selected_slot_type,
            }
            if chosen.item.extra.get("pillar"):
                extra_meta["pillar"] = chosen.item.extra["pillar"]
            store.mark_seen(chosen.item, extra=extra_meta)
            store.save()
            print(f"Updated seen_updates.json with {chosen.item.uid} (slot_type={selected_slot_type})", flush=True)

        if args.auto_upload or args.upload_live:
            slug_name = Path(render_res.output_dir).name
            mode_lbl = "LIVE" if args.upload_live else "DRY-RUN"
            print(f"--- UPLOADER BOT ({mode_lbl}, schedule={args.upload_schedule}) ---", flush=True)
            up_out = run_uploader_bot(
                slug=slug_name,
                live=args.upload_live,
                schedule_mode=args.upload_schedule,
                privacy_override=args.upload_privacy,
            )
            print(up_out, flush=True)
        elif args.dry_run_publisher:
            pub_out = run_publisher_dry_run(Path(render_res.manifest_path))
            print("--- PUBLISHER DRY-RUN ---", flush=True)
            print(pub_out, flush=True)
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
