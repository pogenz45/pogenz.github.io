"""Antigravity bridge using official Sidecar `agentapi` CLI and `ConversationService`."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .config import BridgeConfig
from .state import StateStore

_UUID_RE = re.compile(
    r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b"
)

# Friendly short aliases for the specialized AI_video_tiktok Bot Conversations
BOT_ALIAS_RULES: list[tuple[str, str]] = [
    ("bot_stickman_video_studio", "stickman"),
    ("bot_stickman_motion_studio", "motion"),
    ("bot_emulator_news_video_training", "emulator"),
    ("bot_auto_upload_tiktok_youtube", "uploader"),
    ("bot_mit_family_auto_publisher", "mit_family"),
    ("bot_ai_daily_life_studio", "daily"),
    ("bot_custom_video_creator", "custom"),
    ("bot_tiktok_format_deep_analyzer", "analyzer"),
    ("bot_tiktok_ai_trend_radar", "trend"),
    ("bot_cinematic_3d_story_studio", "3d"),
    ("bot_training_tiktok_content", "training"),
]


def infer_alias(title: str, tags: list[str] | None = None) -> str:
    hay = (title or "").lower()
    tag_set = {str(t).lower() for t in (tags or [])}
    for prefix, alias in BOT_ALIAS_RULES:
        if f"roster:{prefix}" in tag_set or prefix in hay:
            return alias
    return ""


@dataclass
class ConversationSummary:
    id: str
    title: str
    run_state: str = "RUN_STATE_UNKNOWN"
    tags: list[str] = field(default_factory=list)
    update_time: str = ""
    alias: str = ""

    @property
    def short_id(self) -> str:
        return self.id[:8]

    @property
    def is_bot(self) -> bool:
        return bool(self.alias) or self.title.lower().startswith("bot_")

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "run_state": self.run_state,
            "tags": list(self.tags),
            "update_time": self.update_time,
            "alias": self.alias,
        }

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "ConversationSummary":
        title = str(raw.get("title") or raw.get("summary") or raw.get("id") or "")
        tags = [str(t) for t in (raw.get("tags") or [])]
        alias = str(raw.get("alias") or "") or infer_alias(title, tags)
        return cls(
            id=str(raw["id"]),
            title=title,
            run_state=str(raw.get("run_state") or "RUN_STATE_UNKNOWN"),
            tags=tags,
            update_time=str(raw.get("update_time") or ""),
            alias=alias,
        )


class AgentBridge:
    """Interfaces with Antigravity via official `agentapi` CLI and `ConversationService`."""

    def __init__(self, config: BridgeConfig, store: StateStore) -> None:
        self.config = config
        self.store = store

    @staticmethod
    def _unwrap_agentapi_bat(bat_path: str) -> str | None:
        """Extract the underlying language_server.exe path from Windows agentapi.BAT."""
        p = Path(bat_path)
        if p.suffix.lower() not in (".bat", ".cmd") or not p.is_file():
            return None
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return None
        m = re.search(r'"([^"]+language_server\.exe)"\s+agentapi', text, re.IGNORECASE)
        if m and Path(m.group(1)).is_file():
            return m.group(1)
        return None

    def find_agentapi(self) -> str | None:
        """Locate direct agentapi executable (preferred on Windows) or `agentapi` on PATH."""
        exe = os.environ.get("ANTIGRAVITY_AGENTAPI_EXE", "").strip()
        if exe and Path(exe).is_file():
            return exe
        bat = shutil.which("agentapi")
        if bat:
            return self._unwrap_agentapi_bat(bat) or bat
        return None

    def _build_agentapi_cmd(self, subargs: list[str]) -> list[str] | None:
        """Build direct argv bypassing Windows .BAT shell mangling for multi-line Unicode prompts."""
        exe = os.environ.get("ANTIGRAVITY_AGENTAPI_EXE", "").strip()
        if exe and Path(exe).is_file():
            return [exe, "agentapi", *subargs]
        bat = shutil.which("agentapi")
        if bat:
            unwrapped = self._unwrap_agentapi_bat(bat)
            if unwrapped:
                return [unwrapped, "agentapi", *subargs]
            return [bat, *subargs]
        return None

    @staticmethod
    def _build_agentapi_env() -> dict[str, str]:
        """Return subprocess env with IPv4 127.0.0.1 loopback to avoid Windows [::1] socket issues."""
        env = dict(os.environ)
        addr = env.get("ANTIGRAVITY_LS_ADDRESS", "")
        if addr.startswith("localhost:"):
            env["ANTIGRAVITY_LS_ADDRESS"] = "127.0.0.1:" + addr[len("localhost:") :]
        return env

    @staticmethod
    def _parse_agentapi_json(raw: str) -> dict[str, Any] | None:
        text = (raw or "").strip()
        if not text:
            return None
        try:
            parsed = json.loads(text)
            return parsed if isinstance(parsed, dict) else None
        except json.JSONDecodeError:
            return None

    def has_conversation_service_env(self) -> bool:
        return bool(os.environ.get("ANTIGRAVITY_LS_ADDRESS") and os.environ.get("ANTIGRAVITY_CSRF_TOKEN"))

    def _call_conversation_service(self, method: str, payload: dict[str, Any]) -> dict[str, Any]:
        addr = os.environ.get("ANTIGRAVITY_LS_ADDRESS", "").strip()
        if addr.startswith("localhost:"):
            addr = "127.0.0.1:" + addr[len("localhost:") :]
        csrf = os.environ.get("ANTIGRAVITY_CSRF_TOKEN", "").strip()
        if not addr or not csrf:
            raise RuntimeError("ANTIGRAVITY_LS_ADDRESS / ANTIGRAVITY_CSRF_TOKEN not present in environment")
        url = f"http://{addr}/product.v1.ConversationService/{method}"
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=body,
            headers={
                "Content-Type": "application/json",
                "Connect-Protocol-Version": "1",
                "x-antigravity-csrf-token": csrf,
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=15.0) as resp:
            return json.loads(resp.read().decode("utf-8", errors="replace"))

    def sync_conversations_from_service(self) -> list[ConversationSummary]:
        """Query official ConversationService/ListConversations and refresh state cache."""
        if not self.has_conversation_service_env():
            return []
        try:
            resp = self._call_conversation_service(
                "ListConversations",
                {
                    "projectId": self.config.project_id,
                    "pageSize": 50,
                    "includeArchived": False,
                },
            )
        except (urllib.error.URLError, RuntimeError, json.JSONDecodeError):
            return []

        summaries: list[ConversationSummary] = []
        for item in resp.get("conversations", []):
            cid = str(item.get("id") or "")
            if not cid:
                continue
            ann = item.get("annotations") or {}
            st = item.get("state") or {}
            meta = item.get("metadata") or {}
            title = str(ann.get("title") or st.get("summary") or cid)
            tags = [str(t) for t in (meta.get("tags") or ann.get("tags") or [])]
            summaries.append(
                ConversationSummary(
                    id=cid,
                    title=title,
                    run_state=str(st.get("runState") or "RUN_STATE_UNKNOWN"),
                    tags=tags,
                    update_time=str(st.get("updateTime") or ""),
                    alias=infer_alias(title, tags),
                )
            )

        if summaries:
            def _save(state: dict[str, Any]) -> None:
                known = state.setdefault("known_conversations", {})
                for s in summaries:
                    known[s.id] = s.to_dict()
            self.store.update(_save)

        return summaries

    def _scan_sidecar_events(self) -> list[str]:
        """Extract any conversation IDs logged in Antigravity's sidecar events/ directory."""
        events_dir = self.config.sidecar_events_dir
        if not events_dir.is_dir():
            return []
        found: list[str] = []
        files = sorted(events_dir.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
        for p in files[:30]:
            try:
                text = p.read_text(encoding="utf-8", errors="replace")
                for m in _UUID_RE.findall(text):
                    if m != self.config.project_id and m not in found:
                        found.append(m)
            except OSError:
                continue
        return found

    def list_conversations(self, refresh_service: bool = True) -> list[ConversationSummary]:
        """Return project conversations from ConversationService or synced local cache."""
        if refresh_service and self.has_conversation_service_env():
            live = self.sync_conversations_from_service()
            if live:
                return live

        state = self.store.load()
        known_raw = state.get("known_conversations") or {}
        by_id: dict[str, ConversationSummary] = {}
        for cid, raw in known_raw.items():
            if isinstance(raw, dict) and raw.get("id"):
                by_id[cid] = ConversationSummary.from_dict(raw)

        # Merge any newly discovered IDs from sidecar events/
        for cid in self._scan_sidecar_events():
            if cid not in by_id:
                by_id[cid] = ConversationSummary(id=cid, title=f"Conversation {cid[:8]}")

        # Sort most recently updated first (bot conversations without timestamp stay neatly listed)
        items = list(by_id.values())
        items.sort(key=lambda c: (c.update_time or "", c.title.lower()), reverse=True)
        return items

    def get_conversation_state(self, conversation_id: str) -> str:
        """Return RUN_STATE_* from ConversationService if available, else local estimate."""
        if self.has_conversation_service_env():
            try:
                resp = self._call_conversation_service(
                    "GetConversation",
                    {"conversationId": conversation_id},
                )
                conv = resp.get("conversation") or resp
                st = (conv.get("state") or {}).get("runState")
                if st:
                    return str(st)
            except (urllib.error.URLError, RuntimeError, json.JSONDecodeError):
                pass
        state = self.store.load()
        watched = (state.get("watched_conversations") or {}).get(conversation_id) or {}
        if watched.get("awaiting_reply"):
            return "RUN_STATE_RUNNING"
        known = (state.get("known_conversations") or {}).get(conversation_id) or {}
        return str(known.get("run_state") or "RUN_STATE_IDLE")

    def _snapshot_brain_dirs(self) -> set[str]:
        brain_dir = self.config.app_data_dir / "brain"
        if not brain_dir.is_dir():
            return set()
        return {p.name for p in brain_dir.iterdir() if p.is_dir() and _UUID_RE.fullmatch(p.name)}

    def _extract_uuid_from_text(self, text: str) -> str | None:
        for match in _UUID_RE.findall(text or ""):
            if match != self.config.project_id:
                return match
        return None

    def create_conversation(self, prompt: str, title: str | None = None) -> dict[str, Any]:
        """Create a new conversation via `agentapi new-conversation` (or ConversationService)."""
        subargs = ["new-conversation"]
        if title:
            subargs.append(f"--title={title}")
        subargs.extend(["--", prompt])
        cmd = self._build_agentapi_cmd(subargs)
        if cmd:
            before_dirs = self._snapshot_brain_dirs()
            before_events = set(self._scan_sidecar_events())
            try:
                proc = subprocess.run(
                    cmd,
                    env=self._build_agentapi_env(),
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=60,
                )
            except (OSError, subprocess.SubprocessError) as exc:
                return {"ok": False, "method": "agentapi", "error": str(exc)}

            parsed = self._parse_agentapi_json(proc.stdout)
            json_err = str((parsed or {}).get("error") or "").strip()
            combined = f"{proc.stdout or ''}\n{proc.stderr or ''}".strip()
            if proc.returncode != 0 or json_err:
                return {
                    "ok": False,
                    "method": "agentapi",
                    "returncode": proc.returncode,
                    "error": json_err or combined or f"agentapi exited with code {proc.returncode}",
                }

            cid = self._extract_uuid_from_text(combined)
            if not cid:
                # Check sidecar events or newly created brain directory briefly
                for _ in range(10):
                    after_events = [c for c in self._scan_sidecar_events() if c not in before_events]
                    if after_events:
                        cid = after_events[0]
                        break
                    after_dirs = self._snapshot_brain_dirs() - before_dirs
                    if after_dirs:
                        cid = sorted(after_dirs)[0]
                        break
                    time.sleep(0.3)

            if cid:
                label = title or (prompt[:60].strip() + ("..." if len(prompt) > 60 else ""))
                self.register_known_conversation(cid, label, run_state="RUN_STATE_RUNNING")

            return {
                "ok": True,
                "method": "agentapi",
                "conversation_id": cid,
                "stdout": (proc.stdout or "").strip(),
            }

        # Fallback: ConversationService/CreateConversation if running with LS env
        if self.has_conversation_service_env():
            payload: dict[str, Any] = {
                "projectId": self.config.project_id,
                "tags": ["telegram-bridge"],
                "prompt": [{"text": prompt}],
            }
            if title:
                payload["title"] = title
            try:
                resp = self._call_conversation_service("CreateConversation", payload)
                conv = resp.get("conversation") or {}
                cid = str(conv.get("id") or "")
                if cid:
                    label = title or (prompt[:60].strip() + ("..." if len(prompt) > 60 else ""))
                    self.register_known_conversation(cid, label, run_state="RUN_STATE_RUNNING")
                return {"ok": bool(cid), "method": "ConversationService", "conversation_id": cid}
            except Exception as exc:
                return {"ok": False, "method": "ConversationService", "error": str(exc)}

        return {
            "ok": False,
            "method": "none",
            "error": (
                "Không tìm thấy `agentapi` trên PATH. Hãy chạy bot thông qua Antigravity Sidecar "
                "(đã cấu hình trong ~/.gemini/config/sidecars/telegram_bridge/sidecar.json)."
            ),
        }

    def send_message(self, conversation_id: str, prompt: str) -> dict[str, Any]:
        """Send a user prompt into an existing conversation via `agentapi send-message --as-user`."""
        cmd = self._build_agentapi_cmd(["send-message", "--as-user", "--", conversation_id, prompt])
        if not cmd:
            return {
                "ok": False,
                "method": "none",
                "error": (
                    "Không tìm thấy `agentapi` trên PATH. Lệnh gửi tiếp vào cuộc hội thoại có sẵn "
                    "yêu cầu bot đang chạy ở chế độ Antigravity Sidecar (mở Antigravity App để sidecar tự chạy)."
                ),
            }
        try:
            proc = subprocess.run(
                cmd,
                env=self._build_agentapi_env(),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=60,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            return {"ok": False, "method": "agentapi", "error": str(exc)}

        parsed = self._parse_agentapi_json(proc.stdout)
        json_err = str((parsed or {}).get("error") or "").strip()
        combined = f"{proc.stdout or ''}\n{proc.stderr or ''}".strip()
        if proc.returncode != 0 or json_err:
            return {
                "ok": False,
                "method": "agentapi",
                "returncode": proc.returncode,
                "error": json_err or combined or f"agentapi send-message exited with code {proc.returncode}",
            }
        return {
            "ok": True,
            "method": "agentapi",
            "conversation_id": conversation_id,
            "stdout": (proc.stdout or "").strip(),
        }

    def register_known_conversation(
        self,
        conversation_id: str,
        title: str,
        run_state: str = "RUN_STATE_IDLE",
        tags: list[str] | None = None,
    ) -> None:
        alias = infer_alias(title, tags)
        now_iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

        def _mut(state: dict[str, Any]) -> None:
            known = state.setdefault("known_conversations", {})
            existing = known.get(conversation_id) or {}
            known[conversation_id] = {
                "id": conversation_id,
                "title": title or existing.get("title") or conversation_id,
                "run_state": run_state,
                "tags": tags if tags is not None else existing.get("tags", []),
                "update_time": now_iso,
                "alias": alias or existing.get("alias", ""),
            }

        self.store.update(_mut)

    @staticmethod
    def resolve_conversation(
        query: str,
        conversations: list[ConversationSummary],
    ) -> ConversationSummary | None:
        """Resolve a user query by 1-based number, alias, UUID prefix, or title substring."""
        q = (query or "").strip()
        if not q:
            return None
        if q.isdigit():
            idx = int(q) - 1
            if 0 <= idx < len(conversations):
                return conversations[idx]
        q_low = q.lower()
        # 1. Exact alias or exact ID
        for c in conversations:
            if c.id.lower() == q_low or (c.alias and c.alias.lower() == q_low):
                return c
        # 2. UUID prefix
        for c in conversations:
            if c.id.lower().startswith(q_low):
                return c
        # 3. Title substring
        for c in conversations:
            if q_low in c.title.lower():
                return c
        return None
