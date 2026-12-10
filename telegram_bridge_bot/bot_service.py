"""Main Telegram Long-Polling bot service and reply delivery engine."""

from __future__ import annotations

import html
import logging
import signal
import threading
import time
from pathlib import Path
from typing import Any

from .agent_bridge import AgentBridge, ConversationSummary
from .config import BridgeConfig
from .state import StateStore
from .telegram_api import TelegramAPIError, TelegramClient
from .transcript_reader import (
    extract_latest_reply,
    extract_recent_turns,
    get_latest_step_index,
    resolve_best_transcript,
)

LOG = logging.getLogger("telegram_bridge_bot")

TELEGRAM_COMMANDS = [
    {"command": "bots", "description": "Chọn nhanh các Bot Conversation trong dự án"},
    {"command": "list", "description": "Danh sách các cuộc hội thoại gần đây"},
    {"command": "switch", "description": "Chuyển hội thoại (/switch stickman hoặc số thứ tự)"},
    {"command": "new", "description": "Tạo cuộc hội thoại mới (/new <nội dung>)"},
    {"command": "last", "description": "Đọc lại câu trả lời mới nhất của hội thoại hiện tại"},
    {"command": "history", "description": "Xem 3 lượt hỏi-đáp gần nhất"},
    {"command": "status", "description": "Kiểm tra trạng thái kết nối & hội thoại đang chọn"},
    {"command": "notify", "description": "Bật/tắt nhận thông báo mọi hội thoại (/notify on|off)"},
    {"command": "help", "description": "Hướng dẫn các lệnh điều khiển"},
]


def deliver_conversation_reply(
    config: BridgeConfig,
    store: StateStore,
    tg: TelegramClient,
    conversation_id: str,
    *,
    hint_transcript_path: str | Path | None = None,
    require_final: bool = True,
    mark_idle: bool = False,
    termination_reason: str = "",
    error_text: str = "",
) -> bool:
    """Atomically read and deliver any unsent assistant reply to Telegram (dedup-safe)."""
    transcript_path = resolve_best_transcript(
        config.app_data_dir,
        conversation_id,
        hint_transcript_path=hint_transcript_path,
    )

    delivery_plan: dict[str, Any] | None = None

    def _inspect_and_claim(state: dict[str, Any]) -> dict[str, Any] | None:
        watched_map = state.setdefault("watched_conversations", {})
        watched = watched_map.get(conversation_id)
        notify_all = bool(state.get("notify_all"))
        known = (state.get("known_conversations") or {}).get(conversation_id) or {}
        title = str((watched or {}).get("title") or known.get("title") or f"Chat {conversation_id[:8]}")

        if mark_idle and conversation_id in (state.get("known_conversations") or {}):
            state["known_conversations"][conversation_id]["run_state"] = "RUN_STATE_IDLE"

        if not watched and not notify_all:
            return None

        chat_id = (watched or {}).get("chat_id") or state.get("primary_chat_id")
        if not chat_id and config.allowed_user_ids:
            chat_id = sorted(config.allowed_user_ids)[0]
        if not chat_id:
            return None

        last_sent = int((watched or {}).get("last_sent_step_index", -1))
        reply = extract_latest_reply(
            transcript_path,
            after_step_index=last_sent,
            require_final=require_final,
        )

        if reply is None:
            if mark_idle and watched and watched.get("awaiting_reply"):
                watched["awaiting_reply"] = False
                if error_text or termination_reason in ("ERROR", "USER_CANCELED"):
                    return {
                        "chat_id": int(chat_id),
                        "title": title,
                        "text": f"⚠️ [{title}] kết thúc ({termination_reason or 'IDLE'}): {error_text or 'Không có nội dung mới.'}",
                    }
            return None

        step_index = int(reply["step_index"])
        entry = watched or {
            "chat_id": int(chat_id),
            "title": title,
            "last_sent_step_index": -1,
            "awaiting_reply": False,
        }
        entry["last_sent_step_index"] = step_index
        entry["title"] = title
        if mark_idle or not reply.get("has_tool_calls"):
            entry["awaiting_reply"] = False
        watched_map[conversation_id] = entry

        return {
            "chat_id": int(chat_id),
            "title": title,
            "markdown": reply["content"],
            "header_html": f"🤖 <b>{html.escape(title, quote=False)}</b>",
            "step_index": step_index,
        }

    delivery_plan = store.update(_inspect_and_claim)
    if not delivery_plan:
        return False

    try:
        if "markdown" in delivery_plan:
            tg.send_markdown(
                delivery_plan["chat_id"],
                delivery_plan["markdown"],
                header_html=delivery_plan.get("header_html", ""),
            )
        else:
            tg.send_message(delivery_plan["chat_id"], delivery_plan["text"])
        return True
    except TelegramAPIError as exc:
        LOG.warning("Failed to send Telegram reply for %s: %s", conversation_id[:8], exc)
        return False


