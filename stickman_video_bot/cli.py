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
    VOICE_PROFILES,
    resolve_font_path,
)
from stickman_video_bot.schemas import StickmanProject
from stickman_video_bot.story_engine import (
    build_project_from_topic,
    export_model_a_prompt_pack,
    export_publishing_kit,
)


def _cmd_doctor(_args: argparse.Namespace) -> int:
    checks: dict[str, bool] = {}
    for exe in ("ffmpeg", "ffprobe"):
        try:
            subprocess.run([exe, "-version"], capture_output=True, check=True)
            checks[exe] = True
        except Exception:
            checks[exe] = False
    for mod in ("PIL", "numpy", "edge_tts"):
        try:
            __import__(mod)
            checks[mod] = True
        except Exception:
            checks[mod] = False
    for fkind in ("display", "bold", "mono"):
        try:
            checks[f"font_{fkind}"] = resolve_font_path(fkind).exists()
        except Exception:
            checks[f"font_{fkind}"] = False

    payload = {
        "ok": all(checks.values()),
        "checks": checks,
        "voices": VOICE_PROFILES,
        "output_root": str(STICKMAN_OUTPUT_ROOT),
        "isolation_note": "Hoàn toàn độc lập với emulator_bot, remotion_renderer, custom_video_bot và uploader_bot.",
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0 if payload["ok"] else 1


def _cmd_styles(_args: argparse.Namespace) -> int:
    print("=== Code Engine B (Render Cục bộ $0 trong stickman_video_bot) ===")
    for sid, st in CODE_ENGINE_STYLES.items():
        print(f"  - {sid}: {st.name} [{st.kaomei_equivalent}] -> {st.description}")
    print("\n=== Model Engine A (Xuất Prompt 4-Block cho Google Flow / Kling / Veo) ===")
    for aid, info in MODEL_ENGINE_A_STYLES.items():
        print(f"  - {aid}: {info['name']} -> {info['good_for']}")
    return 0


def _write_project_artifacts(project: StickmanProject, project_dir: Path) -> dict[str, Path]:
    project_dir.mkdir(parents=True, exist_ok=True)
    proj_json = project.save_json(project_dir / "project.json")
    prompts_md = project_dir / "model_a_prompts.md"
    prompts_md.write_text(export_model_a_prompt_pack(project), encoding="utf-8")
    pub_md = project_dir / "publishing_kit.md"
    pub_md.write_text(export_publishing_kit(project), encoding="utf-8")
    return {"project_json": proj_json, "model_a_prompts": prompts_md, "publishing_kit": pub_md}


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
    )
    result["rubric_score"] = audit.total_score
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
    )
    summary = {"slug": project.slug, "rubric_score": audit.total_score, "preview": preview_res}
    if args.full:
        full_res = render_stickman_video(
            project=project,
            output_dir=proj_dir,
            preview_only=False,
            use_synthetic_voice=args.synthetic_voice,
        )
        summary["full"] = full_res
        (proj_dir / "render_manifest.json").write_text(json.dumps(full_res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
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
        print(
            f"- {p.slug} [{p.style_id} | {p.ratio} | {p.language}] "
            f"preview={'YES' if has_prev else 'NO'} full={'YES' if has_full else 'NO'} -> {pj.parent}"
        )
    return 0


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(
        description="Stickman Video Director Bot (Nhánh độc lập — lấy cảm hứng từ @IfverseTales, @stickknowsmedia & kaomei/stickman-video-director)"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_doc = sub.add_parser("doctor", help="Kiểm tra FFmpeg, Pillow, numpy, edge-tts và font hệ thống")
    p_doc.set_defaults(func=_cmd_doctor)

    p_st = sub.add_parser("styles", help="Liệt kê 5 phong cách Code Engine B & 9 phong cách Model Engine A")
    p_st.set_defaults(func=_cmd_styles)

    p_plan = sub.add_parser("plan", help="Bước 1: Lập kịch bản, project.json, Prompt Pack Engine A & Publishing Kit")
    p_plan.add_argument("--topic", required=True, help="Ý tưởng / tiền đề (ví dụ: 'phản xạ của bạn nhanh gấp 10 lần')")
    p_plan.add_argument("--slug", default=None)
    p_plan.add_argument("--style", choices=list(CODE_ENGINE_STYLES), default="S1_IFVERSE_NOIR")
    p_plan.add_argument("--archetype", choices=["what_if", "explainer", "survival_clock", "prehistoric_satire"], default="what_if")
    p_plan.add_argument("--ratio", choices=list(RATIO_DIMENSIONS), default="9:16")
    p_plan.add_argument("--lang", choices=["vi", "en"], default="vi")
    p_plan.add_argument("--series-tag", default="PART 1")
    p_plan.add_argument("--thumb-headline", default=None)
    p_plan.add_argument("--output-root", type=Path, default=STICKMAN_OUTPUT_ROOT)
    p_plan.set_defaults(func=_cmd_plan)

    p_aud = sub.add_parser("audit", help="Bước 2: Chấm điểm Rubric 100 điểm & kiểm tra Font/Voice/Safe Zone")
    p_aud.add_argument("project_json", type=Path)
    p_aud.set_defaults(func=_cmd_audit)

    p_prev = sub.add_parser("preview", help="Bước 3: Render bản xem thử 20 giây có tiếng + ảnh QA Contact Sheet")
    p_prev.add_argument("project_json", type=Path)
    p_prev.add_argument("--seconds", type=float, default=PREVIEW_MAX_SECONDS)
    p_prev.add_argument("--allow-low-rubric", action="store_true")
    p_prev.add_argument("--synthetic-voice", action="store_true", help="Dùng âm thanh giả lập offline để test nhanh")
    p_prev.set_defaults(func=_cmd_preview)

    p_ren = sub.add_parser("render", help="Bước 4: Render full video MP4 + Thumbnail 16:9 + Cover 9:16 + QA Sheet")
    p_ren.add_argument("project_json", type=Path)
    p_ren.add_argument("--allow-low-rubric", action="store_true")
    p_ren.add_argument("--synthetic-voice", action="store_true")
    p_ren.set_defaults(func=_cmd_render)

    p_qk = sub.add_parser("quick", help="Chạy trọn gói plan -> audit -> preview 20s (thêm --full để xuất full video)")
    p_qk.add_argument("--topic", required=True)
    p_qk.add_argument("--slug", default=None)
    p_qk.add_argument("--style", choices=list(CODE_ENGINE_STYLES), default="S1_IFVERSE_NOIR")
    p_qk.add_argument("--archetype", choices=["what_if", "explainer", "survival_clock", "prehistoric_satire"], default="what_if")
    p_qk.add_argument("--ratio", choices=list(RATIO_DIMENSIONS), default="9:16")
    p_qk.add_argument("--lang", choices=["vi", "en"], default="vi")
    p_qk.add_argument("--series-tag", default="PART 1")
    p_qk.add_argument("--thumb-headline", default=None)
    p_qk.add_argument("--preview-seconds", type=float, default=PREVIEW_MAX_SECONDS)
    p_qk.add_argument("--full", action="store_true", help="Render luôn video đầy đủ + Thumbnail sau khi xong preview 20s")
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
