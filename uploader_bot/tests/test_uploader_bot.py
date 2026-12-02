from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

from uploader_bot.bot import execute_upload_batch
from uploader_bot.config import ensure_publisher_on_path
from uploader_bot.queue_manager import UploadStateStore, scan_upload_queue
from uploader_bot.scheduler import SmartSchedulePlanner
from uploader_bot.schemas import ChannelHealth, QueueItemStatus

ensure_publisher_on_path()

from src.adapters.base import BasePublisherAdapter  # noqa: E402
from src.config import AppSettings  # noqa: E402
from src.db import JobDatabase  # noqa: E402
from src.models import (  # noqa: E402
    ChannelConfig,
    JobStatus,
    Platform,
    Provider,
    PublishResult,
    ResolvedTargetPayload,
)
from src.orchestrator import HybridOrchestrator  # noqa: E402


def _make_settings(tmp_path: Path) -> AppSettings:
    return AppSettings(
        base_dir=tmp_path,
        default_timezone="Asia/Ho_Chi_Minh",
        channels_config_path=tmp_path / "channels.json",
        database_path=tmp_path / "data" / "publisher.db",
        youtube_client_secrets_file=tmp_path / ".secrets" / "client_secret.json",
        youtube_token_file=tmp_path / ".secrets" / "token.json",
        zernio_api_key="test_key",
        zernio_base_url="https://zernio.com/api/v1",
        upload_post_api_key="test_up_key",
        upload_post_base_url="https://api.upload-post.com",
    )


def _sample_channels(*, enable_tiktok2: bool = False) -> list[ChannelConfig]:
    return [
        ChannelConfig(
            key="yt_main",
            platform=Platform.YOUTUBE,
            provider=Provider.YOUTUBE_OFFICIAL,
            display_name="YouTube Main",
            enabled=True,
            defaults={"privacy_status": "public"},
        ),
        ChannelConfig(
            key="tiktok_1",
            platform=Platform.TIKTOK,
            provider=Provider.ZERNIO,
            display_name="TikTok 1",
            enabled=True,
            account_id="acc_1",
            defaults={"privacy_level": "PUBLIC_TO_EVERYONE"},
        ),
        ChannelConfig(
            key="tiktok_2",
            platform=Platform.TIKTOK,
            provider=Provider.ZERNIO,
            display_name="TikTok 2",
            enabled=enable_tiktok2,
            account_id="acc_2",
            defaults={"privacy_level": "PUBLIC_TO_EVERYONE"},
        ),
    ]


def _create_video_bundle(
    root: Path,
    slug: str,
    *,
    video_bytes: bytes,
    rubric_score: int = 95,
    rubric_passed: bool = True,
    fatal_errors: list[str] | None = None,
    scheduled_at: str = "2026-11-27T14:00:00",
    target_channels: list[str] | None = None,
) -> Path:
    folder = root / slug
    folder.mkdir(parents=True, exist_ok=True)
    mp4 = folder / f"{slug}.mp4"
    mp4.write_bytes(video_bytes)

    manifest = {
        "video_path": str(mp4),
        "title": f"Title {slug} #shorts",
        "description": f"Desc {slug}",
        "caption": f"Caption {slug}",
        "hashtags": ["gialapandroid", "gamemobile"],
        "tags": ["shorts", "emulator"],
        "scheduled_at": scheduled_at,
        "timezone": "Asia/Ho_Chi_Minh",
        "is_ai_generated": True,
        "normalize_video": False,
        "target_channels": target_channels or ["yt_main", "tiktok_1"],
        "channel_overrides": {
            "tiktok_1": {"caption": f"TT1 {slug}", "scheduled_at": scheduled_at},
            "tiktok_2": {"caption": f"TT2 {slug}", "scheduled_at": scheduled_at},
        },
    }
    (folder / "publish_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")

    rubric = {
        "total_score": rubric_score,
        "passed": rubric_passed,
        "fatal_errors": fatal_errors or [],
    }
    (folder / "rubric.json").write_text(json.dumps(rubric, ensure_ascii=False), encoding="utf-8")
    return folder


