from __future__ import annotations

"""Chrome Skia 2D HTML5 Canvas 60fps Cinematic Engine for stickman_motion_bot.

Zero npm dependencies: drives installed Google Chrome / Microsoft Edge headless via
aiohttp WebSocket CDP across 4 parallel renderer tabs, streaming deterministic
floating-point sub-pixel 60fps frames straight into FFmpeg (H.264 + AAC -14 LUFS).
Completely isolated inside stickman_motion_bot/.
"""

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
from PIL import Image, ImageDraw, ImageFont

from .audio_engine import build_motion_audio
from .schemas import MotionProject, RATIO_DIMENSIONS, resolve_font_path

CHROME_CANDIDATES = (
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
)


def find_headless_browser() -> Path:
    for p in CHROME_CANDIDATES:
        if p.exists():
            return p
    raise FileNotFoundError("Không tìm thấy Google Chrome hoặc Microsoft Edge để chạy Skia HTML5 Canvas engine.")


def _pick_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


CANVAS_THEME_FILES: dict[str, str] = {
    "bach_dang_938": "canvas_scenes.js",
    "white_room_72h": "canvas_story_white_room.js",
    "bunker_series": "canvas_story_bunker.js",
}


def _load_canvas_template_js(canvas_theme: str = "bach_dang_938") -> str:
    fname = CANVAS_THEME_FILES.get(canvas_theme, "canvas_scenes.js")
    js_path = Path(__file__).resolve().parent / fname
    return js_path.read_text(encoding="utf-8")


def build_standalone_scene_html(
    project: MotionProject,
    audio_meta: dict[str, Any],
    width: int,
    height: int,
    intro_sec: float,
) -> str:
    """Build self-contained HTML5 Skia 2D Canvas renderer with exact timeline & WordBoundary data."""
    payload = {
        "width": width,
        "height": height,
        "fps": int(project.fps or 60),
        "introSec": intro_sec,
        "totalDuration": float(audio_meta["total_duration"]),
        "eraBadge": project.era_badge,
        "thumbnailHeadline": project.thumbnail_headline,
        "thumbnailSubline": project.thumbnail_subline,
        "seriesTag": getattr(project, "series_tag", ""),
        "episodeLabel": getattr(project, "episode_label", ""),
        "canvasTheme": getattr(project, "canvas_theme", "bach_dang_938"),
        "scenes": [
            {
                "scene_id": sc.scene_id,
                "role": sc.role,
                "year_tag": sc.year_tag,
                "headline": sc.headline,
                "caption": sc.caption,
                "background": sc.background,
                "weather": sc.weather,
                "tide_level": sc.tide_level,
                "tide_end_level": sc.tide_end_level,
                "focus_keywords": sc.focus_keywords,
                "camera": sc.camera.__dict__,
                "actors": [a.__dict__ for a in sc.actors],
                "props": [p.__dict__ for p in sc.props],
                "visual_cue": dict(getattr(sc, "visual_cue", {}) or {}),
            }
            for sc in project.scenes
        ],
        "timings": audio_meta["scene_timings"],
    }
    scene_js = _load_canvas_template_js(getattr(project, "canvas_theme", "bach_dang_938"))
    data_json = json.dumps(payload, ensure_ascii=False)
    return f"""<!doctype html>
<html lang="vi">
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
window.__MOTION_DATA__ = {data_json};
{scene_js}
</script>
</body>
</html>
"""


