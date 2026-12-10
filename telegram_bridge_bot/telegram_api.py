"""Pure-stdlib Telegram Bot API client (Long Polling + safe message chunking)."""

from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from .formatting import markdown_to_clean_plain, render_telegram_html_chunks

TELEGRAM_API_BASE = "https://api.telegram.org"
DEFAULT_MAX_MESSAGE_LEN = 3900


class TelegramAPIError(RuntimeError):
    """Raised when the Telegram Bot API returns an error response."""

    def __init__(self, method: str, message: str, status_code: int | None = None) -> None:
        super().__init__(f"Telegram API {method} failed ({status_code}): {message}")
        self.method = method
        self.status_code = status_code
        self.api_message = message


def split_telegram_message(text: str, max_len: int = DEFAULT_MAX_MESSAGE_LEN) -> list[str]:
    """Split long text cleanly into Telegram-safe chunks <= max_len."""
    cleaned = (text or "").strip()
    if not cleaned:
        return ["(Trống)"]
    if len(cleaned) <= max_len:
        return [cleaned]

    chunks: list[str] = []
    remaining = cleaned
    while len(remaining) > max_len:
        window = remaining[:max_len]
        split_at = -1
        for sep in ("\n\n", "\n", " "):
            pos = window.rfind(sep)
            if pos >= int(max_len * 0.45):
                split_at = pos + len(sep)
                break
        if split_at <= 0:
            split_at = max_len
        part = remaining[:split_at].rstrip()
        if part:
            chunks.append(part)
        remaining = remaining[split_at:].lstrip()
    if remaining:
        chunks.append(remaining)
    return chunks or [cleaned[:max_len]]


def sanitize_filename(name: str) -> str:
    base = Path(name or "attachment.bin").name
    safe = re.sub(r"[^A-Za-z0-9._-]+", "_", base).strip("._")
    return safe or "attachment.bin"


