from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from stickman_motion_bot.canvas_engine import find_headless_browser, render_canvas_motion_video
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
    for mod in ("PIL", "numpy", "edge_tts", "aiohttp"):
        try:
            __import__(mod)
            checks[mod] = True
        except Exception:
            checks[mod] = False
    try:
        browser_path = str(find_headless_browser())
        checks["headless_browser"] = True
    except Exception:
        browser_path = ""
        checks["headless_browser"] = False
    for fk in ("display", "bold", "mono"):
        try:
            checks[f"font_{fk}"] = resolve_font_path(fk).exists()
        except Exception:
            checks[f"font_{fk}"] = False

    payload = {
        "ok": all(checks.values()),
        "bot": "stickman_motion_bot (Skia HTML5 Canvas 60fps + 2-Bone IK + Parallax + Lip-Sync)",
        "checks": checks,
        "headless_browser_path": browser_path,
        "engines_available": ["canvas", "pillow"],
        "default_engine": "canvas",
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
    out_dir = Path(args.output_root) / proj.slug
    if args.engine == "canvas":
        fps = args.fps if args.fps is not None else 60
        res = render_canvas_motion_video(
            proj,
            out_dir,
            fps=fps,
            workers=args.workers,
            use_synthetic_voice=args.synthetic_voice,
        )
    else:
        proj.fps = args.fps if args.fps is not None else 30
        if args.no_supersample:
            proj.supersample = 1
        res = render_motion_video(proj, out_dir, use_synthetic_voice=args.synthetic_voice)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_render_json(args: argparse.Namespace) -> int:
    proj = MotionProject.load_json(args.project_json)
    out_dir = args.output_root / proj.slug if args.output_root else args.project_json.parent
    if args.engine == "canvas":
        fps = args.fps if args.fps is not None else (proj.fps or 60)
        res = render_canvas_motion_video(
            proj,
            out_dir,
            fps=fps,
            workers=args.workers,
            use_synthetic_voice=args.synthetic_voice,
        )
    else:
        if args.fps is not None:
            proj.fps = args.fps
        res = render_motion_video(proj, out_dir, use_synthetic_voice=args.synthetic_voice)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_render_series(args: argparse.Namespace) -> int:
    ep_nums: list[int] = []
    for part in str(args.episodes).split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            lo, hi = part.split("-", 1)
            ep_nums.extend(range(int(lo), int(hi) + 1))
        else:
            ep_nums.append(int(part))
    ratios = [r.strip() for r in str(args.ratios).split(",") if r.strip()]
    results: list[dict] = []
    for ep in ep_nums:
        key = f"bunker_s1_ep{ep:02d}"
        if key not in DEMO_BUILDERS:
            raise ValueError(f"Không tìm thấy tập '{key}' trong DEMO_BUILDERS.")
        for ratio in ratios:
            proj = DEMO_BUILDERS[key](ratio=ratio, language=args.lang)
            out_dir = Path(args.output_root) / proj.slug
            mp4 = out_dir / "demo_video_60fps.mp4"
            if args.skip_existing and mp4.exists() and mp4.stat().st_size > 1_000_000:
                print(f"[SKIP] {proj.slug} đã tồn tại ({mp4.stat().st_size / 1_048_576:.2f} MB)", flush=True)
                results.append({"slug": proj.slug, "skipped": True, "video_path": str(mp4)})
                continue
            print(f"[RENDER] {proj.slug} ({ratio} @ {args.fps}fps)...", flush=True)
            res = render_canvas_motion_video(
                proj,
                out_dir,
                fps=args.fps,
                workers=args.workers,
                use_synthetic_voice=args.synthetic_voice,
            )
            print(
                f"[DONE] {proj.slug}: {res['duration_sec']:.2f}s | {res['resolution']} | {res['total_frames']}f",
                flush=True,
            )
            results.append(res)
    print(json.dumps({"rendered_count": len(results), "items": results}, ensure_ascii=False, indent=2))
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

    p_demo = sub.add_parser("render-demo", help="Render trực tiếp 1 video demo chuyển động mượt 60fps (Skia Canvas / Pillow)")
    p_demo.add_argument("--name", choices=sorted(DEMO_BUILDERS.keys()), default="bach_dang_938")
    p_demo.add_argument("--engine", choices=["canvas", "pillow"], default="canvas")
    p_demo.add_argument("--ratio", choices=list(RATIO_DIMENSIONS.keys()), default="9:16")
    p_demo.add_argument("--lang", choices=["vi", "en"], default="vi")
    p_demo.add_argument("--fps", type=int, default=None, help="Mặc định 60 cho engine canvas, 30 cho pillow")
    p_demo.add_argument("--workers", type=int, default=4, help="Số tab Chrome Skia render song song (mặc định 4)")
    p_demo.add_argument("--no-supersample", action="store_true")
    p_demo.add_argument("--synthetic-voice", action="store_true")
    p_demo.add_argument("--output-root", type=Path, default=MOTION_OUTPUT_ROOT)
    p_demo.set_defaults(func=_cmd_render_demo)

    p_js = sub.add_parser("render-json", help="Render 1 file project.json tùy chỉnh")
    p_js.add_argument("project_json", type=Path)
    p_js.add_argument("--engine", choices=["canvas", "pillow"], default="canvas")
    p_js.add_argument("--fps", type=int, default=None)
    p_js.add_argument("--workers", type=int, default=4)
    p_js.add_argument("--output-root", type=Path, default=None)
    p_js.add_argument("--synthetic-voice", action="store_true")
    p_js.set_defaults(func=_cmd_render_json)

    p_ser = sub.add_parser("render-series", help="Render hàng loạt nhiều tập Series Hầm Trú Ẩn Số 7 cho cả TikTok & YouTube")
    p_ser.add_argument("--episodes", default="1-7", help="Dải tập, ví dụ '2-7' hoặc '2,3,4'")
    p_ser.add_argument("--ratios", default="9:16,16:9-hd", help="Danh sách tỷ lệ, ví dụ '9:16,16:9-hd'")
    p_ser.add_argument("--lang", choices=["vi", "en"], default="vi")
    p_ser.add_argument("--fps", type=int, default=60)
    p_ser.add_argument("--workers", type=int, default=4)
    p_ser.add_argument("--skip-existing", action="store_true")
    p_ser.add_argument("--synthetic-voice", action="store_true")
    p_ser.add_argument("--output-root", type=Path, default=MOTION_OUTPUT_ROOT)
    p_ser.set_defaults(func=_cmd_render_series)

    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
