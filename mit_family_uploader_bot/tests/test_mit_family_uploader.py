from __future__ import annotations

from datetime import datetime, timedelta
import json
from pathlib import Path
from typing import Any

import pytest

from mit_family_uploader_bot.bot import MitFamilyUploaderBot
from mit_family_uploader_bot.caption_utils import (
    filename_to_teasing_caption,
    normalize_hashtags,
    resolve_video_caption,
)
from mit_family_uploader_bot.config import LOCKED_ACCOUNT_ID, MitFamilyConfig, load_config
from mit_family_uploader_bot.media import VideoProbeResult
from mit_family_uploader_bot.state import get_tz
from mit_family_uploader_bot.zernio_client import ZernioClientError, ZernioDirectClient


class FakeZernioClient(ZernioDirectClient):
    def __init__(self) -> None:
        super().__init__(api_key="fake_test_key")
        self.published_calls: list[dict[str, Any]] = []

    def list_accounts(self) -> list[dict[str, Any]]:
        return [
            {
                "_id": LOCKED_ACCOUNT_ID,
                "platform": "tiktok",
                "username": "mit.family.vlog",
                "displayName": "Mít Family",
                "isActive": True,
            }
        ]

    def publish_video(self, **kwargs: Any) -> dict[str, Any]:
        # Validate payload constraints strictly
        body = self.build_post_payload(
            account_id=kwargs["account_id"],
            caption=kwargs["caption"],
            media_url=f"https://cdn.zernio.test/{kwargs['video_path'].name}",
            privacy=kwargs.get("privacy", "PUBLIC_TO_EVERYONE"),
            scheduled_for=kwargs.get("scheduled_for"),
            timezone_name=kwargs.get("timezone_name", "Asia/Ho_Chi_Minh"),
        )
        self.published_calls.append({"kwargs": kwargs, "body": body})
        idx = len(self.published_calls)
        return {
            "remote_post_id": f"post_{idx}",
            "remote_url": f"https://www.tiktok.com/@mit.family.vlog/video/{1000 + idx}",
            "media_url": f"https://cdn.zernio.test/{kwargs['video_path'].name}",
            "scheduled_for": body.get("scheduledFor"),
            "raw": {"ok": True},
        }


