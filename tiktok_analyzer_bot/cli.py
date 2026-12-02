from __future__ import annotations

import argparse
from datetime import datetime
import json
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tiktok_analyzer_bot.analyzer import analyze_case_study, audit_case_integrity
from tiktok_analyzer_bot.config import ANALYZER_DATA_ROOT, SKILLS_ROOT
from tiktok_analyzer_bot.schemas import (
    AnalysisCaseStudy,
    ContentAnatomy,
    FrameBeat,
    MechanismAnatomy,
    ObservedPost,
    ProductionAnatomy,
)
from tiktok_analyzer_bot.synthesizer import (
    render_deep_analysis_markdown,
    render_production_blueprint_markdown,
    synthesize_skill_bundle,
)


def _cmd_init_case(args: argparse.Namespace) -> int:
    case_dir = Path(args.output_root) / args.slug
    json_path = case_dir / "videos_breakdown.json"
    if json_path.exists() and not args.overwrite:
        print(f"ERROR: {json_path} đã tồn tại (dùng --overwrite để ghi đè).", file=sys.stderr)
        return 1

    urls = [u.strip() for u in args.urls if u.strip()]
    posts = [
        ObservedPost(
            post_id=f"post_{i}",
            input_url=url,
            resolved_url=url,
            author_handle="@handle_placeholder",
            author_display_name="",
            posted_date=None,
            media_type="video",
            archetype_key="video_breakdown",
            duration_sec=None,
            slide_count=None,
            views=None,
            likes=0,
            comments_count=0,
            bookmarks=0,
            shares=0,
            sound_name=None,
            labels_or_anchors=None,
            caption="",
            hashtags=[],
            beats=[
                FrameBeat(
                    position="00:01",
                    role="Hook",
                    visual_layout="Mô tả trực tiếp khung hình quan sát được",
                    burnt_in_text=[],
                    overlay_elements=[],
                    mechanics="Cơ chế chặn lướt 0-3s",
                )
            ],
            comments=[],
            content=ContentAnatomy(
                niche="",
                sub_niche="",
                funnel_stage="TOFU",
                hook_visual="",
                hook_text="",
                hook_verbal_or_audio="",
                story_arc_type="",
                value_proposition="",
                target_audience="",
            ),
            production=ProductionAnatomy(media_type="video"),
            mechanism=MechanismAnatomy(),
        )
        for i, url in enumerate(urls, start=1)
    ]

    case = AnalysisCaseStudy(
        case_slug=args.slug,
        case_title=args.title,
        ecosystem_theme=args.theme,
        analyzed_at=datetime.now().strftime("%Y-%m-%d"),
        source_urls=urls,
        posts=posts,
    )
    case.save_json(json_path)
    print(f"Initialized case study template at: {json_path}")
    return 0


def _cmd_audit_case(args: argparse.Namespace) -> int:
    case = AnalysisCaseStudy.load_json(args.case_json)
    result = audit_case_integrity(case)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["valid"] else 1


def _cmd_analyze(args: argparse.Namespace) -> int:
    case = AnalysisCaseStudy.load_json(args.case_json)
    report = analyze_case_study(case)

    out_dir = Path(args.out_dir) if args.out_dir else args.case_json.parent
    out_dir.mkdir(parents=True, exist_ok=True)

    summary_path = out_dir / "analysis_summary.json"
    report_md_path = out_dir / "deep_analysis_report.md"
    blueprint_md_path = out_dir / "production_blueprint.md"

    summary_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    report_md_path.write_text(render_deep_analysis_markdown(case, report), encoding="utf-8")
    blueprint_md_path.write_text(render_production_blueprint_markdown(case, report), encoding="utf-8")

    totals = report["totals"]
    cp = report["comment_psychology"]
    print(f"=== TikTok Deep Format Analysis: {case.case_title} ===")
    print(
        f"Posts: {totals['posts']} | Creators: {totals['unique_creators']} | Archetypes: {totals['archetype_count']}"
    )
    print(
        f"Totals: {totals['total_likes']} likes | {totals['total_bookmarks']} saves "
        f"({totals['weighted_save_to_like_pct']}% Save/Like) | {totals['total_shares']} shares | "
        f"{totals['total_comments_inspected']} inspected comments ({cp['lead_learn_pct']}% lead intent)"
    )
    for key, arc in report["archetypes"].items():
        print(
            f"  - Archetype [{key}]: {arc['post_count']} posts | creators={arc['creators']} | "
            f"avg Save/Like={arc['avg_save_to_like_pct']}%"
        )
    print(f"Wrote: {summary_path}")
    print(f"Wrote: {report_md_path}")
    print(f"Wrote: {blueprint_md_path}")
    return 0


