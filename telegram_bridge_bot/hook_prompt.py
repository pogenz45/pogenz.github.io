"""Antigravity `PreToolUse` hook handler for instant Telegram confirmation prompts.

Triggers immediately when an Agent invokes an interactive confirmation tool:
- `ask_question` (multiple-choice dialog that pauses waiting for user choice)
- `write_file` / `edit_file` with `ArtifactMetadata.RequestFeedback = true`

Safety contract (https://antigravity.google/docs/hooks.md):
- ALWAYS outputs `{"decision": "allow"}` on stdout and exits 0 so it strictly
  delegates to Antigravity's normal permission policy and NEVER blocks or
  auto-approves any tool call.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from telegram_bridge_bot.bot_service import deliver_confirmation_prompt
from telegram_bridge_bot.config import BridgeConfig, load_config
from telegram_bridge_bot.state import StateStore
from telegram_bridge_bot.telegram_api import TelegramClient
from telegram_bridge_bot.transcript_reader import extract_confirmation_from_tool_call


def _log_hook_error(data_dir: Path, message: str) -> None:
    try:
        data_dir.mkdir(parents=True, exist_ok=True)
        ts = time.strftime("%Y-%m-%d %H:%M:%S")
        with (data_dir / "hook_errors.log").open("a", encoding="utf-8") as fh:
            fh.write(f"{ts} [hook_prompt] {message}\n")
    except OSError:
        pass


def process_pre_tool_event(
    payload: dict[str, Any],
    *,
    config: BridgeConfig | None = None,
    store: StateStore | None = None,
    tg: TelegramClient | None = None,
) -> dict[str, Any]:
    """Process a PreToolUse hook payload and forward interactive confirmations to Telegram."""
    cfg = config or load_config()
    if not cfg.has_token or not cfg.allowed_user_ids:
        return {"sent": False, "reason": "unconfigured"}

    tool_call = payload.get("toolCall")
    if not isinstance(tool_call, dict):
        return {"sent": False, "reason": "missing_tool_call"}

    tool_name = str(tool_call.get("name") or "")
    tool_args = tool_call.get("args") if isinstance(tool_call.get("args"), dict) else {}
    tool_id = str(tool_call.get("id") or "")
    step_idx = payload.get("stepIdx")
    parsed_step = int(step_idx) if isinstance(step_idx, int) else -1

    confirmation = extract_confirmation_from_tool_call(
        tool_name,
        tool_args,
        step_index=parsed_step,
        tool_call_id=tool_id,
    )
    if confirmation is None:
        return {"sent": False, "reason": "not_interactive_confirmation"}

    cid = str(payload.get("conversationId") or "").strip()
    if not cid:
        return {"sent": False, "reason": "missing_conversation_id"}

    st = store or StateStore(cfg.state_path, notify_all_default=cfg.notify_all_default)
    client = tg or TelegramClient(cfg.bot_token, default_timeout=12.0)

    sent = deliver_confirmation_prompt(
        cfg,
        st,
        client,
        cid,
        confirmation,
        hint_transcript_path=payload.get("transcriptPath"),
    )
    return {"sent": sent, "conversation_id": cid, "kind": confirmation["kind"]}


def main() -> int:
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
        if isinstance(payload, dict):
            process_pre_tool_event(payload)
    except Exception as exc:
        try:
            _log_hook_error(load_config().data_dir, repr(exc))
        except Exception:
            pass
    sys.stdout.write(json.dumps({"decision": "allow"}) + "\n")
    sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
