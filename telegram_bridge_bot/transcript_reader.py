"""Reader for Antigravity conversation transcript.jsonl / transcript_full.jsonl.

Extracts both standard assistant text replies and interactive user-confirmation
prompts (`ask_question` multiple-choice dialogs and `ArtifactMetadata.RequestFeedback`
plan/artifact reviews).
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

_USER_REQUEST_RE = re.compile(r"<USER_REQUEST>\s*(.*?)\s*</USER_REQUEST>", re.DOTALL)
_RECOMMENDED_RE = re.compile(r"^\(Recommended\)\s*", re.IGNORECASE)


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


def format_ask_question_markdown(questions: list[dict[str, Any]], intro_text: str = "") -> str:
    """Format an Antigravity `ask_question` tool call as readable Markdown."""
    parts: list[str] = []
    if intro_text.strip():
        parts.append(intro_text.strip())

    valid_qs = [q for q in (questions or []) if isinstance(q, dict) and str(q.get("question") or "").strip()]
    if not valid_qs:
        parts.append("Agent đang mở hộp thoại hỏi xác nhận nhưng không có nội dung câu hỏi.")
    else:
        total = len(valid_qs)
        for idx, q in enumerate(valid_qs, start=1):
            q_text = str(q.get("question") or "").strip()
            multi = bool(q.get("is_multi_select"))
            prefix = f"### Câu hỏi {idx}/{total}" if total > 1 else "### Câu hỏi cần xác nhận"
            if multi:
                prefix += " *(chọn nhiều)*"
            block_lines = [prefix, f"**{q_text}**"]
            options = q.get("options") or []
            if isinstance(options, list):
                for opt_idx, opt in enumerate(options, start=1):
                    raw_opt = str(opt or "").strip()
                    if not raw_opt:
                        continue
                    if _RECOMMENDED_RE.match(raw_opt):
                        clean_opt = _RECOMMENDED_RE.sub("", raw_opt).strip()
                        block_lines.append(f"{opt_idx}. ⭐ **(Đề xuất)** {clean_opt}")
                    else:
                        block_lines.append(f"{opt_idx}. {raw_opt}")
            parts.append("\n".join(block_lines))

    parts.append(
        "> [!IMPORTANT]\n"
        "> Hộp thoại trắc nghiệm `ask_question` đang chờ bạn bấm chọn trên **Antigravity App** "
        "(hoặc qua [Remote Control](https://antigravity.google.com)). "
        "Ngay sau khi bạn xác nhận, bot sẽ tự đẩy kết quả tiếp theo về Telegram."
    )
    return "\n\n".join(parts)


def format_artifact_feedback_markdown(
    tool_name: str,
    args: dict[str, Any],
    intro_text: str = "",
) -> str:
    """Format a `write_file`/`edit_file` ArtifactMetadata.RequestFeedback=True prompt."""
    am = args.get("ArtifactMetadata") or args.get("artifact_metadata") or {}
    raw_path = str(args.get("Path") or args.get("path") or "").strip()
    fname = Path(raw_path).name if raw_path else "Kế hoạch / Tài liệu"
    summary = str(am.get("Summary") or "").strip()

    parts: list[str] = []
    if intro_text.strip():
        parts.append(intro_text.strip())
    parts.append(f"### Tài liệu cần bạn xác nhận (`{fname}`)")
    if summary:
        parts.append(summary)
    parts.append(
        "> [!TIP]\n"
        "> Bạn có thể nhắn trực tiếp **`Đồng ý / Proceed`** (hoặc góp ý chỉnh sửa) ngay tại đây trên Telegram "
        f"(hoặc bấm nút **Proceed** trên Antigravity App). _(Tool: `{tool_name}`)_"
    )
    return "\n\n".join(parts)


def extract_confirmation_from_tool_call(
    tool_name: str,
    args: dict[str, Any] | None,
    *,
    intro_text: str = "",
    step_index: int = -1,
    tool_call_id: str = "",
    created_at: str = "",
    model: str = "",
) -> dict[str, Any] | None:
    """Inspect a single tool call and return a normalized confirmation item if interactive."""
    name = str(tool_name or "").strip()
    safe_args = args if isinstance(args, dict) else {}

    if name == "ask_question":
        questions = safe_args.get("questions") or []
        return {
            "kind": "ask_question",
            "step_index": step_index,
            "tool_call_id": str(tool_call_id or ""),
            "content": format_ask_question_markdown(questions, intro_text=intro_text),
            "created_at": created_at,
            "model": model,
            "has_tool_calls": True,
            "blocking_ui": True,
        }

    if name in ("write_file", "edit_file"):
        am = safe_args.get("ArtifactMetadata") or safe_args.get("artifact_metadata")
        if isinstance(am, dict) and bool(am.get("RequestFeedback")):
            return {
                "kind": "artifact_feedback",
                "step_index": step_index,
                "tool_call_id": str(tool_call_id or ""),
                "content": format_artifact_feedback_markdown(name, safe_args, intro_text=intro_text),
                "created_at": created_at,
                "model": model,
                "has_tool_calls": True,
                "blocking_ui": False,
            }
    return None


def extract_confirmation_from_step(step: dict[str, Any], fallback_index: int = -1) -> dict[str, Any] | None:
    """Return confirmation item if a PLANNER_RESPONSE step invokes an interactive confirmation tool."""
    if step.get("type") != "PLANNER_RESPONSE":
        return None
    if step.get("source") not in ("MODEL", None):
        return None
    if step.get("status") not in ("DONE", None):
        return None

    tool_calls = step.get("tool_calls") or []
    if not isinstance(tool_calls, list) or not tool_calls:
        return None

    step_idx = step.get("step_index")
    if not isinstance(step_idx, int):
        step_idx = fallback_index
    intro = str(step.get("content") or "").strip()
    created_at = str(step.get("created_at") or "")
    model = str(step.get("model") or "")

    for tc in tool_calls:
        if not isinstance(tc, dict):
            continue
        item = extract_confirmation_from_tool_call(
            str(tc.get("name") or ""),
            tc.get("args") if isinstance(tc.get("args"), dict) else {},
            intro_text=intro,
            step_index=step_idx,
            tool_call_id=str(tc.get("id") or ""),
            created_at=created_at,
            model=model,
        )
        if item is not None:
            return item
    return None


def find_pending_confirmation(path: Path | None) -> dict[str, Any] | None:
    """Return an active unanswered confirmation prompt if the conversation is waiting on one.

    - For `ask_question`: considered pending while no subsequent completed `GENERIC` tool
      result step exists after the `PLANNER_RESPONSE` step.
    - For `artifact_feedback`: considered pending if no subsequent `USER_INPUT` or later
      non-confirmation assistant final response exists after it.
    """
    if not path or not path.is_file():
        return None
    steps = read_steps(path)
    if not steps:
        return None

    # Walk backward to inspect the latest meaningful activity
    last_conf: dict[str, Any] | None = None
    last_conf_pos = -1
    for pos in range(len(steps) - 1, -1, -1):
        step = steps[pos]
        if step.get("type") == "USER_INPUT" and step.get("source") == "USER_EXPLICIT":
            # Stop searching past the latest explicit user input only if no ask_question precedes it;
            # note: user messages sent while ask_question is still open queue behind it until GENERIC DONE!
            continue
        conf = extract_confirmation_from_step(step, fallback_index=pos)
        if conf is not None:
            last_conf = conf
            last_conf_pos = pos
            break
        # If there's already a newer final assistant text reply with no tools, confirmation is over
        if (
            step.get("type") == "PLANNER_RESPONSE"
            and step.get("status") in ("DONE", None)
            and not step.get("tool_calls")
            and str(step.get("content") or "").strip()
        ):
            return None

    if last_conf is None:
        return None

    trailing = steps[last_conf_pos + 1 :]
    if last_conf["kind"] == "ask_question":
        # Answered once a completed GENERIC step (the ask_question tool result) or later PLANNER_RESPONSE appears
        for s in trailing:
            if s.get("type") == "GENERIC" and s.get("status") in ("DONE", "ERROR", "CANCELED"):
                return None
            if s.get("type") == "PLANNER_RESPONSE":
                return None
        return last_conf

    if last_conf["kind"] == "artifact_feedback":
        for s in trailing:
            if s.get("type") == "USER_INPUT" and s.get("source") == "USER_EXPLICIT":
                return None
        return last_conf

    return None


def extract_latest_reply(
    path: Path | None,
    after_step_index: int = -1,
    require_final: bool = True,
    include_confirmations: bool = True,
) -> dict[str, Any] | None:
    """Return the latest completed assistant reply or confirmation prompt after `after_step_index`.

    When `require_final=True`, ignores routine intermediate PLANNER_RESPONSE entries
    that contain normal `tool_calls`, EXCEPT interactive confirmation tool calls
    (`ask_question`, `RequestFeedback=True`) when `include_confirmations=True`.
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

        # 1. Interactive confirmation tool calls (even when content is empty!)
        if include_confirmations:
            conf = extract_confirmation_from_step(step, fallback_index=step_idx)
            if conf is not None:
                final_candidates.append(conf)
                any_candidates.append(conf)
                continue

        # 2. Normal assistant text responses
        content = (step.get("content") or "").strip()
        if not content:
            continue
        has_tools = bool(step.get("tool_calls"))
        item = {
            "kind": "reply",
            "step_index": step_idx,
            "content": content,
            "created_at": str(step.get("created_at") or ""),
            "model": str(step.get("model") or ""),
            "has_tool_calls": has_tools,
            "blocking_ui": False,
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
    """Return the most recent user/assistant exchanges (including confirmations) for /history."""
    if not path or not path.is_file():
        return []
    steps = read_steps(path)
    items: list[dict[str, str]] = []
    for idx, step in enumerate(steps):
        stype = step.get("type")
        if stype == "USER_INPUT" and step.get("source") == "USER_EXPLICIT":
            text = extract_user_request_text(str(step.get("content") or ""))
            if text:
                items.append({"role": "user", "text": text, "at": str(step.get("created_at") or "")})
        elif stype == "PLANNER_RESPONSE":
            conf = extract_confirmation_from_step(step, fallback_index=idx)
            if conf is not None:
                items.append({"role": "confirmation", "text": conf["content"], "at": conf["created_at"]})
            elif not step.get("tool_calls"):
                text = str(step.get("content") or "").strip()
                if text:
                    items.append({"role": "assistant", "text": text, "at": str(step.get("created_at") or "")})
    return items[-(limit * 2) :]