class _DummyAdapter(BasePublisherAdapter):
    def __init__(self) -> None:
        self.published_payloads: list[ResolvedTargetPayload] = []

    def build_request_preview(self, payload: ResolvedTargetPayload) -> dict[str, Any]:
        return {
            "channel": payload.channel.key,
            "privacy": payload.privacy,
            "scheduled_at": payload.scheduled_at.isoformat() if payload.scheduled_at else None,
        }

    def publish(self, payload: ResolvedTargetPayload, idempotency_key: str) -> PublishResult:
        self.published_payloads.append(payload)
        return PublishResult(
            channel_key=payload.channel.key,
            platform=payload.channel.platform,
            provider=payload.channel.provider,
            status=JobStatus.SUCCESS,
            idempotency_key=idempotency_key,
            remote_post_id=f"id_{payload.channel.key}_{len(self.published_payloads)}",
            remote_url=f"https://example.com/{payload.channel.key}/{len(self.published_payloads)}",
            scheduled_for=payload.scheduled_at.isoformat() if payload.scheduled_at else None,
            message="OK",
        )


def test_qa_gate_blocks_low_rubric_and_fatal_errors(tmp_path: Path) -> None:
    watch = tmp_path / "output"
    _create_video_bundle(watch, "good_vid", video_bytes=b"good_bytes", rubric_score=92, rubric_passed=True)
    _create_video_bundle(watch, "low_rubric", video_bytes=b"bad_bytes", rubric_score=72, rubric_passed=False)
    _create_video_bundle(
        watch,
        "fatal_vid",
        video_bytes=b"fatal_bytes",
        rubric_score=85,
        rubric_passed=False,
        fatal_errors=["No hook 0-3s"],
    )

    store = UploadStateStore(tmp_path / "state.json", tmp_path / "history.jsonl")
    items = scan_upload_queue(watch, _sample_channels(), state_store=store, probe_media=False)
    by_slug = {it.slug: it for it in items}

    assert by_slug["good_vid"].status == QueueItemStatus.READY
    assert by_slug["low_rubric"].status == QueueItemStatus.BLOCKED_QA
    assert by_slug["fatal_vid"].status == QueueItemStatus.BLOCKED_QA


def test_smart_scheduler_avoids_past_collision_and_delays_tiktok2() -> None:
    # Hiện tại 15:00 -> giờ manifest 13:00 đã quá khứ, 2 video cùng trùng sẽ được giãn ra 18:30 và 20:30
    planner = SmartSchedulePlanner(
        now_dt=datetime(2026, 11, 27, 15, 0, 0),
        golden_slots=("11:30", "18:30", "20:30"),
        min_gap_minutes=120,
        tiktok2_delay_minutes=90,
    )

    plan1 = planner.allocate_for_video(
        channels=["yt_main", "tiktok_1", "tiktok_2"],
        mode="manifest",
        manifest_scheduled_at="2026-11-27T13:00:00",
    )
    assert plan1["yt_main"][0].strftime("%Y-%m-%d %H:%M") == "2026-11-27 18:30"
    assert plan1["tiktok_1"][0].strftime("%Y-%m-%d %H:%M") == "2026-11-27 18:30"
    # tiktok_2 phải trễ đúng +90 phút sau tiktok_1 (18:30 -> 20:00)
    assert plan1["tiktok_2"][0].strftime("%Y-%m-%d %H:%M") == "2026-11-27 20:00"

    # Video thứ 2 nếu cũng truyền giờ 18:30 bị trùng -> tự nhảy sang 20:30
    plan2 = planner.allocate_for_video(
        channels=["yt_main", "tiktok_1"],
        mode="manifest",
        manifest_scheduled_at="2026-11-27T18:30:00",
    )
    assert plan2["yt_main"][0].strftime("%Y-%m-%d %H:%M") == "2026-11-27 20:30"
    assert plan2["tiktok_1"][0].strftime("%Y-%m-%d %H:%M") == "2026-11-27 20:30"