class TelegramBridgeBot:
    """Telegram bot controlling local Antigravity conversations."""

    def __init__(
        self,
        config: BridgeConfig,
        store: StateStore | None = None,
        tg: TelegramClient | None = None,
        bridge: AgentBridge | None = None,
    ) -> None:
        self.config = config
        self.store = store or StateStore(config.state_path, notify_all_default=config.notify_all_default)
        self.tg = tg or TelegramClient(config.bot_token)
        self.bridge = bridge or AgentBridge(config, self.store)
        self._stop_event = threading.Event()
        self._last_typing_sent: dict[str, float] = {}

    def stop(self) -> None:
        self._stop_event.set()

    def _get_active_conversation_id(self, chat_id: int) -> str | None:
        state = self.store.load()
        return (state.get("active_conversation_by_chat") or {}).get(str(chat_id))

    def _set_active_conversation(self, chat_id: int, conv: ConversationSummary) -> None:
        tr = resolve_best_transcript(self.config.app_data_dir, conv.id)
        latest_idx = get_latest_step_index(tr)

        def _mut(state: dict[str, Any]) -> None:
            state["primary_chat_id"] = int(chat_id)
            state.setdefault("active_conversation_by_chat", {})[str(chat_id)] = conv.id
            watched = state.setdefault("watched_conversations", {})
            existing = watched.get(conv.id) or {}
            watched[conv.id] = {
                "chat_id": int(chat_id),
                "title": conv.title,
                "last_sent_step_index": max(int(existing.get("last_sent_step_index", -1)), latest_idx),
                "awaiting_reply": bool(existing.get("awaiting_reply", False)),
                "pending_since": existing.get("pending_since", 0.0),
            }
            state.setdefault("known_conversations", {})[conv.id] = conv.to_dict()

        self.store.update(_mut)

    def _mark_awaiting_reply(self, chat_id: int, conv_id: str, title: str, prompt: str) -> None:
        tr = resolve_best_transcript(self.config.app_data_dir, conv_id)
        latest_idx = get_latest_step_index(tr)
        now = time.time()

        def _mut(state: dict[str, Any]) -> None:
            state["primary_chat_id"] = int(chat_id)
            state.setdefault("active_conversation_by_chat", {})[str(chat_id)] = conv_id
            watched = state.setdefault("watched_conversations", {})
            existing = watched.get(conv_id) or {}
            watched[conv_id] = {
                "chat_id": int(chat_id),
                "title": title,
                "last_sent_step_index": max(int(existing.get("last_sent_step_index", -1)), latest_idx),
                "awaiting_reply": True,
                "pending_since": now,
                "last_user_prompt": prompt[:300],
            }

        self.store.update(_mut)

    def _build_conversation_keyboard(
        self,
        conversations: list[ConversationSummary],
        active_id: str | None,
    ) -> dict[str, Any]:
        rows: list[list[dict[str, str]]] = []
        for c in conversations[:14]:
            marker = "✅ " if c.id == active_id else ""
            label = c.alias or c.title
            if c.alias and c.title:
                short_title = c.title.split("—")[0].strip()
                label = f"{c.alias} ({short_title[:24]})"
            else:
                label = c.title[:34]
            rows.append([{"text": f"{marker}{label}", "callback_data": f"sw:{c.short_id}"}])
        rows.append(
            [
                {"text": "🔄 Làm mới", "callback_data": "cmd:list"},
                {"text": "📥 Đọc tin mới nhất", "callback_data": "cmd:last"},
            ]
        )
        return {"inline_keyboard": rows}

    def _format_help(self, chat_id: int) -> str:
        active_id = self._get_active_conversation_id(chat_id)
        convs = self.bridge.list_conversations(refresh_service=False)
        active = next((c for c in convs if c.id == active_id), None)
        active_line = f"{active.title} ({active.short_id})" if active else "Chưa chọn — hãy bấm /bots hoặc /list"
        agentapi_ok = "✅ Sẵn sàng (Sidecar)" if self.bridge.find_agentapi() else "⚠️ Chưa chạy qua Sidecar"
        return (
            "🎛️ Antigravity Telegram Bridge — AI_video_tiktok\n\n"
            f"• Hội thoại đang chọn: {active_line}\n"
            f"• Kết nối agentapi: {agentapi_ok}\n\n"
            "Các lệnh chính:\n"
            "• /bots — Chọn nhanh các Bot Conversation trong dự án\n"
            "• /list — Xem 15 cuộc hội thoại gần nhất\n"
            "• /switch <tên/số/ID> — Chuyển hội thoại (VD: /switch stickman)\n"
            "• /new <nội dung> — Mở cuộc hội thoại mới\n"
            "• /last — Lấy câu trả lời mới nhất của hội thoại đang chọn\n"
            "• /history [N] — Xem N lượt hỏi-đáp gần nhất\n"
            "• /status — Xem trạng thái kết nối & hội thoại\n"
            "• /notify on|off — Bật/tắt tự đẩy kết quả mọi hội thoại\n\n"
            "💬 Sau khi chọn hội thoại, bạn chỉ cần nhắn tin hoặc gửi ảnh/file bình thường để chat trực tiếp với Agent!"
        )

    def handle_update(self, update: dict[str, Any]) -> None:
        """Process a single Telegram update with strict user whitelist enforcement."""
        if "callback_query" in update:
            self._handle_callback(update["callback_query"])
            return
        if "message" in update:
            self._handle_message(update["message"])

    def _handle_callback(self, cb: dict[str, Any]) -> None:
        user_id = (cb.get("from") or {}).get("id")
        cb_id = str(cb.get("id") or "")
        if not self.config.is_user_allowed(user_id):
            LOG.warning("Blocked unauthorized callback from user_id=%s", user_id)
            return
        msg = cb.get("message") or {}
        chat_id = (msg.get("chat") or {}).get("id")
        data = str(cb.get("data") or "")
        if not chat_id:
            return

        if data.startswith("sw:"):
            prefix = data[3:]
            convs = self.bridge.list_conversations()
            target = self.bridge.resolve_conversation(prefix, convs)
            if target:
                self._set_active_conversation(int(chat_id), target)
                self.tg.answer_callback_query(cb_id, f"Đã chuyển sang {target.title[:40]}")
                self.tg.send_message(
                    int(chat_id),
                    f"✅ Đang chat với: {target.title}\n"
                    f"• ID: {target.id}\n"
                    f"• Trạng thái: {self.bridge.get_conversation_state(target.id)}\n\n"
                    "Nhắn tin bình thường để gửi lệnh cho cuộc hội thoại này (hoặc gõ /last để xem câu trả lời mới nhất).",
                )
            else:
                self.tg.answer_callback_query(cb_id, "Không tìm thấy hội thoại.")
            return

        self.tg.answer_callback_query(cb_id)
        if data == "cmd:list":
            self._cmd_list(int(chat_id), bots_only=False)
        elif data == "cmd:bots":
            self._cmd_list(int(chat_id), bots_only=True)
        elif data == "cmd:last":
            self._cmd_last(int(chat_id))
        elif data == "cmd:status":
            self._cmd_status(int(chat_id))

    def _handle_message(self, msg: dict[str, Any]) -> None:
        user = msg.get("from") or {}
        user_id = user.get("id")
        chat = msg.get("chat") or {}
        chat_id = chat.get("id")
        if chat_id is None:
            return
        if not self.config.is_user_allowed(user_id):
            LOG.warning("Blocked unauthorized message from user_id=%s chat_id=%s", user_id, chat_id)
            return

        # Record primary chat ID for Stop hook notifications
        self.store.update(lambda st: st.__setitem__("primary_chat_id", int(chat_id)))

        text = str(msg.get("text") or "").strip()
        caption = str(msg.get("caption") or "").strip()

        # Attachment handling (photo or document)
        attachment_note = self._maybe_download_attachment(msg)
        if attachment_note:
            prompt = f"{caption}\n\n{attachment_note}".strip() if caption else attachment_note
            self._send_prompt_to_active(int(chat_id), prompt)
            return

        if not text:
            return

        if text.startswith("/"):
            self._route_command(int(chat_id), text)
        else:
            self._send_prompt_to_active(int(chat_id), text)

    def _maybe_download_attachment(self, msg: dict[str, Any]) -> str | None:
        stamp = time.strftime("%Y%m%d_%H%M%S")
        if msg.get("photo"):
            photos = msg["photo"]
            largest = photos[-1]
            fid = str(largest.get("file_id") or "")
            if fid:
                try:
                    saved = self.tg.download_file(fid, self.config.inbox_dir, f"{stamp}_photo.jpg")
                    return f"[Người dùng vừa gửi ảnh từ Telegram, đã lưu tại: {saved.as_posix()} — hãy dùng read_file để xem ảnh này.]"
                except Exception as exc:
                    return f"[Không tải được ảnh từ Telegram: {exc}]"
        if msg.get("document"):
            doc = msg["document"]
            fid = str(doc.get("file_id") or "")
            fname = str(doc.get("file_name") or "file.bin")
            if fid:
                try:
                    saved = self.tg.download_file(fid, self.config.inbox_dir, f"{stamp}_{fname}")
                    return f"[Người dùng vừa gửi tệp từ Telegram, đã lưu tại: {saved.as_posix()} — hãy dùng read_file để đọc tệp này.]"
                except Exception as exc:
                    return f"[Không tải được tệp từ Telegram: {exc}]"
        return None

    def _route_command(self, chat_id: int, text: str) -> None:
        parts = text.split(None, 1)
        cmd = parts[0].split("@", 1)[0].lower()
        arg = parts[1].strip() if len(parts) > 1 else ""

        if cmd in ("/start", "/help"):
            self.tg.send_message(chat_id, self._format_help(chat_id))
        elif cmd == "/bots":
            self._cmd_list(chat_id, bots_only=True)
        elif cmd == "/list":
            self._cmd_list(chat_id, bots_only=False)
        elif cmd == "/switch":
            self._cmd_switch(chat_id, arg)
        elif cmd == "/new":
            self._cmd_new(chat_id, arg)
        elif cmd in ("/status", "/current"):
            self._cmd_status(chat_id)
        elif cmd == "/last":
            self._cmd_last(chat_id)
        elif cmd == "/history":
            self._cmd_history(chat_id, arg)
        elif cmd == "/notify":
            self._cmd_notify(chat_id, arg)
        else:
            self.tg.send_message(chat_id, f"Lệnh `{cmd}` chưa được hỗ trợ. Gõ /help để xem danh sách lệnh.")

    def _cmd_list(self, chat_id: int, bots_only: bool = False) -> None:
        convs = self.bridge.list_conversations()
        if bots_only:
            filtered = [c for c in convs if c.is_bot]
            if filtered:
                convs = filtered
        if not convs:
            self.tg.send_message(
                chat_id,
                "Chưa có danh sách hội thoại nào trong bộ nhớ đệm.\n"
                "Dùng /new <nội dung> để tạo hội thoại mới hoặc chạy `cli.py sync-conversations` trong Antigravity.",
            )
            return

        active_id = self._get_active_conversation_id(chat_id)
        heading = "🤖 Danh sách Bot Conversations (bấm nút bên dưới để chọn):" if bots_only else "💬 Các cuộc hội thoại gần đây:"
        lines = [heading, ""]
        for i, c in enumerate(convs[:15], start=1):
            mark = "✅ " if c.id == active_id else ""
            alias_tag = f" [{c.alias}]" if c.alias else ""
            state_icon = "🟢" if "IDLE" in c.run_state else ("🟡" if "RUNNING" in c.run_state else "⚪")
            lines.append(f"{i}. {mark}{state_icon} {c.title[:55]}{alias_tag} ({c.short_id})")
        lines.append("\nHoặc gõ: /switch <số thứ tự | alias | 8 ký tự ID>")
        kb = self._build_conversation_keyboard(convs[:14], active_id)
        self.tg.send_message(chat_id, "\n".join(lines), reply_markup=kb)

    def _cmd_switch(self, chat_id: int, query: str) -> None:
        if not query:
            self._cmd_list(chat_id, bots_only=False)
            return
        convs = self.bridge.list_conversations()
        target = self.bridge.resolve_conversation(query, convs)
        if not target:
            self.tg.send_message(
                chat_id,
                f"Không tìm thấy cuộc hội thoại khớp `{query}`. Dùng /bots hoặc /list để xem danh sách.",
            )
            return
        self._set_active_conversation(chat_id, target)
        self.tg.send_message(
            chat_id,
            f"✅ Đã chuyển sang: {target.title}\n"
            f"• ID: {target.id}\n"
            f"• Trạng thái: {self.bridge.get_conversation_state(target.id)}",
        )

    def _cmd_new(self, chat_id: int, prompt: str) -> None:
        if not prompt:
            self.tg.send_message(chat_id, "Cú pháp: /new <nội dung prompt đầu tiên>")
            return
        self.tg.send_chat_action(chat_id, "typing")
        res = self.bridge.create_conversation(prompt)
        if not res.get("ok"):
            self.tg.send_message(chat_id, f"❌ Không tạo được hội thoại mới:\n{res.get('error')}")
            return
        cid = res.get("conversation_id")
        if cid:
            title = prompt[:55].strip() + ("..." if len(prompt) > 55 else "")
            self._mark_awaiting_reply(chat_id, cid, title, prompt)
            self.tg.send_message(
                chat_id,
                f"🆕 Đã tạo hội thoại mới & gửi yêu cầu!\n• ID: {cid}\n⏳ Đang chờ Agent trả lời...",
            )
        else:
            self.tg.send_message(
                chat_id,
                "🆕 Đã gửi yêu cầu tạo hội thoại mới tới Antigravity. "
                "Dùng /list sau vài giây để chọn hội thoại mới tạo.",
            )

    def _cmd_status(self, chat_id: int) -> None:
        state = self.store.load()
        active_id = (state.get("active_conversation_by_chat") or {}).get(str(chat_id))
        known = (state.get("known_conversations") or {}).get(active_id or "") or {}
        watched = (state.get("watched_conversations") or {}).get(active_id or "") or {}
        agentapi_path = self.bridge.find_agentapi()
        lines = [
            "📊 Trạng thái Antigravity Telegram Bridge",
            f"• Project ID: {self.config.project_id}",
            f"• agentapi CLI: {'✅ ' + agentapi_path if agentapi_path else '⚠️ Chưa thấy trên PATH'}",
            f"• ConversationService env: {'✅ Có' if self.bridge.has_conversation_service_env() else 'ℹ️ Dùng bộ đệm cục bộ'}",
            f"• Thông báo mọi hội thoại (/notify): {'BẬT' if state.get('notify_all') else 'TẮT'}",
            f"• Hội thoại đang chọn: {known.get('title') or active_id or 'Chưa chọn'}",
        ]
        if active_id:
            lines.append(f"• Active ID: {active_id}")
            lines.append(f"• Trạng thái chạy: {self.bridge.get_conversation_state(active_id)}")
            lines.append(f"• Đang chờ phản hồi: {'Có' if watched.get('awaiting_reply') else 'Không'}")
        self.tg.send_message(chat_id, "\n".join(lines))

    def _cmd_last(self, chat_id: int) -> None:
        active_id = self._get_active_conversation_id(chat_id)
        if not active_id:
            self.tg.send_message(chat_id, "Bạn chưa chọn hội thoại nào. Gõ /bots hoặc /list trước nhé.")
            return
        tr = resolve_best_transcript(self.config.app_data_dir, active_id)
        reply = extract_latest_reply(tr, after_step_index=-1, require_final=False)
        if not reply:
            self.tg.send_message(chat_id, f"Chưa tìm thấy câu trả lời nào trong transcript của {active_id[:8]}.")
            return
        known = (self.store.load().get("known_conversations") or {}).get(active_id) or {}
        title = str(known.get("title") or active_id[:8])
        self.tg.send_markdown(
            chat_id,
            reply["content"],
            header_html=f"📥 <b>{html.escape(title, quote=False)}</b> <i>(mới nhất)</i>",
        )

    def _cmd_history(self, chat_id: int, arg: str) -> None:
        active_id = self._get_active_conversation_id(chat_id)
        if not active_id:
            self.tg.send_message(chat_id, "Bạn chưa chọn hội thoại nào. Gõ /bots hoặc /list trước nhé.")
            return
        limit = 3
        if arg.isdigit():
            limit = max(1, min(10, int(arg)))
        tr = resolve_best_transcript(self.config.app_data_dir, active_id)
        turns = extract_recent_turns(tr, limit=limit)
        if not turns:
            self.tg.send_message(chat_id, "Chưa có lịch sử hội thoại để hiển thị.")
            return
        md_parts: list[str] = []
        for item in turns:
            prefix = "### 👤 Bạn" if item["role"] == "user" else "### 🤖 Agent"
            snippet = item["text"]
            if len(snippet) > 750:
                snippet = snippet[:750].rstrip() + "..."
            md_parts.append(f"{prefix}\n{snippet}")
        self.tg.send_markdown(
            chat_id,
            "\n\n---\n\n".join(md_parts),
            header_html=f"🕘 <b>{len(turns)} tin nhắn gần nhất</b> (<code>{active_id[:8]}</code>)",
        )

    def _cmd_notify(self, chat_id: int, arg: str) -> None:
        mode = arg.strip().lower()
        if mode in ("on", "1", "bat", "bật", "true"):
            self.store.update(lambda st: st.__setitem__("notify_all", True))
            self.tg.send_message(chat_id, "🔔 Đã BẬT tự đẩy thông báo Telegram cho mọi cuộc hội thoại trong dự án khi chạy xong.")
        elif mode in ("off", "0", "tat", "tắt", "false"):
            self.store.update(lambda st: st.__setitem__("notify_all", False))
            self.tg.send_message(chat_id, "🔕 Đã TẮT thông báo toàn cục (chỉ trả lời các hội thoại bạn nhắn từ Telegram).")
        else:
            cur = bool(self.store.load().get("notify_all"))
            self.tg.send_message(chat_id, f"Trạng thái /notify hiện tại: {'BẬT' if cur else 'TẮT'}.\nDùng `/notify on` hoặc `/notify off`.")

    def _send_prompt_to_active(self, chat_id: int, prompt: str) -> None:
        active_id = self._get_active_conversation_id(chat_id)
        if not active_id:
            self._cmd_list(chat_id, bots_only=True)
            self.tg.send_message(
                chat_id,
                "☝️ Hãy chọn một cuộc hội thoại ở trên (hoặc dùng /new <nội dung>) trước khi gửi tin nhắn nhé!",
            )
            return

        known = (self.store.load().get("known_conversations") or {}).get(active_id) or {}
        title = str(known.get("title") or active_id[:8])
        self._mark_awaiting_reply(chat_id, active_id, title, prompt)
        self.tg.send_chat_action(chat_id, "typing")

        res = self.bridge.send_message(active_id, prompt)
        if not res.get("ok"):
            def _clear_wait(st: dict[str, Any]) -> None:
                w = (st.get("watched_conversations") or {}).get(active_id)
                if w:
                    w["awaiting_reply"] = False
            self.store.update(_clear_wait)
            self.tg.send_message(chat_id, f"❌ Gửi tới [{title}] thất bại:\n{res.get('error')}")
            return

        self.tg.send_message(chat_id, f"⏳ Đã gửi tới [{title}]. Đang chờ Agent xử lý...")

    def _watcher_loop(self) -> None:
        """Background loop sending typing indicator and delivering replies if hook didn't."""
        while not self._stop_event.is_set():
            try:
                state = self.store.load()
                watched_map = state.get("watched_conversations") or {}
                now = time.time()
                for cid, info in list(watched_map.items()):
                    if not isinstance(info, dict) or not info.get("awaiting_reply"):
                        continue
                    chat_id = info.get("chat_id")
                    if not chat_id:
                        continue

                    delivered = deliver_conversation_reply(
                        self.config,
                        self.store,
                        self.tg,
                        cid,
                        require_final=True,
                        mark_idle=False,
                    )
                    if delivered:
                        continue

                    pending_since = float(info.get("pending_since") or now)
                    if now - pending_since > self.config.response_timeout_seconds:
                        title = str(info.get("title") or cid[:8])
                        def _expire(st: dict[str, Any], target_cid: str = cid) -> None:
                            w = (st.get("watched_conversations") or {}).get(target_cid)
                            if w:
                                w["awaiting_reply"] = False
                        self.store.update(_expire)
                        try:
                            self.tg.send_message(
                                int(chat_id),
                                f"⌛ [{title}] đang chạy lâu hơn {self.config.response_timeout_seconds}s. "
                                "Bạn có thể gõ /last bất cứ lúc nào để đọc kết quả mới nhất.",
                            )
                        except TelegramAPIError:
                            pass
                        continue

                    # Keep Telegram 'typing...' indicator alive every ~4.5s
                    if now - self._last_typing_sent.get(cid, 0.0) >= 4.5:
                        self.tg.send_chat_action(int(chat_id), "typing")
                        self._last_typing_sent[cid] = now
            except Exception as exc:
                LOG.warning("Watcher loop error: %s", exc)
            self._stop_event.wait(self.config.response_poll_interval)

    def run_forever(self) -> None:
        """Start background reply watcher and Telegram Long-Polling loop."""
        if not self.config.has_token:
            raise RuntimeError(
                f"Missing TELEGRAM_BOT_TOKEN in {self.config.env_path}. "
                "Add your @BotFather token first."
            )
        if not self.config.allowed_user_ids:
            raise RuntimeError(
                f"TELEGRAM_ALLOWED_USER_IDS is empty in {self.config.env_path}. "
                "Refusing to start without an explicit owner whitelist."
            )

        me = self.tg.get_me()
        LOG.info(
            "Connected to Telegram bot @%s (id=%s), whitelist=%s, agentapi=%s",
            me.get("username"),
            me.get("id"),
            sorted(self.config.allowed_user_ids),
            self.bridge.find_agentapi() or "<not on PATH>",
        )
        try:
            self.tg.set_my_commands(TELEGRAM_COMMANDS)
        except TelegramAPIError as exc:
            LOG.warning("Could not register Telegram command menu: %s", exc)

        # Refresh conversations if ConversationService is reachable
        self.bridge.sync_conversations_from_service()

        watcher = threading.Thread(target=self._watcher_loop, name="reply-watcher", daemon=True)
        watcher.start()

        def _handle_sig(signum: int, _frame: Any) -> None:
            LOG.info("Received signal %s, shutting down...", signum)
            self.stop()

        for sig in (signal.SIGINT, signal.SIGTERM):
            try:
                signal.signal(sig, _handle_sig)
            except (ValueError, OSError):
                pass

        backoff = 1.0
        while not self._stop_event.is_set():
            offset = int(self.store.load().get("telegram_update_offset") or 0)
            try:
                updates = self.tg.get_updates(offset=offset, timeout=self.config.poll_timeout_seconds)
                backoff = 1.0
            except TelegramAPIError as exc:
                LOG.warning("getUpdates error: %s (retrying in %.1fs)", exc, backoff)
                self._stop_event.wait(backoff)
                backoff = min(backoff * 2.0, 30.0)
                continue
            except Exception as exc:
                LOG.warning("Unexpected polling error: %s (retrying in %.1fs)", exc, backoff)
                self._stop_event.wait(backoff)
                backoff = min(backoff * 2.0, 30.0)
                continue

            for upd in updates:
                uid = int(upd.get("update_id") or 0)
                if uid >= offset:
                    next_offset = uid + 1
                    self.store.update(
                        lambda st, off=next_offset: st.__setitem__(
                            "telegram_update_offset",
                            max(int(st.get("telegram_update_offset") or 0), off),
                        )
                    )
                try:
                    self.handle_update(upd)
                except Exception as exc:
                    LOG.exception("Failed handling update %s: %s", uid, exc)

        watcher.join(timeout=3.0)
        LOG.info("TelegramBridgeBot stopped cleanly.")
