"""Staging manager & QA verifier for Mit Family 50-video batch (Ep02-Ep51)."""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys
from typing import Any

REPO_ROOT = Path(r"D:\Project\AI_video_tiktok")
STAGING_DIR = REPO_ROOT / "output" / "mit_family_videos" / "staging_batch_50"
QA_DIR = STAGING_DIR / "_qa"
MASTER_PATH = STAGING_DIR / "series_50_master_plan.json"
SANDBOX_REFS = Path(r"C:\Users\anhvt\.gemini\antigravity\brain\e2ecac2b-2596-413c-882d-fb4f5dd8edd8\browser_sandbox\references")

sys.path.insert(0, str(REPO_ROOT))
from mit_family_uploader_bot.media import probe_video_file  # noqa: E402


def load_master() -> dict[str, Any]:
    return json.loads(MASTER_PATH.read_text(encoding="utf-8"))


def save_master(data: dict[str, Any]) -> None:
    MASTER_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def ingest_episode(ep_num: int, src_mp4: str, model_used: str, asset_id: str = "", credits: int = 30) -> dict[str, Any]:
    STAGING_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)
    data = load_master()
    ep = next(e for e in data["episodes"] if e["episode_number"] == ep_num)

    src = Path(src_mp4)
    if not src.exists():
        raise FileNotFoundError(f"Source MP4 not found: {src}")

    dst_mp4 = STAGING_DIR / ep["video_filename"]
    dst_json = STAGING_DIR / ep["sidecar_filename"]
    shutil.copy2(src, dst_mp4)

    sidecar = {
        "caption": ep["caption"],
        "hashtags": ep["hashtags"],
        "video_cover_timestamp_ms": ep["video_cover_timestamp_ms"],
    }
    dst_json.write_text(json.dumps(sidecar, ensure_ascii=False, indent=2), encoding="utf-8")

    probe = probe_video_file(dst_mp4)

    # Render 6-frame QA contact sheet
    qa_img = QA_DIR / f"qa_ep{ep_num:02d}.png"
    fps = 0.6 if (probe.duration_sec or 10.0) >= 9.0 else 0.75
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", str(dst_mp4),
            "-vf", f"fps={fps},scale=360:-1,tile=6x1",
            "-frames:v", "1", str(qa_img),
        ],
        check=False,
    )

    ep["production_status"] = "DONE" if probe.qa_passed else "QA_FAILED"
    ep["model_used"] = model_used
    ep["flow_asset_id"] = asset_id
    ep["credits_spent"] = credits
    ep["output_probe"] = {
        "width": probe.width,
        "height": probe.height,
        "duration_sec": probe.duration_sec,
        "size_bytes": probe.size_bytes,
        "video_codec": probe.video_codec,
        "audio_codec": probe.audio_codec,
        "qa_passed": probe.qa_passed,
        "qa_errors": probe.qa_errors,
        "qa_warnings": probe.qa_warnings,
    }
    save_master(data)

    done_count = sum(1 for e in data["episodes"] if e.get("production_status") == "DONE")
    return {
        "episode_number": ep_num,
        "video": str(dst_mp4),
        "sidecar": str(dst_json),
        "qa_sheet": str(qa_img),
        "probe": ep["output_probe"],
        "progress": f"{done_count}/50",
    }


def stage_batch(ep_nums: list[int], batch_name: str, existing_keyframes: dict[int, str] | None = None) -> str:
    SANDBOX_REFS.mkdir(parents=True, exist_ok=True)
    data = load_master()
    existing_keyframes = existing_keyframes or {}
    items = []
    for num in ep_nums:
        ep = next(e for e in data["episodes"] if e["episode_number"] == num)
        dna_files = []
        mapping = {
            "linh": "01_me_linh_dna.jpg",
            "mit": "02_be_mit_dna.jpg",
            "trung": "03_ba_trung_dna.jpg",
            "bap": "04_be_bap_dna.jpg",
        }
        for c in ep["cast"]:
            dna_files.append(mapping[c])
        items.append({
            "episode_number": ep["episode_number"],
            "filename_stem": ep["filename_stem"],
            "title": ep["title"],
            "dna_reference_files": dna_files,
            "existing_keyframe_id": existing_keyframes.get(num),
            "keyframe_prompt_en": ep["keyframe_prompt_en"],
            "video_prompt_en": ep["video_prompt_en"],
        })
    out_path = SANDBOX_REFS / f"{batch_name}.json"
    out_path.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    return str(out_path)


def status_summary() -> dict[str, Any]:
    data = load_master()
    done = [e["episode_number"] for e in data["episodes"] if e.get("production_status") == "DONE"]
    pending = [e["episode_number"] for e in data["episodes"] if e.get("production_status") != "DONE"]
    credits = sum(int(e.get("credits_spent") or 0) for e in data["episodes"])
    return {
        "done_count": len(done),
        "total": len(data["episodes"]),
        "done_eps": done,
        "pending_eps": pending,
        "credits_accounted": credits,
    }


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "ingest":
        ep_num = int(sys.argv[2])
        src_mp4 = sys.argv[3]
        model_used = sys.argv[4]
        asset_id = sys.argv[5] if len(sys.argv) > 5 else ""
        credits = int(sys.argv[6]) if len(sys.argv) > 6 else 30
        print(json.dumps(ingest_episode(ep_num, src_mp4, model_used, asset_id, credits), ensure_ascii=False, indent=2))
    elif cmd == "stage":
        batch_name = sys.argv[2]
        ep_nums = [int(x) for x in sys.argv[3].split(",")]
        existing = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
        existing_int = {int(k): v for k, v in existing.items()}
        print(stage_batch(ep_nums, batch_name, existing_int))
    elif cmd == "status":
        print(json.dumps(status_summary(), ensure_ascii=False, indent=2))
