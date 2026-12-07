from __future__ import annotations

"""Universal 60 FPS Chrome Skia 2D HTML5 Canvas Engine for stickman_video_bot.

Drives installed Google Chrome / Microsoft Edge headless via aiohttp WebSocket CDP
across parallel renderer tabs, streaming deterministic sub-pixel floating-point frames
directly into FFmpeg (H.264 yuv420p + AAC 48kHz stereo -14 LUFS) with 0.20s Cover
Poster Intro, DirectWrite Karaoke Captions, and QA Contact Sheets.
"""

import asyncio
import base64
from dataclasses import asdict
from io import BytesIO
import json
import math
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
from typing import Any

import aiohttp
from PIL import Image, ImageDraw, ImageFont

from .audio_engine import build_project_audio
from .config import (
    CODE_ENGINE_STYLES,
    COVER_INTRO_SECONDS,
    RATIO_DIMENSIONS,
    TIKTOK_COVER_TIMESTAMP_MS,
    resolve_font_path,
)
from .schemas import StickmanProject

CHROME_CANDIDATES = (
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
)


def find_headless_browser() -> Path | None:
    for p in CHROME_CANDIDATES:
        if p.exists():
            return p
    return None


def _pick_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _load_stage_js() -> str:
    return (Path(__file__).resolve().parent / "canvas_stage.js").read_text(encoding="utf-8")


def build_stickman_stage_html(
    project: StickmanProject,
    audio_manifest: dict[str, Any],
    width: int,
    height: int,
    intro_sec: float,
    fps: int,
) -> str:
    preset = CODE_ENGINE_STYLES[project.style_id]
    payload = {
        "width": width,
        "height": height,
        "fps": fps,
        "introSec": intro_sec,
        "totalDuration": float(audio_manifest["total_duration"]),
        "seriesTag": project.series_tag or "PART 1",
        "thumbnailHeadline": project.thumbnail_headline,
        "thumbnailSubline": project.thumbnail_subline,
        "archetype": project.story_archetype,
        "storyFormat": project.story_format,
        "preset": asdict(preset),
        "character": asdict(project.character),
        "shots": [
            {
                "shot_id": s.shot_id,
                "role": s.role,
                "headline": s.headline,
                "caption": s.caption,
                "pose": s.pose,
                "prop": s.prop,
                "prop_label": s.prop_label,
                "sub_badge": s.sub_badge,
                "camera_motion": s.camera_motion,
                "emotion": s.emotion,
                "focus_keywords": s.focus_keywords,
            }
            for s in project.shots
        ],
        "timings": audio_manifest["shot_timings"],
    }
    stage_js = _load_stage_js()
    data_json = json.dumps(payload, ensure_ascii=False)
    return f"""<!doctype html>
<html lang="{project.language}">
<head>
<meta charset="utf-8" />
<style>
  html, body {{ margin: 0; padding: 0; overflow: hidden; background: #070a12; width: {width}px; height: {height}px; }}
  canvas {{ display: block; width: {width}px; height: {height}px; }}
</style>
</head>
<body>
<canvas id="stage" width="{width}" height="{height}"></canvas>
<script>
window.__STICKMAN_DATA__ = {data_json};
{stage_js}
</script>
</body>
</html>
"""


