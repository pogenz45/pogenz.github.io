from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .auditor import audit_episode
from .config import (
    OUTPUT_ROOT,
    PILOT_SCRIPTS_DIR,
    REMOTION_STUDIO_DIR,
    find_ffmpeg,
    find_ffprobe,
    find_remotion_chrome,
    find_remotion_cli,
)
from .renderer import load_episode_json, render_episode


def _resolve_script(script_arg: str) -> Path:
    p = Path(script_arg)
    if p.exists():
        return p
    candidate = PILOT_SCRIPTS_DIR / script_arg
    if candidate.exists():
        return candidate
    candidate_json = PILOT_SCRIPTS_DIR / f"{script_arg}.json"
    if candidate_json.exists():
        return candidate_json
    raise FileNotFoundError(f"Script not found: {script_arg}")


def cmd_doctor() -> int:
    info = {
        "remotion_studio_dir": str(REMOTION_STUDIO_DIR),
        "remotion_cli": str(find_remotion_cli()) if find_remotion_cli() else None,
        "remotion_chrome": str(find_remotion_chrome()) if find_remotion_chrome() else None,
        "ffmpeg": find_ffmpeg(),
        "ffprobe": find_ffprobe(),
        "pilot_scripts_dir": str(PILOT_SCRIPTS_DIR),
        "pilot_scripts_count": len(list(PILOT_SCRIPTS_DIR.glob("*.json"))) if PILOT_SCRIPTS_DIR.exists() else 0,
        "output_root": str(OUTPUT_ROOT),
    }
    print(json.dumps(info, ensure_ascii=False, indent=2))
    return 0 if info["remotion_cli"] else 1


def cmd_list_pilots() -> int:
    if not PILOT_SCRIPTS_DIR.exists():
        print("No pilot_scripts directory found.")
        return 1
    for f in sorted(PILOT_SCRIPTS_DIR.glob("*.json")):
        ep = load_episode_json(f)
        rep = audit_episode(ep)
        print(
            f"- {ep.episode_id} | pillar={ep.pillar} | scenes={len(ep.scenes)} "
            f"| est={rep.estimated_duration_sec}s | rubric={rep.total_score}/100 ({'PASS' if rep.passed else 'FAIL'}) "
            f"| {ep.title}"
        )
    return 0


def cmd_audit(script_arg: str) -> int:
    ep = load_episode_json(_resolve_script(script_arg))
    rep = audit_episode(ep)
    print(rep.model_dump_json(indent=2))
    return 0 if rep.passed else 2


def cmd_render(args: argparse.Namespace) -> int:
    ep = load_episode_json(_resolve_script(args.script))
    if args.ratio:
        ep.aspect_ratio = args.ratio
    ext_voice = Path(args.voice_file) if args.voice_file else None
    out_dir = Path(args.out_dir) if args.out_dir else None
    result = render_episode(
        episode=ep,
        output_dir=out_dir,
        preview_sec=args.preview_sec,
        external_voice_wav=ext_voice,
        cover_only=args.cover_only,
        allow_low_score=args.allow_low_score,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="dark_finance_bot",
        description="Isolated Dark Starry Vector Finance Video Studio (Minh Dòng Tiền)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("doctor", help="Check Remotion, Chrome headless shell, FFmpeg, and pilot scripts")
    sub.add_parser("list-pilots", help="List and score all pilot scripts")

    p_audit = sub.add_parser("audit", help="Run 100-point Rubric QA Gate on an episode JSON")
    p_audit.add_argument("script", help="Path or slug of episode JSON")

    p_render = sub.add_parser("render", help="Render MP4 + cover_poster.png + QA contact sheet")
    p_render.add_argument("script", help="Path or slug of episode JSON")
    p_render.add_argument("--ratio", choices=["9:16", "16:9"], default=None, help="Override aspect ratio")
    p_render.add_argument("--preview-sec", type=float, default=None, help="Render short preview (e.g. 15s)")
    p_render.add_argument("--voice-file", default=None, help="Optional human/ElevenLabs WAV/MP3 override")
    p_render.add_argument("--out-dir", default=None, help="Custom output directory")
    p_render.add_argument("--cover-only", action="store_true", help="Render only cover_poster.png")
    p_render.add_argument("--allow-low-score", action="store_true", help="Bypass QA Gate (<80)")

    args = parser.parse_args(argv)
    if args.command == "doctor":
        return cmd_doctor()
    if args.command == "list-pilots":
        return cmd_list_pilots()
    if args.command == "audit":
        return cmd_audit(args.script)
    if args.command == "render":
        return cmd_render(args)
    return 1


if __name__ == "__main__":
    sys.exit(main())
