"""Cross-process atomic JSON state store for telegram_bridge_bot (Windows-safe)."""

from __future__ import annotations

import contextlib
import json
import os
import time
from pathlib import Path
from typing import Any, Callable, Iterator, TypeVar

T = TypeVar("T")


def default_state(notify_all: bool = False) -> dict[str, Any]:
    return {
        "schema_version": 1,
        "telegram_update_offset": 0,
        "notify_all": bool(notify_all),
        "primary_chat_id": None,
        "active_conversation_by_chat": {},
        "watched_conversations": {},
        "known_conversations": {},
    }


class StateStore:
    """Thread- and cross-process-safe JSON state store using exclusive lockfile."""

    def __init__(self, state_path: Path, notify_all_default: bool = False) -> None:
        self.state_path = Path(state_path)
        self.lock_path = self.state_path.with_suffix(".lock")
        self.notify_all_default = notify_all_default

    @contextlib.contextmanager
    def _file_lock(self, timeout: float = 10.0, stale_after: float = 15.0) -> Iterator[None]:
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        deadline = time.monotonic() + timeout
        fd: int | None = None
        while True:
            try:
                fd = os.open(str(self.lock_path), os.O_CREAT | os.O_EXCL | os.O_RDWR)
                os.write(fd, f"{os.getpid()}:{time.time():.3f}".encode("ascii", errors="ignore"))
                break
            except FileExistsError:
                try:
                    age = time.time() - self.lock_path.stat().st_mtime
                    if age > stale_after:
                        self.lock_path.unlink(missing_ok=True)
                        continue
                except OSError:
                    pass
                if time.monotonic() >= deadline:
                    raise TimeoutError(f"Could not acquire lock {self.lock_path} within {timeout}s")
                time.sleep(0.05)
        try:
            yield
        finally:
            if fd is not None:
                try:
                    os.close(fd)
                except OSError:
                    pass
            try:
                self.lock_path.unlink(missing_ok=True)
            except OSError:
                pass

    def _read_unlocked(self) -> dict[str, Any]:
        base = default_state(notify_all=self.notify_all_default)
        if not self.state_path.is_file():
            return base
        try:
            raw = json.loads(self.state_path.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                base.update(raw)
        except (OSError, json.JSONDecodeError):
            pass
        for key in ("active_conversation_by_chat", "watched_conversations", "known_conversations"):
            if not isinstance(base.get(key), dict):
                base[key] = {}
        return base

    def _write_unlocked(self, data: dict[str, Any]) -> None:
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.state_path.with_name(f"{self.state_path.name}.{os.getpid()}.tmp")
        payload = json.dumps(data, ensure_ascii=False, indent=2)
        tmp.write_text(payload, encoding="utf-8")
        os.replace(tmp, self.state_path)

    def load(self) -> dict[str, Any]:
        with self._file_lock():
            return self._read_unlocked()

    def update(self, mutator: Callable[[dict[str, Any]], T]) -> T:
        with self._file_lock():
            data = self._read_unlocked()
            result = mutator(data)
            self._write_unlocked(data)
            return result
