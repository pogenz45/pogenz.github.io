from __future__ import annotations

import json
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any

import httpx
import pytest

from src.adapters.base import PublishError
from src.adapters.tiktok_upload_post import UploadPostTikTokAdapter
from src.adapters.tiktok_zernio import ZernioTikTokAdapter
from src.adapters.youtube_official import YouTubeOfficialAdapter
from src.config import AppSettings
from src.db import JobDatabase
from src.media import normalize_video_for_shorts_and_tiktok, probe_video, validate_video_for_platforms
from src.models import (
    ChannelConfig,
    ChannelOverride,
    JobStatus,
    Platform,
    Provider,
    PublishRequest,
    PublishResult,
    ResolvedTargetPayload,
)
from src.orchestrator import HybridOrchestrator


def _make_settings(tmp_path: Path) -> AppSettings:
    return AppSettings(
        base_dir=tmp_path,
        default_timezone="Asia/Ho_Chi_Minh",
        channels_config_path=tmp_path / "channels.json",
        database_path=tmp_path / "data" / "publisher.db",
        youtube_client_secrets_file=tmp_path / ".secrets" / "client_secret.json",
        youtube_token_file=tmp_path / ".secrets" / "token.json",
        zernio_api_key="test_zernio_key",
        zernio_base_url="https://zernio.com/api/v1",
        upload_post_api_key="test_upload_post_key",
        upload_post_base_url="https://api.upload-post.com",
    )


def _sample_channels(tiktok_provider: Provider = Provider.ZERNIO) -> list[ChannelConfig]:
    return [
        ChannelConfig(
            key="yt_main",
            platform=Platform.YOUTUBE,
            provider=Provider.YOUTUBE_OFFICIAL,
            display_name="YouTube Main",
            defaults={"privacy_status": "public", "category_id": "22", "made_for_kids": False},
        ),
        ChannelConfig(
            key="tiktok_1",
            platform=Platform.TIKTOK,
            provider=tiktok_provider,
            display_name="TikTok 1",
            account_id="acc_tt_1",
            upload_post_user="profile_tt_1",
            defaults={"privacy_level": "PUBLIC_TO_EVERYONE", "allow_comment": True},
        ),
        ChannelConfig(
            key="tiktok_2",
            platform=Platform.TIKTOK,
            provider=tiktok_provider,
            display_name="TikTok 2",
            account_id="acc_tt_2",
            upload_post_user="profile_tt_2",
            defaults={"privacy_level": "PUBLIC_TO_EVERYONE", "allow_comment": True},
        ),
    ]


class _FakeYouTubeRequest:
    def __init__(self, response: dict[str, Any]) -> None:
        self._response = response
        self._done = False

    def next_chunk(self):
        self._done = True
        return None, self._response

    def execute(self):
        return self._response


class _FakeYouTubeService:
    def __init__(self) -> None:
        self.insert_bodies: list[dict[str, Any]] = []
        self.thumbnail_calls: list[str] = []

    def videos(self):
        outer = self

        class _VideosResource:
            def insert(self, part, body, media_body):
                outer.insert_bodies.append(body)
                return _FakeYouTubeRequest({"id": "yt_vid_123"})

            def list(self, part, id):
                return _FakeYouTubeRequest(
                    {"items": [{"id": id, "processingDetails": {"processingStatus": "succeeded"}}]}
                )

        return _VideosResource()

    def thumbnails(self):
        outer = self

        class _ThumbsResource:
            def set(self, videoId, media_body):
                outer.thumbnail_calls.append(videoId)
                return _FakeYouTubeRequest({"items": [{"default": {"url": "https://img"}}]})

        return _ThumbsResource()


