from __future__ import annotations

import asyncio
import base64
import json
import math
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
from typing import Any

import aiohttp
from aiohttp import web
from PIL import Image, ImageDraw

from cinematic_3d_story_bot.audio_engine import build_story_audio
from cinematic_3d_story_bot.config import (
    RATIO_DIMENSIONS,
    WEB_RUNTIME_ROOT,
    find_ffmpeg,
    find_headless_browser,
    find_three_module_js,
)
from cinematic_3d_story_bot.schemas import StoryProject


def _pick_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _format_mmss(sec: float) -> str:
    total = max(0, int(round(sec)))
    return f"{total // 60:02d}:{total % 60:02d}"


def _write_longform_blueprint_md(project: StoryProject, audio_meta: dict[str, Any], out_path: Path) -> None:
    lines: list[str] = [
        f"# Dàn Ý Kịch Bản YouTube Dài (14 Phút · 8 Chương): {project.title}",
        "",
        f"> **Slug:** `{project.slug}` · **Phong cách:** Three.js 3D Stylized World + 2D Ricks-Style Code Character · **Giọng đọc:** `{audio_meta['voice']}` (`{audio_meta['rate']}`) · **Chuẩn âm thanh:** `-14 LUFS`",
        "",
        "## 1. Dàn Ý Tổng Thể 8 Chương (14 Phút · Segment Chunking)",
        "",
        "| Chương | Mốc thời gian | Tiêu đề | World Kit 3D | Nhiệm vụ cốt truyện & Open Loop / Twist |",
        "|---:|---|---|---|---|",
    ]
    for ch in project.full_8_chapter_outline:
        kits = ", ".join(f"`{k}`" for k in ch.world_kits)
        lines.append(
            f"| **Ch.{ch.chapter_number}** | `{ch.time_range}` | {ch.title} | {kits} | {ch.narrative_goal} *({ch.open_loop_or_twist})* |"
        )

    lines.extend(["", "## 2. Bảng Phân Cảnh Tập Pilot Đã Dựng (Audio-Synced)", ""])
    lines.append("| # | Mốc thời gian | Bối cảnh 3D | Nhân vật & Đạo cụ | Lời thoại |")
    lines.append("|---:|---|---|---|---|")
    for idx, (sc, tm) in enumerate(zip(project.scenes, audio_meta["scene_timings"]), start=1):
        chars = ", ".join(
            f"{c.name} ({c.expression}" + (f", {c.prop}" if c.prop != "none" else "") + ")"
            for c in sc.characters
        ) or "_Chỉ không gian 3D & Bản đồ_"
        lines.append(
            f"| {idx} | `{_format_mmss(tm['start'])}–{_format_mmss(tm['end'])}` | `{sc.world_kit}` ({sc.time_of_day}) | {chars} | {sc.narration} |"
        )

    lines.extend(["", "## 3. Mốc Chương YouTube (Chapters)", ""])
    seen_labels: set[str] = set()
    for sc, tm in zip(project.scenes, audio_meta["scene_timings"]):
        if sc.chapter_label not in seen_labels:
            seen_labels.add(sc.chapter_label)
            lines.append(f"- `{_format_mmss(tm['start'])}` {sc.chapter_label}")
    lines.append("")
    out_path.write_text("\n".join(lines), encoding="utf-8")


def _build_contact_sheet(frames: list[tuple[str, bytes]], out_png: Path, cols: int = 3) -> None:
    if not frames:
        return
    pil_imgs: list[tuple[str, Image.Image]] = []
    for label, raw in frames:
        from io import BytesIO

        im = Image.open(BytesIO(raw)).convert("RGB")
        im.thumbnail((640, 360), Image.Resampling.LANCZOS)
        pil_imgs.append((label, im))

    tw, th = pil_imgs[0][1].size
    rows = math.ceil(len(pil_imgs) / cols)
    pad = 16
    banner_h = 34
    sheet = Image.new("RGB", (cols * (tw + pad) + pad, rows * (th + banner_h + pad) + pad), (12, 16, 28))
    draw = ImageDraw.Draw(sheet)

    for idx, (label, im) in enumerate(pil_imgs):
        r = idx // cols
        c = idx % cols
        x = pad + c * (tw + pad)
        y = pad + r * (th + banner_h + pad)
        draw.rectangle([x, y, x + tw, y + banner_h], fill=(22, 30, 52))
        draw.text((x + 10, y + 9), label, fill=(250, 204, 21))
        sheet.paste(im, (x, y + banner_h))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_png)


