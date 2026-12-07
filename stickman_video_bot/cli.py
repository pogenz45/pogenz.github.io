from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from stickman_video_bot.animator import render_stickman_video
from stickman_video_bot.auditor import audit_stickman_project
from stickman_video_bot.config import (
    CODE_ENGINE_STYLES,
    MODEL_ENGINE_A_STYLES,
    PREVIEW_MAX_SECONDS,
    RATIO_DIMENSIONS,
    STICKMAN_OUTPUT_ROOT,
    STORY_FORMATS,
    VOICE_PROFILES,
    resolve_font_path,
)
from stickman_video_bot.idea_generator import generate_fresh_episode, list_idea_pool_stats
from stickman_video_bot.publisher_bridge import (
    DEFAULT_STICKMAN_CHANNELS,
    run_stickman_queue,
    run_stickman_upload,
    write_publish_manifest,
)
from stickman_video_bot.schemas import StickmanProject
from stickman_video_bot.story_engine import (
    build_project_from_topic,
    export_model_a_prompt_pack,
    export_publishing_kit,
)
from stickman_video_bot.topic_bank import (
    DAILY_PILLAR_ROTATION,
    DAILY_SLOT_TIMES,
    DEFAULT_STICKMAN_DAILY_LIMIT,
    SEEN_EPISODES_FILE,
    TOPIC_BANK_FILE,
    SeenEpisodesStore,
    append_episodes_to_bank,
    decide_daily_stickman_slot,
    episode_to_project,
    load_topic_bank,
    select_next_episode,
    select_or_generate_next_episode,
)