def test_youtube_official_scheduling_and_thumbnail(tmp_path: Path) -> None:
    settings = _make_settings(tmp_path)
    video = tmp_path / "sample.mp4"
    video.write_bytes(b"fake_mp4_content")
    thumb = tmp_path / "thumb.jpg"
    thumb.write_bytes(b"fake_jpg_content")

    fake_service = _FakeYouTubeService()
    adapter = YouTubeOfficialAdapter(
        settings,
        service_factory=lambda _p: fake_service,
        sleep_fn=lambda _s: None,
    )
    ch = _sample_channels()[0]
    payload = ResolvedTargetPayload(
        channel=ch,
        video_path=video,
        title="Demo Shorts #shorts",
        description="Mô tả test",
        caption="Demo Shorts #shorts",
        tags=["shorts", "ai"],
        thumbnail_path=thumb,
        scheduled_at=datetime(2026, 12, 1, 19, 0, 0),
        timezone="Asia/Ho_Chi_Minh",
        privacy="public",
        is_ai_generated=True,
        extra=ch.defaults,
    )

    res = adapter.publish(payload, "idem_yt_1")
    assert res.status == JobStatus.SUCCESS
    assert res.remote_post_id == "yt_vid_123"
    assert res.remote_url == "https://www.youtube.com/watch?v=yt_vid_123"

    sent_body = fake_service.insert_bodies[0]
    # Khi hẹn giờ publishAt, privacyStatus BẮT BUỘC phải là 'private' và publishAt là UTC (19:00+07 -> 12:00Z)
    assert sent_body["status"]["privacyStatus"] == "private"
    assert sent_body["status"]["publishAt"] == "2026-12-01T12:00:00Z"
    assert sent_body["status"]["containsSyntheticMedia"] is True
    assert fake_service.thumbnail_calls == ["yt_vid_123"]


def test_youtube_channel_custom_token_and_client_secrets_resolution(tmp_path: Path) -> None:
    settings = _make_settings(tmp_path)
    video = tmp_path / "stickman.mp4"
    video.write_bytes(b"fake_mp4")

    yt_main = _sample_channels()[0]
    yt_stickman = ChannelConfig(
        key="yt_stickman",
        platform=Platform.YOUTUBE,
        provider=Provider.YOUTUBE_OFFICIAL,
        display_name="YouTube Stickman",
        youtube_client_secrets_file=".secrets/youtube_client_secret_stickman.json",
        youtube_token_file=".secrets/youtube_token_stickman.json",
        defaults={"privacy_status": "public", "category_id": "24", "made_for_kids": False},
    )

    seen_token_paths: list[Path] = []
    fake_service = _FakeYouTubeService()

    def factory(token_path: Path) -> Any:
        seen_token_paths.append(token_path)
        return fake_service

    adapter = YouTubeOfficialAdapter(settings, service_factory=factory, sleep_fn=lambda _s: None)
    p_main = ResolvedTargetPayload(
        channel=yt_main,
        video_path=video,
        title="Main",
        description="Main",
        caption="Main",
        privacy="public",
        extra=yt_main.defaults,
    )
    p_stick = ResolvedTargetPayload(
        channel=yt_stickman,
        video_path=video,
        title="Stickman #shorts",
        description="Stickman",
        caption="Stickman",
        privacy="public",
        is_ai_generated=True,
        extra=yt_stickman.defaults,
    )

    prev_main = adapter.build_request_preview(p_main)
    prev_stick = adapter.build_request_preview(p_stick)
    assert Path(prev_main["token_file"]) == settings.youtube_token_file
    assert Path(prev_main["client_secrets_file"]) == settings.youtube_client_secrets_file
    assert Path(prev_stick["token_file"]) == tmp_path / ".secrets" / "youtube_token_stickman.json"
    assert (
        Path(prev_stick["client_secrets_file"])
        == tmp_path / ".secrets" / "youtube_client_secret_stickman.json"
    )

    res = adapter.publish(p_stick, "idem_yt_stickman_1")
    assert res.status == JobStatus.SUCCESS
    assert seen_token_paths == [tmp_path / ".secrets" / "youtube_token_stickman.json"]