class _CDPTab:
    def __init__(self, ws: aiohttp.ClientWebSocketResponse) -> None:
        self.ws = ws
        self._cid = 0

    async def call(self, method: str, params: dict[str, Any] | None = None, *, timeout: float = 45.0) -> dict[str, Any]:
        self._cid += 1
        req_id = self._cid
        await self.ws.send_json({"id": req_id, "method": method, "params": params or {}})
        while True:
            raw_msg = await self.ws.receive(timeout=timeout)
            if raw_msg.type != aiohttp.WSMsgType.TEXT:
                raise RuntimeError(f"CDP {method} WebSocket closed/unexpected frame: {raw_msg.type} ({raw_msg.data})")
            msg = json.loads(raw_msg.data)
            if msg.get("id") == req_id:
                if "error" in msg:
                    raise RuntimeError(f"CDP {method} failed: {msg['error']}")
                return msg.get("result", {})

    async def render_and_capture(self, t_sec: float, *, jpeg_quality: int = 94, fmt: str = "jpeg") -> bytes:
        mime = "image/png" if fmt == "png" else "image/jpeg"
        q_arg = f", {jpeg_quality / 100.0:.3f}" if fmt != "png" else ""
        expr = (
            f"(() => {{ window.renderAt({t_sec:.6f}); "
            f"const c = document.getElementById('stage'); "
            f"return c ? c.toDataURL('{mime}'{q_arg}).split(',')[1] : ''; }})()"
        )
        ev = await self.call("Runtime.evaluate", {"expression": expr, "returnByValue": True})
        if "exceptionDetails" in ev:
            raise RuntimeError(f"JS renderAt({t_sec:.3f}) exception: {ev['exceptionDetails']}")
        b64_data = ev.get("result", {}).get("value", "")
        if b64_data:
            return base64.b64decode(b64_data)
        cap_params: dict[str, Any] = {"format": fmt}
        if fmt == "jpeg":
            cap_params["quality"] = jpeg_quality
        res = await self.call("Page.captureScreenshot", cap_params)
        return base64.b64decode(res["data"])


