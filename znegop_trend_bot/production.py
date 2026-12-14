from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess
from typing import Any

from .config import REPO_ROOT, find_ffmpeg, find_project_python
from .publisher_bridge import compute_sha256, probe_video_ffprobe, write_znegop_publish_manifest
from .schemas import ZnegopEpisodePlan


def render_local_episode(ep: ZnegopEpisodePlan) -> dict[str, Any]:
    """
    Render a `local_remotion` slot episode into 1080x1920 MP4 using custom_video_bot CLI as a black box.
    Output stays 100% isolated inside output/znegop_videos/<date>/<slot_slug>/.
    """
    if ep.engine_track != "local_remotion":
        raise ValueError(f"Episode '{ep.slug}' thuộc nhánh '{ep.engine_track}', không phải 'local_remotion'.")
    if ep.rubric is None or not ep.rubric.passed or ep.rubric.total_score < 80:
        raise ValueError(f"Episode '{ep.slug}' chưa đạt QA Gate >= 80/100.")
    if not ep.brief_json_path or not Path(ep.brief_json_path).exists():
        raise FileNotFoundError(f"Không tìm thấy brief.json cho '{ep.slug}': {ep.brief_json_path}")

    ep_dir = Path(ep.output_dir)
    date_root = ep_dir.parent
    py_exe = find_project_python()
    cmd = [
        str(py_exe),
        "-m",
        "custom_video_bot.cli",
        "render",
        str(Path(ep.brief_json_path).resolve()),
        "--output-root",
        str(date_root.resolve()),
    ]
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    proc = subprocess.run(
        cmd,
        cwd=str(REPO_ROOT),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=True,
    )

    # Locate rendered MP4 inside ep_dir (prefer final/video mp4, skip _work)
    mp4_candidates = sorted(
        [p for p in ep_dir.glob("*.mp4") if p.is_file() and p.stat().st_size > 0],
        key=lambda p: p.stat().st_size,
        reverse=True,
    )
    if not mp4_candidates:
        raise FileNotFoundError(f"Render hoàn tất nhưng không thấy file .mp4 trong {ep_dir}.\nSTDOUT:\n{proc.stdout}")

    final_mp4 = mp4_candidates[0]
    probe = probe_video_ffprobe(final_mp4)
    if not probe.get("ok"):
        raise ValueError(f"MP4 sau render không đạt chuẩn ffprobe: {probe}")

    sha = compute_sha256(final_mp4)
    ep.video_path = str(final_mp4)
    ep.video_sha256 = sha
    ep.status = "RENDERED"

    # Overwrite publish_manifest.json strictly locked to tiktok_3 (@znegop.studio)
    manifest_path = write_znegop_publish_manifest(ep, final_mp4, live=False)
    ep.manifest_path = str(manifest_path)
    ep.save_json(ep_dir / "episode_plan.json")

    return {
        "slot": ep.slot,
        "slug": ep.slug,
        "video_path": str(final_mp4),
        "video_sha256": sha,
        "manifest_path": str(manifest_path),
        "probe": probe,
    }


def ingest_flow_clips(
    ep_dir: Path,
    clip_paths: list[Path] | None = None,
    *,
    trim_overlap_sec: float = 0.3,
) -> dict[str, Any]:
    """
    Assemble downloaded Google Flow Ultra clips (720p Omni 1.2 Flash / Veo 3.1 - Lite)
    into Clean Master 1080x1920 H.264 + AAC -14 LUFS MP4 while preserving native ASMR/dialogue audio.
    """
    plan_path = ep_dir / "episode_plan.json"
    if not plan_path.exists():
        raise FileNotFoundError(f"Không tìm thấy episode_plan.json tại {plan_path}")
    ep = ZnegopEpisodePlan.load_json(plan_path)

    if clip_paths:
        clips = [Path(p) for p in clip_paths]
    else:
        raw_dir = ep_dir / "flow_raw"
        clips = sorted([p for p in raw_dir.glob("*.mp4") if p.is_file() and p.stat().st_size > 0])
    if not clips:
        raise FileNotFoundError(f"Không tìm thấy file clip .mp4 nào trong {ep_dir / 'flow_raw'} hoặc tham số --clips.")

    for c in clips:
        if not c.exists() or c.stat().st_size <= 0:
            raise FileNotFoundError(f"Clip không hợp lệ hoặc 0 bytes: {c}")

    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        raise RuntimeError("Không tìm thấy ffmpeg trong PATH để ghép clip Google Flow.")

    out_mp4 = ep_dir / f"{ep.slug}_flow_master.mp4"
    cmd: list[str] = [ffmpeg, "-y"]
    for c in clips:
        cmd.extend(["-i", str(c.resolve())])

    # Build audio-safe filter_complex: scale/crop each clip to 1080x1920 30fps, trim leading overlap on clip 2+, concat v+a, loudnorm -14 LUFS
    filter_parts: list[str] = []
    concat_inputs: list[str] = []
    for idx, c in enumerate(clips):
        probe_c = probe_video_ffprobe(c)
        trim_prefix = f"trim=start={trim_overlap_sec:.2f},setpts=PTS-STARTPTS," if (idx > 0 and trim_overlap_sec > 0) else "setpts=PTS-STARTPTS,"
        filter_parts.append(
            f"[{idx}:v]{trim_prefix}scale=1080:1920:force_original_aspect_ratio=increase,"
            f"crop=1080:1920,fps=30,format=yuv420p[v{idx}]"
        )
        if probe_c.get("has_audio"):
            atrim_prefix = f"atrim=start={trim_overlap_sec:.2f},asetpts=PTS-STARTPTS," if (idx > 0 and trim_overlap_sec > 0) else "asetpts=PTS-STARTPTS,"
            filter_parts.append(f"[{idx}:a]{atrim_prefix}aformat=sample_rates=48000:channel_layouts=stereo[a{idx}]")
        else:
            dur = max(1.0, float(probe_c.get("duration_sec") or 8.0) - (trim_overlap_sec if idx > 0 else 0.0))
            filter_parts.append(f"anullsrc=r=48000:cl=stereo:d={dur:.2f}[a{idx}]")
        concat_inputs.append(f"[v{idx}][a{idx}]")

    n = len(clips)
    filter_parts.append(f"{''.join(concat_inputs)}concat=n={n}:v=1:a=1[vcat][acat]")
    filter_parts.append("[acat]loudnorm=I=-14:TP=-1.5:LRA=11[anorm]")

    cmd.extend(
        [
            "-filter_complex",
            ";".join(filter_parts),
            "-map",
            "[vcat]",
            "-map",
            "[anorm]",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            "48000",
            "-movflags",
            "+faststart",
            str(out_mp4),
        ]
    )
    subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", check=True)

    probe = probe_video_ffprobe(out_mp4)
    if not probe.get("ok"):
        raise ValueError(f"Master Flow MP4 sau ghép không đạt chuẩn ffprobe: {probe}")

    sha = compute_sha256(out_mp4)
    ep.video_path = str(out_mp4)
    ep.video_sha256 = sha
    ep.status = "RENDERED"
    manifest_path = write_znegop_publish_manifest(ep, out_mp4, live=False)
    ep.manifest_path = str(manifest_path)
    ep.save_json(plan_path)

    return {
        "slot": ep.slot,
        "slug": ep.slug,
        "clips_stitched": n,
        "video_path": str(out_mp4),
        "video_sha256": sha,
        "manifest_path": str(manifest_path),
        "probe": probe,
    }