class _CDPTab:
    def __init__(self, ws: aiohttp.ClientWebSocketResponse) -> None:
        self.ws = ws
        self._cid = 0

    async def call(self, method: str, params: dict[str, Any] | None = None, *, timeout: float = 60.0) -> dict[str, Any]:
        self._cid += 1
        req_id = self._cid
        await self.ws.send_json({"id": req_id, "method": method, "params": params or {}})
        while True:
            msg_raw = await self.ws.receive(timeout=timeout)
            if msg_raw.type != aiohttp.WSMsgType.TEXT:
                raise RuntimeError(f"CDP WebSocket unexpected frame: {msg_raw.type}")
            msg = json.loads(msg_raw.data)
            if msg.get("id") == req_id:
                if "error" in msg:
                    raise RuntimeError(f"CDP {method} error: {msg['error']}")
                return msg.get("result", {})

    async def eval_b64(self, js_expr: str) -> bytes:
        res = await self.call("Runtime.evaluate", {"expression": js_expr, "returnByValue": True})
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS eval exception: {res['exceptionDetails']}")
        val = res.get("result", {}).get("value", "")
        if not val:
            raise RuntimeError("Canvas capture returned empty image data.")
        return base64.b64decode(val)


async def _render_webgl_chunk(
    stage_url: str,
    browser_exe: Path,
    ffmpeg: str,
    out_chunk_mp4: Path,
    ffmpeg_log: Path,
    *,
    width: int,
    height: int,
    fps: int,
    start_frame: int,
    end_frame: int,
    total_frames: int,
    workers: int = 2,
    capture_cover_path: Path | None = None,
    thumbnail_variants: list[dict[str, Any]] | None = None,
    qa_sample_times: list[tuple[str, float]] | None = None,
    contact_sheet_path: Path | None = None,
    crf: int = 18,
    maxrate_kbps: int | None = None,
) -> dict[str, Any]:
    cdp_port = _pick_free_port()
    user_data = tempfile.mkdtemp(prefix="cinematic_3d_cdp_")
    chrome_args = [
        str(browser_exe),
        "--headless=new",
        "--use-gl=angle",
        "--enable-webgl",
        "--ignore-gpu-blocklist",
        "--no-sandbox",
        "--disable-dev-shm-usage",
        "--hide-scrollbars",
        "--mute-audio",
        f"--remote-debugging-port={cdp_port}",
        f"--user-data-dir={user_data}",
        f"--window-size={width},{height}",
        "about:blank",
    ]
    proc_chrome = subprocess.Popen(chrome_args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    chunk_frames = max(0, end_frame - start_frame)
    n_workers = 1 if chunk_frames == 0 else max(1, min(workers, chunk_frames))

    try:
        async with aiohttp.ClientSession() as sess:
            base_http = f"http://127.0.0.1:{cdp_port}"
            first_ws: str | None = None
            for _ in range(80):
                try:
                    async with sess.get(f"{base_http}/json/list") as resp:
                        tab_list = await resp.json()
                        for tb in tab_list:
                            if tb.get("type") == "page" and tb.get("webSocketDebuggerUrl"):
                                first_ws = tb["webSocketDebuggerUrl"]
                                break
                        if first_ws:
                            break
                except Exception:
                    await asyncio.sleep(0.15)
            if not first_ws:
                raise RuntimeError("Chrome headless DevTools không khởi động kịp thời gian chờ.")

            ws_urls: list[str] = [first_ws]
            for _ in range(n_workers - 1):
                async with sess.put(f"{base_http}/json/new?about:blank") as resp:
                    created = await resp.json()
                    ws_urls.append(created["webSocketDebuggerUrl"])

            sockets = [await sess.ws_connect(u, max_msg_size=64 * 1024 * 1024) for u in ws_urls]
            tabs = [_CDPTab(s) for s in sockets]

            try:
                async def _load_tab(tab: _CDPTab) -> None:
                    await tab.call(
                        "Emulation.setDeviceMetricsOverride",
                        {"width": width, "height": height, "deviceScaleFactor": 1, "mobile": False},
                    )
                    await tab.call("Page.navigate", {"url": stage_url})

                await asyncio.gather(*(_load_tab(t) for t in tabs))

                for tab in tabs:
                    ready = False
                    for _ in range(120):
                        chk = await tab.call(
                            "Runtime.evaluate",
                            {"expression": "Boolean(window.__STAGE_READY__)", "returnByValue": True},
                        )
                        if chk.get("result", {}).get("value") is True:
                            ready = True
                            break
                        await asyncio.sleep(0.08)
                    if not ready:
                        raise RuntimeError("stage.html không khởi tạo được window.__STAGE_READY__.")

                out_info: dict[str, Any] = {}
                if capture_cover_path is not None:
                    cover_bytes = await tabs[0].eval_b64(
                        "(() => { window.renderCover(0); return document.getElementById('stage').toDataURL('image/png').split(',')[1]; })()"
                    )
                    capture_cover_path.parent.mkdir(parents=True, exist_ok=True)
                    capture_cover_path.write_bytes(cover_bytes)
                    out_info["cover_thumbnail"] = str(capture_cover_path)

                if thumbnail_variants and capture_cover_path is not None:
                    saved_thumbs: list[str] = []
                    for v_idx, var in enumerate(thumbnail_variants):
                        fname = str(var.get("filename") or f"thumb_{v_idx + 1}.png")
                        t_path = capture_cover_path.parent / fname
                        t_bytes = await tabs[0].eval_b64(
                            f"(() => {{ window.renderCover({v_idx}); return document.getElementById('stage').toDataURL('image/png').split(',')[1]; }})()"
                        )
                        t_path.write_bytes(t_bytes)
                        saved_thumbs.append(str(t_path))
                    out_info["ab_thumbnails"] = saved_thumbs

                if qa_sample_times and contact_sheet_path is not None:
                    qa_captures: list[tuple[str, bytes]] = []
                    for label, t_sample in qa_sample_times:
                        img_b = await tabs[0].eval_b64(
                            f"(() => {{ window.renderAt({t_sample:.4f}); return document.getElementById('stage').toDataURL('image/png').split(',')[1]; }})()"
                        )
                        qa_captures.append((label, img_b))
                    cols = 4 if len(qa_captures) > 12 else 3
                    _build_contact_sheet(qa_captures, contact_sheet_path, cols=cols)
                    out_info["contact_sheet"] = str(contact_sheet_path)
                    out_info["scenes_captured"] = len(qa_captures)

                if chunk_frames == 0:
                    return out_info

                out_chunk_mp4.parent.mkdir(parents=True, exist_ok=True)
                ff_cmd = [
                    ffmpeg,
                    "-y",
                    "-f",
                    "image2pipe",
                    "-vcodec",
                    "mjpeg",
                    "-framerate",
                    str(fps),
                    "-i",
                    "-",
                    "-c:v",
                    "libx264",
                    "-preset",
                    "medium",
                    "-crf",
                    str(crf),
                ]
                if maxrate_kbps:
                    ff_cmd.extend(["-maxrate", f"{maxrate_kbps}k", "-bufsize", f"{maxrate_kbps * 2}k"])
                ff_cmd.extend(["-pix_fmt", "yuv420p", str(out_chunk_mp4)])
                with ffmpeg_log.open("ab") as logf:
                    ff_proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE, stdout=logf, stderr=logf)
                    assert ff_proc.stdin is not None
                    try:
                        for base_f in range(start_frame, end_frame, n_workers):
                            count = min(n_workers, end_frame - base_f)
                            tasks = []
                            for k in range(count):
                                f_idx = base_f + k
                                t_s = f_idx / float(fps)
                                expr = (
                                    f"(() => {{ window.renderAt({t_s:.6f}); "
                                    f"return document.getElementById('stage').toDataURL('image/jpeg', 0.93).split(',')[1]; }})()"
                                )
                                tasks.append(tabs[k].eval_b64(expr))
                            jpg_batch = await asyncio.gather(*tasks)
                            for jb in jpg_batch:
                                ff_proc.stdin.write(jb)
                            if ((base_f - start_frame) // n_workers) % 45 == 0:
                                pct = min(100.0, (base_f + count) * 100.0 / total_frames)
                                print(f"  [3D Render] {base_f + count}/{total_frames} frames ({pct:.1f}%)", flush=True)
                    finally:
                        ff_proc.stdin.close()
                    ret = ff_proc.wait()
                    if ret != 0:
                        raise RuntimeError(f"FFmpeg chunk exited with code {ret}; xem log tại {ffmpeg_log}")
                return out_info
            finally:
                await asyncio.gather(*(s.close() for s in sockets), return_exceptions=True)
    finally:
        proc_chrome.terminate()
        try:
            proc_chrome.wait(timeout=5)
        except Exception:
            proc_chrome.kill()
        shutil.rmtree(user_data, ignore_errors=True)


async def _run_browser_render(
    payload_bytes: bytes,
    audio_path: str,
    out_mp4: Path,
    cover_png_path: Path,
    contact_sheet_path: Path,
    ffmpeg_log: Path,
    *,
    width: int,
    height: int,
    fps: int,
    total_frames: int,
    qa_sample_times: list[tuple[str, float]],
    workers: int = 2,
    qa_only: bool = False,
    chunk_size_frames: int = 600,
    thumbnail_variants: list[dict[str, Any]] | None = None,
    resume_chunks: bool = True,
    crf: int = 18,
    maxrate_kbps: int | None = None,
    audio_bitrate: str = "192k",
) -> dict[str, Any]:
    three_js_path = find_three_module_js()
    browser_exe = find_headless_browser()
    ffmpeg = find_ffmpeg()

    app = web.Application()

    async def _serve_payload(_req: web.Request) -> web.Response:
        return web.Response(body=payload_bytes, content_type="application/json")

    async def _serve_three(_req: web.Request) -> web.Response:
        return web.FileResponse(three_js_path)

    async def _serve_file(req: web.Request) -> web.Response:
        fname = req.match_info["fname"]
        fpath = (WEB_RUNTIME_ROOT / fname).resolve()
        if not fpath.exists() or WEB_RUNTIME_ROOT.resolve() not in fpath.parents:
            raise web.HTTPNotFound()
        return web.FileResponse(fpath)

    app.router.add_get("/job_payload.json", _serve_payload)
    app.router.add_get("/three.module.min.js", _serve_three)
    app.router.add_get("/{fname}", _serve_file)

    runner = web.AppRunner(app)
    await runner.setup()
    http_port = _pick_free_port()
    site = web.TCPSite(runner, "127.0.0.1", http_port)
    await site.start()
    stage_url = f"http://127.0.0.1:{http_port}/stage.html"

    try:
        if qa_only:
            res = await _render_webgl_chunk(
                stage_url=stage_url,
                browser_exe=browser_exe,
                ffmpeg=ffmpeg,
                out_chunk_mp4=ffmpeg_log.parent / "_unused.mp4",
                ffmpeg_log=ffmpeg_log,
                width=width,
                height=height,
                fps=fps,
                start_frame=0,
                end_frame=0,
                total_frames=total_frames,
                workers=1,
                capture_cover_path=cover_png_path,
                thumbnail_variants=thumbnail_variants,
                qa_sample_times=qa_sample_times,
                contact_sheet_path=contact_sheet_path,
            )
            res["mode"] = "qa_only"
            return res

        # Chunked WebGL render with automatic per-chunk resume (rock-solid for 10-20 min videos!)
        chunks_dir = ffmpeg_log.parent / "chunks"
        chunks_dir.mkdir(parents=True, exist_ok=True)
        chunk_files: list[Path] = []
        ab_thumbs_out: list[str] = []

        chunk_idx = 0
        for s_frame in range(0, total_frames, chunk_size_frames):
            e_frame = min(total_frames, s_frame + chunk_size_frames)
            c_path = chunks_dir / f"chunk_{chunk_idx:03d}.mp4"
            if resume_chunks and c_path.exists() and c_path.stat().st_size > 20_000 and chunk_idx > 0:
                print(f"[Chunk {chunk_idx + 1}] Reusing cached {c_path.name} ({s_frame}..{e_frame - 1})", flush=True)
                chunk_files.append(c_path)
                chunk_idx += 1
                continue

            print(f"[Chunk {chunk_idx + 1}] Rendering frames {s_frame}..{e_frame - 1}...", flush=True)
            c_info = await _render_webgl_chunk(
                stage_url=stage_url,
                browser_exe=browser_exe,
                ffmpeg=ffmpeg,
                out_chunk_mp4=c_path,
                ffmpeg_log=ffmpeg_log,
                width=width,
                height=height,
                fps=fps,
                start_frame=s_frame,
                end_frame=e_frame,
                total_frames=total_frames,
                workers=workers,
                capture_cover_path=cover_png_path if chunk_idx == 0 else None,
                thumbnail_variants=thumbnail_variants if chunk_idx == 0 else None,
                qa_sample_times=qa_sample_times if chunk_idx == 0 else None,
                contact_sheet_path=contact_sheet_path if chunk_idx == 0 else None,
                crf=crf,
                maxrate_kbps=maxrate_kbps,
            )
            if c_info.get("ab_thumbnails"):
                ab_thumbs_out = list(c_info["ab_thumbnails"])
            chunk_files.append(c_path)
            chunk_idx += 1

        # Stitch chunks losslessly and mux master -14 LUFS audio
        concat_txt = chunks_dir / "chunks_concat.txt"
        concat_txt.write_text(
            "\n".join(f"file '{p.resolve().as_posix()}'" for p in chunk_files),
            encoding="utf-8",
        )
        out_mp4.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(concat_txt),
                "-i",
                audio_path,
                "-map",
                "0:v:0",
                "-map",
                "1:a:0",
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-b:a",
                audio_bitrate,
                "-ar",
                "48000",
                "-movflags",
                "+faststart",
                "-shortest",
                str(out_mp4),
            ],
            capture_output=True,
            check=True,
        )

        return {
            "mode": "full_render",
            "video_path": str(out_mp4),
            "size_bytes": out_mp4.stat().st_size,
            "cover_thumbnail": str(cover_png_path),
            "ab_thumbnails": ab_thumbs_out,
            "contact_sheet": str(contact_sheet_path),
            "total_frames": total_frames,
            "chunks": len(chunk_files),
            "fps": fps,
            "width": width,
            "height": height,
        }
    finally:
        await runner.cleanup()


