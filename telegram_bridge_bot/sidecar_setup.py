"""Install & verify Antigravity Sidecar and workspace Stop hook (additive-only)."""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path
from typing import Any

from .config import BridgeConfig

SIDECAR_DISPLAY_NAME = "Telegram Bridge (AI_video_tiktok)"
HOOK_NAME = "telegram-bridge-stop-notify"
PROMPT_HOOK_NAME = "telegram-bridge-confirmation-notify"


def resolve_python_executable(workspace_root: Path) -> str:
    """Prefer the workspace .venv Python on Windows/POSIX, falling back to sys.executable."""
    candidates = [
        workspace_root / ".venv" / "Scripts" / "python.exe",
        workspace_root / ".venv" / "bin" / "python",
    ]
    for cand in candidates:
        if cand.is_file():
            return str(cand)
    return sys.executable


def build_sidecar_manifest(config: BridgeConfig, python_exe: str | None = None) -> dict[str, Any]:
    py = python_exe or resolve_python_executable(config.workspace_root)
    cli_path = (config.workspace_root / "telegram_bridge_bot" / "cli.py").as_posix()
    return {
        "display_name": SIDECAR_DISPLAY_NAME,
        "description": (
            "Telegram Bot bridge allowing whitelisted owner to control Antigravity "
            "conversations in AI_video_tiktok via agentapi."
        ),
        "command": py,
        "args": ["-u", cli_path, "run", "--wait-for-token"],
        "restart_policy": "always",
        "env": {
            "PYTHONUTF8": "1",
            "WORKSPACE_ROOT": str(config.workspace_root),
            "ANTIGRAVITY_PROJECT_ID": config.project_id,
            "ANTIGRAVITY_APP_DATA_DIR": config.app_data_dir.as_posix(),
        },
    }


def merge_global_config(
    existing: dict[str, Any],
    sidecar_id: str,
    project_id: str,
    *,
    enabled: bool = True,
) -> dict[str, Any]:
    """Additively enable `sidecar_id` inside ~/.gemini/config/config.json without touching other keys."""
    updated = json.loads(json.dumps(existing)) if isinstance(existing, dict) else {}
    sidecars = updated.setdefault("sidecars", {})
    if not isinstance(sidecars, dict):
        sidecars = {}
        updated["sidecars"] = sidecars
    prev_entry = sidecars.get(sidecar_id)
    entry = dict(prev_entry) if isinstance(prev_entry, dict) else {}
    entry["enabled"] = bool(enabled)
    # Preserve Antigravity's managed sidecar projectId if already assigned by schemaVersion 1
    if not entry.get("projectId"):
        entry["projectId"] = project_id
    sidecars[sidecar_id] = entry
    return updated


def merge_hooks_config(
    existing: dict[str, Any],
    workspace_root: Path,
    python_exe: str | None = None,
) -> dict[str, Any]:
    """Additively register `Stop` and `PreToolUse` confirmation hooks in .agents/hooks.json."""
    py = (python_exe or resolve_python_executable(workspace_root)).replace("\\", "/")
    stop_script = (workspace_root / "telegram_bridge_bot" / "hook_stop.py").as_posix()
    prompt_script = (workspace_root / "telegram_bridge_bot" / "hook_prompt.py").as_posix()
    updated = json.loads(json.dumps(existing)) if isinstance(existing, dict) else {}
    updated[HOOK_NAME] = {
        "enabled": True,
        "Stop": [
            {
                "hooks": [
                    {
                        "type": "command",
                        "command": f'"{py}" "{stop_script}"',
                        "timeout": 15,
                    }
                ]
            }
        ],
    }
    updated[PROMPT_HOOK_NAME] = {
        "enabled": True,
        "PreToolUse": [
            {
                "matcher": "ask_question|write_file|edit_file",
                "hooks": [
                    {
                        "type": "command",
                        "command": f'"{py}" "{prompt_script}"',
                        "timeout": 15,
                    }
                ],
            }
        ],
    }
    return updated


