"""CLI entry point for telegram_bridge_bot (doctor, sync-conversations, install-sidecar, run)."""

from __future__ import annotations

import argparse
import json
import logging
import sys
import time
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from telegram_bridge_bot.agent_bridge import AgentBridge
from telegram_bridge_bot.bot_service import TelegramBridgeBot
from telegram_bridge_bot.config import BridgeConfig, load_config
from telegram_bridge_bot.hook_stop import process_stop_event
from telegram_bridge_bot.sidecar_setup import inspect_installation, install_sidecar_and_hook
from telegram_bridge_bot.state import StateStore
from telegram_bridge_bot.telegram_api import TelegramAPIError, TelegramClient
from telegram_bridge_bot.transcript_reader import extract_latest_reply, resolve_best_transcript


def _setup_logging(verbose: bool = False) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def cmd_doctor(args: argparse.Namespace) -> int:
    cfg = load_config(args.env)
    store = StateStore(cfg.state_path, notify_all_default=cfg.notify_all_default)
    bridge = AgentBridge(cfg, store)
    inst = inspect_installation(cfg)

    print("=== Antigravity Telegram Bridge Doctor ===")
    print(f"Env file            : {cfg.env_path} (exists={cfg.env_path.is_file()})")
    print(f"Bot token           : {cfg.masked_token()} (valid_format={cfg.has_token})")
    print(f"Allowed user IDs    : {sorted(cfg.allowed_user_ids)}")
    print(f"Project ID          : {cfg.project_id}")
    print(f"App data dir        : {cfg.app_data_dir} (exists={cfg.app_data_dir.is_dir()})")
    print(f"agentapi on PATH    : {bridge.find_agentapi() or '<not on PATH (normal outside Sidecar)>'}")
    print(f"ConversationService : {'AVAILABLE' if bridge.has_conversation_service_env() else 'not in env'}")
    print(f"Sidecar manifest    : {inst['sidecar_manifest_exists']} ({inst['sidecar_manifest_path']})")
    print(f"Sidecar enabled     : {inst['sidecar_enabled_in_config']} (projectId={inst['sidecar_project_id'] or '<unset>'})")
    print(f"Stop hook wired     : {inst['stop_hook_registered']} ({inst['stop_hook_path']})")
    print(f"PreToolUse hook     : {inst.get('prompt_hook_registered', False)} (ask_question|write_file|edit_file)")

    convs = bridge.list_conversations(refresh_service=False)
    print(f"Cached conversations: {len(convs)}")
    for c in convs[:8]:
        alias_s = f" [{c.alias}]" if c.alias else ""
        print(f"  - {c.short_id} | {c.title[:56]}{alias_s}")

    if cfg.has_token:
        try:
            me = TelegramClient(cfg.bot_token).get_me()
            print(f"Telegram API getMe  : OK (@{me.get('username')} / id={me.get('id')})")
        except TelegramAPIError as exc:
            print(f"Telegram API getMe  : FAIL ({exc})")
            return 2
    else:
        print("Telegram API getMe  : SKIPPED (paste TELEGRAM_BOT_TOKEN from @BotFather into telegram_bridge_bot/.env)")

    return 0


def cmd_sync_conversations(args: argparse.Namespace) -> int:
    cfg = load_config(args.env)
    store = StateStore(cfg.state_path, notify_all_default=cfg.notify_all_default)
    bridge = AgentBridge(cfg, store)
    synced = bridge.sync_conversations_from_service()
    if not synced:
        print("No conversations synced (ANTIGRAVITY_LS_ADDRESS / ANTIGRAVITY_CSRF_TOKEN not present or empty).")
        return 1
    print(f"Synced {len(synced)} conversations into {cfg.state_path}:")
    for c in synced:
        alias_s = f" [{c.alias}]" if c.alias else ""
        print(f"  - {c.id} | {c.title}{alias_s} | {c.run_state}")
    return 0


def cmd_install_sidecar(args: argparse.Namespace) -> int:
    cfg = load_config(args.env)
    res = install_sidecar_and_hook(cfg, dry_run=args.dry_run)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def cmd_test_send(args: argparse.Namespace) -> int:
    cfg = load_config(args.env)
    if not cfg.has_token:
        print(f"ERROR: TELEGRAM_BOT_TOKEN chưa được cấu hình trong {cfg.env_path}")
        return 1
    if not cfg.allowed_user_ids:
        print("ERROR: TELEGRAM_ALLOWED_USER_IDS đang trống.")
        return 1
    chat_id = args.chat_id or sorted(cfg.allowed_user_ids)[0]
    tg = TelegramClient(cfg.bot_token)
    if args.markdown:
        sent = tg.send_markdown(chat_id, args.text, header_html=args.header or "")
    else:
        sent = tg.send_message(chat_id, args.text)
    print(f"Sent {len(sent)} message(s) to chat_id={chat_id}.")
    return 0


