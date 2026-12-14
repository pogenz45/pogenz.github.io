"""Antigravity `Stop` hook handler for instant Telegram reply push.

Contract (https://antigravity.google/docs/hooks.md):
- Reads JSON payload from stdin (`conversationId`, `transcriptPath`, `fullyIdle`, ...).
- Always prints `{"decision": "allow"}` to stdout and exits 0 so it NEVER blocks
  or breaks any Antigravity conversation even if offline or unconfigured.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

# Ensure workspace root is on sys.path when invoked directly by Antigravity Hooks
_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from telegram_bridge_bot.bot_service import deliver_conversation_reply
from telegram_bridge_bot.config import BridgeConfig, load_config
from telegram_bridge_bot.state import StateStore
from telegram_bridge_bot.telegram_api import TelegramClient


def process_stop_event(
    payload: dict[str, Any],
    *,
    config: BridgeConfig | None = None,
    store: StateStore | None = None,
    tg: TelegramClient | None = None,
) -> dict[str, Any]:
    """Process a parsed Stop hook payload and return status metadata."""
    cfg = config or load_config()
    if not cfg.has_token or not cfg.allowed_user_ids:
        return {"sent": False, "reason": "unconfigured"}

    cid = str(payload.get("conversationId") or "").strip()
    if not cid:
        return {"sent": False, "reason": "missing_conversation_id"}

    transcript_path = payload.get("transcriptPath")
    fully_idle = bool(payload.get("fullyIdle", True))
    reason = str(payload.get("terminationReason") or "")
    err = str(payload.get("error") or "")

    st = store or StateStore(cfg.state_path, notify_all_default=cfg.notify_all_default)
    client = tg or TelegramClient(cfg.bot_token, default_timeout=12.0)

    sent = deliver_conversation_reply(
        cfg,
        st,
        client,
        cid,
        hint_transcript_path=transcript_path,
        require_final=False,
        mark_idle=fully_idle,
        termination_reason=reason,
        error_text=err,
    )
    return {"sent": sent, "conversation_id": cid, "fully_idle": fully_idle}


def main() -> int:
    raw = ""
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
        if isinstance(payload, dict):
            process_stop_event(payload)
    except Exception as exc:
        # Never break Antigravity's Stop lifecycle, but keep diagnostic trace
        try:
            data_dir = load_config().data_dir
            data_dir.mkdir(parents=True, exist_ok=True)
            ts = time.strftime("%Y-%m-%d %H:%M:%S")
            with (data_dir / "hook_errors.log").open("a", encoding="utf-8") as fh:
                fh.write(f"{ts} [hook_stop] {exc!r}\n")
        except Exception:
            pass
    sys.stdout.write(json.dumps({"decision": "allow"}) + "\n")
    sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