def _cmd_extract_skill(args: argparse.Namespace) -> int:
    case = AnalysisCaseStudy.load_json(args.case_json)
    report = analyze_case_study(case)
    target_dir = Path(args.write_dir) if args.write_dir else (SKILLS_ROOT / args.skill_name)
    written = synthesize_skill_bundle(
        case=case,
        report=report,
        skill_name=args.skill_name,
        archetype_filter=args.archetype,
        output_dir=target_dir,
        overwrite=args.overwrite,
    )
    print(f"Synthesized skill '{args.skill_name}' (archetype={args.archetype}):")
    for label, path in written.items():
        print(f"  - {label}: {path}")
    return 0


def _cmd_list_cases(args: argparse.Namespace) -> int:
    root = Path(args.data_root)
    if not root.exists():
        print("No analyzer cases directory found.")
        return 0
    cases = sorted(root.glob("*/videos_breakdown.json"))
    if not cases:
        print("No analyzed cases yet.")
        return 0
    for path in cases:
        try:
            case = AnalysisCaseStudy.load_json(path)
            print(
                f"- {case.case_slug}: {case.case_title} ({len(case.posts)} posts, analyzed {case.analyzed_at}) -> {path}"
            )
        except Exception as exc:  # pragma: no cover
            print(f"- {path}: ERROR loading ({exc})")
    return 0


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(
        description="Bot Phân tích Chuyên sâu Nội dung — Cách làm — Cách hoạt động TikTok & Rút ra Skill"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init-case", help="Khởi tạo thư mục case study & file videos_breakdown.json mẫu")
    p_init.add_argument("--slug", required=True)
    p_init.add_argument("--title", required=True)
    p_init.add_argument("--theme", default="")
    p_init.add_argument("--urls", nargs="+", required=True)
    p_init.add_argument("--output-root", type=Path, default=ANALYZER_DATA_ROOT)
    p_init.add_argument("--overwrite", action="store_true")
    p_init.set_defaults(func=_cmd_init_case)

    p_audit = sub.add_parser("audit-case", help="Kiểm tra tính toàn vẹn dữ liệu, hashtag & Safe Zone của case JSON")
    p_audit.add_argument("case_json", type=Path)
    p_audit.set_defaults(func=_cmd_audit_case)

    p_analyze = sub.add_parser("analyze", help="Chạy phân tích 3 trụ cột và xuất báo cáo + production blueprint")
    p_analyze.add_argument("case_json", type=Path)
    p_analyze.add_argument("--out-dir", type=Path, default=None)
    p_analyze.set_defaults(func=_cmd_analyze)

    p_extract = sub.add_parser("extract-skill", help="Tổng hợp Workspace Skill mẫu từ case study đã phân tích")
    p_extract.add_argument("case_json", type=Path)
    p_extract.add_argument("--skill-name", required=True)
    p_extract.add_argument("--archetype", default="all")
    p_extract.add_argument("--write-dir", type=Path, default=None)
    p_extract.add_argument("--overwrite", action="store_true")
    p_extract.set_defaults(func=_cmd_extract_skill)

    p_list = sub.add_parser("list-cases", help="Liệt kê các case study đã phân tích")
    p_list.add_argument("--data-root", type=Path, default=ANALYZER_DATA_ROOT)
    p_list.set_defaults(func=_cmd_list_cases)

    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