def cmd_simulate_stop(args: argparse.Namespace) -> int:
    cfg = load_config(args.env)
    cid = args.conversation_id
    tr = resolve_best_transcript(cfg.app_data_dir, cid)
    if not tr:
        print(f"Transcript not found for conversation_id={cid}")
        return 1
    reply = extract_latest_reply(tr, after_step_index=-1, require_final=False)
    if not reply:
        print(f"No assistant reply found in {tr}")
        return 1
    print(f"Transcript: {tr}")
    print(f"Latest step_index: {reply['step_index']} | model={reply['model']} | chars={len(reply['content'])}")
    print("--- Preview (first 400 chars) ---")
    print(reply["content"][:400])
    if not args.dry_run:
        res = process_stop_event(
            {
                "conversationId": cid,
                "transcriptPath": str(tr),
                "fullyIdle": True,
                "terminationReason": "NO_TOOL_CALL",
            },
            config=cfg,
        )
        print("Stop dispatch result:", json.dumps(res, ensure_ascii=False))
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    _setup_logging(verbose=args.verbose)
    log = logging.getLogger("telegram_bridge_bot.cli")
    waited_logged = False

    while True:
        cfg: BridgeConfig = load_config(args.env)
        if cfg.has_token and cfg.allowed_user_ids:
            bot = TelegramBridgeBot(cfg)
            bot.run_forever()
            return 0
        if not args.wait_for_token:
            log.error(
                "Missing TELEGRAM_BOT_TOKEN or TELEGRAM_ALLOWED_USER_IDS in %s",
                cfg.env_path,
            )
            return 1
        if not waited_logged:
            log.info(
                "Standby mode: waiting for valid TELEGRAM_BOT_TOKEN in %s (checking every 10s)...",
                cfg.env_path,
            )
            waited_logged = True
        try:
            time.sleep(10.0)
        except KeyboardInterrupt:
            return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="telegram_bridge_bot",
        description="Isolated Telegram Bridge Bot for Google Antigravity conversations.",
    )
    parser.add_argument("--env", type=Path, default=None, help="Path to custom .env file")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("doctor", help="Check Telegram token, Sidecar, Stop hook, and conversations")
    sub.add_parser("sync-conversations", help="Sync project conversations from ConversationService")

    p_inst = sub.add_parser("install-sidecar", help="Install Antigravity Sidecar and workspace Stop hook")
    p_inst.add_argument("--dry-run", action="store_true", help="Print target paths without writing files")

    p_run = sub.add_parser("run", help="Start Telegram Long-Polling bot loop")
    p_run.add_argument("--wait-for-token", action="store_true", help="Standby until TELEGRAM_BOT_TOKEN is added to .env")
    p_run.add_argument("--verbose", action="store_true", help="Enable debug logging")

    p_send = sub.add_parser("test-send", help="Send a test Telegram message to whitelisted owner")
    p_send.add_argument("--text", default="✅ Antigravity Telegram Bridge kết nối thành công!", help="Message text")
    p_send.add_argument("--chat-id", type=int, default=None, help="Override target chat_id")
    p_send.add_argument("--markdown", action="store_true", help="Render text as Antigravity-style Telegram HTML")
    p_send.add_argument("--header", default="", help="Optional HTML header line when --markdown is used")

    p_sim = sub.add_parser("simulate-stop", help="Inspect/test Stop hook reply extraction for a conversation")
    p_sim.add_argument("--conversation-id", required=True, help="Antigravity conversation UUID")
    p_sim.add_argument("--dry-run", action="store_true", help="Preview reply only without sending to Telegram")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "doctor":
        return cmd_doctor(args)
    if args.command == "sync-conversations":
        return cmd_sync_conversations(args)
    if args.command == "install-sidecar":
        return cmd_install_sidecar(args)
    if args.command == "test-send":
        return cmd_test_send(args)
    if args.command == "simulate-stop":
        return cmd_simulate_stop(args)
    if args.command == "run":
        return cmd_run(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
