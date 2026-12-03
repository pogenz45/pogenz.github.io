from __future__ import annotations

from dataclasses import dataclass, field
import json
import os
from pathlib import Path
from typing import Any

BOT_DIR = Path(__file__).resolve().parent
REPO_ROOT = BOT_DIR.parent
DEFAULT_CONFIG_PATH = BOT_DIR / "config" / "channel.json"
DEFAULT_ENV_PATH = BOT_DIR / ".env"
DEFAULT_DATA_DIR = BOT_DIR / "data"

LOCKED_ACCOUNT_ID = "6b10d28be67d38a932c92614"
LOCKED_USERNAME = "@mit.family.vlog"
DEFAULT_ZERNIO_BASE_URL = "https://zernio.com/api/v1"

ALLOWED_PRIVACY_LEVELS = {
    "PUBLIC_TO_EVERYONE",
    "MUTUAL_FOLLOW_FRIENDS",
    "FOLLOWER_OF_CREATOR",
    "SELF_ONLY",
}


def load_dotenv_simple(env_path: Path) -> dict[str, str]:
    """Parse KEY=VALUE lines from a local .env file without third-party deps."""
    parsed: dict[str, str] = {}
    if not env_path.exists():
        return parsed
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        if key:
            parsed[key] = value
    return parsed


def _resolve_path(raw: str, root: Path) -> Path:
    p = Path(raw)
    return p if p.is_absolute() else (root / p)


@dataclass
class MitFamilyConfig:
    channel_key: str = "tiktok_mit_family"
    platform: str = "tiktok"
    provider: str = "zernio"
    username: str = LOCKED_USERNAME
    display_name: str = "Mít Family"
    account_id: str = LOCKED_ACCOUNT_ID
    profile_id: str = "6b10cef64f1d39ef45fdefcc"
    api_key_env: str = "ZERNIO_MIT_FAMILY_API_KEY"
    zernio_base_url: str = DEFAULT_ZERNIO_BASE_URL
    timezone: str = "Asia/Ho_Chi_Minh"
    daily_limit: int = 4
    min_gap_minutes: int = 120
    schedule_slots: list[str] = field(
        default_factory=lambda: ["07:30", "11:45", "18:15", "20:45"]
    )
    default_privacy: str = "PUBLIC_TO_EVERYONE"
    allow_comment: bool = True
    allow_duet: bool = True
    allow_stitch: bool = True
    is_aigc: bool = False
    video_cover_timestamp_ms: int = 500
    default_hashtags: list[str] = field(
        default_factory=lambda: [
            "#giadinhviet",
            "#doithuong",
            "#embe",
            "#haigiadinh",
            "#mitfamily",
        ]
    )
    inbox_dir: Path = field(default_factory=lambda: REPO_ROOT / "output" / "mit_family_videos" / "inbox")
    published_dir: Path = field(default_factory=lambda: REPO_ROOT / "output" / "mit_family_videos" / "published")
    logs_dir: Path = field(default_factory=lambda: REPO_ROOT / "output" / "mit_family_videos" / "logs")
    data_dir: Path = field(default_factory=lambda: DEFAULT_DATA_DIR)
    move_after_publish: bool = True
    env_path: Path = field(default_factory=lambda: DEFAULT_ENV_PATH)

    def resolve_api_key(self) -> str:
        """Read API key from process env first, then isolated mit_family_uploader_bot/.env."""
        env_val = os.getenv(self.api_key_env, "").strip()
        if env_val and not env_val.startswith("REPLACE_WITH_"):
            return env_val
        dotenv_map = load_dotenv_simple(self.env_path)
        file_val = dotenv_map.get(self.api_key_env, "").strip()
        if file_val and not file_val.startswith("REPLACE_WITH_"):
            return file_val
        return ""

    def ensure_directories(self) -> None:
        self.inbox_dir.mkdir(parents=True, exist_ok=True)
        self.published_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        self.data_dir.mkdir(parents=True, exist_ok=True)


def load_config(
    config_path: Path | None = None,
    env_path: Path | None = None,
    repo_root: Path | None = None,
) -> MitFamilyConfig:
    root = (repo_root or REPO_ROOT).resolve()
    cfg_file = config_path or DEFAULT_CONFIG_PATH
    if not cfg_file.exists():
        cfg_file = BOT_DIR / "config" / "channel.example.json"
    raw: dict[str, Any] = json.loads(cfg_file.read_text(encoding="utf-8"))

    target_env = env_path or DEFAULT_ENV_PATH
    dotenv_map = load_dotenv_simple(target_env)
    base_url = (
        os.getenv("ZERNIO_BASE_URL")
        or dotenv_map.get("ZERNIO_BASE_URL")
        or str(raw.get("zernio_base_url") or DEFAULT_ZERNIO_BASE_URL)
    ).rstrip("/")

    account_id = str(raw.get("account_id", LOCKED_ACCOUNT_ID)).strip()
    if account_id != LOCKED_ACCOUNT_ID:
        raise ValueError(
            f"Cách ly kênh: mit_family_uploader_bot khóa cứng account_id='{LOCKED_ACCOUNT_ID}' "
            f"(@mit.family.vlog), không chấp nhận '{account_id}'."
        )

    privacy = str(raw.get("default_privacy", "PUBLIC_TO_EVERYONE")).strip()
    if privacy not in ALLOWED_PRIVACY_LEVELS:
        raise ValueError(f"default_privacy không hợp lệ: {privacy}")

    data_dir = _resolve_path(str(raw.get("data_dir", "mit_family_uploader_bot/data")), root)

    return MitFamilyConfig(
        channel_key=str(raw.get("channel_key", "tiktok_mit_family")),
        platform="tiktok",
        provider="zernio",
        username=str(raw.get("username", LOCKED_USERNAME)),
        display_name=str(raw.get("display_name", "Mít Family")),
        account_id=account_id,
        profile_id=str(raw.get("profile_id", "6b10cef64f1d39ef45fdefcc")),
        api_key_env=str(raw.get("api_key_env", "ZERNIO_MIT_FAMILY_API_KEY")),
        zernio_base_url=base_url,
        timezone=str(raw.get("timezone", "Asia/Ho_Chi_Minh")),
        daily_limit=max(1, min(6, int(raw.get("daily_limit", 4)))),
        min_gap_minutes=max(0, int(raw.get("min_gap_minutes", 120))),
        schedule_slots=[str(x) for x in raw.get("schedule_slots", ["07:30", "11:45", "18:15", "20:45"])],
        default_privacy=privacy,
        allow_comment=bool(raw.get("allow_comment", True)),
        allow_duet=bool(raw.get("allow_duet", True)),
        allow_stitch=bool(raw.get("allow_stitch", True)),
        is_aigc=bool(raw.get("is_aigc", False)),
        video_cover_timestamp_ms=int(raw.get("video_cover_timestamp_ms", 500)),
        default_hashtags=[str(x) for x in raw.get("default_hashtags", [])],
        inbox_dir=_resolve_path(str(raw.get("inbox_dir", "output/mit_family_videos/inbox")), root),
        published_dir=_resolve_path(str(raw.get("published_dir", "output/mit_family_videos/published")), root),
        logs_dir=_resolve_path(str(raw.get("logs_dir", "output/mit_family_videos/logs")), root),
        data_dir=data_dir,
        move_after_publish=bool(raw.get("move_after_publish", True)),
        env_path=target_env,
    )