class TelegramClient:
    """Minimal, zero-dependency Telegram Bot API client over HTTPS."""

    def __init__(self, bot_token: str, default_timeout: float = 20.0) -> None:
        self.bot_token = bot_token.strip()
        self.default_timeout = default_timeout

    def _call(
        self,
        method: str,
        payload: dict[str, Any] | None = None,
        timeout: float | None = None,
        retries: int = 3,
    ) -> Any:
        if not self.bot_token:
            raise TelegramAPIError(method, "Missing TELEGRAM_BOT_TOKEN")
        url = f"{TELEGRAM_API_BASE}/bot{self.bot_token}/{method}"
        data = json.dumps(payload or {}, ensure_ascii=False).encode("utf-8")
        req_timeout = timeout if timeout is not None else self.default_timeout
        max_attempts = 1 if method == "getUpdates" else max(1, int(retries))

        raw = ""
        for attempt in range(max_attempts):
            req = urllib.request.Request(
                url,
                data=data,
                headers={"Content-Type": "application/json; charset=utf-8"},
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=req_timeout) as resp:
                    raw = resp.read().decode("utf-8", errors="replace")
                break
            except urllib.error.HTTPError as exc:
                body = exc.read().decode("utf-8", errors="replace")
                desc = body
                try:
                    parsed = json.loads(body)
                    desc = str(parsed.get("description") or body)
                except json.JSONDecodeError:
                    pass
                if exc.code >= 500 and attempt + 1 < max_attempts:
                    time.sleep(1.0 * (attempt + 1))
                    continue
                raise TelegramAPIError(method, desc, status_code=exc.code) from exc
            except (urllib.error.URLError, OSError, TimeoutError) as exc:
                if attempt + 1 < max_attempts:
                    time.sleep(1.0 * (attempt + 1))
                    continue
                reason = getattr(exc, "reason", exc)
                raise TelegramAPIError(method, str(reason)) from exc

        try:
            parsed_resp = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise TelegramAPIError(method, f"Invalid JSON response: {raw[:200]}") from exc
        if not parsed_resp.get("ok"):
            raise TelegramAPIError(
                method,
                str(parsed_resp.get("description") or "Unknown error"),
                status_code=parsed_resp.get("error_code"),
            )
        return parsed_resp.get("result")

    def get_me(self) -> dict[str, Any]:
        return dict(self._call("getMe") or {})

    def get_updates(self, offset: int = 0, timeout: int = 25) -> list[dict[str, Any]]:
        payload: dict[str, Any] = {
            "timeout": int(timeout),
            "allowed_updates": ["message", "callback_query"],
        }
        if offset > 0:
            payload["offset"] = int(offset)
        result = self._call("getUpdates", payload, timeout=float(timeout) + 15.0)
        return list(result or [])

    def set_my_commands(self, commands: list[dict[str, str]]) -> bool:
        return bool(self._call("setMyCommands", {"commands": commands}))

    def send_chat_action(self, chat_id: int, action: str = "typing") -> bool:
        try:
            return bool(self._call("sendChatAction", {"chat_id": int(chat_id), "action": action}, timeout=10.0))
        except TelegramAPIError:
            return False

    def answer_callback_query(self, callback_query_id: str, text: str = "") -> bool:
        payload: dict[str, Any] = {"callback_query_id": callback_query_id}
        if text:
            payload["text"] = text[:180]
        try:
            return bool(self._call("answerCallbackQuery", payload, timeout=10.0))
        except TelegramAPIError:
            return False

    def send_message(
        self,
        chat_id: int,
        text: str,
        reply_markup: dict[str, Any] | None = None,
        parse_mode: str | None = None,
        disable_web_page_preview: bool = True,
    ) -> list[dict[str, Any]]:
        """Send text (auto-chunked if > 3900 chars) with plain-text fallback on parse errors."""
        chunks = split_telegram_message(text)
        sent: list[dict[str, Any]] = []
        total = len(chunks)
        for idx, chunk in enumerate(chunks):
            body_text = chunk if total == 1 else f"[{idx + 1}/{total}]\n{chunk}"
            payload: dict[str, Any] = {
                "chat_id": int(chat_id),
                "text": body_text,
                "disable_web_page_preview": disable_web_page_preview,
            }
            if parse_mode:
                payload["parse_mode"] = parse_mode
            if reply_markup and idx == total - 1:
                payload["reply_markup"] = reply_markup
            try:
                res = self._call("sendMessage", payload)
            except TelegramAPIError as exc:
                if parse_mode and exc.status_code == 400:
                    payload.pop("parse_mode", None)
                    res = self._call("sendMessage", payload)
                else:
                    raise
            if isinstance(res, dict):
                sent.append(res)
        return sent

    def send_markdown(
        self,
        chat_id: int,
        markdown_text: str,
        *,
        header_html: str = "",
        reply_markup: dict[str, Any] | None = None,
        disable_web_page_preview: bool = True,
    ) -> list[dict[str, Any]]:
        """Render Markdown to block-safe Telegram HTML chunks with clean plain-text fallback."""
        html_chunks = render_telegram_html_chunks(markdown_text, header_html=header_html)
        sent: list[dict[str, Any]] = []
        total = len(html_chunks)
        for idx, chunk in enumerate(html_chunks):
            payload: dict[str, Any] = {
                "chat_id": int(chat_id),
                "text": chunk,
                "parse_mode": "HTML",
                "disable_web_page_preview": disable_web_page_preview,
            }
            if reply_markup and idx == total - 1:
                payload["reply_markup"] = reply_markup
            try:
                res = self._call("sendMessage", payload)
            except TelegramAPIError as exc:
                if exc.status_code == 400:
                    # Fallback cleanly to readable plain text without raw HTML/Markdown noise
                    plain_fallback = markdown_to_clean_plain(
                        re.sub(r"<[^>]+>", "", chunk)
                    )
                    payload.pop("parse_mode", None)
                    payload["text"] = plain_fallback[:DEFAULT_MAX_MESSAGE_LEN]
                    res = self._call("sendMessage", payload)
                else:
                    raise
            if isinstance(res, dict):
                sent.append(res)
        return sent

    def download_file(
        self,
        file_id: str,
        dest_dir: Path,
        preferred_name: str | None = None,
    ) -> Path:
        """Download a Telegram file by file_id into dest_dir."""
        info = self._call("getFile", {"file_id": file_id})
        if not isinstance(info, dict) or not info.get("file_path"):
            raise TelegramAPIError("getFile", "Missing file_path in Telegram response")
        remote_path = str(info["file_path"]).lstrip("/")
        file_url = f"{TELEGRAM_API_BASE}/file/bot{self.bot_token}/{urllib.parse.quote(remote_path)}"

        dest_dir.mkdir(parents=True, exist_ok=True)
        fname = sanitize_filename(preferred_name or Path(remote_path).name)
        target = dest_dir / fname
        req = urllib.request.Request(file_url, method="GET")
        with urllib.request.urlopen(req, timeout=60.0) as resp:
            target.write_bytes(resp.read())
        return target