def _make_bot(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[MitFamilyUploaderBot, FakeZernioClient]:
    env_file = tmp_path / ".env"
    env_file.write_text("ZERNIO_MIT_FAMILY_API_KEY=fake_key_123\n", encoding="utf-8")
    cfg = MitFamilyConfig(
        inbox_dir=tmp_path / "inbox",
        published_dir=tmp_path / "published",
        logs_dir=tmp_path / "logs",
        data_dir=tmp_path / "data",
        env_path=env_file,
    )
    fake_client = FakeZernioClient()

    def _fake_probe(fpath: Path) -> VideoProbeResult:
        data = fpath.read_bytes()
        import hashlib

        return VideoProbeResult(
            path=fpath,
            size_bytes=len(data),
            sha256=hashlib.sha256(data).hexdigest(),
            width=720,
            height=1280,
            duration_sec=18.5,
            video_codec="h264",
            audio_codec="aac",
            ffprobe_available=True,
            qa_passed=len(data) > 0,
            qa_errors=[] if len(data) > 0 else ["Empty file"],
            qa_warnings=[],
        )

    monkeypatch.setattr("mit_family_uploader_bot.bot.probe_video_file", _fake_probe)
    return MitFamilyUploaderBot(cfg, client=fake_client), fake_client


def test_caption_and_hashtag_sanitization(tmp_path: Path) -> None:
    assert filename_to_teasing_caption(Path("Series_Ep2_Ai_duoc_Ba_be.mp4")) == "Ai duoc Ba be"
    tags = normalize_hashtags(["#viral", "##cute", "#xuhuong", "#giadinhviet", "#embe"])
    assert "#viral" not in [t.lower() for t in tags]
    assert "#xuhuong" not in [t.lower() for t in tags]
    assert "#cute" in tags
    assert 4 <= len(tags) <= 5

    vid = tmp_path / "Series_Ep3_Ba_chon_ai.mp4"
    vid.write_bytes(b"mp4bytes")
    vid.with_suffix(".json").write_text(
        json.dumps(
            {
                "caption": "Ba chọn lẹ đi",
                "hashtags": ["#giadinhviet", "#mitfamily", "#viral", "#doithuong", "#embe"],
                "privacy": "SELF_ONLY",
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    meta = resolve_video_caption(vid)
    assert meta.source == "sidecar_json"
    assert meta.caption_body == "Ba chọn lẹ đi"
    assert meta.privacy == "SELF_ONLY"
    assert "#viral" not in meta.full_caption.lower()
    assert "#giadinhviet" in meta.full_caption


def test_locked_account_isolation(tmp_path: Path) -> None:
    bad_cfg = tmp_path / "bad_channel.json"
    bad_cfg.write_text(json.dumps({"account_id": "other_channel_id"}), encoding="utf-8")
    with pytest.raises(ValueError):
        load_config(config_path=bad_cfg, repo_root=tmp_path)

    with pytest.raises(ZernioClientError):
        ZernioDirectClient.build_post_payload(
            account_id="wrong_id",
            caption="test",
            media_url="https://example.com/a.mp4",
        )


def test_run_once_dry_run_live_dedupe_gap_and_daily_cap(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    bot, fake = _make_bot(tmp_path, monkeypatch)
    tz = get_tz("Asia/Ho_Chi_Minh")
    t0 = datetime(2026, 12, 3, 7, 30, 0, tzinfo=tz)

    # Empty inbox
    empty_res = bot.run_once(live=False, now=t0)
    assert empty_res["action"] == "SKIPPED_EMPTY_INBOX"

    # Drop 5 unique videos into inbox
    for i in range(1, 6):
        (bot.config.inbox_dir / f"Series_Ep{i}_Tap_{i}.mp4").write_bytes(f"unique-video-content-{i}".encode())

    # Dry-run must not publish or move file
    dry = bot.run_once(live=False, now=t0)
    assert dry["action"] == "WOULD_PUBLISH"
    assert len(fake.published_calls) == 0
    assert (bot.config.inbox_dir / "Series_Ep1_Tap_1.mp4").exists()

    # Live publish #1
    res1 = bot.run_once(live=True, now=t0)
    assert res1["action"] == "SUCCESS"
    assert len(fake.published_calls) == 1
    assert not (bot.config.inbox_dir / "Series_Ep1_Tap_1.mp4").exists()
    assert (bot.config.published_dir / "Series_Ep1_Tap_1.mp4").exists()

    # Too soon (30 min < 120 min gap) -> skipped
    too_soon = bot.run_once(live=True, now=t0 + timedelta(minutes=30))
    assert too_soon["action"] == "SKIPPED_MIN_GAP"

    # Re-drop exact duplicate of Ep1 -> must be detected as ALREADY_PUBLISHED
    (bot.config.inbox_dir / "Series_Ep1_Copy.mp4").write_bytes(b"unique-video-content-1")
    entries = {e.video_path.name: e.status for e in bot.scan_inbox()}
    assert entries["Series_Ep1_Copy.mp4"] == "ALREADY_PUBLISHED"

    # Publish #2, #3, #4 spaced 150 minutes apart
    for step in (1, 2, 3):
        r = bot.run_once(live=True, now=t0 + timedelta(minutes=150 * step))
        assert r["action"] == "SUCCESS"
    assert len(fake.published_calls) == 4

    # 5th video on same day hits hard cap 4/4
    cap_res = bot.run_once(live=True, now=t0 + timedelta(minutes=150 * 4))
    assert cap_res["action"] == "SKIPPED_DAILY_LIMIT"


def test_schedule_batch_assigns_4_slots_per_day(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    bot, fake = _make_bot(tmp_path, monkeypatch)
    tz = get_tz("Asia/Ho_Chi_Minh")
    morning = datetime(2026, 12, 3, 7, 0, 0, tzinfo=tz)

    for i in range(1, 6):
        (bot.config.inbox_dir / f"Ep{i}.mp4").write_bytes(f"batch-vid-{i}".encode())

    batch = bot.schedule_batch(live=True, max_videos=5, now=morning)
    assert batch["count"] == 5
    slots = [item["slot"] for item in batch["items"]]
    assert slots == [
        "2026-12-03T07:30:00",
        "2026-12-03T11:45:00",
        "2026-12-03T18:15:00",
        "2026-12-03T20:45:00",
        "2026-12-04T07:30:00",
    ]
    assert len(fake.published_calls) == 5
    assert fake.published_calls[0]["body"]["scheduledFor"] == "2026-12-03T07:30:00"
    assert fake.published_calls[0]["body"]["platforms"][0]["accountId"] == LOCKED_ACCOUNT_ID
