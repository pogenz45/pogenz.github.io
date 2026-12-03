from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
from typing import Any

SUPPORTED_VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm"}
MAX_TIKTOK_SIZE_BYTES = 280 * 1024 * 1024  # 280 MB safe ceiling
MIN_DURATION_SEC = 3.0
MAX_DURATION_SEC = 180.0


@dataclass
class VideoProbeResult:
    path: Path
    size_bytes: int
    sha256: str
    width: int | None
    height: int | None
    duration_sec: float | None
    video_codec: str | None
    audio_codec: str | None
    ffprobe_available: bool
    qa_passed: bool
    qa_errors: list[str]
    qa_warnings: list[str]


def compute_sha256(file_path: Path) -> str:
    h = hashlib.sha256()
    with file_path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def find_ffprobe() -> str | None:
    found = shutil.which("ffprobe")
    if found:
        return found
    for candidate in (
        r"D:\App\ffmpeg\ffmpeg-8.0.1-essentials_build\bin\ffprobe.exe",
        r"C:\ffmpeg\bin\ffprobe.exe",
    ):
        if os.path.exists(candidate):
            return candidate
    return None


def probe_video_file(file_path: Path) -> VideoProbeResult:
    errors: list[str] = []
    warnings: list[str] = []

    if not file_path.exists() or not file_path.is_file():
        return VideoProbeResult(
            path=file_path,
            size_bytes=0,
            sha256="",
            width=None,
            height=None,
            duration_sec=None,
            video_codec=None,
            audio_codec=None,
            ffprobe_available=False,
            qa_passed=False,
            qa_errors=[f"Không tìm thấy file video: {file_path}"],
            qa_warnings=[],
        )

    size_bytes = file_path.stat().st_size
    if size_bytes <= 0:
        errors.append("File video rỗng (0 bytes).")
    elif size_bytes > MAX_TIKTOK_SIZE_BYTES:
        errors.append(f"Dung lượng video ({size_bytes / (1024 * 1024):.1f} MB) vượt ngưỡng an toàn 280 MB.")

    sha256 = compute_sha256(file_path) if size_bytes > 0 else ""

    width: int | None = None
    height: int | None = None
    duration_sec: float | None = None
    video_codec: str | None = None
    audio_codec: str | None = None

    ffprobe_bin = find_ffprobe()
    ffprobe_ok = False
    if ffprobe_bin and size_bytes > 0:
        try:
            proc = subprocess.run(
                [
                    ffprobe_bin,
                    "-v",
                    "quiet",
                    "-print_format",
                    "json",
                    "-show_format",
                    "-show_streams",
                    str(file_path),
                ],
                capture_output=True,
                text=True,
                timeout=20,
                check=False,
            )
            if proc.returncode == 0 and proc.stdout.strip():
                ffprobe_ok = True
                meta: dict[str, Any] = json.loads(proc.stdout)
                streams = meta.get("streams", [])
                v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
                a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
                if v_stream is None:
                    errors.append("File không có video stream hợp lệ.")
                else:
                    width = int(v_stream.get("width") or 0) or None
                    height = int(v_stream.get("height") or 0) or None
                    video_codec = str(v_stream.get("codec_name") or "") or None
                    if width and height and width > height:
                        warnings.append(
                            f"Video đang ở khung ngang ({width}x{height}); chuẩn TikTok gia đình nên là dọc 9:16."
                        )
                if a_stream is not None:
                    audio_codec = str(a_stream.get("codec_name") or "") or None
                else:
                    warnings.append("Video không có audio stream (nên có thoại Việt hoặc nhạc nền nhẹ).")

                raw_dur = (meta.get("format") or {}).get("duration") or (v_stream or {}).get("duration")
                if raw_dur is not None:
                    duration_sec = round(float(raw_dur), 2)
                    if duration_sec < MIN_DURATION_SEC:
                        errors.append(f"Thời lượng video quá ngắn ({duration_sec}s < {MIN_DURATION_SEC}s).")
                    elif duration_sec > MAX_DURATION_SEC:
                        warnings.append(f"Thời lượng video khá dài ({duration_sec}s > 180s).")
            else:
                errors.append("ffprobe không đọc được file video (file có thể bị hỏng).")
        except Exception as exc:
            warnings.append(f"Không chạy được ffprobe ({exc}); chỉ kiểm tra kích thước & đuôi file.")
    elif not ffprobe_bin:
        warnings.append("Chưa tìm thấy ffprobe trong PATH; bỏ qua kiểm tra codec/độ phân giải.")

    return VideoProbeResult(
        path=file_path,
        size_bytes=size_bytes,
        sha256=sha256,
        width=width,
        height=height,
        duration_sec=duration_sec,
        video_codec=video_codec,
        audio_codec=audio_codec,
        ffprobe_available=ffprobe_ok,
        qa_passed=len(errors) == 0,
        qa_errors=errors,
        qa_warnings=warnings,
    )