def install_sidecar_and_hook(
    config: BridgeConfig,
    *,
    gemini_config_dir: Path | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Install sidecar.json, enable in ~/.gemini/config/config.json, and wire .agents/hooks.json."""
    gdir = Path(gemini_config_dir) if gemini_config_dir else (Path.home() / ".gemini" / "config")
    sidecar_dir = gdir / "sidecars" / config.sidecar_id
    sidecar_json_path = sidecar_dir / "sidecar.json"
    global_cfg_path = gdir / "config.json"
    hooks_json_path = config.workspace_root / ".agents" / "hooks.json"

    py = resolve_python_executable(config.workspace_root)
    manifest = build_sidecar_manifest(config, python_exe=py)

    existing_global: dict[str, Any] = {}
    if global_cfg_path.is_file():
        existing_global = json.loads(global_cfg_path.read_text(encoding="utf-8"))
    merged_global = merge_global_config(existing_global, config.sidecar_id, config.project_id, enabled=True)

    existing_hooks: dict[str, Any] = {}
    if hooks_json_path.is_file():
        existing_hooks = json.loads(hooks_json_path.read_text(encoding="utf-8"))
    merged_hooks = merge_hooks_config(existing_hooks, config.workspace_root, python_exe=py)

    if not dry_run:
        sidecar_dir.mkdir(parents=True, exist_ok=True)
        sidecar_json_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        gdir.mkdir(parents=True, exist_ok=True)
        if global_cfg_path.is_file():
            backup_path = global_cfg_path.with_suffix(".json.bak")
            shutil.copy2(global_cfg_path, backup_path)
        global_cfg_path.write_text(json.dumps(merged_global, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        hooks_json_path.parent.mkdir(parents=True, exist_ok=True)
        hooks_json_path.write_text(json.dumps(merged_hooks, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    return {
        "dry_run": dry_run,
        "python": py,
        "sidecar_json": str(sidecar_json_path),
        "global_config_json": str(global_cfg_path),
        "hooks_json": str(hooks_json_path),
        "sidecar_id": config.sidecar_id,
        "project_id": config.project_id,
    }


def inspect_installation(
    config: BridgeConfig,
    *,
    gemini_config_dir: Path | None = None,
) -> dict[str, Any]:
    """Return read-only status of Sidecar manifest, config.json entry, and workspace Stop hook."""
    gdir = Path(gemini_config_dir) if gemini_config_dir else (Path.home() / ".gemini" / "config")
    sidecar_json_path = gdir / "sidecars" / config.sidecar_id / "sidecar.json"
    global_cfg_path = gdir / "config.json"
    hooks_json_path = config.workspace_root / ".agents" / "hooks.json"

    sidecar_enabled = False
    sidecar_project_id = ""
    if global_cfg_path.is_file():
        try:
            gcfg = json.loads(global_cfg_path.read_text(encoding="utf-8"))
            entry = (gcfg.get("sidecars") or {}).get(config.sidecar_id) or {}
            sidecar_enabled = bool(entry.get("enabled"))
            sidecar_project_id = str(entry.get("projectId") or "")
        except (OSError, json.JSONDecodeError):
            pass

    hook_registered = False
    prompt_hook_registered = False
    if hooks_json_path.is_file():
        try:
            hcfg = json.loads(hooks_json_path.read_text(encoding="utf-8"))
            hook_registered = bool((hcfg.get(HOOK_NAME) or {}).get("enabled", False))
            prompt_hook_registered = bool((hcfg.get(PROMPT_HOOK_NAME) or {}).get("enabled", False))
        except (OSError, json.JSONDecodeError):
            pass

    return {
        "sidecar_manifest_exists": sidecar_json_path.is_file(),
        "sidecar_manifest_path": str(sidecar_json_path),
        "sidecar_enabled_in_config": sidecar_enabled,
        "sidecar_project_id": sidecar_project_id,
        "stop_hook_registered": hook_registered,
        "prompt_hook_registered": prompt_hook_registered,
        "stop_hook_path": str(hooks_json_path),
    }