class _CDPTab:
    def __init__(self, ws: aiohttp.ClientWebSocketResponse) -> None:
        self.ws = ws
        self._cid = 0

    async def call(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        self._cid += 1
        req_id = self._cid
        await self.ws.send_json({"id": req_id, "method": method, "params": params or {}})
        while True:
            msg = await self.ws.receive_json()
            if msg.get("id") == req_id:
                if "error" in msg:
                    raise RuntimeError(f"CDP {method} failed: {msg['error']}")
                return msg.get("result", {})

    async def eval_and_capture(self, js_expr: str, *, jpeg_quality: int = 94, fmt: str = "jpeg") -> bytes:
        ev = await self.call("Runtime.evaluate", {"expression": js_expr, "returnByValue": True})
        if "exceptionDetails" in ev:
            raise RuntimeError(f"JS exception in '{js_expr}': {ev['exceptionDetails']}")
        cap_params: dict[str, Any] = {"format": fmt}
        if fmt == "jpeg":
            cap_params["quality"] = jpeg_quality
        res = await self.call("Page.captureScreenshot", cap_params)
        return base64.b64decode(res["data"])


async def _capture_stickman_video_async(
    html_path: Path,
    audio_path: str,
    out_mp4: Path,
    ffmpeg_log: Path,
    *,
    width: int,
    height: int,
    fps: int,
    total_frames: int,
    qa_frame_map: dict[int, str],
    cover_exports: list[tuple[Path, Path, int, int]],  # [(html_path, out_png, w, h), ...]
    workers: int = 4,
) -> list[tuple[str, Image.Image]]:
    browser_exe = find_headless_browser()
    if browser_exe is None:
        raise FileNotFoundError("Không tìm thấy Google Chrome hoặc Microsoft Edge để chạy Skia HTML5 Canvas.")

    port = _pick_free_port()
    user_data = tempfile.mkdtemp(prefix="stickman_tiktok_cdp_")
    proc_chrome = subprocess.Popen(
        [
            str(browser_exe),
            "--headless=new",
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--hide-scrollbars",
            "--mute-audio",
            f"--remote-debugging-port={port}",
            f"--user-data-dir={user_data}",
            f"--window-size={width},{height}",
            "about:blank",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    captured_qa: list[tuple[str, Image.Image]] = []
    file_url = html_path.resolve().as_uri()
    n_workers = max(1, min(workers, total_frames))

    try:
        async with aiohttp.ClientSession() as sess:
            base_http = f"http://127.0.0.1:{port}"
            first_ws: str | None = None
            for _ in range(60):
                try:
                    async with sess.get(f"{base_http}/json/list") as resp:
                        tabs = await resp.json()
                        for tb in tabs:
                            if tb.get("type") == "page" and tb.get("webSocketDebuggerUrl"):
                                first_ws = tb["webSocketDebuggerUrl"]
                                break
                        if first_ws:
                            break
                except Exception:
                    await asyncio.sleep(0.15)
            if not first_ws:
                raise RuntimeError("Chrome headless DevTools did not start in time.")

            ws_urls: list[str] = [first_ws]
            for _ in range(n_workers - 1):
                async with sess.put(f"{base_http}/json/new?about:blank") as resp:
                    created = await resp.json()
                    ws_urls.append(created["webSocketDebuggerUrl"])

            sockets = [await sess.ws_connect(u, max_msg_size=64 * 1024 * 1024) for u in ws_urls]
            tabs = [_CDPTab(s) for s in sockets]
            try:
                async def _init_tab(tab: _CDPTab, url: str, vw: int, vh: int) -> None:
                    await tab.call(
                        "Emulation.setDeviceMetricsOverride",
                        {"width": vw, "height": vh, "deviceScaleFactor": 1, "mobile": False},
                    )
                    await tab.call("Page.navigate", {"url": url})
                    ready = False
                    for _ in range(60):
                        chk = await tab.call(
                            "Runtime.evaluate",
                            {"expression": "typeof window.renderAt === 'function'", "returnByValue": True},
                        )
                        if chk.get("result", {}).get("value") is True:
                            ready = True
                            break
                        await asyncio.sleep(0.05)
                    if not ready:
                        raise RuntimeError(f"Canvas HTML '{url}' failed to initialize window.renderAt.")

                await asyncio.gather(*(_init_tab(tb, file_url, width, height) for tb in tabs))

                # Stream deterministic MJPEG directly into FFmpeg H.264 + AAC (48kHz stereo, faststart)
                cmd = [
                    "ffmpeg", "-y",
                    "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(fps), "-i", "-",
                    "-i", audio_path,
                    "-vf", "format=yuv420p",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k", "-movflags", "+faststart", "-shortest",
                    str(out_mp4),
                ]
                with ffmpeg_log.open("wb") as log_fh:
                    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=log_fh)
                    assert ff.stdin is not None
                    try:
                        for base_f in range(0, total_frames, n_workers):
                            batch = list(range(base_f, min(total_frames, base_f + n_workers)))
                            jpgs = await asyncio.gather(
                                *(
                                    tabs[i].eval_and_capture(f"window.renderAt({f_idx / fps:.6f})", jpeg_quality=94, fmt="jpeg")
                                    for i, f_idx in enumerate(batch)
                                )
                            )
                            for f_idx, jpg in zip(batch, jpgs):
                                ff.stdin.write(jpg)
                                if f_idx in qa_frame_map:
                                    img = Image.open(BytesIO(jpg)).convert("RGB")
                                    captured_qa.append((qa_frame_map[f_idx], img))
                    finally:
                        ff.stdin.close()
                    rc = ff.wait()
                if rc != 0:
                    err_tail = ffmpeg_log.read_text(encoding="utf-8", errors="replace")[-800:]
                    raise RuntimeError(f"FFmpeg canvas encode failed ({rc}): {err_tail}")

                # Capture crisp PNG covers (cover_9x16.png & thumbnail_16x9.png) using tab 0!
                for c_html, c_png, cw, ch in cover_exports:
                    await _init_tab(tabs[0], c_html.resolve().as_uri(), cw, ch)
                    png_bytes = await tabs[0].eval_and_capture("window.renderCoverOnly()", fmt="png")
                    c_png.parent.mkdir(parents=True, exist_ok=True)
                    c_png.write_bytes(png_bytes)
            finally:
                for s in sockets:
                    await s.close()
    finally:
        proc_chrome.terminate()
        try:
            proc_chrome.wait(timeout=5)
        except Exception:
            proc_chrome.kill()
        shutil.rmtree(user_data, ignore_errors=True)

    return captured_qa


def _render_qa_contact_sheet(sample_frames: list[tuple[str, Image.Image]], out_path: Path) -> Path:
    if not sample_frames:
        return out_path
    cols = min(3, len(sample_frames))
    rows = math.ceil(len(sample_frames) / cols)
    fw, fh = sample_frames[0][1].size
    cell_w = 360
    cell_h = int(cell_w * (fh / fw))
    pad = 16
    sheet = Image.new("RGB", (cols * cell_w + (cols + 1) * pad, rows * cell_h + (rows + 1) * pad), (18, 20, 26))
    draw = ImageDraw.Draw(sheet)
    lbl_font = ImageFont.truetype(str(resolve_font_path("bold")), 20)
    for idx, (label, img) in enumerate(sample_frames):
        r, c = idx // cols, idx % cols
        x, y = pad + c * (cell_w + pad), pad + r * (cell_h + pad)
        sheet.paste(img.resize((cell_w, cell_h), Image.Resampling.LANCZOS), (x, y))
        draw.rectangle([x, y, x + cell_w, y + 32], fill=(10, 12, 18))
        draw.text((x + 10, y + 5), label, font=lbl_font, fill=(255, 214, 0))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    return out_path


def render_canvas_stickman_video(
    project: StickmanProject,
    output_dir: Path,
    *,
    preview_only: bool = False,
    preview_seconds: float = 20.0,
    embed_cover_intro: bool = True,
    use_synthetic_voice: bool = False,
    fps_override: int | None = None,
    workers: int = 4,
) -> dict[str, Any]:
    """Render buttery-smooth 60 FPS Chrome Skia HTML5 Canvas video for any StickmanProject."""
    output_dir.mkdir(parents=True, exist_ok=True)
    work_dir = output_dir / "_work"
    work_dir.mkdir(parents=True, exist_ok=True)

    width, height = RATIO_DIMENSIONS[project.ratio]
    # Respect explicit low FPS in fast unit tests (e.g. <= 20), otherwise upgrade default 30 -> smooth 60 FPS!
    raw_fps = int(fps_override if fps_override is not None else (project.fps or 60))
    fps = 60 if (fps_override is None and raw_fps == 30) else raw_fps

    intro_frames = max(0, int(round(COVER_INTRO_SECONDS * fps))) if embed_cover_intro else 0
    intro_lead_sec = round(intro_frames / fps, 3)

    audio_manifest = build_project_audio(
        project=project,
        work_dir=work_dir,
        max_seconds=preview_seconds if preview_only else None,
        intro_lead_sec=intro_lead_sec,
        use_synthetic_voice=use_synthetic_voice,
    )
    total_dur = float(audio_manifest["total_duration"])
    timings = audio_manifest["shot_timings"]
    total_frames = max(1, int(math.ceil(total_dur * fps)))

    stage_html = work_dir / ("stage_preview.html" if preview_only else "stage.html")
    stage_html.write_text(
        build_stickman_stage_html(project, audio_manifest, width, height, intro_lead_sec, fps),
        encoding="utf-8",
    )

    qa_frame_map: dict[int, str] = {}
    for item in timings:
        f_mid = min(total_frames - 1, max(0, int(round((item["start"] + item["duration"] * 0.52) * fps))))
        qa_frame_map[f_mid] = f"Shot {item['shot_id']} ({item['role']}) @ {f_mid / fps:.1f}s"

    cover_exports: list[tuple[Path, Path, int, int]] = []
    thumb_16x9 = output_dir / "thumbnail_16x9.png"
    cover_9x16 = output_dir / "cover_9x16.png"
    if not preview_only:
        c9_html = work_dir / "cover_9x16.html"
        c9_w, c9_h = RATIO_DIMENSIONS["9:16"]
        c9_html.write_text(
            build_stickman_stage_html(project, audio_manifest, c9_w, c9_h, intro_lead_sec, fps),
            encoding="utf-8",
        )
        cover_exports.append((c9_html, cover_9x16, c9_w, c9_h))

        c16_html = work_dir / "cover_16x9.html"
        c16_w, c16_h = RATIO_DIMENSIONS["16:9"]
        c16_html.write_text(
            build_stickman_stage_html(project, audio_manifest, c16_w, c16_h, intro_lead_sec, fps),
            encoding="utf-8",
        )
        cover_exports.append((c16_html, thumb_16x9, c16_w, c16_h))

    out_mp4 = output_dir / ("preview_20s.mp4" if preview_only else "final_video.mp4")
    ffmpeg_log = work_dir / ("ffmpeg_canvas_preview.log" if preview_only else "ffmpeg_canvas_render.log")

    captured_qa = asyncio.run(
        _capture_stickman_video_async(
            html_path=stage_html,
            audio_path=audio_manifest["audio_path"],
            out_mp4=out_mp4,
            ffmpeg_log=ffmpeg_log,
            width=width,
            height=height,
            fps=fps,
            total_frames=total_frames,
            qa_frame_map=qa_frame_map,
            cover_exports=cover_exports,
            workers=workers,
        )
    )

    qa_sheet_path = output_dir / ("qa_preview_sheet.png" if preview_only else "qa_contact_sheet.png")
    _render_qa_contact_sheet(captured_qa, qa_sheet_path)

    result: dict[str, Any] = {
        "render_engine": "skia_html5_canvas",
        "video_path": str(out_mp4),
        "qa_sheet_path": str(qa_sheet_path),
        "stage_html_path": str(stage_html),
        "audio_path": audio_manifest["audio_path"],
        "duration_sec": total_dur,
        "resolution": f"{width}x{height}",
        "fps": fps,
        "shots_rendered": len(timings),
        "cover_intro_frames": intro_frames,
        "video_cover_timestamp_ms": TIKTOK_COVER_TIMESTAMP_MS if intro_frames > 0 else 1000,
        "preview_only": preview_only,
        "audio_craft": audio_manifest.get("audio_craft", {}),
    }
    if not preview_only:
        result["thumbnail_16x9_path"] = str(thumb_16x9)
        result["cover_9x16_path"] = str(cover_9x16)
    return result