def stage_flow_assets(
    ep_dir: Path,
    *,
    frame_paths: list[Path],
    clip_paths: list[Path],
    trim_overlap_sec: float = 0.3,
    stitch: bool = True,
) -> dict[str, Any]:
    """
    Copy downloaded Google Flow keyframe images & 720p clips into `<ep_dir>/frames/` and `<ep_dir>/flow_raw/`,
    strictly verify integrity (`> 0 bytes` & `ffprobe` pass on every clip), optionally stitch Clean Master
    1080x1920 -14 LUFS and render `qa_contact_sheet.png`.
    Safe for unattended scheduled automation (all verification happens BEFORE deleting media on Flow).
    """
    frames_dir = ep_dir / "frames"
    raw_dir = ep_dir / "flow_raw"
    frames_dir.mkdir(parents=True, exist_ok=True)
    raw_dir.mkdir(parents=True, exist_ok=True)

    staged_frames: list[dict[str, Any]] = []
    for idx, src in enumerate(frame_paths, start=1):
        if not src.exists() or src.stat().st_size <= 0:
            raise FileNotFoundError(f"Ảnh keyframe không tồn tại hoặc 0 bytes: {src}")
        ext = src.suffix.lower() or ".jpg"
        dst = frames_dir / f"frame_{idx:02d}{ext}"
        shutil.copy2(src, dst)
        if not dst.exists() or dst.stat().st_size <= 0:
            raise IOError(f"Copy ảnh keyframe thất bại: {dst}")
        staged_frames.append({"path": str(dst), "size_bytes": dst.stat().st_size})

    staged_clips: list[dict[str, Any]] = []
    copied_clip_paths: list[Path] = []
    for idx, src in enumerate(clip_paths, start=1):
        if not src.exists() or src.stat().st_size <= 0:
            raise FileNotFoundError(f"Clip video 720p không tồn tại hoặc 0 bytes: {src}")
        dst = raw_dir / f"scene_{idx:02d}.mp4"
        shutil.copy2(src, dst)
        probe = probe_video_ffprobe(dst)
        if not probe.get("ok"):
            raise ValueError(f"Clip video không đạt chuẩn ffprobe: {dst} -> {probe}")
        copied_clip_paths.append(dst)
        staged_clips.append({"path": str(dst), "probe": probe})

    result: dict[str, Any] = {
        "verified_ok": True,
        "ep_dir": str(ep_dir),
        "frames_count": len(staged_frames),
        "clips_count": len(staged_clips),
        "staged_frames": staged_frames,
        "staged_clips": staged_clips,
    }

    if stitch and copied_clip_paths:
        stitched = ingest_flow_clips(ep_dir, copied_clip_paths, trim_overlap_sec=trim_overlap_sec)
        result["stitched"] = stitched
        ffmpeg = find_ffmpeg()
        master_mp4 = Path(stitched["video_path"])
        qa_png = ep_dir / "qa_contact_sheet.png"
        if ffmpeg and master_mp4.exists():
            dur = float(stitched.get("probe", {}).get("duration_sec") or 38.0)
            step = max(2.0, round(dur / 8.0, 2))
            subprocess.run(
                [
                    ffmpeg,
                    "-y",
                    "-i",
                    str(master_mp4),
                    "-vf",
                    f"fps=1/{step},scale=270:480,tile=4x2",
                    "-frames:v",
                    "1",
                    str(qa_png),
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            if qa_png.exists() and qa_png.stat().st_size > 0:
                result["qa_contact_sheet"] = str(qa_png)

    return result
