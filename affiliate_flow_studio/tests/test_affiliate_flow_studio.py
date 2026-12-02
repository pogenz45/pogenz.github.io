from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image

from affiliate_flow_studio.config import find_ffmpeg
from affiliate_flow_studio.server import app
from affiliate_flow_studio.storage import get_job_dir


def _make_sample_image(path: Path, color: tuple[int, int, int]) -> Path:
    im = Image.new("RGB", (720, 1280), color)
    im.save(path, format="PNG")
    return path


def _make_sample_clip(path: Path, color_hex: str, duration_sec: int = 5) -> Path:
    ffmpeg = find_ffmpeg()
    subprocess.run(
        [
            ffmpeg, "-y",
            "-f", "lavfi", "-i", f"color=c={color_hex}:s=720x1280:r=30:d={duration_sec}",
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return path


def test_end_to_end_affiliate_flow_pipeline(tmp_path: Path) -> None:
    client = TestClient(app)

    # 1. Verify Web Form serves cleanly
    r_home = client.get("/")
    assert r_home.status_code == 200
    assert "Affiliate Flow Studio" in r_home.text

    # 2. Create job with Product + Model images + Ad brief
    prod_img = _make_sample_image(tmp_path / "product.png", (235, 225, 210))
    model_img = _make_sample_image(tmp_path / "model.png", (65, 110, 150))

    with prod_img.open("rb") as pf, model_img.open("rb") as mf:
        r_create = client.post(
            "/api/jobs",
            data={
                "product_name": "Nồi chiên không dầu mặt kính 6L",
                "ad_brief": "Chiên rán không bắn dầu khắp bếp. Nhìn xuyên qua mặt kính dễ canh độ giòn. Rửa lòng nồi cực nhanh chỉ 1 phút, dung tích 6L đủ cho cả gia đình.",
                "price_or_offer": "đang giảm còn 890K",
                "blueprint": "A1",
                "flow_model": "veo_3_1_lite",
                "outputs_per_scene": "2",
                "voice": "vi-VN-NamMinhNeural",
            },
            files={
                "product_image": ("product.png", pf, "image/png"),
                "model_image": ("model.png", mf, "image/png"),
            },
        )
    assert r_create.status_code == 200, r_create.text
    job = r_create.json()
    job_id = job["job_id"]
    job_dir = get_job_dir(job_id)

    try:
        assert job["rubric"]["passed"] is True
        assert job["rubric"]["total_score"] >= 80
        assert job["credit_estimate"]["image_credits"] == 0
        assert job["credit_estimate"]["total_video_credits"] == 40
        assert len(job["scenes"]) == 4
        assert (job_dir / "flow_runbook.md").exists()

        # 3. Upload 4 synthetic 9:16 Flow clips & render final MP4
        clip_colors = ["0x1e293b", "0x14532d", "0x7c2d12", "0x1e3a8a"]
        clip_paths = [
            _make_sample_clip(tmp_path / f"s{i}.mp4", c, duration_sec=4)
            for i, c in enumerate(clip_colors, start=1)
        ]

        files_payload = {}
        handles = []
        try:
            for i, cp in enumerate(clip_paths, start=1):
                h = cp.open("rb")
                handles.append(h)
                files_payload[f"scene_0{i}"] = (cp.name, h, "video/mp4")
            r_up = client.post(f"/api/jobs/{job_id}/upload-media", files=files_payload)
        finally:
            for h in handles:
                h.close()

        assert r_up.status_code == 200, r_up.text
        up_job = r_up.json()
        assert up_job["status"] == "clips_ready"

        # 4. Render final 1080x1920 MP4 + QA Safe Zone contact sheet
        r_ren = client.post(f"/api/jobs/{job_id}/render?preview=false")
        assert r_ren.status_code == 200, r_ren.text
        done_job = r_ren.json()

        assert done_job["status"] == "rendered"
        assert done_job["render_meta"]["width"] == 1080
        assert done_job["render_meta"]["height"] == 1920
        assert done_job["render_meta"]["video_codec"] == "h264"
        assert done_job["render_meta"]["audio_codec"] == "aac"
        assert done_job["render_meta"]["duration_sec"] >= 16.0
        assert done_job["render_meta"]["used_flow_clips"] == 4
        assert (job_dir / "final_affiliate_9x16.mp4").exists()
        assert (job_dir / "qa_safezone_sheet.png").exists()
    finally:
        if job_dir.exists():
            shutil.rmtree(job_dir, ignore_errors=True)
