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

from cinematic_3d_story_bot.audio_engine import build_story_audio, export_srt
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
    dur_str = _format_mmss(float(audio_meta["total_duration"]))
    is_full = len(project.scenes) >= 12
    heading_kind = f"Bản Đầy Đủ ({dur_str} · {len(project.full_8_chapter_outline)} Chương)" if is_full else f"Bản Pilot ({dur_str})"
    lines: list[str] = [
        f"# Dàn Ý & Bảng Phân Cảnh YouTube {heading_kind}: {project.title}",
        "",
        f"> **Slug:** `{project.slug}` · **Thời lượng thực:** `{dur_str}` ({len(project.scenes)} cảnh) · **Phong cách:** Three.js 3D Stylized World + 2D Ricks-Style Code Character · **Giọng đọc:** `{audio_meta['voice']}` (`{audio_meta['rate']}`) · **Chuẩn âm thanh:** `-14.0 LUFS` (2-pass linear)",
        "",
        "## 1. Dàn Ý Tổng Thể 8 Chương (Segment Chunking)",
        "",
        "| Chương | Mốc thời gian dự kiến | Tiêu đề | World Kit 3D | Nhiệm vụ cốt truyện & Open Loop / Twist |",
        "|---:|---|---|---|---|",
    ]
    for ch in project.full_8_chapter_outline:
        kits = ", ".join(f"`{k}`" for k in ch.world_kits)
        lines.append(
            f"| **Ch.{ch.chapter_number}** | `{ch.time_range}` | {ch.title} | {kits} | {ch.narrative_goal} *({ch.open_loop_or_twist})* |"
        )

    lines.extend(["", f"## 2. Bảng Phân Cảnh Đã Dựng ({len(project.scenes)} Cảnh · Audio-Synced)", ""])
    lines.append("| # | Mốc thời gian | Bối cảnh 3D | Mood / Ambience / Overlay | Nhân vật & Đạo cụ | Lời thoại |")
    lines.append("|---:|---|---|---|---|---|")
    for idx, (sc, tm) in enumerate(zip(project.scenes, audio_meta["scene_timings"]), start=1):
        chars = ", ".join(
            f"{c.name} ({c.expression}" + (f", {c.prop}" if c.prop != "none" else "") + ")"
            for c in sc.characters
        ) or "_Chỉ không gian 3D / Infographic_"
        meta_bits = [f"mood:`{sc.mood}`"]
        if sc.ambience != "none":
            meta_bits.append(f"amb:`{sc.ambience}`")
        if sc.chapter_intro_sec > 0:
            meta_bits.append(f"card:`{sc.chapter_intro_sec:.1f}s`")
        if sc.camera_beat_cuts:
            meta_bits.append(f"cuts:`{len(sc.camera_beat_cuts)}`")
        if sc.infographic and sc.infographic.get("kind"):
            meta_bits.append(f"info:`{sc.infographic['kind']}`")
        if sc.foreground_desk:
            meta_bits.append("desk")
        nar_disp = sc.narration if sc.narration.strip() else "_[Nhạc nền kết phim + YouTube End Screen]_"
        lines.append(
            f"| {idx} | `{_format_mmss(tm['start'])}–{_format_mmss(tm['end'])}` | `{sc.world_kit}` ({sc.time_of_day}) | {' · '.join(meta_bits)} | {chars} | {nar_disp} |"
        )

    lines.extend(["", "## 3. Mốc Chương YouTube (Chapters)", ""])
    seen_labels: set[str] = set()
    for sc, tm in zip(project.scenes, audio_meta["scene_timings"]):
        if sc.infographic and sc.infographic.get("kind") == "end_screen":
            continue
        if sc.chapter_label not in seen_labels:
            seen_labels.add(sc.chapter_label)
            lines.append(f"- `{_format_mmss(tm['start'])}` {sc.chapter_label}")
    lines.append("")
    out_path.write_text("\n".join(lines), encoding="utf-8")


