"""Configuration loader for telegram_bridge_bot (pure stdlib, strict whitelist)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
DEFAULT_WORKSPACE_ROOT = PACKAGE_DIR.parent
DEFAULT_ENV_PATH = PACKAGE_DIR / ".env"
DEFAULT_PROJECT_ID = "ec033578-3dc3-4ecf-aa37-b1e16ed40b5f"


def parse_dotenv_file(path: Path) -> dict[str, str]:
    """Parse a simple KEY=VALUE .env file safely without external dependencies."""
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for raw_line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
            val = val[1:-1]
        if key:
            values[key] = val
    return values


def _parse_int_set(raw: str) -> frozenset[int]:
    ids: set[int] = set()
    for part in raw.replace(";", ",").split(","):
        token = part.strip()
        if not token:
            continue
        try:
            ids.add(int(token))
        except ValueError:
            continue
    return frozenset(ids)


def _parse_bool(raw: str, default: bool = False) -> bool:
    val = raw.strip().lower()
    if val in ("1", "true", "yes", "on"):
        return True
    if val in ("0", "false", "no", "off"):
        return False
    return default


@dataclass(frozen=True)
class BridgeConfig:
    bot_token: str
    allowed_user_ids: frozenset[int]
    project_id: str
    app_data_dir: Path
    workspace_root: Path
    data_dir: Path
    inbox_dir: Path
    env_path: Path
    sidecar_id: str = "telegram_bridge"
    poll_timeout_seconds: int = 25
    response_poll_interval: float = 2.0
    response_timeout_seconds: int = 900
    notify_all_default: bool = False

    def is_user_allowed(self, user_id: int | None) -> bool:
        """Strictly authorize only explicitly whitelisted Telegram user IDs."""
        if user_id is None or not self.allowed_user_ids:
            return False
        return int(user_id) in self.allowed_user_ids

    @property
    def has_token(self) -> bool:
        tok = self.bot_token.strip()
        return bool(tok) and ":" in tok and not tok.startswith("YOUR_")

    def masked_token(self) -> str:
        tok = self.bot_token.strip()
        if not tok:
            return "<missing>"
        if len(tok) <= 12:
            return "***"
        return f"{tok[:6]}...{tok[-4:]}"

    @property
    def state_path(self) -> Path:
        return self.data_dir / "bridge_state.json"

    @property
    def sidecar_events_dir(self) -> Path:
        return self.app_data_dir / "sidecar_data" / self.sidecar_id / "events"


def load_config(env_path: Path | None = None) -> BridgeConfig:
    """Load BridgeConfig from .env with environment variable overrides."""
    resolved_env = Path(env_path) if env_path else DEFAULT_ENV_PATH
    file_vals = parse_dotenv_file(resolved_env)

    def get_val(key: str, default: str = "") -> str:
        env_v = os.environ.get(key)
        if env_v is not None and env_v.strip() != "":
            return env_v.strip()
        return file_vals.get(key, default).strip()

    bot_token = get_val("TELEGRAM_BOT_TOKEN", "")
    allowed_ids = _parse_int_set(get_val("TELEGRAM_ALLOWED_USER_IDS", ""))
    project_id = get_val("ANTIGRAVITY_PROJECT_ID", DEFAULT_PROJECT_ID) or DEFAULT_PROJECT_ID

    raw_app_data = get_val("ANTIGRAVITY_APP_DATA_DIR", "")
    app_data_dir = Path(raw_app_data) if raw_app_data else (Path.home() / ".gemini" / "antigravity")

    raw_ws = get_val("WORKSPACE_ROOT", "")
    workspace_root = Path(raw_ws) if raw_ws else DEFAULT_WORKSPACE_ROOT

    raw_data = get_val("TELEGRAM_BRIDGE_DATA_DIR", "")
    data_dir = Path(raw_data) if raw_data else (PACKAGE_DIR / "data")

    raw_inbox = get_val("TELEGRAM_BRIDGE_INBOX_DIR", "")
    inbox_dir = Path(raw_inbox) if raw_inbox else (PACKAGE_DIR / "inbox")

    sidecar_id = get_val("ANTIGRAVITY_SIDECAR_ID", "telegram_bridge") or "telegram_bridge"

    def get_int(key: str, default: int) -> int:
        try:
            return int(get_val(key, str(default)))
        except ValueError:
            return default

    def get_float(key: str, default: float) -> float:
        try:
            return float(get_val(key, str(default)))
        except ValueError:
            return default

    return BridgeConfig(
        bot_token=bot_token,
        allowed_user_ids=allowed_ids,
        project_id=project_id,
        app_data_dir=app_data_dir,
        workspace_root=workspace_root,
        data_dir=data_dir,
        inbox_dir=inbox_dir,
        env_path=resolved_env,
        sidecar_id=sidecar_id,
        poll_timeout_seconds=max(5, get_int("POLL_TIMEOUT_SECONDS", 25)),
        response_poll_interval=max(0.5, get_float("RESPONSE_POLL_INTERVAL", 2.0)),
        response_timeout_seconds=max(30, get_int("RESPONSE_TIMEOUT_SECONDS", 900)),
        notify_all_default=_parse_bool(get_val("NOTIFY_ALL_CONVERSATIONS", "false"), False),
    )
