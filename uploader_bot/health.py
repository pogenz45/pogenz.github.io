from __future__ import annotations

from typing import Any

from uploader_bot.config import ensure_publisher_on_path
from uploader_bot.schemas import ChannelHealth

ensure_publisher_on_path()

from src.adapters.tiktok_zernio import ZernioTikTokAdapter  # noqa: E402
from src.adapters.youtube_official import YouTubeOfficialAdapter  # noqa: E402
from src.config import AppSettings  # noqa: E402
from src.models import ChannelConfig, Platform, Provider  # noqa: E402


def check_channel_health(
    channel: ChannelConfig,
    settings: AppSettings,
    *,
    zernio_accounts_cache: list[dict[str, Any]] | None = None,
    zernio_error: str | None = None,
) -> ChannelHealth:
    """Kiểm tra trạng thái sẵn sàng thực tế của 1 kênh đích (YouTube hoặc TikTok)."""
    if not channel.enabled:
        return ChannelHealth(
            channel_key=channel.key,
            platform=channel.platform.value,
            provider=channel.provider.value,
            display_name=channel.display_name,
            enabled=False,
            ready=False,
            status_code="DISABLED",
            detail="Kênh đang tắt (enabled=false trong channels.json).",
        )

    if channel.platform == Platform.YOUTUBE and channel.provider == Provider.YOUTUBE_OFFICIAL:
        return _check_youtube(channel, settings)

    if channel.platform == Platform.TIKTOK and channel.provider == Provider.ZERNIO:
        return _check_zernio_tiktok(
            channel,
            settings,
            accounts_cache=zernio_accounts_cache,
            cache_error=zernio_error,
        )

    if channel.platform == Platform.TIKTOK and channel.provider == Provider.UPLOAD_POST:
        return _check_upload_post_tiktok(channel, settings)

    return ChannelHealth(
        channel_key=channel.key,
        platform=channel.platform.value,
        provider=channel.provider.value,
        display_name=channel.display_name,
        enabled=True,
        ready=False,
        status_code="UNSUPPORTED_PROVIDER",
        detail=f"Không hỗ trợ provider '{channel.provider.value}'.",
    )


def _check_youtube(channel: ChannelConfig, settings: AppSettings) -> ChannelHealth:
    adapter = YouTubeOfficialAdapter(settings)
    token_path = settings.youtube_token_file
    if channel.youtube_token_file:
        from pathlib import Path

        p = Path(channel.youtube_token_file)
        token_path = p if p.is_absolute() else (settings.base_dir / p)

    if not token_path.exists():
        return ChannelHealth(
            channel_key=channel.key,
            platform=channel.platform.value,
            provider=channel.provider.value,
            display_name=channel.display_name,
            enabled=True,
            ready=False,
            status_code="MISSING_TOKEN",
            detail=f"Chưa có OAuth token tại {token_path}. Hãy chạy `python -m src.cli auth-youtube` trong publisher/.",
        )

    try:
        svc = adapter._get_service(token_path)
        resp = svc.channels().list(part="snippet,statistics", mine=True).execute()
        items = resp.get("items", [])
        if not items:
            return ChannelHealth(
                channel_key=channel.key,
                platform=channel.platform.value,
                provider=channel.provider.value,
                display_name=channel.display_name,
                enabled=True,
                ready=False,
                status_code="NO_CHANNEL_YET",
                detail=(
                    "Token Google OAuth sống nhưng tài khoản này chưa tạo kênh YouTube "
                    "(hoặc chọn nhầm tài khoản gốc thay vì Brand Account). "
                    "Mở youtube.com bấm Tạo kênh hoặc chạy lại `auth-youtube`."
                ),
            )
        ch_item = items[0]
        sn = ch_item.get("snippet", {})
        st = ch_item.get("statistics", {})
        return ChannelHealth(
            channel_key=channel.key,
            platform=channel.platform.value,
            provider=channel.provider.value,
            display_name=channel.display_name,
            enabled=True,
            ready=True,
            status_code="OK",
            detail=f"Kết nối kênh '{sn.get('title')}' ({sn.get('customUrl') or ch_item.get('id')}) thành công.",
            account_info={
                "channel_id": ch_item.get("id"),
                "title": sn.get("title"),
                "handle": sn.get("customUrl"),
                "subscribers": st.get("subscriberCount"),
                "videos": st.get("videoCount"),
            },
        )
    except Exception as exc:
        return ChannelHealth(
            channel_key=channel.key,
            platform=channel.platform.value,
            provider=channel.provider.value,
            display_name=channel.display_name,
            enabled=True,
            ready=False,
            status_code="AUTH_ERROR",
            detail=f"Lỗi xác thực YouTube API: {exc}",
        )