def _write_youtube_upload_pack_md(
    project: StoryProject,
    chapter_lines: list[str],
    total_duration: float,
    out_path: Path,
) -> None:
    dur_str = _format_mmss(total_duration)
    hashtags_str = " ".join(f"#{h.lstrip('#')}" for h in project.hashtags)
    lines = [
        f"# Gói Xuất Bản YouTube: {project.title}",
        "",
        f"- **Thời lượng:** `{dur_str}`",
        f"- **Phụ đề CC kèm theo:** `subtitles.srt` (tự động đồng bộ dấu câu theo mệnh đề)",
        f"- **Số biến thể A/B Thumbnail:** `{len(project.thumbnail_variants) or 1}`",
        "",
        "## 1. Tiêu đề đề xuất (A/B Test)",
        f"- **Bản chính:** `{project.title}`",
        "- **Bản tò mò CTR cao:** `Kẻ Bán Đứt Tháp Eiffel 2 Lần: Cú Lật Tâm Lý Đỉnh Nhất Lịch Sử (Paris 1925)`",
        "",
        "## 2. Mô tả YouTube (Copy-Paste kèm Chapters)",
        "```text",
        project.youtube_description.strip(),
        "",
        "MỐC THỜI GIAN (CHAPTERS):",
        *chapter_lines,
        "",
        hashtags_str,
        "```",
        "",
        "## 3. Bình luận ghim (Pinned Comment kích thảo luận)",
        "> Theo bạn, nếu là ông trùm phế liệu André Poisson năm 1925, lúc thấy vị 'quan chức' hạ giọng đòi tiền hối lộ riêng, bạn có tin sái cổ không? Và bạn đoán Victor Lustig đã dùng chiêu gì để lấy $50.000 của trùm mafia Al Capone mà vẫn sống sót? Bình luận bên dưới nhé!",
        "",
        "## 4. Hướng dẫn gắn YouTube End Screen (14 giây cuối)",
        "- Mở YouTube Studio → **Màn hình kết thúc (End Screen)** tại 14 giây cuối video.",
        "- Đặt **1 thẻ Video tập tiếp theo** vào khung nét đứt **bên trái**, **1 thẻ Danh sách phát** vào khung nét đứt **bên phải**, và **nút Đăng ký kênh** ngay vào **vòng tròn vàng ở giữa**.",
        "",
    ]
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


