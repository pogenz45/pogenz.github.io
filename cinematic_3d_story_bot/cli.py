from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cinematic_3d_story_bot.config import (
    OUTPUT_ROOT,
    VOICE_PROFILES,
    find_ffmpeg,
    find_ffprobe,
    find_headless_browser,
    find_three_module_js,
)
from cinematic_3d_story_bot.full_eiffel_1925 import build_eiffel_1925_full_10min
from cinematic_3d_story_bot.pilot_eiffel_1925 import PILOT_BUILDERS
from cinematic_3d_story_bot.renderer_3d import render_story_project
from cinematic_3d_story_bot.schemas import StoryProject

EPISODE_BUILDERS = {
    **PILOT_BUILDERS,
    "eiffel_1925_full": build_eiffel_1925_full_10min,
}


def _cmd_doctor(_args: argparse.Namespace) -> int:
    checks: dict[str, Any] = {}
    for label, fn in (
        ("ffmpeg", find_ffmpeg),
        ("ffprobe", find_ffprobe),
        ("headless_browser", find_headless_browser),
        ("three_js_module", find_three_module_js),
    ):
        try:
            checks[label] = {"ok": True, "path": str(fn())}
        except Exception as exc:
            checks[label] = {"ok": False, "error": str(exc)}

    for mod in ("aiohttp", "edge_tts", "PIL", "pydantic"):
        try:
            __import__(mod)
            checks[f"py_{mod}"] = {"ok": True}
        except Exception as exc:
            checks[f"py_{mod}"] = {"ok": False, "error": str(exc)}

    ok = all(v["ok"] for v in checks.values())
    payload = {
        "ok": ok,
        "bot": "cinematic_3d_story_bot v2 (7 Three.js 3D Worlds + 2D Ricks-Style Characters + Multi-Mood Audio -14.0 LUFS + SRT)",
        "checks": checks,
        "voices": VOICE_PROFILES,
        "pilots_available": sorted(EPISODE_BUILDERS.keys()),
        "output_root": str(OUTPUT_ROOT),
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0 if ok else 1


def _cmd_list_pilots(_args: argparse.Namespace) -> int:
    for key, builder in EPISODE_BUILDERS.items():
        proj = builder()
        print(f"- {key} | {len(proj.scenes)} scenes | {len(proj.full_8_chapter_outline)} chapters outline | {proj.title}")
    return 0


def _cmd_render_pilot(args: argparse.Namespace) -> int:
    builder = EPISODE_BUILDERS[args.name]
    proj = builder(ratio=args.ratio, language=args.lang)
    if args.fps:
        proj.fps = args.fps
    if args.no_burn_subs:
        proj.burn_subtitles = False
    out_dir = Path(args.output_root) / proj.slug
    res = render_story_project(
        proj,
        out_dir,
        workers=args.workers,
        qa_only=args.qa_only,
        resume_chunks=not args.no_resume,
        quality_preset=args.quality,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_render_json(args: argparse.Namespace) -> int:
    proj = StoryProject.load_json(Path(args.project_json))
    if args.fps:
        proj.fps = args.fps
    if args.no_burn_subs:
        proj.burn_subtitles = False
    out_dir = Path(args.output_root) / proj.slug if args.output_root else Path(args.project_json).parent
    res = render_story_project(
        proj,
        out_dir,
        workers=args.workers,
        qa_only=args.qa_only,
        resume_chunks=not args.no_resume,
        quality_preset=args.quality,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cinematic_3d_story_bot",
        description="Isolated Three.js 3D-World + 2D Ricks-Style Code-Drawn Storytelling Studio (v2)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_doc = sub.add_parser("doctor", help="Kiểm tra Three.js, Chrome WebGL, FFmpeg và Edge TTS")
    p_doc.set_defaults(func=_cmd_doctor)

    p_ls = sub.add_parser("list-pilots", help="Xem danh sách tập dựng sẵn")
    p_ls.set_defaults(func=_cmd_list_pilots)

    p_rp = sub.add_parser("render-pilot", help="Render ảnh QA Contact Sheet hoặc video MP4 cho 1 tập")
    p_rp.add_argument("name", choices=sorted(EPISODE_BUILDERS.keys()))
    p_rp.add_argument("--ratio", choices=["16:9", "16:9_720p", "9:16"], default="16:9")
    p_rp.add_argument("--lang", choices=["vi", "en"], default="vi")
    p_rp.add_argument("--fps", type=int, default=30)
    p_rp.add_argument("--workers", type=int, default=2)
    p_rp.add_argument("--qa-only", action="store_true", help="Chỉ xuất cover + Contact Sheet + Highlights QA + SRT")
    p_rp.add_argument("--no-resume", action="store_true", help="Render lại từ đầu tất cả các khúc WebGL")
    p_rp.add_argument(
        "--quality",
        choices=["github_compact", "youtube_master"],
        default="github_compact",
        help="github_compact (<95MB lưu Git) hoặc youtube_master (CRF 18 ~6Mbps chuẩn upload YouTube)",
    )
    p_rp.add_argument("--no-burn-subs", action="store_true", help="Tắt phụ đề burn-in để chỉ dùng file subtitles.srt trên YouTube")
    p_rp.add_argument("--output-root", default=str(OUTPUT_ROOT))
    p_rp.set_defaults(func=_cmd_render_pilot)

    p_rj = sub.add_parser("render-json", help="Render từ file project.json tùy chỉnh")
    p_rj.add_argument("project_json")
    p_rj.add_argument("--fps", type=int, default=0)
    p_rj.add_argument("--workers", type=int, default=2)
    p_rj.add_argument("--qa-only", action="store_true")
    p_rj.add_argument("--no-resume", action="store_true")
    p_rj.add_argument("--quality", choices=["github_compact", "youtube_master"], default="github_compact")
    p_rj.add_argument("--no-burn-subs", action="store_true")
    p_rj.add_argument("--output-root", default="")
    p_rj.set_defaults(func=_cmd_render_json)

    return parser


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
