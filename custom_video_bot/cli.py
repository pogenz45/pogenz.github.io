from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from custom_video_bot.builder import build_video_script_from_brief
from custom_video_bot.config import (
    CUSTOM_OUTPUT_ROOT,
    DEFAULT_CHANNEL_NAME,
    DEFAULT_TTS_PROVIDER,
    DEFAULT_TTS_RATE,
    DEFAULT_TTS_VOICE,
)
from custom_video_bot.renderer import render_from_brief, trigger_uploader_bot
from custom_video_bot.schemas import CustomBeatInput, CustomVideoBrief


def _print_rubric_summary(script) -> None:
    print(f"Rubric Score: {script.rubric.total_score}/100 | passed={script.rubric.passed}", flush=True)
    for c in script.rubric.criteria:
        print(f"  - {c.name}: {c.score}/{c.max_score} ({c.notes})", flush=True)
    if script.rubric.fatal_errors:
        print("  FATAL ERRORS:", flush=True)
        for err in script.rubric.fatal_errors:
            print(f"    ! {err}", flush=True)
    failed_checks = [k for k, v in script.rubric.anti_flop_checks.items() if not v]
    if failed_checks:
        print(f"  ANTI-FLOP FAILED: {', '.join(failed_checks)}", flush=True)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(
        description="Custom TikTok/Shorts Video Studio (kết hợp luật Bot Content + engine Remotion/TTS Bot Emulator)"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # 1. init-brief
    p_init = sub.add_parser("init-brief", help="Sinh file brief JSON mẫu sẵn khung 5 beat để chỉnh sửa")
    p_init.add_argument("--slug", required=True)
    p_init.add_argument("--topic", required=True)
    p_init.add_argument("--hook-top", required=True)
    p_init.add_argument("--hook-bottom", required=True)
    p_init.add_argument("--funnel", choices=["TOFU", "BOFU"], default="TOFU")
    p_init.add_argument("--template", choices=["A", "B", "C", "D", "E"], default="A")
    p_init.add_argument("--niche", default="Công nghệ & AI")
    p_init.add_argument("--channel-name", default=DEFAULT_CHANNEL_NAME)
    p_init.add_argument("--out", type=Path, required=True)

    # 2. audit
    p_audit = sub.add_parser("audit", help="Kiểm duyệt & chấm điểm Rubric 100 điểm cho file brief JSON trước khi render")
    p_audit.add_argument("brief_path", type=Path)

    # 3. render
    p_render = sub.add_parser("render", help="Render video 1080x1920 từ file brief JSON")
    p_render.add_argument("brief_path", type=Path)
    p_render.add_argument("--output-root", type=Path, default=CUSTOM_OUTPUT_ROOT)
    p_render.add_argument("--renderer", choices=["auto", "remotion", "pillow"], default=None)
    p_render.add_argument("--tts-provider", choices=["auto", "cit", "edge"], default=None)
    p_render.add_argument("--voice", default=None)
    p_render.add_argument("--rate", default=None)
    p_render.add_argument("--channel-name", default=None)
    p_render.add_argument("--allow-low-rubric", action="store_true")
    p_render.add_argument("--auto-upload", action="store_true", help="Chạy uploader_bot (DRY-RUN mặc định)")
    p_render.add_argument("--upload-live", action="store_true", help="Cho phép uploader_bot đăng thật")
    p_render.add_argument("--upload-schedule", choices=["smart", "manifest", "now"], default="smart")
    p_render.add_argument("--upload-privacy", choices=["public", "private", "unlisted"], default=None)

    # 4. quick
    p_quick = sub.add_parser("quick", help="Dựng nhanh video từ tham số dòng lệnh không cần tự viết JSON")
    p_quick.add_argument("--slug", required=True)
    p_quick.add_argument("--topic", required=True)
    p_quick.add_argument("--hook-top", required=True)
    p_quick.add_argument("--hook-bottom", required=True)
    p_quick.add_argument("--points", default="", help="Các ý chính cách nhau bằng '|'")
    p_quick.add_argument("--comparisons", default="", help="Các cặp so sánh cách nhau bằng '|'")
    p_quick.add_argument("--steps", default="", help="Các bước hướng dẫn cách nhau bằng '|'")
    p_quick.add_argument("--hashtags", default="", help="4-5 hashtag sạch cách nhau dấu phẩy")
    p_quick.add_argument("--keyword", default="", help="Từ khóa kích hoạt Comment Loop")
    p_quick.add_argument("--funnel", choices=["TOFU", "BOFU"], default="TOFU")
    p_quick.add_argument("--template", choices=["A", "B", "C", "D", "E"], default="A")
    p_quick.add_argument("--niche", default="Công nghệ & AI")
    p_quick.add_argument("--channel-name", default=DEFAULT_CHANNEL_NAME)
    p_quick.add_argument("--renderer", choices=["auto", "remotion", "pillow"], default="auto")
    p_quick.add_argument("--tts-provider", choices=["auto", "cit", "edge"], default=DEFAULT_TTS_PROVIDER)
    p_quick.add_argument("--voice", default=DEFAULT_TTS_VOICE)
    p_quick.add_argument("--rate", default=DEFAULT_TTS_RATE)
    p_quick.add_argument("--avatar-image", default=None)
    p_quick.add_argument("--proof-image", default=None)
    p_quick.add_argument("--audit-only", action="store_true", help="Chỉ chấm điểm Rubric, chưa render")
    p_quick.add_argument("--auto-upload", action="store_true")
    p_quick.add_argument("--upload-live", action="store_true")

    # 5. list
    p_list = sub.add_parser("list", help="Liệt kê các video đã tạo trong output/custom_videos/")
    p_list.add_argument("--output-root", type=Path, default=CUSTOM_OUTPUT_ROOT)

    args = parser.parse_args(argv)

    if args.command == "init-brief":
        brief = CustomVideoBrief(
            slug=args.slug,
            topic=args.topic,
            niche=args.niche,
            channel_name=args.channel_name,
            funnel=args.funnel,
            template=args.template,
            hook_top_pill=args.hook_top,
            hook_bottom_pill=args.hook_bottom,
        )
        script = build_video_script_from_brief(brief)
        # Điền sẵn beats đã sinh vào brief để người dùng/bot sửa tinh chỉnh từng câu
        brief.beats = [
            CustomBeatInput(
                label=b.label,
                card_style=b.card_style,
                banner_top=b.banner_top,
                banner_bottom=b.banner_bottom,
                show_banner=b.show_banner,
                card_title=b.card_title,
                card_subtitle=b.card_subtitle,
                callout_badge=b.callout_badge,
                bullets=b.bullets,
                highlight_index=b.highlight_index,
                red_flash=b.red_flash,
                narration=b.narration,
                sfx_cue=b.sfx_cue,
            )
            for b in script.beats
        ]
        brief.youtube_title = script.youtube_title
        brief.youtube_description = script.youtube_description
        brief.tiktok_caption = script.tiktok_caption
        brief.hashtags = script.hashtags
        brief.keyword_comment_prompt = script.keyword_comment_prompt
        brief.seeding_24h_plan = script.seeding_24h_plan

        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(brief.model_dump_json(indent=2), encoding="utf-8")
        print(f"Created brief template: {args.out}", flush=True)
        _print_rubric_summary(script)
        return 0

    if args.command == "audit":
        brief = CustomVideoBrief.model_validate_json(args.brief_path.read_text(encoding="utf-8"))
        script = build_video_script_from_brief(brief)
        _print_rubric_summary(script)
        return 0 if script.rubric.passed else 2

    if args.command == "render":
        brief = CustomVideoBrief.model_validate_json(args.brief_path.read_text(encoding="utf-8"))
        updates = {}
        if args.renderer:
            updates["renderer"] = args.renderer
        if args.tts_provider:
            updates["tts_provider"] = args.tts_provider
        if args.voice:
            updates["voice"] = args.voice
        if args.rate:
            updates["rate"] = args.rate
        if args.channel_name:
            updates["channel_name"] = args.channel_name
        if updates:
            brief = brief.model_copy(update=updates)

        script, res = render_from_brief(
            brief,
            output_root=args.output_root,
            allow_low_rubric=args.allow_low_rubric,
        )
        _print_rubric_summary(script)
        print("Rendered Custom MP4:", res.video_path, flush=True)
        print(json.dumps(res.model_dump(), ensure_ascii=False, indent=2), flush=True)

        if args.auto_upload or args.upload_live:
            slug_name = Path(res.output_dir).name
            out = trigger_uploader_bot(
                slug=slug_name,
                watch_dir=args.output_root,
                live=args.upload_live,
                schedule_mode=args.upload_schedule,
                privacy_override=args.upload_privacy,
            )
            print("--- UPLOADER BOT ---", flush=True)
            print(out, flush=True)
        return 0

    if args.command == "quick":
        brief = CustomVideoBrief(
            slug=args.slug,
            topic=args.topic,
            niche=args.niche,
            channel_name=args.channel_name,
            funnel=args.funnel,
            template=args.template,
            hook_top_pill=args.hook_top,
            hook_bottom_pill=args.hook_bottom,
            key_points=[x.strip() for x in args.points.split("|") if x.strip()],
            comparison_pairs=[x.strip() for x in args.comparisons.split("|") if x.strip()],
            action_steps=[x.strip() for x in args.steps.split("|") if x.strip()],
            hashtags=[x.strip() for x in args.hashtags.split(",") if x.strip()],
            keyword_comment_prompt=args.keyword,
            avatar_image=args.avatar_image,
            proof_image=args.proof_image,
            renderer=args.renderer,
            tts_provider=args.tts_provider,
            voice=args.voice,
            rate=args.rate,
        )
        if args.audit_only:
            script = build_video_script_from_brief(brief)
            _print_rubric_summary(script)
            return 0 if script.rubric.passed else 2

        script, res = render_from_brief(brief)
        _print_rubric_summary(script)
        print("Rendered Custom MP4:", res.video_path, flush=True)
        print(json.dumps(res.model_dump(), ensure_ascii=False, indent=2), flush=True)

        if args.auto_upload or args.upload_live:
            slug_name = Path(res.output_dir).name
            out = trigger_uploader_bot(
                slug=slug_name,
                watch_dir=CUSTOM_OUTPUT_ROOT,
                live=args.upload_live,
            )
            print("--- UPLOADER BOT ---", flush=True)
            print(out, flush=True)
        return 0

    if args.command == "list":
        root: Path = args.output_root
        if not root.exists():
            print(f"Chưa có video custom nào trong {root}.", flush=True)
            return 0
        manifests = sorted(root.glob("*/publish_manifest.json"))
        if not manifests:
            print(f"Chưa có video custom nào trong {root}.", flush=True)
            return 0
        for m in manifests:
            slug = m.parent.name
            data = json.loads(m.read_text(encoding="utf-8"))
            rubric_f = m.parent / "rubric.json"
            score_txt = "?"
            if rubric_f.exists():
                rb = json.loads(rubric_f.read_text(encoding="utf-8"))
                score_txt = f"{rb.get('total_score')}/100"
            print(f"- {slug} | Rubric {score_txt} | {data.get('title', '')}", flush=True)
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
