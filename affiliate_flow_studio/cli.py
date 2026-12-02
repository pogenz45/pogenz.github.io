from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

import uvicorn

from affiliate_flow_studio.planner import build_affiliate_job
from affiliate_flow_studio.schemas import AffiliateJobInput
from affiliate_flow_studio.storage import get_job_dir, list_jobs, load_manifest, save_manifest
from affiliate_flow_studio.video_assembler import assemble_affiliate_video


def cmd_serve(args: argparse.Namespace) -> None:
    print(f"[Affiliate Flow Studio] Mo Web Form tai: http://{args.host}:{args.port}")
    uvicorn.run("affiliate_flow_studio.server:app", host=args.host, port=args.port, reload=False)


def cmd_create(args: argparse.Namespace) -> None:
    prod_src = Path(args.product_image).resolve()
    if not prod_src.exists():
        raise FileNotFoundError(f"Không thấy ảnh sản phẩm: {prod_src}")
    model_src = Path(args.model_image).resolve() if args.model_image else None
    if model_src is not None and not model_src.exists():
        raise FileNotFoundError(f"Không thấy ảnh model: {model_src}")

    inp = AffiliateJobInput(
        product_name=args.product_name,
        ad_brief=args.ad_brief,
        price_or_offer=args.offer or "",
        blueprint=args.blueprint,
        flow_model=args.flow_model,
        outputs_per_scene=args.outputs,
        voice=args.voice,
    )
    manifest = build_affiliate_job(
        inp,
        product_image_rel=f"inputs/product{prod_src.suffix.lower() or '.png'}",
        model_image_rel=f"inputs/model{model_src.suffix.lower() or '.png'}" if model_src else None,
    )
    job_dir = get_job_dir(manifest.job_id)
    (job_dir / "inputs").mkdir(parents=True, exist_ok=True)
    (job_dir / "keyframes").mkdir(parents=True, exist_ok=True)
    (job_dir / "clips").mkdir(parents=True, exist_ok=True)
    shutil.copy2(prod_src, job_dir / manifest.product_image)
    if model_src and manifest.model_image:
        shutil.copy2(model_src, job_dir / manifest.model_image)

    save_manifest(manifest)
    print(json.dumps({"job_id": manifest.job_id, "job_dir": str(job_dir), "rubric": manifest.rubric.total_score, "credits": manifest.credit_estimate.total_video_credits}, ensure_ascii=False, indent=2))


def cmd_assemble(args: argparse.Namespace) -> None:
    manifest = load_manifest(args.job_id)
    job_dir = get_job_dir(args.job_id)
    video_path, qa_path, meta = assemble_affiliate_video(job_dir, manifest, preview_mode=args.preview)
    if args.preview:
        manifest.preview_video_file = video_path.name
    else:
        manifest.final_video_file = video_path.name
        manifest.status = "rendered"
    manifest.qa_sheet_file = qa_path.name
    manifest.render_meta = meta
    save_manifest(manifest)
    print(json.dumps({"video": str(video_path), "qa_sheet": str(qa_path), "meta": meta}, ensure_ascii=False, indent=2))


def cmd_list(_: argparse.Namespace) -> None:
    jobs = list_jobs(limit=20)
    for j in jobs:
        clips = sum(1 for sc in j.scenes if sc.clip_filename)
        print(f"{j.job_id} | {j.status:13s} | {j.input.blueprint} | clips={clips}/4 | rubric={j.rubric.total_score}/100 | {j.input.product_name}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="affiliate_flow_studio", description="Standalone New-Style AI Affiliate Video Studio for Google Flow Ultra")
    sub = parser.add_subparsers(dest="command", required=True)

    p_serve = sub.add_parser("serve", help="Khởi chạy Web Form cục bộ")
    p_serve.add_argument("--host", default="127.0.0.1")
    p_serve.add_argument("--port", type=int, default=8765)
    p_serve.set_defaults(func=cmd_serve)

    p_create = sub.add_parser("create", help="Tạo nhanh 1 Job Affiliate từ CLI")
    p_create.add_argument("--product-name", required=True)
    p_create.add_argument("--ad-brief", required=True)
    p_create.add_argument("--product-image", required=True)
    p_create.add_argument("--model-image", default=None)
    p_create.add_argument("--offer", default="")
    p_create.add_argument("--blueprint", choices=["A1", "A2", "A3"], default="A1")
    p_create.add_argument("--flow-model", choices=["veo_3_1_lite", "omni_1_2_flash_720p"], default="veo_3_1_lite")
    p_create.add_argument("--outputs", type=int, default=2)
    p_create.add_argument("--voice", default="vi-VN-NamMinhNeural")
    p_create.set_defaults(func=cmd_create)

    p_asm = sub.add_parser("assemble", help="Ghép 4 clip Google Flow + giọng Việt + Safe Zone <= 71% thành MP4")
    p_asm.add_argument("job_id")
    p_asm.add_argument("--preview", action="store_true", help="Xuất bản xem thử Storyboard trước khi gen clip Flow")
    p_asm.set_defaults(func=cmd_assemble)

    p_list = sub.add_parser("list", help="Liệt kê các job Affiliate đã tạo")
    p_list.set_defaults(func=cmd_list)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
