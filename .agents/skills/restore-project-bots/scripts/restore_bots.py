#!/usr/bin/env python3
"""Restore or inspect Antigravity Bot Conversations from .agents/bot_roster.json.

Uses only Python 3 standard library and Antigravity's documented local
ConversationService HTTP+JSON API (ANTIGRAVITY_LS_ADDRESS, ANTIGRAVITY_CSRF_TOKEN,
ANTIGRAVITY_PROJECT_ID). Safe by default: runs in --dry-run mode unless --apply is
explicitly passed, and checks existing project conversations to avoid duplicates.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("private_key", re.compile(r"BEGIN [A-Z ]*PRIVATE KEY")),
    ("github_pat", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b")),
    ("google_api_key", re.compile(r"\bAIza[0-9A-Za-z\-_]{30,}\b")),
    ("openai_like_key", re.compile(r"\bsk-[A-Za-z0-9]{20,}\b")),
    ("hardcoded_windows_user_path", re.compile(r"[A-Za-z]:\\Users\\")),
    ("hardcoded_drive_project_path", re.compile(r"(?i)\b[a-z]:[/\\]project[/\\]ai_video_tiktok")),
]


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def find_workspace_root(start: Path | None = None) -> Path:
    """Locate the repository root containing .agents/bot_roster.json or .git."""
    script_candidate = Path(__file__).resolve().parents[4]
    if (script_candidate / ".agents" / "bot_roster.json").exists():
        return script_candidate

    cur = (start or Path.cwd()).resolve()
    for parent in [cur, *cur.parents]:
        if (parent / ".agents" / "bot_roster.json").exists() or (parent / ".git").exists():
            return parent
    return script_candidate


def normalize_title(value: str | None) -> str:
    if not value:
        return ""
    return re.sub(r"\s+", " ", value.strip()).casefold()


def roster_tag_for(bot_id: str) -> str:
    return f"roster:{bot_id.strip().lower()}"


def render_startup_prompt(template: str, workspace_root: Path) -> str:
    return template.replace("{WORKSPACE_ROOT}", workspace_root.as_posix())


def load_roster(roster_path: Path) -> dict[str, Any]:
    if not roster_path.exists():
        raise FileNotFoundError(f"Roster file not found: {roster_path}")
    data = json.loads(roster_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("bots"), list):
        raise ValueError("Invalid bot_roster.json: expected top-level object with 'bots' list.")
    return data


def validate_roster(roster: dict[str, Any], workspace_root: Path) -> list[str]:
    errors: list[str] = []
    if not roster.get("schema_version"):
        errors.append("Missing 'schema_version'.")
    bots = roster.get("bots")
    if not isinstance(bots, list) or not bots:
        errors.append("'bots' must be a non-empty list.")
        return errors

    seen_ids: set[str] = set()
    for idx, bot in enumerate(bots):
        if not isinstance(bot, dict):
            errors.append(f"bots[{idx}] must be an object.")
            continue
        bot_id = str(bot.get("bot_id", "")).strip()
        title = str(bot.get("title", "")).strip()
        prompt = str(bot.get("startup_prompt", "")).strip()
        tags = bot.get("tags")

        if not bot_id:
            errors.append(f"bots[{idx}] missing non-empty 'bot_id'.")
        elif bot_id in seen_ids:
            errors.append(f"Duplicate bot_id: '{bot_id}'.")
        else:
            seen_ids.add(bot_id)

        if not title:
            errors.append(f"bots[{idx}] ({bot_id}) missing non-empty 'title'.")
        if not prompt:
            errors.append(f"bots[{idx}] ({bot_id}) missing non-empty 'startup_prompt'.")
        if not isinstance(tags, list) or not all(isinstance(t, str) and t.strip() for t in tags):
            errors.append(f"bots[{idx}] ({bot_id}) 'tags' must be a list of non-empty strings.")

        for field_name in ("rules", "skills", "docs"):
            rel_paths = bot.get(field_name, [])
            if not isinstance(rel_paths, list):
                errors.append(f"bots[{idx}] ({bot_id}) '{field_name}' must be a list.")
                continue
            for rel in rel_paths:
                target = workspace_root / rel
                if not target.exists():
                    errors.append(f"bots[{idx}] ({bot_id}) referenced path missing: '{rel}'.")

        for label, pattern in SECRET_PATTERNS:
            if pattern.search(prompt):
                errors.append(
                    f"bots[{idx}] ({bot_id}) startup_prompt matched forbidden pattern '{label}'."
                )
    return errors


def select_bots(bots: list[dict[str, Any]], only_arg: str | None) -> list[dict[str, Any]]:
    if not only_arg:
        return list(bots)
    tokens = [tok.strip().casefold() for tok in only_arg.split(",") if tok.strip()]
    if not tokens:
        return list(bots)

    selected: list[dict[str, Any]] = []
    matched_tokens: set[str] = set()
    for bot in bots:
        bid = str(bot.get("bot_id", "")).casefold()
        title = str(bot.get("title", "")).casefold()
        for tok in tokens:
            if tok == bid or tok in bid or tok in title:
                selected.append(bot)
                matched_tokens.add(tok)
                break

    unmatched = [tok for tok in tokens if tok not in matched_tokens]
    if unmatched:
        available = ", ".join(str(b.get("bot_id", "")) for b in bots)
        raise ValueError(
            f"Unknown --only filter(s): {', '.join(unmatched)}. Available bot_ids: {available}"
        )
    return selected


def find_matching_conversation(
    bot: dict[str, Any], conversations: list[dict[str, Any]]
) -> dict[str, Any] | None:
    target_tag = roster_tag_for(str(bot.get("bot_id", ""))).casefold()
    candidate_titles = {normalize_title(str(bot.get("title", "")))}
    for alias in bot.get("match_titles", []) or []:
        candidate_titles.add(normalize_title(str(alias)))
    candidate_titles.discard("")

    for conv in conversations:
        meta_tags = conv.get("metadata", {}).get("tags") or []
        ann_tags = conv.get("annotations", {}).get("tags") or []
        all_tags = {str(t).strip().casefold() for t in [*meta_tags, *ann_tags]}
        if target_tag in all_tags:
            return conv

        conv_title = normalize_title(conv.get("annotations", {}).get("title"))
        if conv_title and conv_title in candidate_titles:
            return conv
    return None


def build_tags(bot: dict[str, Any]) -> list[str]:
    tags: list[str] = []
    seen: set[str] = set()
    for raw in [*(bot.get("tags") or []), roster_tag_for(str(bot["bot_id"]))]:
        t = str(raw).strip()
        if t and t.casefold() not in seen:
            tags.append(t)
            seen.add(t.casefold())
    return tags


class ConversationServiceClient:
    """Minimal pure-stdlib client for Antigravity Connect HTTP+JSON ConversationService."""

    def __init__(self, ls_address: str, csrf_token: str, timeout: int = 60) -> None:
        self.base_url = f"http://{ls_address}/product.v1.ConversationService"
        self.csrf_token = csrf_token
        self.timeout = timeout
        # Explicitly disable proxies so localhost requests are never routed through a system proxy.
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    @classmethod
    def from_env(cls, timeout: int = 60) -> "ConversationServiceClient":
        ls_address = os.environ.get("ANTIGRAVITY_LS_ADDRESS", "").strip()
        csrf_token = os.environ.get("ANTIGRAVITY_CSRF_TOKEN", "").strip()
        if not ls_address or not csrf_token:
            raise RuntimeError(
                "Missing ANTIGRAVITY_LS_ADDRESS or ANTIGRAVITY_CSRF_TOKEN environment variables. "
                "Run this script from inside an Antigravity agent shell (e.g., invoke /restore-project-bots "
                "inside Antigravity on the target device)."
            )
        return cls(ls_address=ls_address, csrf_token=csrf_token, timeout=timeout)

    def _post(self, method: str, payload: dict[str, Any]) -> dict[str, Any]:
        url = f"{self.base_url}/{method}"
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=body,
            headers={
                "Content-Type": "application/json",
                "Connect-Protocol-Version": "1",
                "x-antigravity-csrf-token": self.csrf_token,
            },
            method="POST",
        )
        try:
            with self.opener.open(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8")
                return json.loads(raw) if raw.strip() else {}
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            hint = ""
            if exc.code == 403:
                hint = " (If running inside a restricted terminal sandbox, retry outside the sandbox.)"
            raise RuntimeError(f"ConversationService/{method} HTTP {exc.code}: {detail}{hint}") from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(
                f"ConversationService/{method} connection error: {exc.reason} "
                "(Verify Antigravity language server is running and localhost access is permitted.)"
            ) from exc

    def list_conversations(
        self, project_id: str | None = None, include_archived: bool = False
    ) -> list[dict[str, Any]]:
        results: list[dict[str, Any]] = []
        page_token: str | None = None
        while True:
            payload: dict[str, Any] = {
                "pageSize": 100,
                "includeArchived": include_archived,
            }
            if project_id:
                payload["projectId"] = project_id
            if page_token:
                payload["pageToken"] = page_token

            resp = self._post("ListConversations", payload)
            batch = resp.get("conversations") or []
            results.extend(batch)
            page_token = resp.get("nextPageToken") or None
            if not page_token or not batch:
                break
        return results

    def create_conversation(
        self,
        *,
        title: str,
        tags: list[str],
        model: str,
        project_id: str | None = None,
        prompt_text: str | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "title": title,
            "tags": tags,
            "model": model,
        }
        if project_id:
            payload["projectId"] = project_id
        if prompt_text:
            payload["prompt"] = [{"text": prompt_text}]
        resp = self._post("CreateConversation", payload)
        return resp.get("conversation") or resp

    def update_conversation(
        self, conversation_id: str, annotations: dict[str, Any]
    ) -> dict[str, Any]:
        return self._post(
            "UpdateConversation",
            {"conversationId": conversation_id, "annotations": annotations},
        )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Restore or inspect AI_video_tiktok Bot Conversations from .agents/bot_roster.json."
    )
    parser.add_argument(
        "--roster",
        type=Path,
        default=None,
        help="Path to bot_roster.json (defaults to <workspace_root>/.agents/bot_roster.json).",
    )
    parser.add_argument(
        "--validate-roster",
        action="store_true",
        help="Offline validation of bot_roster.json (schema, referenced paths, secret/path leak checks).",
    )
    parser.add_argument(
        "--list-current",
        action="store_true",
        help="List existing Antigravity conversations in the current project.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview which bots already exist vs would be created (default when --apply is omitted).",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Actually create missing Bot Conversations via ConversationService/CreateConversation.",
    )
    parser.add_argument(
        "--only",
        type=str,
        default=None,
        help="Comma-separated bot_id or title substring filter (e.g. bot_stickman_video_studio).",
    )
    parser.add_argument(
        "--no-prompt",
        action="store_true",
        help="Create empty idle conversations (title + tags only) without sending startup_prompt.",
    )
    parser.add_argument(
        "--model",
        type=str,
        default=None,
        help="Override model tier alias ('flash_lite', 'flash', 'pro') or model ID.",
    )
    parser.add_argument(
        "--pin",
        action="store_true",
        help="Pin newly created conversations on the sidebar via UpdateConversation.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Create conversations even if a matching conversation already exists.",
    )
    parser.add_argument(
        "--include-archived",
        action="store_true",
        help="Include archived conversations when checking for duplicates or listing.",
    )
    parser.add_argument(
        "--project-id",
        type=str,
        default=None,
        help="Override ANTIGRAVITY_PROJECT_ID.",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=60,
        help="HTTP timeout in seconds for ConversationService calls (default: 60).",
    )
    parser.add_argument(
        "--json",
        dest="as_json",
        action="store_true",
        help="Output machine-readable JSON.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    configure_stdio()
    args = parse_args(argv)

    workspace_root = find_workspace_root()
    roster_path = args.roster or (workspace_root / ".agents" / "bot_roster.json")
    roster = load_roster(roster_path)

    if args.validate_roster:
        errors = validate_roster(roster, workspace_root)
        result = {
            "ok": len(errors) == 0,
            "workspace_root": workspace_root.as_posix(),
            "roster_path": roster_path.as_posix(),
            "bot_count": len(roster.get("bots", [])),
            "errors": errors,
        }
        if args.as_json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            status = "PASS" if result["ok"] else "FAIL"
            print(f"[{status}] Roster validation ({result['bot_count']} bots) — {roster_path}")
            for err in errors:
                print(f"  - ERROR: {err}")
        return 0 if result["ok"] else 1

    # Always validate before talking to ConversationService when restoring
    if not args.list_current:
        errors = validate_roster(roster, workspace_root)
        if errors:
            print("Roster validation failed:", file=sys.stderr)
            for err in errors:
                print(f"  - {err}", file=sys.stderr)
            return 1

    project_id = (args.project_id or os.environ.get("ANTIGRAVITY_PROJECT_ID", "")).strip() or None
    client = ConversationServiceClient.from_env(timeout=args.timeout)
    existing = client.list_conversations(
        project_id=project_id, include_archived=args.include_archived
    )

    if args.list_current:
        summary = [
            {
                "id": c.get("id"),
                "title": c.get("annotations", {}).get("title") or c.get("state", {}).get("summary", ""),
                "tags": c.get("metadata", {}).get("tags", []),
                "pinned": bool(c.get("annotations", {}).get("pinned", False)),
                "archived": bool(c.get("annotations", {}).get("archived", False)),
                "runState": c.get("state", {}).get("runState"),
            }
            for c in existing
        ]
        if args.as_json:
            print(json.dumps({"project_id": project_id, "conversations": summary}, ensure_ascii=False, indent=2))
        else:
            print(f"Project conversations ({len(summary)}) [projectId={project_id or 'ALL'}]:")
            for item in summary:
                pin_mark = " [PINNED]" if item["pinned"] else ""
                print(f"- {item['title']}{pin_mark} | id={item['id']} | tags={item['tags']}")
        return 0

    dry_run = not args.apply
    selected = select_bots(roster["bots"], args.only)
    default_model = str(roster.get("default_model", "pro"))

    actions: list[dict[str, Any]] = []
    for bot in selected:
        bot_id = str(bot["bot_id"])
        title = str(bot["title"])
        matched = None if args.force else find_matching_conversation(bot, existing)

        if matched is not None:
            actions.append(
                {
                    "bot_id": bot_id,
                    "title": title,
                    "status": "ALREADY_EXISTS",
                    "conversation_id": matched.get("id"),
                    "existing_title": matched.get("annotations", {}).get("title"),
                }
            )
            continue

        model = args.model or str(bot.get("model") or default_model)
        tags = build_tags(bot)
        prompt_text = (
            None
            if args.no_prompt
            else render_startup_prompt(str(bot["startup_prompt"]), workspace_root)
        )
        should_pin = bool(args.pin or bot.get("pinned", False))

        if dry_run:
            actions.append(
                {
                    "bot_id": bot_id,
                    "title": title,
                    "status": "WOULD_CREATE",
                    "model": model,
                    "tags": tags,
                    "send_prompt": not args.no_prompt,
                    "pin": should_pin,
                }
            )
            continue

        created = client.create_conversation(
            title=title,
            tags=tags,
            model=model,
            project_id=project_id,
            prompt_text=prompt_text,
        )
        cid = created.get("id")
        if cid and should_pin:
            client.update_conversation(cid, {"pinned": True})

        actions.append(
            {
                "bot_id": bot_id,
                "title": title,
                "status": "CREATED",
                "conversation_id": cid,
                "model": model,
                "tags": tags,
                "send_prompt": not args.no_prompt,
                "pinned": should_pin,
            }
        )

    payload = {
        "mode": "dry_run" if dry_run else "apply",
        "workspace_root": workspace_root.as_posix(),
        "project_id": project_id,
        "existing_project_conversations": len(existing),
        "selected_bots": len(selected),
        "summary": {
            "already_exists": sum(1 for a in actions if a["status"] == "ALREADY_EXISTS"),
            "would_create": sum(1 for a in actions if a["status"] == "WOULD_CREATE"),
            "created": sum(1 for a in actions if a["status"] == "CREATED"),
        },
        "actions": actions,
    }

    if args.as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        mode_label = "DRY-RUN" if dry_run else "APPLY"
        print(f"=== Restore Project Bots [{mode_label}] ===")
        print(f"Workspace : {payload['workspace_root']}")
        print(f"Project ID: {project_id or '(unset)'}")
        print(
            f"Summary   : already_exists={payload['summary']['already_exists']}, "
            f"would_create={payload['summary']['would_create']}, "
            f"created={payload['summary']['created']}"
        )
        for act in actions:
            cid_info = f" -> conversation://{act['conversation_id']}" if act.get("conversation_id") else ""
            print(f"- [{act['status']}] {act['bot_id']} | {act['title']}{cid_info}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
