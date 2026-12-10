"""Unit tests for telegram_bridge_bot (security whitelist, transcript reader, Stop hook, routing)."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock

from telegram_bridge_bot.agent_bridge import AgentBridge, ConversationSummary, infer_alias
from telegram_bridge_bot.bot_service import TelegramBridgeBot, deliver_conversation_reply
from telegram_bridge_bot.config import BridgeConfig, load_config
from telegram_bridge_bot.formatting import (
    format_inline_html,
    markdown_to_clean_plain,
    render_telegram_html_chunks,
)
from telegram_bridge_bot.hook_stop import process_stop_event
from telegram_bridge_bot.sidecar_setup import (
    HOOK_NAME,
    install_sidecar_and_hook,
    merge_global_config,
    merge_hooks_config,
)
from telegram_bridge_bot.state import StateStore
from telegram_bridge_bot.telegram_api import split_telegram_message
from telegram_bridge_bot.transcript_reader import (
    extract_latest_reply,
    extract_recent_turns,
    extract_user_request_text,
)


def _make_config(tmp: Path, *, token: str = "123456:TEST_TOKEN_ABC", allowed: set[int] | None = None) -> BridgeConfig:
    return BridgeConfig(
        bot_token=token,
        allowed_user_ids=frozenset({5109801583} if allowed is None else allowed),
        project_id="ec033578-3dc3-4ecf-aa37-b1e16ed40b5f",
        app_data_dir=tmp / "app_data",
        workspace_root=tmp / "ws",
        data_dir=tmp / "data",
        inbox_dir=tmp / "inbox",
        env_path=tmp / ".env",
    )


class TestTelegramBridge(unittest.TestCase):
    def test_whitelist_strictness(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            cfg = _make_config(Path(td), allowed={5109801583})
            self.assertTrue(cfg.is_user_allowed(5109801583))
            self.assertFalse(cfg.is_user_allowed(9999999999))
            self.assertFalse(cfg.is_user_allowed(None))

            empty_cfg = _make_config(Path(td), allowed=set())
            self.assertFalse(empty_cfg.is_user_allowed(5109801583))

    def test_dotenv_loading(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            env_p = Path(td) / ".env"
            env_p.write_text(
                'TELEGRAM_BOT_TOKEN="99999:SECRET_TEST"\n'
                "TELEGRAM_ALLOWED_USER_IDS=5109801583, 12345\n"
                "NOTIFY_ALL_CONVERSATIONS=true\n",
                encoding="utf-8",
            )
            cfg = load_config(env_p)
            self.assertTrue(cfg.has_token)
            self.assertEqual(cfg.allowed_user_ids, frozenset({5109801583, 12345}))
            self.assertTrue(cfg.notify_all_default)
            self.assertNotIn("SECRET_TEST", cfg.masked_token())

    def test_split_telegram_message_preserves_content(self) -> None:
        long_text = "\n\n".join(f"Đoạn {i}: " + ("nội dung kiểm thử " * 30) for i in range(15))
        chunks = split_telegram_message(long_text, max_len=1000)
        self.assertGreater(len(chunks), 3)
        for c in chunks:
            self.assertLessEqual(len(c), 1000)
        self.assertIn("Đoạn 0:", chunks[0])
        self.assertIn("Đoạn 14:", chunks[-1])

    def test_transcript_reader_prefers_final_response(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tr = Path(td) / "transcript_full.jsonl"
            steps = [
                {
                    "step_index": 10,
                    "source": "USER_EXPLICIT",
                    "type": "USER_INPUT",
                    "status": "DONE",
                    "content": "<USER_REQUEST>\nKiểm tra trạng thái giúp tôi\n</USER_REQUEST>\n<ADDITIONAL_METADATA>...</ADDITIONAL_METADATA>",
                },
                {
                    "step_index": 11,
                    "source": "MODEL",
                    "type": "PLANNER_RESPONSE",
                    "status": "DONE",
                    "content": "Đang chạy kiểm tra...",
                    "tool_calls": [{"name": "run_command"}],
                },
                {
                    "step_index": 12,
                    "source": "MODEL",
                    "type": "PLANNER_RESPONSE",
                    "status": "DONE",
                    "content": "Hoàn tất kiểm tra: mọi kênh đều OK!",
                },
            ]
            tr.write_text("\n".join(json.dumps(s, ensure_ascii=False) for s in steps) + "\n", encoding="utf-8")

            self.assertEqual(extract_user_request_text(steps[0]["content"]), "Kiểm tra trạng thái giúp tôi")
            reply = extract_latest_reply(tr, after_step_index=10, require_final=True)
            self.assertIsNotNone(reply)
            self.assertEqual(reply["step_index"], 12)
            self.assertIn("mọi kênh đều OK", reply["content"])

            # Nothing newer after step 12
            self.assertIsNone(extract_latest_reply(tr, after_step_index=12, require_final=True))

            turns = extract_recent_turns(tr, limit=3)
            self.assertEqual(len(turns), 2)
            self.assertEqual(turns[0]["role"], "user")
            self.assertEqual(turns[1]["role"], "assistant")

    def test_stop_hook_dedup_and_notify_scope(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            cfg = _make_config(tmp)
            store = StateStore(cfg.state_path)
            tg = MagicMock()

            cid = "dfafe634-5843-41f7-8c25-9369824adc73"
            logs_dir = cfg.app_data_dir / "brain" / cid / ".system_generated" / "logs"
            logs_dir.mkdir(parents=True, exist_ok=True)
            tr_full = logs_dir / "transcript_full.jsonl"
            tr_full.write_text(
                json.dumps(
                    {
                        "step_index": 5,
                        "source": "MODEL",
                        "type": "PLANNER_RESPONSE",
                        "status": "DONE",
                        "content": "Đã render xong tập Stickman 60 FPS!",
                    },
                    ensure_ascii=False,
                )
                + "\n",
                encoding="utf-8",
            )

            # Unwatched conversation with notify_all=False -> must NOT spam Telegram
            res0 = process_stop_event(
                {"conversationId": cid, "transcriptPath": str(logs_dir / "transcript.jsonl"), "fullyIdle": True},
                config=cfg,
                store=store,
                tg=tg,
            )
            self.assertFalse(res0["sent"])
            tg.send_message.assert_not_called()

            # Mark conversation watched -> Stop hook delivers ONCE
            store.update(
                lambda st: st["watched_conversations"].__setitem__(
                    cid,
                    {
                        "chat_id": 5109801583,
                        "title": "Bot_stickman_video_studio",
                        "last_sent_step_index": 3,
                        "awaiting_reply": True,
                    },
                )
            )
            res1 = process_stop_event(
                {"conversationId": cid, "transcriptPath": str(logs_dir / "transcript.jsonl"), "fullyIdle": True},
                config=cfg,
                store=store,
                tg=tg,
            )
            self.assertTrue(res1["sent"])
            self.assertEqual(tg.send_markdown.call_count, 1)
            sent_chat, sent_md = tg.send_markdown.call_args[0]
            self.assertEqual(sent_chat, 5109801583)
            self.assertIn("Đã render xong tập Stickman 60 FPS!", sent_md)

            # Second Stop/watcher call for same step_index -> deduped (0 extra messages!)
            res2 = deliver_conversation_reply(cfg, store, tg, cid, require_final=False, mark_idle=True)
            self.assertFalse(res2)
            self.assertEqual(tg.send_markdown.call_count, 1)

    def test_bot_routing_and_unauthorized_block(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            cfg = _make_config(tmp)
            store = StateStore(cfg.state_path)
            tg = MagicMock()
            bridge = AgentBridge(cfg, store)
            bridge.find_agentapi = MagicMock(return_value="C:/bin/agentapi.exe")
            bridge.send_message = MagicMock(return_value={"ok": True, "method": "agentapi"})
            bridge.create_conversation = MagicMock(
                return_value={"ok": True, "method": "agentapi", "conversation_id": "11111111-2222-3333-4444-555555555555"}
            )

            stickman_id = "dfafe634-5843-41f7-8c25-9369824adc73"
            bridge.register_known_conversation(
                stickman_id,
                "Bot_stickman_video_studio",
                run_state="RUN_STATE_IDLE",
                tags=["roster:bot_stickman_video_studio"],
            )
            self.assertEqual(infer_alias("Bot_stickman_video_studio"), "stickman")

            bot = TelegramBridgeBot(cfg, store=store, tg=tg, bridge=bridge)

            # Unauthorized user is completely blocked
            bot.handle_update(
                {"message": {"from": {"id": 111111}, "chat": {"id": 111111}, "text": "/bots"}}
            )
            tg.send_message.assert_not_called()
            bridge.send_message.assert_not_called()

            # Authorized user switches via alias
            bot.handle_update(
                {"message": {"from": {"id": 5109801583}, "chat": {"id": 5109801583}, "text": "/switch stickman"}}
            )
            self.assertEqual(
                store.load()["active_conversation_by_chat"]["5109801583"],
                stickman_id,
            )

            # Authorized user sends normal message -> forwarded to agentapi send-message
            bot.handle_update(
                {"message": {"from": {"id": 5109801583}, "chat": {"id": 5109801583}, "text": "Kiểm tra slot hôm nay"}}
            )
            bridge.send_message.assert_called_once_with(stickman_id, "Kiểm tra slot hôm nay")

            # Authorized user creates new conversation
            bot.handle_update(
                {"message": {"from": {"id": 5109801583}, "chat": {"id": 5109801583}, "text": "/new Lên ý tưởng 3 video"}}
            )
            bridge.create_conversation.assert_called_once_with("Lên ý tưởng 3 video")

    def test_additive_sidecar_and_hooks_install(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            cfg = _make_config(tmp)
            gdir = tmp / "gemini_config"
            gdir.mkdir(parents=True, exist_ok=True)
            (gdir / "config.json").write_text(
                json.dumps(
                    {
                        "plugins": {"swarm": {"enabled": True}},
                        "sidecars": {"swarm/swarm_board": {"projectId": "keep-me"}},
                        "userSettings": {"enableTerminalSandbox": False},
                    }
                ),
                encoding="utf-8",
            )
            res = install_sidecar_and_hook(cfg, gemini_config_dir=gdir, dry_run=False)
            self.assertTrue(Path(res["sidecar_json"]).is_file())
            self.assertTrue(Path(res["hooks_json"]).is_file())
            self.assertTrue((gdir / "config.json.bak").is_file())

            merged = json.loads((gdir / "config.json").read_text(encoding="utf-8"))
            self.assertEqual(merged["sidecars"]["swarm/swarm_board"]["projectId"], "keep-me")
            self.assertTrue(merged["sidecars"]["telegram_bridge"]["enabled"])
            self.assertEqual(merged["sidecars"]["telegram_bridge"]["projectId"], cfg.project_id)
            self.assertEqual(merged["plugins"]["swarm"]["enabled"], True)

            hooks = json.loads(Path(res["hooks_json"]).read_text(encoding="utf-8"))
            self.assertTrue(hooks[HOOK_NAME]["enabled"])
            self.assertIn("Stop", hooks[HOOK_NAME])

            # Ensure merge preserves pre-existing hooks too
            merged_hooks = merge_hooks_config({"other-hook": {"enabled": True}}, cfg.workspace_root)
            self.assertIn("other-hook", merged_hooks)
            self.assertIn(HOOK_NAME, merged_hooks)

            merged_cfg = merge_global_config({"sidecars": {"a": {"enabled": True}}}, "b", "pid-1")
            self.assertIn("a", merged_cfg["sidecars"])
            self.assertIn("b", merged_cfg["sidecars"])

    def test_agentapi_ipv4_and_direct_exe(self) -> None:
        import os
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            fake_exe = tmp / "language_server.exe"
            fake_exe.write_bytes(b"stub")
            cfg = _make_config(tmp)
            bridge = AgentBridge(cfg, StateStore(cfg.state_path))
            with patch.dict(
                os.environ,
                {
                    "ANTIGRAVITY_AGENTAPI_EXE": str(fake_exe),
                    "ANTIGRAVITY_LS_ADDRESS": "localhost:28041",
                },
            ):
                cmd = bridge._build_agentapi_cmd(["send-message", "--as-user", "--", "cid-1", "Xin chào"])
                self.assertEqual(cmd, [str(fake_exe), "agentapi", "send-message", "--as-user", "--", "cid-1", "Xin chào"])
                env = bridge._build_agentapi_env()
                self.assertEqual(env["ANTIGRAVITY_LS_ADDRESS"], "127.0.0.1:28041")
                self.assertIsNotNone(bridge._parse_agentapi_json('{"response": {}, "error": "boom"}'))

    def test_markdown_to_telegram_html_rendering(self) -> None:
        md = (
            "### **1. Tổng quan `AI_video_tiktok`**\n\n"
            "Xem [bot_service.py](file:///d:/Project/AI_video_tiktok/telegram_bridge_bot/bot_service.py#L10-L20) "
            "và [Trang chủ](https://antigravity.google) với `x < y & z > 0`.\n\n"
            "> [!TIP]\n"
            "> Dùng `Win + L` kèm **Sleep = Never**.\n\n"
            "| Kênh | Trạng thái | Tần suất |\n"
            "| :--- | :---: | :--- |\n"
            "| `@gialap.game` | **OK** | 2 bài/ngày |\n"
            "| `@stickman.what_if` | **OK** | 4 bài/ngày |\n\n"
            "```python\n"
            "if a < b and c > 0:\n"
            "    print('OK')\n"
            "```\n"
            "- [x] Hoàn tất format\n"
            "- Mục thường với `snake_case_var`\n"
        )
        chunks = render_telegram_html_chunks(md, header_html="🤖 <b>Bot Demo</b>")
        self.assertEqual(len(chunks), 1)
        out = chunks[0]
        # Clean heading without nested <b><b>
        self.assertIn("<b>▸ 1. Tổng quan <code>AI_video_tiktok</code></b>", out)
        self.assertNotIn("<b><b>", out)
        self.assertNotIn("<code><code>", out)
        # Local file:/// URLs converted to clean filename pill (no ugly file:/// path)
        self.assertIn("<code>bot_service.py</code>", out)
        self.assertNotIn("file:///", out)
        # Real HTTP link preserved
        self.assertIn('<a href="https://antigravity.google">Trang chủ</a>', out)
        # Escaped HTML entities inside inline code and fenced code
        self.assertIn("<code>x &lt; y &amp; z &gt; 0</code>", out)
        self.assertIn('<pre><code class="language-python">if a &lt; b and c &gt; 0:', out)
        # Alert blockquote + mobile-friendly table card + checkbox
        self.assertIn("<blockquote>💡 <b>Mẹo</b>", out)
        self.assertIn("<b>▸ <code>@gialap.game</code></b>", out)
        self.assertIn("☑️ Hoàn tất format", out)
        # snake_case_var untouched
        self.assertIn("<code>snake_case_var</code>", out)

        # Inline bold link with backticks never produces nested <code><code>
        inline = format_inline_html("Xem [`README.md`](file:///d:/README.md)")
        self.assertEqual(inline, "Xem <code>README.md</code>")

        # Multi-chunk HTML splitting keeps every chunk <= max_len with balanced tags
        big_md = "\n\n".join(f"### Mục {i}\n\n" + ("Nội dung **rất dài** cần chia đoạn sạch. " * 25) for i in range(10))
        big_chunks = render_telegram_html_chunks(big_md, max_len=1200)
        self.assertGreater(len(big_chunks), 3)
        for ch in big_chunks:
            self.assertLessEqual(len(ch), 1200)
            self.assertEqual(ch.count("<b>"), ch.count("</b>"))

        # Clean plain fallback strips ugly file:/// and **
        plain = markdown_to_clean_plain("Xem **[a.py](file:///d:/a.py)**")
        self.assertEqual(plain, "Xem a.py")


if __name__ == "__main__":
    unittest.main()
