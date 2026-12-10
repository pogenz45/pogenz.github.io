"""Reader for Antigravity conversation transcript.jsonl / transcript_full.jsonl."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

_USER_REQUEST_RE = re.compile(r"<USER_REQUEST>\s*(.*?)\s*</USER_REQUEST>", re.DOTALL)


def get_transcript_paths(app_data_dir: Path, conversation_id: str) -> tuple[Path, Path]:
    """Return (transcript_full.jsonl, transcript.jsonl) for a conversation ID."""
    logs_dir = Path(app_data_dir) / "brain" / conversation_id / ".system_generated" / "logs"
    return logs_dir / "transcript_full.jsonl", logs_dir / "transcript.jsonl"


def resolve_best_transcript(
    app_data_dir: Path,
    conversation_id: str,
    hint_transcript_path: str | Path | None = None,
) -> Path | None:
    """Resolve the best available transcript path, preferring transcript_full.jsonl."""
    candidates: list[Path] = []
    if hint_transcript_path:
        hint = Path(str(hint_transcript_path)).expanduser()
        if hint.name == "transcript.jsonl":
            candidates.append(hint.with_name("transcript_full.jsonl"))
        candidates.append(hint)
    if conversation_id:
        full_p, compact_p = get_transcript_paths(app_data_dir, conversation_id)
        candidates.extend([full_p, compact_p])

    seen: set[str] = set()
    for path in candidates:
        key = str(path).lower()
        if key in seen:
            continue
        seen.add(key)
        if path.is_file():
            return path
    return None


def extract_user_request_text(raw_content: str) -> str:
    """Extract clean human prompt text from Antigravity USER_INPUT wrapper."""
    if not raw_content:
        return ""
    match = _USER_REQUEST_RE.search(raw_content)
    if match:
        return match.group(1).strip()
    return raw_content.strip()


def read_steps(path: Path) -> list[dict[str, Any]]:
    """Read JSONL transcript steps tolerating incomplete trailing writes."""
    if not path or not path.is_file():
        return []
    steps: list[dict[str, Any]] = []
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    for line in text.splitlines():
        s = line.strip()
        if not s:
            continue
        try:
            obj = json.loads(s)
            if isinstance(obj, dict):
                steps.append(obj)
        except json.JSONDecodeError:
            continue
    return steps


def get_latest_step_index(path: Path | None) -> int:
    """Return the highest step_index present in a transcript file, or -1."""
    if not path or not path.is_file():
        return -1
    steps = read_steps(path)
    if not steps:
        return -1
    indices = [int(s["step_index"]) for s in steps if isinstance(s.get("step_index"), int)]
    return max(indices) if indices else (len(steps) - 1)


def extract_latest_reply(
    path: Path | None,
    after_step_index: int = -1,
    require_final: bool = True,
) -> dict[str, Any] | None:
    """Return the latest completed assistant text response after `after_step_index`.

    When `require_final=True`, ignores intermediate PLANNER_RESPONSE entries that
    contain `tool_calls` (mid-turn narration) and returns only a final response.
    When `require_final=False` (e.g. inside the `Stop` hook), prefers a response
    without `tool_calls`, falling back to the last non-empty response if needed.
    """
    if not path or not path.is_file():
        return None
    steps = read_steps(path)
    if not steps:
        return None

    final_candidates: list[dict[str, Any]] = []
    any_candidates: list[dict[str, Any]] = []

    for idx, step in enumerate(steps):
        step_idx = step.get("step_index")
        if not isinstance(step_idx, int):
            step_idx = idx
        if step_idx <= after_step_index:
            continue
        if step.get("type") != "PLANNER_RESPONSE":
            continue
        if step.get("source") not in ("MODEL", None):
            continue
        if step.get("status") not in ("DONE", None):
            continue
        content = (step.get("content") or "").strip()
        if not content:
            continue
        has_tools = bool(step.get("tool_calls"))
        item = {
            "step_index": step_idx,
            "content": content,
            "created_at": str(step.get("created_at") or ""),
            "model": str(step.get("model") or ""),
            "has_tool_calls": has_tools,
        }
        any_candidates.append(item)
        if not has_tools:
            final_candidates.append(item)

    if final_candidates:
        return final_candidates[-1]
    if not require_final and any_candidates:
        return any_candidates[-1]
    return None


def extract_recent_turns(path: Path | None, limit: int = 3) -> list[dict[str, str]]:
    """Return the most recent user/assistant exchanges for Telegram /history."""
    if not path or not path.is_file():
        return []
    steps = read_steps(path)
    items: list[dict[str, str]] = []
    for step in steps:
        stype = step.get("type")
        if stype == "USER_INPUT" and step.get("source") == "USER_EXPLICIT":
            text = extract_user_request_text(str(step.get("content") or ""))
            if text:
                items.append({"role": "user", "text": text, "at": str(step.get("created_at") or "")})
        elif stype == "PLANNER_RESPONSE" and not step.get("tool_calls"):
            text = str(step.get("content") or "").strip()
            if text:
                items.append({"role": "assistant", "text": text, "at": str(step.get("created_at") or "")})
    return items[-(limit * 2) :]
