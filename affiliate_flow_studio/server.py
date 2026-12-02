from __future__ import annotations

import shutil
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel

from affiliate_flow_studio.config import (
    FLOW_VIDEO_PRESETS,
    GOOGLE_FLOW_DEFAULT_URL,
    GOOGLE_FLOW_IMAGE_MODEL,
    STATIC_DIR,
    VOICE_PRESETS,
)
from affiliate_flow_studio.planner import audit_affiliate_job, build_affiliate_job
from affiliate_flow_studio.schemas import AffiliateJobInput
from affiliate_flow_studio.storage import get_job_dir, list_jobs, load_manifest, save_manifest
from affiliate_flow_studio.video_assembler import assemble_affiliate_video

app = FastAPI(
    title="Affiliate Flow Studio (Standalone — Zero-Impact)",
    version="1.0.0",
)


def _save_upload(upload: UploadFile, dest_no_ext: Path, default_ext: str) -> str:
    orig_suffix = Path(upload.filename or "").suffix.lower()
    ext = orig_suffix if orig_suffix in (".png", ".jpg", ".jpeg", ".webp", ".mp4", ".mov", ".webm", ".mp3", ".wav", ".m4a") else default_ext
    dest = dest_no_ext.with_suffix(ext)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("wb") as f:
        shutil.copyfileobj(upload.file, f)
    return dest.name


@app.get("/", response_class=HTMLResponse)
def index_page() -> HTMLResponse:
    html_path = STATIC_DIR / "index.html"
    if not html_path.exists():
        raise HTTPException(status_code=500, detail="Thiếu static/index.html")
    return HTMLResponse(html_path.read_text(encoding="utf-8"))


@app.get("/api/presets")
def get_presets() -> dict:
    return {
        "image_model": GOOGLE_FLOW_IMAGE_MODEL,
        "video_presets": FLOW_VIDEO_PRESETS,
        "voices": VOICE_PRESETS,
        "default_flow_url": GOOGLE_FLOW_DEFAULT_URL,
    }


@app.get("/api/jobs")
def api_list_jobs() -> dict:
    jobs = list_jobs(limit=30)
    return {"jobs": [j.model_dump() for j in jobs]}


@app.get("/api/jobs/{job_id}")
def api_get_job(job_id: str) -> dict:
    try:
        manifest = load_manifest(job_id)
        save_manifest(manifest)
        return manifest.model_dump()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@app.post("/api/jobs")
async def api_create_job(
    product_name: str = Form(...),
    ad_brief: str = Form(...),
    target_audience: str = Form("Người tiêu dùng trẻ, mẹ bỉm & dân văn phòng Việt Nam"),
    price_or_offer: str = Form(""),
    product_visual_notes: str = Form(""),
    model_visual_notes: str = Form(""),
    blueprint: str = Form("A1"),
    flow_model: str = Form("veo_3_1_lite"),
    outputs_per_scene: int = Form(2),
    voice: str = Form("vi-VN-NamMinhNeural"),
    voice_rate: str = Form("+12%"),
    flow_project_url: str = Form(GOOGLE_FLOW_DEFAULT_URL),
    use_nano_banana_keyframes: bool = Form(True),
    product_image: UploadFile = File(...),
    model_image: UploadFile | None = File(None),
) -> dict:
    inp = AffiliateJobInput(
        product_name=product_name.strip(),
        ad_brief=ad_brief.strip(),
        target_audience=target_audience.strip() or "Khách hàng TikTok Việt Nam",
        price_or_offer=price_or_offer.strip(),
        product_visual_notes=product_visual_notes.strip(),
        model_visual_notes=model_visual_notes.strip(),
        blueprint=blueprint if blueprint in ("A1", "A2", "A3") else "A1",
        flow_model=flow_model if flow_model in FLOW_VIDEO_PRESETS else "veo_3_1_lite",
        outputs_per_scene=max(1, min(4, int(outputs_per_scene))),
        voice=voice if voice in VOICE_PRESETS else "vi-VN-NamMinhNeural",
        voice_rate=voice_rate.strip() or "+12%",
        flow_project_url=flow_project_url.strip() or GOOGLE_FLOW_DEFAULT_URL,
        use_nano_banana_keyframes=bool(use_nano_banana_keyframes),
    )

    manifest = build_affiliate_job(
        inp,
        product_image_rel="inputs/product.png",
        model_image_rel="inputs/model.png" if model_image and model_image.filename else None,
    )
    job_dir = get_job_dir(manifest.job_id)
    (job_dir / "inputs").mkdir(parents=True, exist_ok=True)
    (job_dir / "keyframes").mkdir(parents=True, exist_ok=True)
    (job_dir / "clips").mkdir(parents=True, exist_ok=True)

    prod_fname = _save_upload(product_image, job_dir / "inputs" / "product", ".png")
    manifest.product_image = f"inputs/{prod_fname}"

    if model_image is not None and model_image.filename:
        mod_fname = _save_upload(model_image, job_dir / "inputs" / "model", ".png")
        manifest.model_image = f"inputs/{mod_fname}"
    else:
        manifest.model_image = None

    save_manifest(manifest)
    return manifest.model_dump()