def _check_zernio_tiktok(
    channel: ChannelConfig,
    settings: AppSettings,
    *,
    accounts_cache: list[dict[str, Any]] | None = None,
    cache_error: str | None = None,
) -> ChannelHealth:
    if not settings.zernio_api_key or settings.zernio_api_key.startswith("your_"):
        return ChannelHealth(
            channel_key=channel.key,
            platform=channel.platform.value,
            provider=channel.provider.value,
            display_name=channel.display_name,
            enabled=True,
            ready=False,
            status_code="MISSING_API_KEY",
            detail="Thiếu `ZERNIO_API_KEY` trong `publisher/.env`.",
        )

    if not channel.account_id or channel.account_id.startswith("REPLACE_WITH_"):
        return ChannelHealth(
            channel_key=channel.key,
            platform=channel.platform.value,
            provider=channel.provider.value,
            display_name=channel.display_name,
            enabled=True,
            ready=False,
            status_code="MISSING_ACCOUNT_ID",
            detail="Chưa điền `account_id` Zernio trong `publisher/config/channels.json`.",
        )

    if cache_error:
        return ChannelHealth(
            channel_key=channel.key,
            platform=channel.platform.value,
            provider=channel.provider.value,
            display_name=channel.display_name,
            enabled=True,
            ready=False,
            status_code="API_ERROR",
            detail=f"Không gọi được Zernio API: {cache_error}",
        )

    accounts = accounts_cache
    if accounts is None:
        try:
            accounts = ZernioTikTokAdapter(settings).list_accounts()
        except Exception as exc:
            return ChannelHealth(
                channel_key=channel.key,
                platform=channel.platform.value,
                provider=channel.provider.value,
                display_name=channel.display_name,
                enabled=True,
                ready=False,
                status_code="API_ERROR",
                detail=f"Không gọi được Zernio API: {exc}",
            )

    matched = None
    for acc in accounts:
        aid = str(acc.get("_id") or acc.get("id") or "")
        if aid == channel.account_id:
            matched = acc
            break

    if not matched:
        return ChannelHealth(
            channel_key=channel.key,
            platform=channel.platform.value,
            provider=channel.provider.value,
            display_name=channel.display_name,
            enabled=True,
            ready=False,
            status_code="ACCOUNT_NOT_FOUND",
            detail=f"Không tìm thấy account_id '{channel.account_id}' trên Zernio dashboard.",
        )

    is_active = bool(matched.get("isActive", True))
    username = matched.get("username") or matched.get("displayName") or matched.get("name") or ""
    if not is_active:
        return ChannelHealth(
            channel_key=channel.key,
            platform=channel.platform.value,
            provider=channel.provider.value,
            display_name=channel.display_name,
            enabled=True,
            ready=False,
            status_code="ACCOUNT_INACTIVE",
            detail=f"Tài khoản TikTok @{username} trên Zernio đang inactive — cần reconnect OAuth.",
            account_info={"account_id": channel.account_id, "username": username, "isActive": False},
        )

    return ChannelHealth(
        channel_key=channel.key,
        platform=channel.platform.value,
        provider=channel.provider.value,
        display_name=channel.display_name,
        enabled=True,
        ready=True,
        status_code="OK",
        detail=f"Kết nối TikTok @{username} qua Zernio sẵn sàng (active=True).",
        account_info={"account_id": channel.account_id, "username": username, "isActive": True},
    )


def _check_upload_post_tiktok(channel: ChannelConfig, settings: AppSettings) -> ChannelHealth:
    if not settings.upload_post_api_key or settings.upload_post_api_key.startswith("your_"):
        return ChannelHealth(
            channel_key=channel.key,
            platform=channel.platform.value,
            provider=channel.provider.value,
            display_name=channel.display_name,
            enabled=True,
            ready=False,
            status_code="MISSING_API_KEY",
            detail="Thiếu `UPLOAD_POST_API_KEY` trong `publisher/.env`.",
        )
    if not channel.upload_post_user:
        return ChannelHealth(
            channel_key=channel.key,
            platform=channel.platform.value,
            provider=channel.provider.value,
            display_name=channel.display_name,
            enabled=True,
            ready=False,
            status_code="MISSING_PROFILE",
            detail="Thiếu `upload_post_user` trong `publisher/config/channels.json`.",
        )
    return ChannelHealth(
        channel_key=channel.key,
        platform=channel.platform.value,
        provider=channel.provider.value,
        display_name=channel.display_name,
        enabled=True,
        ready=True,
        status_code="OK",
        detail=f"Đã cấu hình Upload-Post profile '{channel.upload_post_user}'.",
        account_info={"upload_post_user": channel.upload_post_user},
    )


def check_all_channels(
    channels: list[ChannelConfig],
    settings: AppSettings,
) -> list[ChannelHealth]:
    """Kiểm tra toàn bộ kênh cấu hình (tối ưu gọi Zernio /accounts chỉ 1 lần)."""
    has_enabled_zernio = any(
        ch.enabled and ch.provider == Provider.ZERNIO for ch in channels
    )
    zernio_accounts: list[dict[str, Any]] | None = None
    zernio_err: str | None = None
    if has_enabled_zernio and settings.zernio_api_key and not settings.zernio_api_key.startswith("your_"):
        try:
            zernio_accounts = ZernioTikTokAdapter(settings).list_accounts()
        except Exception as exc:
            zernio_err = str(exc)

    return [
        check_channel_health(
            ch,
            settings,
            zernio_accounts_cache=zernio_accounts,
            zernio_error=zernio_err,
        )
        for ch in channels
    ]
