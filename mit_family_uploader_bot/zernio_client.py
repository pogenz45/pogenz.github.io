from __future__ import annotations

import json
import mimetypes
from pathlib import Path
from typing import Any
import urllib.error
import urllib.request

from .config import LOCKED_ACCOUNT_ID


class ZernioClientError(RuntimeError):
    """Raised when Zernio API returns an error or invalid response."""


def _guess_mime(video_path: Path) -> str:
    mime, _ = mimetypes.guess_type(str(video_path))
    if mime and mime.startswith("video/"):
        return mime
    ext = video_path.suffix.lower()
    if ext == ".mov":
        return "video/quicktime"
    if ext == ".webm":
        return "video/webm"
    return "video/mp4"


class ZernioDirectClient:
    """Zero-dependency Zernio API client locked exclusively to @mit.family.vlog."""

    def __init__(self, api_key: str, base_url: str = "https://zernio.com/api/v1") -> None:
        self.api_key = api_key.strip()
        self.base_url = base_url.rstrip("/")

    def _headers(self) -> dict[str, str]:
        if not self.api_key:
            raise ZernioClientError(
                "Thiếu ZERNIO_MIT_FAMILY_API_KEY trong mit_family_uploader_bot/.env (hoặc biến môi trường)."
            )
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "User-Agent": "MitFamilyUploaderBot/1.0",
        }

    def _request_json(self, method: str, path: str, payload: dict[str, Any] | None = None, timeout: int = 60) -> Any:
        url = f"{self.base_url}/{path.lstrip('/')}"
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        req = urllib.request.Request(url, data=data, headers=self._headers(), method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                return json.loads(raw) if raw.strip() else {}
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")[:800]
            raise ZernioClientError(f"Zernio API HTTP {exc.code} ({method} {path}): {body}") from exc
        except Exception as exc:
            raise ZernioClientError(f"Lỗi mạng khi gọi Zernio ({method} {path}): {exc}") from exc

    def list_accounts(self) -> list[dict[str, Any]]:
        data = self._request_json("GET", "/accounts", timeout=30)
        if isinstance(data, list):
            return data
        if isinstance(data, dict):
            return list(data.get("accounts") or data.get("data") or [])
        return []

    def upload_media_presigned(self, video_path: Path) -> str:
        if not video_path.exists():
            raise ZernioClientError(f"Không tìm thấy file video: {video_path}")
        content_type = _guess_mime(video_path)
        size = video_path.stat().st_size
        presign = self._request_json(
            "POST",
            "/media/presign",
            payload={
                "filename": video_path.name,
                "contentType": content_type,
                "size": size,
            },
            timeout=60,
        )
        upload_url = presign.get("uploadUrl")
        public_url = presign.get("publicUrl")
        if not upload_url or not public_url:
            raise ZernioClientError(f"Zernio /media/presign thiếu uploadUrl/publicUrl: {presign}")

        # PUT raw binary to presigned storage URL WITHOUT Authorization header
        raw_bytes = video_path.read_bytes()
        put_req = urllib.request.Request(
            str(upload_url),
            data=raw_bytes,
            headers={
                "Content-Type": content_type,
                "Content-Length": str(len(raw_bytes)),
            },
            method="PUT",
        )
        try:
            with urllib.request.urlopen(put_req, timeout=300) as put_resp:
                if not (200 <= put_resp.status < 300):
                    raise ZernioClientError(f"PUT presigned media thất bại: HTTP {put_resp.status}")
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")[:500]
            raise ZernioClientError(f"PUT presigned media lỗi HTTP {exc.code}: {body}") from exc
        except Exception as exc:
            raise ZernioClientError(f"Lỗi mạng khi upload binary lên Zernio: {exc}") from exc

        return str(public_url)

    @staticmethod
    def build_post_payload(
        *,
        account_id: str,
        caption: str,
        media_url: str,
        privacy: str = "PUBLIC_TO_EVERYONE",
        allow_comment: bool = True,
        allow_duet: bool = True,
        allow_stitch: bool = True,
        is_aigc: bool = False,
        video_cover_timestamp_ms: int | None = 500,
        scheduled_for: str | None = None,
        timezone_name: str = "Asia/Ho_Chi_Minh",
    ) -> dict[str, Any]:
        if account_id != LOCKED_ACCOUNT_ID:
            raise ZernioClientError(
                f"Khóa an toàn kênh: chỉ được đăng lên account_id='{LOCKED_ACCOUNT_ID}' (@mit.family.vlog)."
            )
        tiktok_settings: dict[str, Any] = {
            "privacy_level": privacy,
            "allow_comment": bool(allow_comment),
            "allow_duet": bool(allow_duet),
            "allow_stitch": bool(allow_stitch),
            "content_preview_confirmed": True,
            "express_consent_given": True,
        }
        if is_aigc:
            tiktok_settings["is_aigc"] = True
        if video_cover_timestamp_ms is not None and int(video_cover_timestamp_ms) >= 0:
            tiktok_settings["video_cover_timestamp_ms"] = int(video_cover_timestamp_ms)

        body: dict[str, Any] = {
            "content": caption[:2200],
            "mediaItems": [{"type": "video", "url": media_url}],
            "platforms": [{"platform": "tiktok", "accountId": account_id}],
            "tiktokSettings": tiktok_settings,
        }
        if scheduled_for:
            body["scheduledFor"] = scheduled_for
            body["timezone"] = timezone_name
        else:
            body["publishNow"] = True
        return body

    def publish_video(
        self,
        *,
        video_path: Path,
        account_id: str,
        caption: str,
        privacy: str = "PUBLIC_TO_EVERYONE",
        allow_comment: bool = True,
        allow_duet: bool = True,
        allow_stitch: bool = True,
        is_aigc: bool = False,
        video_cover_timestamp_ms: int | None = 500,
        scheduled_for: str | None = None,
        timezone_name: str = "Asia/Ho_Chi_Minh",
    ) -> dict[str, Any]:
        media_url = self.upload_media_presigned(video_path)
        body = self.build_post_payload(
            account_id=account_id,
            caption=caption,
            media_url=media_url,
            privacy=privacy,
            allow_comment=allow_comment,
            allow_duet=allow_duet,
            allow_stitch=allow_stitch,
            is_aigc=is_aigc,
            video_cover_timestamp_ms=video_cover_timestamp_ms,
            scheduled_for=scheduled_for,
            timezone_name=timezone_name,
        )
        resp = self._request_json("POST", "/posts", payload=body, timeout=120)
        post_obj = resp.get("post", resp) if isinstance(resp, dict) else {}
        remote_id = post_obj.get("_id") or post_obj.get("id") or (resp.get("id") if isinstance(resp, dict) else None)
        remote_url = post_obj.get("platformPostUrl") or post_obj.get("url")
        return {
            "remote_post_id": str(remote_id) if remote_id else None,
            "remote_url": str(remote_url) if remote_url else None,
            "media_url": media_url,
            "scheduled_for": body.get("scheduledFor"),
            "raw": resp,
        }
