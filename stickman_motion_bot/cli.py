from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from stickman_motion_bot.demo_scripts import DEMO_BUILDERS
from stickman_motion_bot.renderer import render_motion_video
from stickman_motion_bot.schemas import (
    MOTION_OUTPUT_ROOT,
    MotionProject,
    RATIO_DIMENSIONS,
    VOICE_PROFILES,
    resolve_font_path,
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
    for fk in ("display", "bold", "mono"):
        try:
            checks[f"font_{fk}"] = resolve_font_path(fk).exists()
        except Exception:
            checks[f"font_{fk}"] = False

    payload = {
        "ok": all(checks.values()),
        "bot": "stickman_motion_bot (2-Bone IK + Multi-Actor + Parallax Camera + Lip-Sync)",
        "checks": checks,
        "voices": VOICE_PROFILES,
        "demos_available": sorted(DEMO_BUILDERS.keys()),
        "output_root": str(MOTION_OUTPUT_ROOT),
        "isolation_note": "Hoàn toàn độc lập 100% — không dùng chung thư mục, state hay uploader với stickman_video_bot, emulator_bot hay bất kỳ bot nào khác.",
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0 if payload["ok"] else 1


def _cmd_list_demos(_args: argparse.Namespace) -> int:
    print("=== Stickman Motion Bot — Historical & Storytelling Demos ===")
    for name, builder in DEMO_BUILDERS.items():
        proj = builder()
        print(f"  - {name:<18} | {len(proj.scenes)} scenes | {proj.era_badge} | {proj.title}")
    return 0


def _cmd_render_demo(args: argparse.Namespace) -> int:
    builder = DEMO_BUILDERS[args.name]
    proj = builder(ratio=args.ratio, language=args.lang)
    if args.fps:
        proj.fps = args.fps
    if args.no_supersample:
        proj.supersample = 1
    out_dir = Path(args.output_root) / proj.slug
    res = render_motion_video(proj, out_dir, use_synthetic_voice=args.synthetic_voice)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_render_json(args: argparse.Namespace) -> int:
    proj = MotionProject.load_json(args.project_json)
    out_dir = args.output_root / proj.slug if args.output_root else args.project_json.parent
    res = render_motion_video(proj, out_dir, use_synthetic_voice=args.synthetic_voice)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(
        description="Stickman Motion Bot (Độc lập 100%) — Hoạt hình Stickman 2-Bone IK, Đa nhân vật, Parallax & Lip-Sync cho Lịch sử & Kể chuyện"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_doc = sub.add_parser("doctor", help="Kiểm tra môi trường chạy độc lập của stickman_motion_bot")
    p_doc.set_defaults(func=_cmd_doctor)

    p_ls = sub.add_parser("list-demos", help="Xem danh sách kịch bản demo Lịch sử / Cốt truyện")
    p_ls.set_defaults(func=_cmd_list_demos)

    p_demo = sub.add_parser("render-demo", help="Render trực tiếp 1 video demo chuyển động 2-Bone IK")
    p_demo.add_argument("--name", choices=sorted(DEMO_BUILDERS.keys()), default="bach_dang_938")
    p_demo.add_argument("--ratio", choices=list(RATIO_DIMENSIONS.keys()), default="9:16")
    p_demo.add_argument("--lang", choices=["vi", "en"], default="vi")
    p_demo.add_argument("--fps", type=int, default=30)
    p_demo.add_argument("--no-supersample", action="store_true")
    p_demo.add_argument("--synthetic-voice", action="store_true")
    p_demo.add_argument("--output-root", type=Path, default=MOTION_OUTPUT_ROOT)
    p_demo.set_defaults(func=_cmd_render_demo)

    p_js = sub.add_parser("render-json", help="Render 1 file project.json tùy chỉnh")
    p_js.add_argument("project_json", type=Path)
    p_js.add_argument("--output-root", type=Path, default=None)
    p_js.add_argument("--synthetic-voice", action="store_true")
    p_js.set_defaults(func=_cmd_render_json)

    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