def render_story_project(
    project: StoryProject,
    out_dir: Path,
    *,
    workers: int = 2,
    qa_only: bool = False,
    resume_chunks: bool = True,
) -> dict[str, Any]:
    """End-to-end 3D World + 2D Ricks Character render pipeline with Contact Sheet QA & chunk resume."""
    out_dir.mkdir(parents=True, exist_ok=True)
    work_dir = out_dir / "_work"
    work_dir.mkdir(parents=True, exist_ok=True)

    project.save_json(out_dir / "project.json")

    # 1. Build Edge TTS + WordBoundary + Procedural BGM/SFX (-14 LUFS)
    audio_meta = build_story_audio(project, work_dir)
    total_duration = float(audio_meta["total_duration"])

    width, height = RATIO_DIMENSIONS[project.ratio]
    fps = int(project.fps or 30)
    total_frames = int(math.ceil(total_duration * fps))

    payload = {
        "width": width,
        "height": height,
        "fps": fps,
        "totalDuration": total_duration,
        "thumbnailKicker": project.thumbnail_kicker,
        "thumbnailHeadline": project.thumbnail_headline,
        "thumbnailSubline": project.thumbnail_subline,
        "thumbnailVariants": project.thumbnail_variants,
        "scenes": [s.model_dump(mode="json") for s in project.scenes],
        "timings": audio_meta["scene_timings"],
    }
    payload_bytes = json.dumps(payload, ensure_ascii=False).encode("utf-8")

    # Pick crisp midpoint of each scene for Contact Sheet QA
    qa_samples: list[tuple[str, float]] = []
    for idx, (sc, tm) in enumerate(zip(project.scenes, audio_meta["scene_timings"]), start=1):
        mid_t = float(tm["speech_start"]) + max(0.8, (float(tm["speech_end"]) - float(tm["speech_start"])) * 0.45)
        qa_samples.append((f"S{idx:02d} {sc.world_kit} ({_format_mmss(mid_t)})", mid_t))

    out_mp4 = out_dir / f"{project.slug}.mp4"
    cover_png = out_dir / "cover_thumbnail_16x9.png"
    contact_sheet = out_dir / "qa_contact_sheet.png"
    ffmpeg_log = work_dir / "ffmpeg_render.log"

    # Export full 8-chapter blueprint & deduplicated YouTube Chapters file
    blueprint_md = out_dir / "full_8_chapter_blueprint.md"
    _write_longform_blueprint_md(project, audio_meta, blueprint_md)

    chapters_txt = out_dir / "youtube_chapters.txt"
    chapter_lines: list[str] = []
    seen_ch: set[str] = set()
    for sc, tm in zip(project.scenes, audio_meta["scene_timings"]):
        if sc.chapter_label not in seen_ch:
            seen_ch.add(sc.chapter_label)
            chapter_lines.append(f"{_format_mmss(tm['start'])} {sc.chapter_label}")
    chapters_txt.write_text("\n".join(chapter_lines) + "\n", encoding="utf-8")

    # Adaptive quality control: keep 10-15 min 1080p MP4 crisp AND cleanly under 95 MB for GitHub!
    is_longform = total_duration >= 180.0
    crf = 22 if is_longform else 18
    maxrate_kbps = 950 if is_longform else None
    audio_bitrate = "128k" if is_longform else "192k"

    render_res = asyncio.run(
        _run_browser_render(
            payload_bytes=payload_bytes,
            audio_path=audio_meta["master_audio_path"],
            out_mp4=out_mp4,
            cover_png_path=cover_png,
            contact_sheet_path=contact_sheet,
            ffmpeg_log=ffmpeg_log,
            width=width,
            height=height,
            fps=fps,
            total_frames=total_frames,
            qa_sample_times=qa_samples,
            workers=workers,
            qa_only=qa_only,
            thumbnail_variants=project.thumbnail_variants or None,
            resume_chunks=resume_chunks,
            crf=crf,
            maxrate_kbps=maxrate_kbps,
            audio_bitrate=audio_bitrate,
        )
    )
    render_res["duration_seconds"] = total_duration
    render_res["voice"] = audio_meta["voice"]
    render_res["blueprint_md"] = str(blueprint_md)
    render_res["chapters_txt"] = str(chapters_txt)
    return render_res