def test_live_batch_skips_unready_youtube_publishes_tiktok_and_prevents_duplicates(
    tmp_path: Path, monkeypatch
) -> None:
    watch = tmp_path / "output"
    _create_video_bundle(watch, "peanuts_v1", video_bytes=b"video_payload_1", rubric_score=97)

    settings = _make_settings(tmp_path)
    channels = _sample_channels()
    db = JobDatabase(settings.database_path)
    store = UploadStateStore(tmp_path / "state.json", tmp_path / "history.jsonl")

    yt_adapter = _DummyAdapter()
    tt_adapter = _DummyAdapter()
    orch = HybridOrchestrator(
        settings,
        channels,
        db,
        adapters={
            Provider.YOUTUBE_OFFICIAL: yt_adapter,
            Provider.ZERNIO: tt_adapter,
        },
        sleep_fn=lambda _s: None,
    )

    # Giả lập yt_main chưa có kênh (NO_CHANNEL_YET), tiktok_1 OK
    monkeypatch.setattr(
        "uploader_bot.bot.check_all_channels",
        lambda _chs, _s: [
            ChannelHealth(
                channel_key="yt_main",
                platform="youtube",
                provider="youtube_official",
                display_name="YT",
                enabled=True,
                ready=False,
                status_code="NO_CHANNEL_YET",
                detail="Chưa tạo kênh",
            ),
            ChannelHealth(
                channel_key="tiktok_1",
                platform="tiktok",
                provider="zernio",
                display_name="TT1",
                enabled=True,
                ready=True,
                status_code="OK",
                detail="OK",
            ),
        ],
    )

    reports = execute_upload_batch(
        watch_dir=watch,
        settings=settings,
        channels=channels,
        state_store=store,
        db=db,
        orchestrator=orch,
        schedule_mode="smart",
        privacy_override="private",
        skip_unready_channels=True,
        live=True,
        probe_media=False,
        now_dt=datetime(2026, 11, 27, 11, 0, 0),
    )

    assert len(reports) == 1
    assert "yt_main" in reports[0]["skipped_channels"]
    assert len(tt_adapter.published_payloads) == 1
    assert tt_adapter.published_payloads[0].privacy == "SELF_ONLY"
    assert len(yt_adapter.published_payloads) == 0

    # Sau đó quét lại queue -> trạng thái phải là PARTIAL (đã đăng tiktok_1, còn thiếu yt_main)
    q_after = scan_upload_queue(watch, channels, state_store=store, publisher_db=db, probe_media=False)
    assert q_after[0].status == QueueItemStatus.PARTIAL
    assert q_after[0].published_channels == ["tiktok_1"]
    assert q_after[0].pending_channels == ["yt_main"]

    # Khi yt_main đã sẵn sàng -> chạy lại batch chỉ đăng nốt yt_main, KHÔNG đăng trùng tiktok_1 dù giờ hẹn đã thay đổi!
    monkeypatch.setattr(
        "uploader_bot.bot.check_all_channels",
        lambda _chs, _s: [
            ChannelHealth(
                channel_key="yt_main",
                platform="youtube",
                provider="youtube_official",
                display_name="YT",
                enabled=True,
                ready=True,
                status_code="OK",
                detail="OK",
            ),
            ChannelHealth(
                channel_key="tiktok_1",
                platform="tiktok",
                provider="zernio",
                display_name="TT1",
                enabled=True,
                ready=True,
                status_code="OK",
                detail="OK",
            ),
        ],
    )

    reports2 = execute_upload_batch(
        watch_dir=watch,
        settings=settings,
        channels=channels,
        state_store=store,
        db=db,
        orchestrator=orch,
        schedule_mode="now",
        privacy_override="private",
        live=True,
        probe_media=False,
        now_dt=datetime(2026, 11, 27, 16, 0, 0),
    )
    assert len(reports2) == 1
    assert len(yt_adapter.published_payloads) == 1
    assert yt_adapter.published_payloads[0].privacy == "private"
    assert len(tt_adapter.published_payloads) == 1  # Không đăng trùng tiktok_1!

    q_final = scan_upload_queue(watch, channels, state_store=store, publisher_db=db, probe_media=False)
    assert q_final[0].status == QueueItemStatus.PUBLISHED


