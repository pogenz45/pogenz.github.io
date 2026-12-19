from __future__ import annotations

import json
from pathlib import Path
import sys
from unittest import mock

import pytest
import yt_dlp

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from video_downloader_bot import cli, downloader
from video_downloader_bot.downloader import DownloadOptions, build_format_selector
from video_downloader_bot.parser import collect_links, detect_platform, extract_urls_from_text


def test_detect_platform() -> None:
    assert detect_platform("https://www.youtube.com/watch?v=dQw4w9WgXcQ") == "youtube"
    assert detect_platform("https://youtu.be/dQw4w9WgXcQ") == "youtube"
    assert detect_platform("https://youtube.com/shorts/abc123") == "youtube"
    assert detect_platform("https://www.tiktok.com/@user/video/123456") == "tiktok"
    assert detect_platform("https://vt.tiktok.com/ZS12345/") == "tiktok"
    assert detect_platform("https://example.com/video") == "other"


def test_collect_links_from_file_dedup_and_filter(tmp_path: Path) -> None:
    links_file = tmp_path / "links.txt"
    links_file.write_text(
        "\n".join(
            [
                "# comment line",
                "1. https://www.youtube.com/watch?v=abc123,",
                "https://www.youtube.com/watch?v=abc123",  # duplicate
                "https://vt.tiktok.com/ZS99999/ # tiktok clip",
                "https://www.youtube.com/playlist?list=PL12345",
                "https://vimeo.com/12345",
            ]
        ),
        encoding="utf-8",
    )

    accepted, rejected = collect_links(links_file=links_file)
    assert [x.url for x in accepted] == [
        "https://www.youtube.com/watch?v=abc123",
        "https://vt.tiktok.com/ZS99999/",
        "https://www.youtube.com/playlist?list=PL12345",
    ]
    assert [x.platform for x in accepted] == ["youtube", "tiktok", "youtube"]
    assert accepted[0].is_playlist_url is False
    assert accepted[2].is_playlist_url is True
    assert rejected == ["https://vimeo.com/12345"]

    accepted_all, rejected_all = collect_links(
        links_file=links_file, allow_other_platforms=True
    )
    assert len(accepted_all) == 4
    assert accepted_all[-1].platform == "other"
    assert rejected_all == []


def test_extract_urls_strips_punctuation() -> None:
    urls = extract_urls_from_text("(https://youtu.be/abc123).")
    assert urls == ["https://youtu.be/abc123"]


@pytest.mark.parametrize(
    ("platform", "max_height", "prefer_h264"),
    [
        ("youtube", None, False),
        ("youtube", 1080, False),
        ("youtube", 1080, True),
        ("tiktok", None, False),
        ("tiktok", 1080, True),
    ],
)
def test_format_selectors_parse_cleanly_in_yt_dlp(
    platform: str, max_height: int | None, prefer_h264: bool
) -> None:
    selector = build_format_selector(
        platform, max_height=max_height, prefer_h264=prefer_h264
    )
    with yt_dlp.YoutubeDL({"quiet": True, "format": selector}) as ydl:
        fn = ydl.build_format_selector(selector)
        assert callable(fn)


def test_cli_dry_run_json(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    links_file = tmp_path / "batch.txt"
    links_file.write_text(
        "https://youtu.be/abc123\nhttps://www.tiktok.com/@a/video/777\n",
        encoding="utf-8",
    )
    rc = cli.main(["-f", str(links_file), "--dry-run", "--json"])
    assert rc == 0
    data = json.loads(capsys.readouterr().out)
    assert data["mode"] == "dry_run"
    assert data["total"] == 2
    assert [x["platform"] for x in data["links"]] == ["youtube", "tiktok"]


def test_download_batch_records_failed_links(tmp_path: Path) -> None:
    links, _ = collect_links(
        direct_urls=[
            "https://youtu.be/ok123",
            "https://www.tiktok.com/@a/video/999",
        ]
    )
    fake_data_dir = tmp_path / "data"
    fake_failed_file = fake_data_dir / "failed_links.txt"

    def _fake_single(link, opts, **_kw):
        if link.platform == "youtube":
            return downloader.DownloadResult(
                url=link.url,
                platform=link.platform,
                status="downloaded",
                title="Sample",
                video_id="ok123",
                filepath=str(tmp_path / "youtube" / "sample.mp4"),
                resolution="1920x1080",
                filesize_bytes=1024 * 1024,
            )
        return downloader.DownloadResult(
            url=link.url,
            platform=link.platform,
            status="failed",
            error="HTTP Error 403",
        )

    opts = DownloadOptions(output_dir=tmp_path / "out", quiet=True)
    with (
        mock.patch.object(downloader, "download_single", side_effect=_fake_single),
        mock.patch.object(downloader, "DEFAULT_DATA_DIR", fake_data_dir),
        mock.patch.object(downloader, "DEFAULT_FAILED_FILE", fake_failed_file),
    ):
        summary = downloader.download_batch(links, opts)

    assert summary.total == 2
    assert summary.downloaded == 1
    assert summary.failed == 1
    assert fake_failed_file.exists()
    assert fake_failed_file.read_text(encoding="utf-8").strip() == "https://www.tiktok.com/@a/video/999"
    assert summary.report_file and Path(summary.report_file).exists()