async def _capture_frames_parallel_to_ffmpeg(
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
    cover_path: Path,
    workers: int = 4,
) -> list[tuple[str, Image.Image]]:
    browser_exe = find_headless_browser()
    port = _pick_free_port()
    user_data = tempfile.mkdtemp(prefix="stickman_canvas_cdp_")
    proc_chrome = subprocess.Popen(
        [
            str(browser_exe),
            "--headless=new",
            "--disable-gpu",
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
            # Wait for DevTools HTTP endpoint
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

            # Connect all worker tabs & load local HTML
            sockets = [await sess.ws_connect(u, max_msg_size=64 * 1024 * 1024) for u in ws_urls]
            tabs = [_CDPTab(s) for s in sockets]
            try:
                async def _init_tab(tab: _CDPTab) -> None:
                    await tab.call(
                        "Emulation.setDeviceMetricsOverride",
                        {"width": width, "height": height, "deviceScaleFactor": 1, "mobile": False},
                    )
                    await tab.call("Page.navigate", {"url": file_url})

                await asyncio.gather(*(_init_tab(tb) for tb in tabs))
                # Wait until window.renderAt is defined on all tabs
                for tb in tabs:
                    ready = False
                    for _ in range(60):
                        chk = await tb.call("Runtime.evaluate", {"expression": "typeof window.renderAt === 'function'", "returnByValue": True})
                        if chk.get("result", {}).get("value") is True:
                            ready = True
                            break
                        await asyncio.sleep(0.05)
                    if not ready:
                        raise RuntimeError("Canvas stage.html failed to initialize window.renderAt (check JS syntax).")

                # Capture crisp PNG Cover Poster at t=0.05 (inside cover intro)
                cover_png = await tabs[0].render_and_capture(0.05, fmt="png")
                cover_path.parent.mkdir(parents=True, exist_ok=True)
                cover_path.write_bytes(cover_png)

                # Pipe deterministic MJPEG stream directly into FFmpeg H.264 + AAC (strict yuv420p + 48kHz)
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
                            batch_indices = list(range(base_f, min(total_frames, base_f + n_workers)))
                            batch_bytes = await asyncio.gather(
                                *(tabs[i].render_and_capture(f_idx / fps, jpeg_quality=94, fmt="jpeg") for i, f_idx in enumerate(batch_indices))
                            )
                            for f_idx, jpg in zip(batch_indices, batch_bytes):
                                ff.stdin.write(jpg)
                                if f_idx in qa_frame_map:
                                    from io import BytesIO
                                    img = Image.open(BytesIO(jpg)).convert("RGB")
                                    captured_qa.append((qa_frame_map[f_idx], img))
                    finally:
                        ff.stdin.close()
                    rc = ff.wait()
                if rc != 0:
                    err_tail = ffmpeg_log.read_text(encoding="utf-8", errors="replace")[-800:]
                    raise RuntimeError(f"FFmpeg encode failed ({rc}): {err_tail}")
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


def _save_qa_strip(samples: list[tuple[str, Image.Image]], out_path: Path) -> Path:
    if not samples:
        return out_path
    cols = 3
    rows = math.ceil(len(samples) / cols)
    fw, fh = samples[0][1].size
    cw = 320
    ch = int(cw * (fh / fw))
    lbl_h = 28
    pad = 14
    cell_h = ch + lbl_h
    sheet = Image.new("RGB", (cols * cw + (cols + 1) * pad, rows * cell_h + (rows + 1) * pad), (14, 16, 22))
    draw = ImageDraw.Draw(sheet)
    lbl_f = ImageFont.truetype(str(resolve_font_path("bold")), 18)
    for idx, (label, img) in enumerate(samples):
        r, c = idx // cols, idx % cols
        x, y = pad + c * (cw + pad), pad + r * (cell_h + pad)
        draw.rectangle([x, y, x + cw, y + lbl_h], fill=(8, 10, 16))
        draw.text((x + 8, y + 4), label, font=lbl_f, fill=(255, 218, 64))
        sheet.paste(img.resize((cw, ch), Image.Resampling.LANCZOS), (x, y + lbl_h))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    return out_path


def render_canvas_motion_video(
    project: MotionProject,
    output_dir: Path,
    *,
    fps: int = 60,
    workers: int = 4,
    use_synthetic_voice: bool = False,
) -> dict[str, Any]:
    """Render buttery-smooth 60fps Skia HTML5 Canvas cinematic animation to H.264 MP4."""
    project.fps = fps
    project.boil_on_2s = False  # Pure smooth on-1s sub-pixel motion!
    output_dir.mkdir(parents=True, exist_ok=True)
    work_dir = output_dir / "_work"
    work_dir.mkdir(parents=True, exist_ok=True)
    project.save_json(output_dir / "project.json")

    w, h = RATIO_DIMENSIONS[project.ratio]
    intro_sec = 0.20
    audio_meta = build_motion_audio(
        project,
        work_dir,
        intro_lead_sec=intro_sec,
        use_synthetic_voice=use_synthetic_voice,
    )
    total_dur = float(audio_meta["total_duration"])
    total_frames = max(1, int(math.ceil(total_dur * fps)))

    html_src = build_standalone_scene_html(project, audio_meta, w, h, intro_sec)
    html_path = work_dir / "stage.html"
    html_path.write_text(html_src, encoding="utf-8")

    # Capture 3 motion checkpoints per scene (20%, 52%, 84%)
    qa_map: dict[int, str] = {}
    for item in audio_meta["scene_timings"]:
        for pct, tag in ((0.20, "A"), (0.52, "B"), (0.84, "C")):
            f_i = min(total_frames - 1, max(0, int(round((item["start"] + item["duration"] * pct) * fps))))
            qa_map[f_i] = f"Sc{item['scene_id']}-{tag} ({item['role']}) @ {f_i / fps:.1f}s"

    out_mp4 = output_dir / "demo_video_60fps.mp4"
    cover_path = output_dir / "cover_poster.png"
    ffmpeg_log = work_dir / "ffmpeg_canvas.log"

    samples = asyncio.run(
        _capture_frames_parallel_to_ffmpeg(
            html_path=html_path,
            audio_path=audio_meta["audio_path"],
            out_mp4=out_mp4,
            ffmpeg_log=ffmpeg_log,
            width=w,
            height=h,
            fps=fps,
            total_frames=total_frames,
            qa_frame_map=qa_map,
            cover_path=cover_path,
            workers=workers,
        )
    )
    qa_sheet = _save_qa_strip(samples, output_dir / "qa_motion_strip_60fps.png")

    return {
        "engine": "skia_html5_canvas_60fps",
        "slug": project.slug,
        "video_path": str(out_mp4),
        "cover_path": str(cover_path),
        "qa_motion_strip_path": str(qa_sheet),
        "stage_html_path": str(html_path),
        "audio_path": audio_meta["audio_path"],
        "duration_sec": total_dur,
        "resolution": f"{w}x{h}",
        "fps": fps,
        "total_frames": total_frames,
        "scenes_rendered": len(audio_meta["scene_timings"]),
        "audio_craft": audio_meta["audio_craft"],
    }