def test_smart_scheduler_respects_cross_run_reserved_slots(tmp_path: Path) -> None:
    """Giả lập lượt chạy trước đã hẹn 18:30 -> lượt chạy mới phải tự đẩy sang 20:30 thay vì trùng 18:30."""
    state_file = tmp_path / "state.json"
    state_file.write_text(
        json.dumps(
            {
                "published_by_sha": {
                    "sha_prev": {
                        "yt_main": {
                            "status": "SUCCESS",
                            "scheduled_for": "2026-11-27T11:30:00Z",  # = 18:30+07:00
                        },
                        "tiktok_1": {
                            "status": "SUCCESS",
                            "scheduled_for": "2026-11-27T18:30:00",
                        },
                    }
                },
                "published_by_slug": {},
            }
        ),
        encoding="utf-8",
    )
    store = UploadStateStore(state_file, tmp_path / "history.jsonl")
    reserved = store.get_reserved_slots("Asia/Ho_Chi_Minh")
    planner = SmartSchedulePlanner(
        timezone_name="Asia/Ho_Chi_Minh",
        now_dt=datetime(2026, 11, 27, 14, 0, 0),
        golden_slots=("11:30", "18:30", "20:30"),
        min_gap_minutes=120,
        existing_reservations=reserved,
    )
    plan = planner.allocate_for_video(channels=["yt_main", "tiktok_1"], mode="smart")
    assert plan["yt_main"][0].strftime("%Y-%m-%d %H:%M") == "2026-11-27 20:30"
    assert plan["tiktok_1"][0].strftime("%Y-%m-%d %H:%M") == "2026-11-27 20:30"


def test_health_check_isolates_multiple_zernio_api_keys(tmp_path: Path, monkeypatch) -> None:
    from uploader_bot.health import check_all_channels

    monkeypatch.setenv("ZERNIO_API_KEY_2", "key_two_live")
    monkeypatch.delenv("ZERNIO_API_KEY_3", raising=False)
    settings = _make_settings(tmp_path)

    channels = [
        ChannelConfig(
            key="tiktok_1",
            platform=Platform.TIKTOK,
            provider=Provider.ZERNIO,
            account_id="acc_k1_a",
        ),
        ChannelConfig(
            key="tiktok_2",
            platform=Platform.TIKTOK,
            provider=Provider.ZERNIO,
            account_id="acc_k1_b",
        ),
        ChannelConfig(
            key="tiktok_3",
            platform=Platform.TIKTOK,
            provider=Provider.ZERNIO,
            api_key_env="ZERNIO_API_KEY_2",
            account_id="acc_k2_a",
        ),
        ChannelConfig(
            key="tiktok_4",
            platform=Platform.TIKTOK,
            provider=Provider.ZERNIO,
            api_key_env="ZERNIO_API_KEY_3",
            account_id="acc_k3_a",
        ),
    ]

    called_envs: list[str] = []

    def fake_list_accounts(self, *, channel=None, api_key=None, api_key_env=None):
        env_name = api_key_env or (channel.api_key_env if channel else None) or "ZERNIO_API_KEY"
        called_envs.append(env_name)
        if env_name == "ZERNIO_API_KEY":
            return [
                {"_id": "acc_k1_a", "username": "kenh1", "isActive": True},
                {"_id": "acc_k1_b", "username": "kenh2", "isActive": True},
            ]
        if env_name == "ZERNIO_API_KEY_2":
            return [{"_id": "acc_k2_a", "username": "kenh3", "isActive": True}]
        raise RuntimeError("unexpected key")

    monkeypatch.setattr("uploader_bot.health.ZernioTikTokAdapter.list_accounts", fake_list_accounts)

    healths = check_all_channels(channels, settings)
    by_key = {h.channel_key: h for h in healths}

    # Mỗi API key hợp lệ chỉ gọi list_accounts đúng 1 lần
    assert called_envs == ["ZERNIO_API_KEY", "ZERNIO_API_KEY_2"]
    assert by_key["tiktok_1"].ready is True
    assert by_key["tiktok_1"].account_info["api_key_env"] == "ZERNIO_API_KEY"
    assert by_key["tiktok_2"].ready is True
    assert by_key["tiktok_3"].ready is True
    assert by_key["tiktok_3"].account_info["api_key_env"] == "ZERNIO_API_KEY_2"
    assert by_key["tiktok_4"].ready is False
    assert by_key["tiktok_4"].status_code == "MISSING_API_KEY"
    assert "ZERNIO_API_KEY_3" in by_key["tiktok_4"].detail
