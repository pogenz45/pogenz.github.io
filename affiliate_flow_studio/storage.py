from __future__ import annotations

import json
from pathlib import Path

from affiliate_flow_studio.config import OUTPUT_ROOT
from affiliate_flow_studio.planner import render_flow_runbook_markdown
from affiliate_flow_studio.schemas import AffiliateJobManifest


def get_job_dir(job_id: str) -> Path:
    safe_id = Path(job_id).name
    return OUTPUT_ROOT / safe_id


def save_manifest(manifest: AffiliateJobManifest) -> Path:
    job_dir = get_job_dir(manifest.job_id)
    job_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = job_dir / "job.json"
    manifest_path.write_text(manifest.model_dump_json(indent=2), encoding="utf-8")
    (job_dir / "flow_runbook.md").write_text(render_flow_runbook_markdown(manifest), encoding="utf-8")
    return manifest_path


def load_manifest(job_id: str) -> AffiliateJobManifest:
    job_dir = get_job_dir(job_id)
    manifest_path = job_dir / "job.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"Không tìm thấy job '{job_id}' tại {manifest_path}")
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest = AffiliateJobManifest.model_validate(data)
    return sync_manifest_files(job_dir, manifest)


def sync_manifest_files(job_dir: Path, manifest: AffiliateJobManifest) -> AffiliateJobManifest:
    """Tự động nhận diện các clip/keyframe đã được tải vào thư mục clips/ hoặc keyframes/."""
    clips_found = 0
    for sc in manifest.scenes:
        # Tự phát hiện clip scene_01.mp4 .. scene_04.mp4 kể cả khi Agent tải thẳng vào ổ đĩa
        for ext in (".mp4", ".mov", ".webm"):
            cand = job_dir / "clips" / f"scene_{sc.scene_index:02d}{ext}"
            if cand.exists():
                sc.clip_filename = f"clips/scene_{sc.scene_index:02d}{ext}"
                break
        if sc.clip_filename and (job_dir / sc.clip_filename).exists():
            clips_found += 1
        else:
            sc.clip_filename = None

        for ext in (".png", ".jpg", ".jpeg", ".webp"):
            kcand = job_dir / "keyframes" / f"scene_{sc.scene_index:02d}{ext}"
            if kcand.exists():
                sc.keyframe_filename = f"keyframes/scene_{sc.scene_index:02d}{ext}"
                break

    if (job_dir / "final_affiliate_9x16.mp4").exists():
        manifest.final_video_file = "final_affiliate_9x16.mp4"
    if (job_dir / "preview_storyboard_9x16.mp4").exists():
        manifest.preview_video_file = "preview_storyboard_9x16.mp4"
    if (job_dir / "qa_safezone_sheet.png").exists():
        manifest.qa_sheet_file = "qa_safezone_sheet.png"

    if manifest.final_video_file and clips_found > 0:
        manifest.status = "rendered"
    elif clips_found == len(manifest.scenes) and len(manifest.scenes) > 0:
        manifest.status = "clips_ready"
    elif clips_found > 0:
        manifest.status = "clips_partial"
    else:
        manifest.status = "planned"

    return manifest


def list_jobs(limit: int = 30) -> list[AffiliateJobManifest]:
    if not OUTPUT_ROOT.exists():
        return []
    jobs: list[AffiliateJobManifest] = []
    for sub in sorted(OUTPUT_ROOT.iterdir(), key=lambda p: p.name, reverse=True):
        if sub.is_dir() and (sub / "job.json").exists():
            try:
                jobs.append(load_manifest(sub.name))
            except Exception:
                continue
            if len(jobs) >= limit:
                break
    return jobs