def _pick_highlight_samples(project: StoryProject, scene_timings: list[dict[str, Any]]) -> list[tuple[str, float]]:
    """Select key showcase frames (Chapter Card, Infographics, Close-Up Cut, Female, Chicago, End Screen) for QA."""
    picks: list[tuple[str, float]] = []
    added_keys: set[str] = set()

    def _add(key: str, label: str, t_val: float) -> None:
        if key not in added_keys:
            added_keys.add(key)
            picks.append((label, t_val))

    for idx, (sc, tm) in enumerate(zip(project.scenes, scene_timings), start=1):
        start = float(tm["start"])
        sp_start = float(tm["speech_start"])
        sp_end = float(tm["speech_end"])
        sp_dur = max(1.0, sp_end - sp_start)

        if sc.chapter_intro_sec > 0.2 and "chapter_card" not in added_keys:
            _add("chapter_card", f"CHAPTER CARD Ch.{sc.chapter_index} (S{idx:02d})", start + sc.chapter_intro_sec * 0.48)

        info_kind = (sc.infographic or {}).get("kind")
        if info_kind == "end_screen":
            _add("end_screen", f"END SCREEN (S{idx:02d})", start + min(5.0, float(tm["duration"]) * 0.4))
        elif info_kind:
            _add(f"info_{info_kind}_{idx}", f"INFOGRAPHIC {info_kind} (S{idx:02d})", sp_start + sp_dur * 0.65)

        if sc.camera_beat_cuts and len([k for k in added_keys if k.startswith("closeup_")]) < 2:
            # Find first zoom beat cut
            for cut in sc.camera_beat_cuts:
                if float(cut.get("zoom_2d", 1.0)) > 1.1:
                    at_p = float(cut.get("at_progress", 0.4))
                    t_cut = sp_start + sp_dur * min(0.88, at_p + 0.12)
                    _add(f"closeup_{idx}", f"CLOSE-UP CUT (S{idx:02d})", t_cut)
                    break

        if any(c.is_female for c in sc.characters) and "female_char" not in added_keys:
            _add("female_char", f"FEMALE CHAR (S{idx:02d})", sp_start + sp_dur * 0.45)

        if sc.world_kit == "train_europe_1925" and "train_v2" not in added_keys:
            _add("train_v2", f"TRAIN 3D v2 (S{idx:02d})", sp_start + sp_dur * 0.45)

        if sc.world_kit == "chicago_1920s_night" and "chicago_1920s" not in added_keys:
            _add("chicago_1920s", f"CHICAGO 1920s (S{idx:02d})", sp_start + sp_dur * 0.48)

    return picks[:12]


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
    highlight_sample_times: list[tuple[str, float]] | None = None,
    highlights_sheet_path: Path | None = None,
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
            for _ in range(150):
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

                if highlight_sample_times and highlights_sheet_path is not None:
                    hl_captures: list[tuple[str, bytes]] = []
                    for label, t_sample in highlight_sample_times:
                        img_b = await tabs[0].eval_b64(
                            f"(() => {{ window.renderAt({t_sample:.4f}); return document.getElementById('stage').toDataURL('image/png').split(',')[1]; }})()"
                        )
                        hl_captures.append((label, img_b))
                    _build_contact_sheet(hl_captures, highlights_sheet_path, cols=3)
                    out_info["highlights_sheet"] = str(highlights_sheet_path)

                if chunk_frames == 0:
                    return out_info

                out_chunk_mp4.parent.mkdir(parents=True, exist_ok=True)
                # Explicit YouTube-standard bt709 TV-range yuv420p encoding (eliminates yuvj420p/bt470bg shift!)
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
                    "-vf",
                    "scale=in_range=full:out_range=tv,format=yuv420p",
                    "-c:v",
                    "libx264",
                    "-preset",
                    "medium",
                    "-crf",
                    str(crf),
                ]
                if maxrate_kbps:
                    ff_cmd.extend(["-maxrate", f"{maxrate_kbps}k", "-bufsize", f"{maxrate_kbps * 2}k"])
                ff_cmd.extend(
                    [
                        "-colorspace",
                        "bt709",
                        "-color_primaries",
                        "bt709",
                        "-color_trc",
                        "bt709",
                        "-color_range",
                        "tv",
                        "-pix_fmt",
                        "yuv420p",
                        str(out_chunk_mp4),
                    ]
                )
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
                                    f"return document.getElementById('stage').toDataURL('image/jpeg', 0.94).split(',')[1]; }})()"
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
    highlights_sheet_path: Path,
    ffmpeg_log: Path,
    *,
    width: int,
    height: int,
    fps: int,
    total_frames: int,
    qa_sample_times: list[tuple[str, float]],
    highlight_sample_times: list[tuple[str, float]],
    workers: int = 2,
    qa_only: bool = False,
    chunk_size_frames: int = 600,
    thumbnail_variants: list[dict[str, Any]] | None = None,
    resume_chunks: bool = True,
    crf: int = 18,
    maxrate_kbps: int | None = None,
    audio_bitrate: str = "192k",
    chunks_subdir: str = "chunks",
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
                highlight_sample_times=highlight_sample_times,
                highlights_sheet_path=highlights_sheet_path,
            )
            res["mode"] = "qa_only"
            return res

        chunks_dir = ffmpeg_log.parent / chunks_subdir
        chunks_dir.mkdir(parents=True, exist_ok=True)
        if not resume_chunks:
            for stale_chunk in chunks_dir.glob("chunk_*.mp4"):
                try:
                    stale_chunk.unlink()
                except OSError:
                    pass
        chunk_files: list[Path] = []
        ab_thumbs_out: list[str] = []

        chunk_idx = 0
        for s_frame in range(0, total_frames, chunk_size_frames):
            e_frame = min(total_frames, s_frame + chunk_size_frames)
            c_path = chunks_dir / f"chunk_{chunk_idx:03d}.mp4"
            if resume_chunks and c_path.exists() and c_path.stat().st_size > 20_000:
                print(f"[Chunk {chunk_idx + 1}] Reusing cached {c_path.name} ({s_frame}..{e_frame - 1})", flush=True)
                chunk_files.append(c_path)
                chunk_idx += 1
                continue

            print(f"[Chunk {chunk_idx + 1}] Rendering frames {s_frame}..{e_frame - 1}...", flush=True)
            c_info: dict[str, Any] = {}
            last_chunk_err: Exception | None = None
            for attempt in range(1, 4):
                try:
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
                        highlight_sample_times=highlight_sample_times if chunk_idx == 0 else None,
                        highlights_sheet_path=highlights_sheet_path if chunk_idx == 0 else None,
                        crf=crf,
                        maxrate_kbps=maxrate_kbps,
                    )
                    last_chunk_err = None
                    break
                except Exception as exc:
                    last_chunk_err = exc
                    print(f"  [Chunk {chunk_idx + 1}] Retry {attempt}/3 after Chrome/CDP hiccup: {exc}", flush=True)
                    await asyncio.sleep(2.5 * attempt)
            if last_chunk_err is not None:
                raise last_chunk_err
            if c_info.get("ab_thumbnails"):
                ab_thumbs_out = list(c_info["ab_thumbnails"])
            chunk_files.append(c_path)
            chunk_idx += 1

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
            "highlights_sheet": str(highlights_sheet_path),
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
    quality_preset: str = "github_compact",
) -> dict[str, Any]:
    """End-to-end 3D World + 2D Ricks Character render pipeline with Contact Sheet QA, SRT, & chunk resume."""
    out_dir.mkdir(parents=True, exist_ok=True)
    work_dir = out_dir / "_work"
    work_dir.mkdir(parents=True, exist_ok=True)

    project.save_json(out_dir / "project.json")

    # 1. Build Edge TTS + Punctuated WordBoundary + Multi-Mood BGM/Ambience/SFX (2-pass -14.0 LUFS)
    audio_meta = build_story_audio(project, work_dir)
    total_duration = float(audio_meta["total_duration"])

    # Export clean punctuated .srt for YouTube CC / SEO
    srt_path = export_srt(audio_meta["scene_timings"], out_dir / "subtitles.srt")

    width, height = RATIO_DIMENSIONS[project.ratio]
    fps = int(project.fps or 30)
    total_frames = int(math.ceil(total_duration * fps))

    payload = {
        "width": width,
        "height": height,
        "fps": fps,
        "totalDuration": total_duration,
        "burnSubtitles": project.burn_subtitles,
        "thumbnailKicker": project.thumbnail_kicker,
        "thumbnailHeadline": project.thumbnail_headline,
        "thumbnailSubline": project.thumbnail_subline,
        "thumbnailVariants": project.thumbnail_variants,
        "scenes": [s.model_dump(mode="json") for s in project.scenes],
        "timings": audio_meta["scene_timings"],
    }
    payload_bytes = json.dumps(payload, ensure_ascii=False).encode("utf-8")

    # Pick crisp live midpoint of each scene (after chapter intro card!) for Contact Sheet QA
    qa_samples: list[tuple[str, float]] = []
    for idx, (sc, tm) in enumerate(zip(project.scenes, audio_meta["scene_timings"]), start=1):
        if sc.infographic and sc.infographic.get("kind") == "end_screen":
            mid_t = float(tm["start"]) + min(5.0, float(tm["duration"]) * 0.45)
        else:
            sp_dur = max(1.0, float(tm["speech_end"]) - float(tm["speech_start"]))
            mid_t = float(tm["speech_start"]) + max(0.9, sp_dur * 0.48)
        qa_samples.append((f"S{idx:02d} {sc.world_kit} ({_format_mmss(mid_t)})", mid_t))

    highlight_samples = _pick_highlight_samples(project, audio_meta["scene_timings"])

    is_master = quality_preset == "youtube_master"
    out_mp4 = out_dir / (f"{project.slug}_youtube_master.mp4" if is_master else f"{project.slug}.mp4")
    cover_png = out_dir / "cover_thumbnail_16x9.png"
    contact_sheet = out_dir / "qa_contact_sheet.png"
    highlights_sheet = out_dir / "qa_highlights_sheet.png"
    ffmpeg_log = work_dir / "ffmpeg_render.log"

    blueprint_md = out_dir / "full_8_chapter_blueprint.md"
    _write_longform_blueprint_md(project, audio_meta, blueprint_md)

    chapters_txt = out_dir / "youtube_chapters.txt"
    chapter_lines: list[str] = []
    seen_ch: set[str] = set()
    for sc, tm in zip(project.scenes, audio_meta["scene_timings"]):
        if sc.infographic and sc.infographic.get("kind") == "end_screen":
            continue
        if sc.chapter_label not in seen_ch:
            seen_ch.add(sc.chapter_label)
            chapter_lines.append(f"{_format_mmss(tm['start'])} {sc.chapter_label}")
    chapters_txt.write_text("\n".join(chapter_lines) + "\n", encoding="utf-8")

    upload_pack_md = out_dir / "youtube_upload_pack.md"
    _write_youtube_upload_pack_md(project, chapter_lines, total_duration, upload_pack_md)

    is_longform = total_duration >= 180.0
    if is_master:
        crf = 18
        maxrate_kbps = 6000
        audio_bitrate = "192k"
        chunks_subdir = "chunks_master"
    else:
        crf = 22 if is_longform else 18
        maxrate_kbps = 950 if is_longform else None
        audio_bitrate = "128k" if is_longform else "192k"
        chunks_subdir = "chunks"

    render_res = asyncio.run(
        _run_browser_render(
            payload_bytes=payload_bytes,
            audio_path=audio_meta["master_audio_path"],
            out_mp4=out_mp4,
            cover_png_path=cover_png,
            contact_sheet_path=contact_sheet,
            highlights_sheet_path=highlights_sheet,
            ffmpeg_log=ffmpeg_log,
            width=width,
            height=height,
            fps=fps,
            total_frames=total_frames,
            qa_sample_times=qa_samples,
            highlight_sample_times=highlight_samples,
            workers=workers,
            qa_only=qa_only,
            thumbnail_variants=project.thumbnail_variants or None,
            resume_chunks=resume_chunks,
            crf=crf,
            maxrate_kbps=maxrate_kbps,
            audio_bitrate=audio_bitrate,
            chunks_subdir=chunks_subdir,
        )
    )
    render_res["duration_seconds"] = total_duration
    render_res["voice"] = audio_meta["voice"]
    render_res["quality_preset"] = quality_preset
    render_res["srt_path"] = str(srt_path)
    render_res["blueprint_md"] = str(blueprint_md)
    render_res["chapters_txt"] = str(chapters_txt)
    render_res["upload_pack_md"] = str(upload_pack_md)
    return render_res