def _cmd_doctor(_args: argparse.Namespace) -> int:
    checks: dict[str, bool] = {}
    for exe in ("ffmpeg", "ffprobe"):
        try:
            subprocess.run([exe, "-version"], capture_output=True, check=True)
            checks[exe] = True
        except Exception:
            checks[exe] = False
    for mod in ("PIL", "numpy", "edge_tts", "aiohttp"):
        try:
            __import__(mod)
            checks[mod] = True
        except Exception:
            checks[mod] = False
    try:
        from stickman_video_bot.canvas_renderer import find_headless_browser

        browser_path = find_headless_browser()
        checks["headless_browser"] = browser_path is not None
    except Exception:
        browser_path = None
        checks["headless_browser"] = False
    for fkind in ("display", "bold", "mono"):
        try:
            checks[f"font_{fkind}"] = resolve_font_path(fkind).exists()
        except Exception:
            checks[f"font_{fkind}"] = False

    episodes = load_topic_bank()
    store = SeenEpisodesStore()
    unseen_count = sum(1 for ep in episodes if not store.is_seen(ep["uid"]))
    slot = decide_daily_stickman_slot(store, daily_limit=DEFAULT_STICKMAN_DAILY_LIMIT)

    payload = {
        "ok": all(checks.values()),
        "checks": checks,
        "default_render_engine": "canvas (Skia HTML5 60fps)" if checks.get("headless_browser") and checks.get("aiohttp") else "pillow (30fps fallback)",
        "headless_browser_path": str(browser_path) if browser_path else "",
        "voices": VOICE_PROFILES,
        "default_upload_channels": DEFAULT_STICKMAN_CHANNELS,
        "daily_rule": {
            "posts_per_day": DEFAULT_STICKMAN_DAILY_LIMIT,
            "slot_times_vn": list(DAILY_SLOT_TIMES),
            "pillar_rotation": list(DAILY_PILLAR_ROTATION),
            "today_status": {
                "local_date": slot["local_date"],
                "count_today": slot["count_today"],
                "remaining_today": slot["remaining_today"],
                "next_pillar": slot["preferred_pillar"],
            },
        },
        "topic_bank": {
            "path": str(TOPIC_BANK_FILE),
            "total_episodes": len(episodes),
            "unseen_episodes": unseen_count,
        },
        "auto_idea_generator": list_idea_pool_stats(),
        "code_engine_styles_count": len(CODE_ENGINE_STYLES),
        "story_formats_count": len(STORY_FORMATS),
        "output_root": str(STICKMAN_OUTPUT_ROOT),
        "isolation_note": "Bot Stickman độc lập 100%, khóa kênh đăng tiktok_2 (@stickman.what_if) + yt_stickman (YouTube Stickman), 0% ảnh hưởng tới emulator_bot, yt_main hay tiktok_1.",
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0 if payload["ok"] else 1


def _cmd_styles(_args: argparse.Namespace) -> int:
    print(f"=== Code Engine B ({len(CODE_ENGINE_STYLES)} phong cách Render Cục bộ $0 trong stickman_video_bot) ===")
    for sid, st in CODE_ENGINE_STYLES.items():
        boil_lbl = "boil-on-2s" if st.boil_on_2s else "smooth-1s"
        print(f"  - {sid}: {st.name} [{st.kaomei_equivalent} | {boil_lbl}] -> {st.description}")
    print(f"\n=== 8 Short-Form Story Formats (Story Grammar) ===")
    for fid, info in STORY_FORMATS.items():
        print(f"  - {fid}: {info['name']} (best_for={info['best_for']}) -> {info['plot_engine']}")
    print("\n=== Model Engine A (Xuất Prompt 4-Block cho Google Flow / Kling / Veo) ===")
    for aid, info in MODEL_ENGINE_A_STYLES.items():
        print(f"  - {aid}: {info['name']} -> {info['good_for']}")
    return 0


def _cmd_bank_list(args: argparse.Namespace) -> int:
    episodes = load_topic_bank(args.bank_path)
    store = SeenEpisodesStore(args.seen_file)
    slot = decide_daily_stickman_slot(store, daily_limit=DEFAULT_STICKMAN_DAILY_LIMIT)
    next_ep, next_src = select_or_generate_next_episode(
        store,
        bank_path=args.bank_path,
        preferred_pillar=slot["preferred_pillar"],
    )
    next_uid = next_ep["uid"] if next_ep else None

    print(
        f"=== Stickman What-If Topic Bank ({len(episodes)} curated | Today: {slot['count_today']}/{slot['daily_limit']} | "
        f"Next Pillar: {slot['preferred_pillar']} | Target: tiktok_2 @stickman.what_if) ==="
    )
    for idx, ep in enumerate(episodes, start=1):
        uid = ep["uid"]
        status = "SEEN" if store.is_seen(uid) else ("NEXT" if uid == next_uid else "NEW ")
        print(
            f"{idx:2d}. [{status}] {uid:<28} | {ep.get('style_id'):<21} | "
            f"{ep.get('story_archetype'):<18} | {ep.get('title')}"
        )
    if next_src == "auto_generated" and next_ep:
        print(
            f"\n[AUTO-GEN READY] Tập kế tiếp sẽ tự sinh từ idea_generator.py: "
            f"{next_ep['uid']} [{next_ep['style_id']} | {next_ep['story_archetype']}] -> {next_ep['title']}"
        )
    return 0


def _cmd_slot_status(args: argparse.Namespace) -> int:
    """Display today's 4-posts/day Stickman quota status, pillars covered, and exact next episode preview."""
    store = SeenEpisodesStore(args.seen_file)
    slot = decide_daily_stickman_slot(store, daily_limit=args.daily_limit)
    next_ep, next_source = select_or_generate_next_episode(
        store,
        bank_path=args.bank_path,
        preferred_pillar=slot["preferred_pillar"],
        prefer_fresh=args.prefer_fresh,
    )

    next_preview = None
    if next_ep is not None:
        proj = episode_to_project(next_ep, ratio="9:16", language="vi")
        audit = audit_stickman_project(proj)
        next_preview = {
            "uid": next_ep["uid"],
            "source": next_source,
            "pillar": next_ep["story_archetype"],
            "style_id": next_ep["style_id"],
            "thumbnail_headline": next_ep.get("thumbnail_headline"),
            "title": next_ep["title"],
            "rubric_score": audit.total_score,
            "rubric_passed": audit.passed,
        }

    payload = {
        "channel": "tiktok_2 (@stickman.what_if) + yt_stickman (YouTube)",
        "default_upload_channels": DEFAULT_STICKMAN_CHANNELS,
        "rule": ".agents/rules/stickman-auto-publish.md",
        "daily_schedule_vn": [
            {"slot": idx + 1, "time": DAILY_SLOT_TIMES[idx]}
            for idx in range(len(DAILY_SLOT_TIMES))
        ],
        "pillar_rotation_cycle": list(DAILY_PILLAR_ROTATION),
        "today": slot,
        "next_episode_preview": next_preview,
        "auto_generator_capacity": list_idea_pool_stats(),
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


def _cmd_gen_ideas(args: argparse.Namespace) -> int:
    """Auto-generate N fresh, non-duplicate, Rubric-verified Stickman episodes across pillars."""
    store = SeenEpisodesStore(args.seen_file)
    bank_episodes = load_topic_bank(args.bank_path)
    used_uids = store.seen_uids() | {str(ep.get("uid", "")) for ep in bank_episodes}
    history = store.history()
    avoid_style = store.last_style_id()

    if args.pillar == "all":
        pillars_seq = [DAILY_PILLAR_ROTATION[i % len(DAILY_PILLAR_ROTATION)] for i in range(args.count)]
    else:
        pillars_seq = [args.pillar for _ in range(args.count)]

    generated_list: list[dict] = []
    report_items: list[dict] = []

    for idx, pillar in enumerate(pillars_seq, start=1):
        ep = generate_fresh_episode(
            pillar=pillar,
            seen_uids=used_uids,
            seen_records=history,
            avoid_style=avoid_style,
        )
        proj = episode_to_project(ep, ratio=args.ratio, language=args.lang)
        audit = audit_stickman_project(proj)
        used_uids.add(ep["uid"])
        avoid_style = ep["style_id"]
        history.append(
            {
                "uid": ep["uid"],
                "slug": ep["slug"],
                "title": ep["title"],
                "style_id": ep["style_id"],
                "archetype": ep["story_archetype"],
            }
        )
        generated_list.append(ep)
        report_items.append(
            {
                "index": idx,
                "uid": ep["uid"],
                "pillar": ep["story_archetype"],
                "style_id": ep["style_id"],
                "thumbnail": f"{ep.get('thumbnail_headline')} | {ep.get('thumbnail_subline')}",
                "title": ep["title"],
                "shots": len(ep.get("shots", [])),
                "rubric_score": audit.total_score,
                "rubric_passed": audit.passed,
                "fatal_errors": audit.fatal_errors,
            }
        )

    saved_count = 0
    if args.save_to_bank:
        saved_count = append_episodes_to_bank(generated_list, bank_path=args.bank_path)

    if args.json:
        print(
            json.dumps(
                {
                    "generated_count": len(report_items),
                    "saved_to_bank": saved_count,
                    "ideas": report_items,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print(f"=== Tự Động Sinh {len(report_items)} Chủ Đề Stickman Mới Mẻ (Target: tiktok_2 @stickman.what_if) ===")
        for item in report_items:
            ok_lbl = "PASS" if item["rubric_passed"] else "FAIL"
            print(
                f"{item['index']:2d}. [{ok_lbl} {item['rubric_score']}/100] [{item['pillar']:<18} | {item['style_id']:<21}] "
                f"{item['uid']}"
            )
            print(f"    Title: {item['title']}")
            print(f"    Thumb: {item['thumbnail']}")
        if args.save_to_bank:
            print(f"\nĐã lưu thêm {saved_count} tập mới vào {args.bank_path}")

    all_passed = all(i["rubric_passed"] for i in report_items)
    return 0 if all_passed else 1


def _write_project_artifacts(project: StickmanProject, project_dir: Path) -> dict[str, Path]:
    project_dir.mkdir(parents=True, exist_ok=True)
    proj_json = project.save_json(project_dir / "project.json")
    prompts_md = project_dir / "model_a_prompts.md"
    prompts_md.write_text(export_model_a_prompt_pack(project), encoding="utf-8")
    pub_md = project_dir / "publishing_kit.md"
    pub_md.write_text(export_publishing_kit(project), encoding="utf-8")
    return {"project_json": proj_json, "model_a_prompts": prompts_md, "publishing_kit": pub_md}


def _parse_channels(raw: str | None) -> list[str]:
    if not raw:
        return list(DEFAULT_STICKMAN_CHANNELS)
    return [c.strip() for c in raw.split(",") if c.strip()] or list(DEFAULT_STICKMAN_CHANNELS)


def _cmd_plan(args: argparse.Namespace) -> int:
    project = build_project_from_topic(
        topic=args.topic,
        slug=args.slug,
        style_id=args.style,
        archetype=args.archetype,
        ratio=args.ratio,
        language=args.lang,
        series_tag=args.series_tag,
        thumbnail_headline=args.thumb_headline,
        story_format=args.story_format,
    )
    proj_dir = Path(args.output_root) / project.slug
    files = _write_project_artifacts(project, proj_dir)
    audit = audit_stickman_project(project)
    (proj_dir / "rubric.json").write_text(json.dumps(audit.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Planned Stickman Project: {project.slug}")
    print(f"  Style={project.style_id} | Ratio={project.ratio} | Lang={project.language} | Voice={project.voice}")
    print(f"  Shots={len(project.shots)} | Rubric={audit.total_score}/100 (passed={audit.passed})")
    for k, p in files.items():
        print(f"  - {k}: {p}")
    return 0


def _cmd_audit(args: argparse.Namespace) -> int:
    project = StickmanProject.load_json(args.project_json)
    audit = audit_stickman_project(project)
    print(json.dumps(audit.to_dict(), ensure_ascii=False, indent=2))
    return 0 if audit.passed else 1


def _cmd_preview(args: argparse.Namespace) -> int:
    project = StickmanProject.load_json(args.project_json)
    audit = audit_stickman_project(project)
    if not audit.passed and not args.allow_low_rubric:
        print(f"BLOCKED by QA Gate: Rubric={audit.total_score}/100 | fatal={audit.fatal_errors}", file=sys.stderr)
        return 1
    out_dir = args.project_json.parent
    result = render_stickman_video(
        project=project,
        output_dir=out_dir,
        preview_only=True,
        preview_seconds=args.seconds,
        use_synthetic_voice=args.synthetic_voice,
        render_engine=args.engine,
        fps_override=args.fps,
        workers=args.workers,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def _cmd_render(args: argparse.Namespace) -> int:
    project = StickmanProject.load_json(args.project_json)
    audit = audit_stickman_project(project)
    if not audit.passed and not args.allow_low_rubric:
        print(f"BLOCKED by QA Gate: Rubric={audit.total_score}/100 | fatal={audit.fatal_errors}", file=sys.stderr)
        return 1
    out_dir = args.project_json.parent
    _write_project_artifacts(project, out_dir)
    (out_dir / "rubric.json").write_text(json.dumps(audit.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
    result = render_stickman_video(
        project=project,
        output_dir=out_dir,
        preview_only=False,
        use_synthetic_voice=args.synthetic_voice,
        render_engine=args.engine,
        fps_override=args.fps,
        workers=args.workers,
    )
    manifest_path = write_publish_manifest(
        project,
        Path(result["video_path"]),
        out_dir,
        target_channels=_parse_channels(args.channels),
    )
    result["rubric_score"] = audit.total_score
    result["manifest_path"] = str(manifest_path)
    (out_dir / "render_manifest.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def _cmd_quick(args: argparse.Namespace) -> int:
    project = build_project_from_topic(
        topic=args.topic,
        slug=args.slug,
        style_id=args.style,
        archetype=args.archetype,
        ratio=args.ratio,
        language=args.lang,
        series_tag=args.series_tag,
        thumbnail_headline=args.thumb_headline,
        story_format=args.story_format,
    )
    proj_dir = Path(args.output_root) / project.slug
    _write_project_artifacts(project, proj_dir)
    audit = audit_stickman_project(project)
    (proj_dir / "rubric.json").write_text(json.dumps(audit.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
    if not audit.passed:
        print(f"BLOCKED by QA Gate: Rubric={audit.total_score}/100 | fatal={audit.fatal_errors}", file=sys.stderr)
        return 1

    preview_res = render_stickman_video(
        project=project,
        output_dir=proj_dir,
        preview_only=True,
        preview_seconds=args.preview_seconds,
        use_synthetic_voice=args.synthetic_voice,
        render_engine=args.engine,
        fps_override=args.fps,
        workers=args.workers,
    )
    summary = {"slug": project.slug, "rubric_score": audit.total_score, "preview": preview_res}
    if args.full:
        full_res = render_stickman_video(
            project=project,
            output_dir=proj_dir,
            preview_only=False,
            use_synthetic_voice=args.synthetic_voice,
            render_engine=args.engine,
            fps_override=args.fps,
            workers=args.workers,
        )
        manifest_path = write_publish_manifest(
            project,
            Path(full_res["video_path"]),
            proj_dir,
            target_channels=_parse_channels(args.channels),
        )
        full_res["manifest_path"] = str(manifest_path)
        summary["full"] = full_res
        (proj_dir / "render_manifest.json").write_text(json.dumps(full_res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


def _cmd_run_once(args: argparse.Namespace) -> int:
    """Autonomous 4-posts/day Stickman Bot cycle: Daily Slot Check -> Pick/Auto-Gen -> QA -> Render -> Manifest -> Optional Upload."""
    store = SeenEpisodesStore(args.seen_file)
    slot = decide_daily_stickman_slot(store, daily_limit=args.daily_limit)

    if slot["limit_reached"] and not args.force_daily_limit and not args.topic and not args.uid:
        print(f"[STICKMAN BOT] SKIP: {slot['reason']}", flush=True)
        return 0

    chosen_uid: str | None = None
    ep_source = "custom_topic"

    if args.topic:
        project = build_project_from_topic(
            topic=args.topic,
            slug=args.slug,
            style_id=args.style or "S1_IFVERSE_NOIR",
            archetype=args.archetype,
            ratio=args.ratio,
            language=args.lang,
            series_tag=args.series_tag,
        )
        chosen_uid = project.slug
    else:
        preferred_pillar = slot["preferred_pillar"] if args.pillar == "auto" else args.pillar
        ep, ep_source = select_or_generate_next_episode(
            store,
            bank_path=args.bank_path,
            target_uid=args.uid,
            preferred_pillar=preferred_pillar,
            preferred_style=args.style,
            allow_seen=args.allow_seen,
            prefer_fresh=args.prefer_fresh,
        )
        if ep is None:
            print(f"[STICKMAN BOT] Không tìm thấy tập '{args.uid}' (trạng thái: {ep_source}).", file=sys.stderr)
            return 1
        chosen_uid = str(ep["uid"])
        project = episode_to_project(
            ep,
            ratio=args.ratio,
            language=args.lang,
            style_override=args.style,
        )

    proj_dir = Path(args.output_root) / project.slug
    _write_project_artifacts(project, proj_dir)
    audit = audit_stickman_project(project)
    (proj_dir / "rubric.json").write_text(json.dumps(audit.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"[STICKMAN BOT] Slot=#{slot['slot_index']}/{args.daily_limit} | Source={ep_source} | "
        f"Pillar={project.story_archetype} | Episode={chosen_uid} | Style={project.style_id} | "
        f"Ratio={project.ratio} | Voice={project.voice} | Rubric={audit.total_score}/100 (passed={audit.passed})",
        flush=True,
    )
    if not audit.passed:
        print(f"BLOCKED by QA Gate: fatal={audit.fatal_errors}", file=sys.stderr)
        return 1

    preview_res = None
    if not args.skip_preview:
        preview_res = render_stickman_video(
            project=project,
            output_dir=proj_dir,
            preview_only=True,
            preview_seconds=args.preview_seconds,
            use_synthetic_voice=args.synthetic_voice,
            render_engine=args.engine,
            fps_override=args.fps,
            workers=args.workers,
        )

    full_res = render_stickman_video(
        project=project,
        output_dir=proj_dir,
        preview_only=False,
        use_synthetic_voice=args.synthetic_voice,
        render_engine=args.engine,
        fps_override=args.fps,
        workers=args.workers,
    )
    target_channels = _parse_channels(args.channels)
    manifest_path = write_publish_manifest(
        project,
        Path(full_res["video_path"]),
        proj_dir,
        target_channels=target_channels,
    )
    full_res["rubric_score"] = audit.total_score
    full_res["manifest_path"] = str(manifest_path)
    full_res["target_channels"] = target_channels
    full_res["source"] = ep_source
    (proj_dir / "render_manifest.json").write_text(json.dumps(full_res, ensure_ascii=False, indent=2), encoding="utf-8")

    if args.commit_seen and chosen_uid:
        store.mark_seen(
            chosen_uid,
            {
                "slug": project.slug,
                "title": project.title,
                "style_id": project.style_id,
                "archetype": project.story_archetype,
                "source": ep_source,
                "rubric_score": audit.total_score,
                "video_path": full_res["video_path"],
                "target_channels": target_channels,
            },
        )
        store.save()

    summary: dict = {
        "slot_index": slot["slot_index"],
        "daily_limit": args.daily_limit,
        "source": ep_source,
        "uid": chosen_uid,
        "slug": project.slug,
        "pillar": project.story_archetype,
        "rubric_score": audit.total_score,
        "target_channels": target_channels,
        "preview": preview_res,
        "full": full_res,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2), flush=True)

    if args.auto_upload or args.upload_live:
        mode_lbl = "LIVE" if args.upload_live else "DRY-RUN"
        print(f"--- STICKMAN UPLOADER ({mode_lbl} | channels={target_channels}) ---", flush=True)
        up_out = run_stickman_upload(
            slug=project.slug,
            live=args.upload_live,
            schedule_mode=args.upload_schedule,
            channels=target_channels,
            privacy_override=args.upload_privacy,
            watch_dir=Path(args.output_root),
        )
        print(up_out, flush=True)

    return 0


def _cmd_upload(args: argparse.Namespace) -> int:
    if args.queue:
        print(run_stickman_queue(watch_dir=Path(args.output_root)), flush=True)
        return 0
    out = run_stickman_upload(
        slug=args.slug,
        live=args.live,
        schedule_mode=args.schedule_mode,
        channels=_parse_channels(args.channels),
        privacy_override=args.privacy_override,
        watch_dir=Path(args.output_root),
        max_videos=args.max_videos,
    )
    print(out, flush=True)
    return 0


def _cmd_list(args: argparse.Namespace) -> int:
    root = Path(args.output_root)
    if not root.exists():
        print("Chưa có dự án stickman nào.")
        return 0
    found = sorted(root.glob("*/project.json"))
    if not found:
        print("Chưa có dự án stickman nào.")
        return 0
    for pj in found:
        p = StickmanProject.load_json(pj)
        has_full = (pj.parent / "final_video.mp4").exists()
        has_prev = (pj.parent / "preview_20s.mp4").exists()
        has_man = (pj.parent / "publish_manifest.json").exists()
        print(
            f"- {p.slug} [{p.style_id} | {p.ratio} | {p.language}] "
            f"preview={'YES' if has_prev else 'NO'} full={'YES' if has_full else 'NO'} "
            f"manifest={'YES' if has_man else 'NO'} -> {pj.parent}"
        )
    return 0


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    default_channels_csv = ",".join(DEFAULT_STICKMAN_CHANNELS)
    parser = argparse.ArgumentParser(
        description="Stickman Video Bot Riêng Biệt (Độc lập 100% — 4 bài/ngày mượt 60 FPS Chrome Skia Canvas, caption hỏi chọn phe riêng từng tập, đăng tiktok_2 @stickman.what_if + yt_stickman)"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_doc = sub.add_parser("doctor", help="Kiểm tra FFmpeg, Chrome Skia, Pillow, numpy, edge-tts, font, hạn mức 4 bài/ngày & kho chủ đề")
    p_doc.set_defaults(func=_cmd_doctor)

    p_st = sub.add_parser("styles", help="Liệt kê 8 phong cách Code Engine B, 8 Story Formats & 9 phong cách Model Engine A")
    p_st.set_defaults(func=_cmd_styles)

    p_bank = sub.add_parser("bank-list", help="Xem kho chủ đề Stickman What-If & trạng thái đã làm/chưa làm")
    p_bank.add_argument("--bank-path", type=Path, default=TOPIC_BANK_FILE)
    p_bank.add_argument("--seen-file", type=Path, default=SEEN_EPISODES_FILE)
    p_bank.set_defaults(func=_cmd_bank_list)

    p_slot = sub.add_parser("slot-status", help="Xem trạng thái 4 bài/ngày hôm nay & xem trước tập kế tiếp sẽ chạy/tự sinh")
    p_slot.add_argument("--daily-limit", type=int, default=DEFAULT_STICKMAN_DAILY_LIMIT)
    p_slot.add_argument("--prefer-fresh", action="store_true", help="Xem trước tập tự sinh mới từ idea_generator.py")
    p_slot.add_argument("--bank-path", type=Path, default=TOPIC_BANK_FILE)
    p_slot.add_argument("--seen-file", type=Path, default=SEEN_EPISODES_FILE)
    p_slot.set_defaults(func=_cmd_slot_status)

    p_gen = sub.add_parser("gen-ideas", help="Tự động sinh N chủ đề Stickman mới mẻ, không trùng và tự kiểm duyệt Rubric >= 80")
    p_gen.add_argument("--count", type=int, default=4, help="Số chủ đề mới muốn sinh (mặc định 4 để đủ 4 trụ cột)")
    p_gen.add_argument(
        "--pillar",
        choices=["all", "what_if", "explainer", "prehistoric_satire", "survival_clock"],
        default="all",
        help="Chọn trụ cột nội dung hoặc 'all' để xoay vòng đủ 4 trụ cột",
    )
    p_gen.add_argument("--ratio", choices=list(RATIO_DIMENSIONS), default="9:16")
    p_gen.add_argument("--lang", choices=["vi", "en"], default="vi")
    p_gen.add_argument("--save-to-bank", action="store_true", help="Lưu nối tiếp các chủ đề mới sinh vào stickman_topics_bank.json")
    p_gen.add_argument("--json", action="store_true", help="Xuất định dạng JSON")
    p_gen.add_argument("--bank-path", type=Path, default=TOPIC_BANK_FILE)
    p_gen.add_argument("--seen-file", type=Path, default=SEEN_EPISODES_FILE)
    p_gen.set_defaults(func=_cmd_gen_ideas)

    p_run = sub.add_parser("run-once", help="Chạy tự động 1 tập Stickman mới (giới hạn 4 bài/ngày -> chọn/tự sinh -> QA -> Render 60fps -> tiktok_2)")
    p_run.add_argument("--uid", default=None, help="Chỉ định 1 mã tập cụ thể trong kho hoặc fresh blueprints")
    p_run.add_argument("--topic", default=None, help="Hoặc nhập nhanh ý tưởng tùy chỉnh thay vì lấy từ kho/tự sinh")
    p_run.add_argument("--slug", default=None)
    p_run.add_argument("--style", choices=list(CODE_ENGINE_STYLES), default=None)
    p_run.add_argument("--archetype", choices=["what_if", "explainer", "survival_clock", "prehistoric_satire"], default="what_if")
    p_run.add_argument(
        "--pillar",
        choices=["auto", "what_if", "explainer", "prehistoric_satire", "survival_clock"],
        default="auto",
        help="Trụ cột ưu tiên cho slot hôm nay (mặc định 'auto' xoay vòng đều đủ 4 trụ cột qua các ngày)",
    )
    p_run.add_argument("--daily-limit", type=int, default=DEFAULT_STICKMAN_DAILY_LIMIT, help="Trần cứng số bài/ngày (mặc định 4, đặt 0 để tắt)")
    p_run.add_argument("--force-daily-limit", action="store_true", help="Bỏ qua trần ngày nếu muốn chạy thêm thủ công")
    p_run.add_argument("--prefer-fresh", action="store_true", help="Bỏ qua kho tĩnh và ép tự sinh chủ đề hoàn toàn mới từ idea_generator.py")
    p_run.add_argument("--ratio", choices=list(RATIO_DIMENSIONS), default="9:16")
    p_run.add_argument("--lang", choices=["vi", "en"], default="vi")
    p_run.add_argument("--series-tag", default="PART 1")
    p_run.add_argument("--channels", default=default_channels_csv, help="Kênh đăng đích (mặc định tiktok_2,yt_stickman; cấm yt_main/tiktok_1)")
    p_run.add_argument("--commit-seen", action="store_true", help="Lưu đánh dấu tập đã sản xuất vào seen_episodes.json")
    p_run.add_argument("--allow-seen", action="store_true", help="Cho phép chạy lại tập đã có trong seen_episodes.json")
    p_run.add_argument("--skip-preview", action="store_true", help="Bỏ qua bước xuất riêng preview_20s.mp4 để chạy nhanh hơn")
    p_run.add_argument("--preview-seconds", type=float, default=PREVIEW_MAX_SECONDS)
    p_run.add_argument("--auto-upload", action="store_true", help="Gọi uploader_bot chế độ DRY-RUN sau khi render")
    p_run.add_argument("--upload-live", action="store_true", help="Đăng thật lên kênh đích Stickman (mặc định tiktok_2,yt_stickman)")
    p_run.add_argument("--upload-schedule", choices=["now", "smart", "manifest"], default="now")
    p_run.add_argument("--upload-privacy", choices=["public", "private"], default=None)
    p_run.add_argument("--engine", choices=["canvas", "pillow"], default="canvas", help="Engine đồ họa: 'canvas' (Chrome Skia 60fps mượt, mặc định) hoặc 'pillow'")
    p_run.add_argument("--fps", type=int, default=None, help="Mặc định 60 cho canvas, 30 cho pillow")
    p_run.add_argument("--workers", type=int, default=4, help="Số tab Chrome Skia render song song (mặc định 4)")
    p_run.add_argument("--synthetic-voice", action="store_true")
    p_run.add_argument("--bank-path", type=Path, default=TOPIC_BANK_FILE)
    p_run.add_argument("--seen-file", type=Path, default=SEEN_EPISODES_FILE)
    p_run.add_argument("--output-root", type=Path, default=STICKMAN_OUTPUT_ROOT)
    p_run.set_defaults(func=_cmd_run_once)

    p_up = sub.add_parser("upload", help="Xem hàng đợi hoặc đăng video Stickman lên tiktok_2 + yt_stickman")
    p_up.add_argument("--queue", action="store_true", help="Chỉ hiển thị hàng đợi video trong output/stickman_videos/")
    p_up.add_argument("--slug", default=None, help="Chỉ định 1 thư mục video Stickman cụ thể")
    p_up.add_argument("--channels", default=default_channels_csv, help="Mặc định tiktok_2,yt_stickman")
    p_up.add_argument("--schedule-mode", choices=["now", "smart", "manifest"], default="now")
    p_up.add_argument("--privacy-override", choices=["public", "private"], default=None)
    p_up.add_argument("--max-videos", type=int, default=1)
    p_up.add_argument("--live", action="store_true", help="Đăng thật (mặc định DRY-RUN an toàn)")
    p_up.add_argument("--output-root", type=Path, default=STICKMAN_OUTPUT_ROOT)
    p_up.set_defaults(func=_cmd_upload)

    p_plan = sub.add_parser("plan", help="Bước 1: Lập kịch bản, project.json, Prompt Pack Engine A & Publishing Kit")
    p_plan.add_argument("--topic", required=True)
    p_plan.add_argument("--slug", default=None)
    p_plan.add_argument("--style", choices=list(CODE_ENGINE_STYLES), default="S1_IFVERSE_NOIR")
    p_plan.add_argument("--archetype", choices=["what_if", "explainer", "survival_clock", "prehistoric_satire"], default="what_if")
    p_plan.add_argument("--ratio", choices=list(RATIO_DIMENSIONS), default="9:16")
    p_plan.add_argument("--lang", choices=["vi", "en"], default="vi")
    p_plan.add_argument("--series-tag", default="PART 1")
    p_plan.add_argument("--thumb-headline", default=None)
    p_plan.add_argument("--story-format", choices=list(STORY_FORMATS), default=None, help="Chọn 1 trong 8 Short-Form Story Formats")
    p_plan.add_argument("--output-root", type=Path, default=STICKMAN_OUTPUT_ROOT)
    p_plan.set_defaults(func=_cmd_plan)

    p_aud = sub.add_parser("audit", help="Bước 2: Chấm điểm Rubric 100 điểm & kiểm tra Font/Voice/Safe Zone")
    p_aud.add_argument("project_json", type=Path)
    p_aud.set_defaults(func=_cmd_audit)

    p_prev = sub.add_parser("preview", help="Bước 3: Render bản xem thử 20 giây có tiếng + ảnh QA Contact Sheet")
    p_prev.add_argument("project_json", type=Path)
    p_prev.add_argument("--seconds", type=float, default=PREVIEW_MAX_SECONDS)
    p_prev.add_argument("--allow-low-rubric", action="store_true")
    p_prev.add_argument("--engine", choices=["canvas", "pillow"], default="canvas")
    p_prev.add_argument("--fps", type=int, default=None)
    p_prev.add_argument("--workers", type=int, default=4)
    p_prev.add_argument("--synthetic-voice", action="store_true")
    p_prev.set_defaults(func=_cmd_preview)

    p_ren = sub.add_parser("render", help="Bước 4: Render full video MP4 + Thumbnail + QA Sheet + publish_manifest.json (tiktok_2,yt_stickman)")
    p_ren.add_argument("project_json", type=Path)
    p_ren.add_argument("--channels", default=default_channels_csv)
    p_ren.add_argument("--engine", choices=["canvas", "pillow"], default="canvas")
    p_ren.add_argument("--fps", type=int, default=None)
    p_ren.add_argument("--workers", type=int, default=4)
    p_ren.add_argument("--allow-low-rubric", action="store_true")
    p_ren.add_argument("--synthetic-voice", action="store_true")
    p_ren.set_defaults(func=_cmd_render)

    p_qk = sub.add_parser("quick", help="Chạy trọn gói plan -> audit -> preview 20s (thêm --full để xuất full video + manifest)")
    p_qk.add_argument("--topic", required=True)
    p_qk.add_argument("--slug", default=None)
    p_qk.add_argument("--style", choices=list(CODE_ENGINE_STYLES), default="S1_IFVERSE_NOIR")
    p_qk.add_argument("--archetype", choices=["what_if", "explainer", "survival_clock", "prehistoric_satire"], default="what_if")
    p_qk.add_argument("--ratio", choices=list(RATIO_DIMENSIONS), default="9:16")
    p_qk.add_argument("--lang", choices=["vi", "en"], default="vi")
    p_qk.add_argument("--series-tag", default="PART 1")
    p_qk.add_argument("--thumb-headline", default=None)
    p_qk.add_argument("--story-format", choices=list(STORY_FORMATS), default=None, help="Chọn 1 trong 8 Short-Form Story Formats")
    p_qk.add_argument("--channels", default=default_channels_csv)
    p_qk.add_argument("--preview-seconds", type=float, default=PREVIEW_MAX_SECONDS)
    p_qk.add_argument("--full", action="store_true")
    p_qk.add_argument("--engine", choices=["canvas", "pillow"], default="canvas")
    p_qk.add_argument("--fps", type=int, default=None)
    p_qk.add_argument("--workers", type=int, default=4)
    p_qk.add_argument("--synthetic-voice", action="store_true")
    p_qk.add_argument("--output-root", type=Path, default=STICKMAN_OUTPUT_ROOT)
    p_qk.set_defaults(func=_cmd_quick)

    p_ls = sub.add_parser("list", help="Liệt kê các dự án stickman đã tạo trong output/stickman_videos/")
    p_ls.add_argument("--output-root", type=Path, default=STICKMAN_OUTPUT_ROOT)
    p_ls.set_defaults(func=_cmd_list)

    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