class SceneEditPayload(BaseModel):
    scene_index: int
    top_pill_text: str | None = None
    subtitle_text: str | None = None
    voiceover_vi: str | None = None
    nano_banana_prompt: str | None = None
    flow_video_prompt: str | None = None


@app.post("/api/jobs/{job_id}/scenes/update")
def api_update_scenes(job_id: str, updates: list[SceneEditPayload]) -> dict:
    try:
        manifest = load_manifest(job_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    by_idx = {u.scene_index: u for u in updates}
    for sc in manifest.scenes:
        if sc.scene_index in by_idx:
            u = by_idx[sc.scene_index]
            if u.top_pill_text is not None:
                sc.top_pill_text = u.top_pill_text.strip()
            if u.subtitle_text is not None:
                sc.subtitle_text = u.subtitle_text.strip()
            if u.voiceover_vi is not None:
                sc.voiceover_vi = u.voiceover_vi.strip()
            if u.nano_banana_prompt is not None:
                sc.nano_banana_prompt = u.nano_banana_prompt.strip()
            if u.flow_video_prompt is not None:
                sc.flow_video_prompt = u.flow_video_prompt.strip()

    manifest.rubric = audit_affiliate_job(manifest)
    save_manifest(manifest)
    return manifest.model_dump()


@app.post("/api/jobs/{job_id}/upload-media")
async def api_upload_media(
    job_id: str,
    scene_01: UploadFile | None = File(None),
    scene_02: UploadFile | None = File(None),
    scene_03: UploadFile | None = File(None),
    scene_04: UploadFile | None = File(None),
    real_broll: UploadFile | None = File(None),
    bgm_audio: UploadFile | None = File(None),
) -> dict:
    try:
        manifest = load_manifest(job_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    job_dir = get_job_dir(job_id)
    scene_uploads = {1: scene_01, 2: scene_02, 3: scene_03, 4: scene_04}
    for idx, up in scene_uploads.items():
        if up is not None and up.filename:
            fname = _save_upload(up, job_dir / "clips" / f"scene_{idx:02d}", ".mp4")
            for sc in manifest.scenes:
                if sc.scene_index == idx:
                    sc.clip_filename = f"clips/{fname}"

    if real_broll is not None and real_broll.filename:
        bfname = _save_upload(real_broll, job_dir / "inputs" / "real_broll", ".mp4")
        manifest.real_broll_clip = f"inputs/{bfname}"

    if bgm_audio is not None and bgm_audio.filename:
        afname = _save_upload(bgm_audio, job_dir / "inputs" / "bgm", ".mp3")
        manifest.bgm_audio = f"inputs/{afname}"

    manifest = load_manifest(job_id)
    # Bảo toàn real_broll & bgm
    if real_broll is not None and real_broll.filename:
        manifest.real_broll_clip = f"inputs/{bfname}"
    if bgm_audio is not None and bgm_audio.filename:
        manifest.bgm_audio = f"inputs/{afname}"
    save_manifest(manifest)
    return manifest.model_dump()


@app.post("/api/jobs/{job_id}/render")
def api_render_job(job_id: str, preview: bool = False) -> dict:
    try:
        manifest = load_manifest(job_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    job_dir = get_job_dir(job_id)
    try:
        video_path, qa_path, meta = assemble_affiliate_video(job_dir, manifest, preview_mode=preview)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Lỗi render video: {exc}")

    if preview:
        manifest.preview_video_file = video_path.name
    else:
        manifest.final_video_file = video_path.name
        manifest.status = "rendered"
    manifest.qa_sheet_file = qa_path.name
    manifest.render_meta = meta
    save_manifest(manifest)
    return manifest.model_dump()


@app.get("/api/jobs/{job_id}/files/{subpath:path}")
def api_serve_job_file(job_id: str, subpath: str) -> FileResponse:
    job_dir = get_job_dir(job_id).resolve()
    target = (job_dir / subpath).resolve()
    if not str(target).startswith(str(job_dir)) or not target.exists() or not target.is_file():
        raise HTTPException(status_code=404, detail="Không tìm thấy tệp.")
    return FileResponse(target)