def test_zernio_presigned_upload_and_shared_url_for_two_tiktok_channels(tmp_path: Path) -> None:
    settings = _make_settings(tmp_path)
    video = tmp_path / "clip.mp4"
    video.write_bytes(b"0123456789abcdef")

    calls: list[tuple[str, str, dict[str, str]]] = []
    post_payloads: list[dict[str, Any]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append((request.method, str(request.url), dict(request.headers)))
        if request.url.path.endswith("/media/presign"):
            assert request.headers.get("authorization") == "Bearer test_zernio_key"
            return httpx.Response(
                200,
                json={
                    "uploadUrl": "https://r2.storage.example/upload/signed-1",
                    "publicUrl": "https://zernio.com/temp/signed-1.mp4",
                    "expiresIn": 3600,
                },
            )
        if str(request.url) == "https://r2.storage.example/upload/signed-1":
            # Khi PUT lên R2 presigned URL tuyệt đối KHÔNG gửi header Authorization
            assert "authorization" not in {k.lower() for k in request.headers.keys()}
            assert request.headers.get("content-type") == "video/mp4"
            return httpx.Response(200)
        if request.url.path.endswith("/posts"):
            body = json.loads(request.content.decode("utf-8"))
            post_payloads.append(body)
            acc = body["platforms"][0]["accountId"]
            return httpx.Response(200, json={"post": {"_id": f"post_{acc}", "url": f"https://tiktok.com/{acc}"}})
        return httpx.Response(404, json={"error": "not found"})

    mock_client = httpx.Client(transport=httpx.MockTransport(handler))
    fake_yt = _FakeYouTubeService()

    channels = _sample_channels(Provider.ZERNIO)
    db = JobDatabase(settings.database_path)
    orch = HybridOrchestrator(
        settings,
        channels,
        db,
        adapters={
            Provider.YOUTUBE_OFFICIAL: YouTubeOfficialAdapter(settings, service_factory=lambda _p: fake_yt),
            Provider.ZERNIO: ZernioTikTokAdapter(settings, http_client=mock_client),
            Provider.UPLOAD_POST: UploadPostTikTokAdapter(settings),
        },
        sleep_fn=lambda _s: None,
    )

    req = PublishRequest(
        video_path=video,
        title="Video AI test",
        caption="Caption chung",
        hashtags=["ai", "tiktok"],
        video_cover_timestamp_ms=60,
        scheduled_at=datetime(2026, 12, 1, 19, 0, 0),
        is_ai_generated=True,
        channel_overrides={
            "tiktok_2": ChannelOverride(
                caption="Caption riêng kênh 2",
                video_cover_timestamp_ms=120,
                scheduled_at=datetime(2026, 12, 1, 20, 30, 0),
            )
        },
    )

    results = orch.run(req)
    assert len(results) == 3
    assert all(r.status == JobStatus.SUCCESS for r in results)

    # Kiểm tra tối ưu: presign và PUT chỉ được gọi ĐÚNG 1 LẦN dù đăng cho 2 kênh TikTok!
    presign_calls = [c for c in calls if c[1].endswith("/media/presign")]
    put_calls = [c for c in calls if c[0] == "PUT"]
    assert len(presign_calls) == 1
    assert len(put_calls) == 1
    assert len(post_payloads) == 2

    assert post_payloads[0]["platforms"][0]["accountId"] == "acc_tt_1"
    assert post_payloads[0]["scheduledFor"] == "2026-12-01T19:00:00"
    assert post_payloads[0]["tiktokSettings"]["is_aigc"] is True
    assert post_payloads[0]["tiktokSettings"]["content_preview_confirmed"] is True
    assert post_payloads[0]["tiktokSettings"]["video_cover_timestamp_ms"] == 60

    assert post_payloads[1]["platforms"][0]["accountId"] == "acc_tt_2"
    assert post_payloads[1]["scheduledFor"] == "2026-12-01T20:30:00"
    assert post_payloads[1]["tiktokSettings"]["video_cover_timestamp_ms"] == 120
    assert "Caption riêng kênh 2" in post_payloads[1]["content"]

    # Chạy lại lần 2 cùng request -> phải bị SKIPPED nhờ chống trùng lặp SQLite!
    results_second = orch.run(req)
    assert all(r.status == JobStatus.SKIPPED for r in results_second)
    assert len(post_payloads) == 2  # Không bắn thêm API nào


def test_upload_post_adapter_and_smart_retry(tmp_path: Path) -> None:
    settings = _make_settings(tmp_path)
    video = tmp_path / "uclip.mp4"
    video.write_bytes(b"mp4data")

    attempt_counter = {"tiktok_1": 0, "tiktok_2": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers.get("authorization") == "Apikey test_upload_post_key"
        raw = request.content.decode("utf-8", errors="ignore")
        if "profile_tt_1" in raw:
            attempt_counter["tiktok_1"] += 1
            if attempt_counter["tiktok_1"] == 1:
                return httpx.Response(503, json={"error": "temporary unavailable"})
            return httpx.Response(200, json={"request_id": "up_1", "results": {"tiktok": {"url": "https://tiktok.com/up1"}}})
        # Kênh 2 trả về 403 -> KHÔNG được retry!
        attempt_counter["tiktok_2"] += 1
        return httpx.Response(403, json={"error": "plan does not allow tiktok"})

    mock_client = httpx.Client(transport=httpx.MockTransport(handler))
    channels = [c for c in _sample_channels(Provider.UPLOAD_POST) if c.platform == Platform.TIKTOK]
    db = JobDatabase(settings.database_path)

    orch = HybridOrchestrator(
        settings,
        channels,
        db,
        adapters={Provider.UPLOAD_POST: UploadPostTikTokAdapter(settings, http_client=mock_client)},
        max_retries=3,
        sleep_fn=lambda _s: None,
    )

    req = PublishRequest(video_path=video, title="Test Upload-Post")
    results = orch.run(req)

    by_key = {r.channel_key: r for r in results}
    assert by_key["tiktok_1"].status == JobStatus.SUCCESS
    assert attempt_counter["tiktok_1"] == 2  # Retry 1 lần sau 503 rồi thành công

    assert by_key["tiktok_2"].status == JobStatus.FAILED
    assert attempt_counter["tiktok_2"] == 1  # Lỗi 403 dừng ngay, không retry


def test_dry_run_does_not_write_db(tmp_path: Path) -> None:
    settings = _make_settings(tmp_path)
    video = tmp_path / "dry.mp4"
    video.write_bytes(b"dry_data")

    db = JobDatabase(settings.database_path)
    orch = HybridOrchestrator(settings, _sample_channels(Provider.ZERNIO), db)
    results = orch.run(PublishRequest(video_path=video, title="Dry test", dry_run=True))

    assert len(results) == 3
    assert all(r.status == JobStatus.SKIPPED for r in results)
    assert db.list_recent() == []


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="FFmpeg không có sẵn trong PATH")
def test_ffmpeg_probe_and_normalize_real_video(tmp_path: Path) -> None:
    raw_video = tmp_path / "raw_landscape.mp4"
    norm_video = tmp_path / "clean_vertical.mp4"

    # Tạo 1 video 1 giây ngang 640x360 kèm audio sine wave bằng ffmpeg thật
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "lavfi",
            "-i",
            "color=c=blue:s=640x360:d=1:r=25",
            "-f",
            "lavfi",
            "-i",
            "sine=frequency=440:duration=1",
            "-c:v",
            "libx264",
            "-c:a",
            "aac",
            str(raw_video),
        ],
        check=True,
        capture_output=True,
    )

    raw_meta = probe_video(raw_video)
    assert raw_meta.width == 640 and raw_meta.height == 360
    assert raw_meta.is_youtube_short_eligible is False

    normalize_video_for_shorts_and_tiktok(raw_video, norm_video)
    norm_meta = probe_video(norm_video)
    assert norm_meta.width == 1080 and norm_meta.height == 1920
    assert norm_meta.video_codec == "h264"
    assert norm_meta.audio_codec == "aac"
    assert norm_meta.is_youtube_short_eligible is True
    assert validate_video_for_platforms(norm_meta, {Platform.YOUTUBE, Platform.TIKTOK}) == []


