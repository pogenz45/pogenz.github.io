from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from urllib.parse import urlparse

URL_RE = re.compile(r"https?://[^\s<>\"'\]\)]+", re.IGNORECASE)

YOUTUBE_HOSTS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "music.youtube.com",
    "youtu.be",
    "www.youtu.be",
    "youtube-nocookie.com",
    "www.youtube-nocookie.com",
}

TIKTOK_HOSTS = {
    "tiktok.com",
    "www.tiktok.com",
    "m.tiktok.com",
    "vm.tiktok.com",
    "vt.tiktok.com",
    "vn.tiktok.com",
}


@dataclass(frozen=True)
class ParsedLink:
    url: str
    platform: str  # "youtube" | "tiktok" | "other"
    is_playlist_url: bool = False


def clean_url(raw: str) -> str:
    """Trim trailing punctuation commonly copied with URLs."""
    url = raw.strip()
    while url and url[-1] in ".,;!?)}]>\"'":
        url = url[:-1]
    return url


def detect_platform(url: str) -> str:
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    if host in YOUTUBE_HOSTS or host.endswith(".youtube.com"):
        return "youtube"
    if host in TIKTOK_HOSTS or host.endswith(".tiktok.com"):
        return "tiktok"
    return "other"


def is_explicit_playlist_url(url: str, platform: str) -> bool:
    if platform != "youtube":
        return False
    parsed = urlparse(url)
    path = (parsed.path or "").rstrip("/").lower()
    return path == "/playlist"


def extract_urls_from_text(text: str) -> list[str]:
    """Extract URLs from raw text, ignoring comment lines starting with #."""
    urls: list[str] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        # Strip inline comment separated by whitespace + #
        if " #" in line:
            line = line.split(" #", 1)[0].strip()
        matches = URL_RE.findall(line)
        for m in matches:
            cleaned = clean_url(m)
            if cleaned:
                urls.append(cleaned)
    return urls


def collect_links(
    *,
    direct_urls: list[str] | None = None,
    links_file: Path | None = None,
    allow_other_platforms: bool = False,
) -> tuple[list[ParsedLink], list[str]]:
    """Collect, deduplicate, and classify URLs from CLI args and/or a text file.

    Returns (accepted_links, rejected_urls).
    """
    raw_urls: list[str] = []
    if links_file is not None:
        if not links_file.exists():
            raise FileNotFoundError(f"Không tìm thấy file danh sách link: {links_file}")
        raw_urls.extend(extract_urls_from_text(links_file.read_text(encoding="utf-8-sig")))

    for item in direct_urls or []:
        found = extract_urls_from_text(item)
        if found:
            raw_urls.extend(found)
        elif item.strip():
            raw_urls.append(clean_url(item))

    seen: set[str] = set()
    accepted: list[ParsedLink] = []
    rejected: list[str] = []

    for url in raw_urls:
        if url in seen:
            continue
        seen.add(url)

        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            rejected.append(url)
            continue

        platform = detect_platform(url)
        if platform == "other" and not allow_other_platforms:
            rejected.append(url)
            continue

        accepted.append(
            ParsedLink(
                url=url,
                platform=platform,
                is_playlist_url=is_explicit_playlist_url(url, platform),
            )
        )

    return accepted, rejected