def test_channel_config_validates_api_key_env_name() -> None:
    ch = ChannelConfig(
        key="tiktok_3",
        platform=Platform.TIKTOK,
        provider=Provider.ZERNIO,
        api_key_env="  ZERNIO_API_KEY_2  ",
        account_id="acc_3",
    )
    assert ch.api_key_env == "ZERNIO_API_KEY_2"

    with pytest.raises(ValueError):
        ChannelConfig(
            key="tiktok_bad",
            platform=Platform.TIKTOK,
            provider=Provider.ZERNIO,
            api_key_env="sk-live-do-not-put-raw-secret-here",
            account_id="acc_bad",
        )


def test_zernio_multi_api_key_groups_presign_and_isolates_auth(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("ZERNIO_API_KEY_2", "second_zernio_key")
    monkeypatch.setenv("ZERNIO_API_KEY_3", "third_zernio_key")

    settings = _make_settings(tmp_path)
    video = tmp_path / "multi_key.mp4"
    video.write_bytes(b"multi_key_video_bytes")

    presign_auths: list[str] = []
    post_records: list[tuple[str, str, str]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        auth = request.headers.get("authorization", "")
        if request.url.path.endswith("/media/presign"):
            presign_auths.append(auth)
            tag = auth.split()[-1]
            return httpx.Response(
                200,
                json={
                    "uploadUrl": f"https://r2.storage.example/upload/{tag}",
                    "publicUrl": f"https://zernio.com/temp/{tag}.mp4",
                },
            )
        if request.method == "PUT":
            assert "authorization" not in {k.lower() for k in request.headers.keys()}
            return httpx.Response(200)
        if request.url.path.endswith("/posts"):
            body = json.loads(request.content.decode("utf-8"))
            acc = body["platforms"][0]["accountId"]
            media_url = body["mediaItems"][0]["url"]
            post_records.append((auth, acc, media_url))
            return httpx.Response(200, json={"post": {"_id": f"post_{acc}"}})
        return httpx.Response(404)

    mock_client = httpx.Client(transport=httpx.MockTransport(handler))
    channels = [
        ChannelConfig(
            key="tiktok_1",
            platform=Platform.TIKTOK,
            provider=Provider.ZERNIO,
            account_id="acc_1",
        ),
        ChannelConfig(
            key="tiktok_2",
            platform=Platform.TIKTOK,
            provider=Provider.ZERNIO,
            account_id="acc_2",
        ),
        ChannelConfig(
            key="tiktok_3",
            platform=Platform.TIKTOK,
            provider=Provider.ZERNIO,
            api_key_env="ZERNIO_API_KEY_2",
            account_id="acc_3",
        ),
        ChannelConfig(
            key="tiktok_4",
            platform=Platform.TIKTOK,
            provider=Provider.ZERNIO,
            api_key_env="ZERNIO_API_KEY_2",
            account_id="acc_4",
        ),
        ChannelConfig(
            key="tiktok_5",
            platform=Platform.TIKTOK,
            provider=Provider.ZERNIO,
            api_key_env="ZERNIO_API_KEY_3",
            account_id="acc_5",
        ),
    ]

    db = JobDatabase(settings.database_path)
    orch = HybridOrchestrator(
        settings,
        channels,
        db,
        adapters={Provider.ZERNIO: ZernioTikTokAdapter(settings, http_client=mock_client)},
        sleep_fn=lambda _s: None,
    )

    results = orch.run(PublishRequest(video_path=video, title="Multi-key broadcast"))
    assert len(results) == 5
    assert all(r.status == JobStatus.SUCCESS for r in results)

    # 3 nhóm API key -> đúng 3 lần presign (mỗi nhóm 1 lần, không trộn URL giữa các key khác nhau)
    assert presign_auths == [
        "Bearer test_zernio_key",
        "Bearer second_zernio_key",
        "Bearer third_zernio_key",
    ]
    assert post_records == [
        ("Bearer test_zernio_key", "acc_1", "https://zernio.com/temp/test_zernio_key.mp4"),
        ("Bearer test_zernio_key", "acc_2", "https://zernio.com/temp/test_zernio_key.mp4"),
        ("Bearer second_zernio_key", "acc_3", "https://zernio.com/temp/second_zernio_key.mp4"),
        ("Bearer second_zernio_key", "acc_4", "https://zernio.com/temp/second_zernio_key.mp4"),
        ("Bearer third_zernio_key", "acc_5", "https://zernio.com/temp/third_zernio_key.mp4"),
    ]


def test_upload_post_channel_custom_api_key_env(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("UPLOAD_POST_API_KEY_2", "second_upload_post_key")
    settings = _make_settings(tmp_path)
    video = tmp_path / "up2.mp4"
    video.write_bytes(b"mp4data")

    seen_auths: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen_auths.append(request.headers.get("authorization", ""))
        return httpx.Response(200, json={"request_id": "req_2", "results": {"tiktok": {"url": "https://tiktok.com/2"}}})

    mock_client = httpx.Client(transport=httpx.MockTransport(handler))
    ch = ChannelConfig(
        key="tiktok_up_2",
        platform=Platform.TIKTOK,
        provider=Provider.UPLOAD_POST,
        api_key_env="UPLOAD_POST_API_KEY_2",
        upload_post_user="profile_2",
    )
    adapter = UploadPostTikTokAdapter(settings, http_client=mock_client)
    payload = ResolvedTargetPayload(
        channel=ch,
        video_path=video,
        title="Custom Upload-Post Key",
        description="Desc",
        caption="Caption",
        privacy="PUBLIC_TO_EVERYONE",
    )
    preview = adapter.build_request_preview(payload)
    assert preview["api_key_env"] == "UPLOAD_POST_API_KEY_2"

    res = adapter.publish(payload, "idem_up_2")
    assert res.status == JobStatus.SUCCESS
    assert seen_auths == ["Apikey second_upload_post_key"]
