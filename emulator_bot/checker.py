from __future__ import annotations

import html
import json
import os
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any

import requests

from emulator_bot.config import REGISTRY_PATH, SEEN_UPDATES_PATH
from emulator_bot.schemas import SourceEntry, UpdateItem

ATOM_NS = {"atom": "http://www.w3.org/2005/Atom"}
BOT_CHALLENGE_MARKERS = (
    "making sure you're not a bot",
    "making sure you&#39;re not a bot",
    "/.within.website/",
    "just a moment...",
    "cf-turnstile",
    "g-recaptcha",
    "hcaptcha",
    "verify you are human",
    "establishing a secure connection",
)


class BotProtectionDetected(RuntimeError):
    """Raised when a remote source presents CAPTCHA, Cloudflare, or Anubis PoW."""


def _strip_html(raw: str) -> str:
    text = re.sub(r"<br\s*/?>|</p>|</li>|</tr>|</h\d>", "\n", raw, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    lines = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines()]
    return "\n".join(line for line in lines if line)


def _extract_highlights(body_text: str, limit: int = 12) -> list[str]:
    """Extract crisp bullet/table highlights from markdown or plain changelog text."""
    highlights: list[str] = []
    for raw_line in body_text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith(("- ", "* ", "• ")):
            cleaned = re.sub(r"\*\*([^*]+)\*\*", r"\1", line[2:].strip())
            cleaned = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", cleaned)
            cleaned = cleaned.replace("`", "")
            cleaned = re.sub(r"\s+in\s+https?://\S+", "", cleaned)
            cleaned = re.sub(r"https?://\S+", "", cleaned)
            cleaned = re.sub(r"\s+", " ", cleaned).strip(" -—:")
            if len(cleaned) >= 8 and not cleaned.lower().endswith(".apk"):
                highlights.append(cleaned[:220])
        elif line.startswith("|") and not line.startswith("|---") and not line.lower().startswith("| game |") and not line.lower().startswith("| new game"):
            cells = [c.strip() for c in line.strip("|").split("|") if c.strip()]
            if len(cells) >= 2:
                highlights.append(" — ".join(cells[:2])[:220])
        if len(highlights) >= limit:
            break
    if not highlights and body_text.strip():
        for sent in re.split(r"(?<=[.!?])\s+", body_text.strip()):
            sent = sent.strip()
            if len(sent) >= 15:
                highlights.append(sent[:220])
            if len(highlights) >= min(limit, 5):
                break
    return highlights


def _parse_iso_dt(raw: str | None) -> datetime | None:
    if not raw:
        return None
    cleaned = raw.strip()
    if cleaned.endswith("Z"):
        cleaned = cleaned[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(cleaned)
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        pass
    try:
        dt = parsedate_to_datetime(cleaned)
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return None


def _check_response_for_bot_block(resp: requests.Response, source_name: str) -> None:
    if resp.status_code in (403, 429, 451):
        lower_text = resp.text[:4000].lower()
        if resp.status_code == 451:
            raise BotProtectionDetected(f"{source_name}: HTTP 451 DMCA / Unavailable For Legal Reasons.")
        if "rate limit" in lower_text and "github" in resp.url:
            return
        if any(m in lower_text for m in BOT_CHALLENGE_MARKERS) or resp.headers.get("cf-mitigated"):
            raise BotProtectionDetected(f"{source_name}: Blocked by anti-bot/Cloudflare/Anubis (HTTP {resp.status_code}).")
    lower_head = resp.text[:3000].lower()
    if any(m in lower_head for m in BOT_CHALLENGE_MARKERS) or resp.headers.get("cf-mitigated"):
        raise BotProtectionDetected(f"{source_name}: Bot challenge / CAPTCHA detected at {resp.url}.")


def load_registry(registry_path: Path = REGISTRY_PATH, *, enabled_only: bool = True) -> list[SourceEntry]:
    """Load verified source entries from sources_registry.json."""
    raw = json.loads(registry_path.read_text(encoding="utf-8"))
    entries: list[SourceEntry] = []
    for group_name, items in raw.get("groups", {}).items():
        for item in items:
            entry = SourceEntry(group=group_name, **item)
            if enabled_only and not entry.enabled:
                continue
            entries.append(entry)
    return entries


class SeenUpdatesStore:
    """Persistent state preventing duplicate video generation across runs."""

    def __init__(self, path: Path = SEEN_UPDATES_PATH) -> None:
        self.path = path
        self.data: dict[str, Any] = {"version": "1.0", "updated_at": None, "seen": {}}
        if self.path.exists():
            try:
                loaded = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict) and isinstance(loaded.get("seen"), dict):
                    self.data = loaded
            except json.JSONDecodeError:
                pass

    def is_seen(self, uid: str) -> bool:
        return uid in self.data.get("seen", {})

    def mark_seen(self, item: UpdateItem, *, extra: dict[str, Any] | None = None) -> None:
        self.data.setdefault("seen", {})[item.uid] = {
            "source_id": item.source_id,
            "title": item.title,
            "version": item.version,
            "url": item.url,
            "published_at": item.published_at.isoformat() if item.published_at else None,
            "recorded_at": datetime.now(timezone.utc).isoformat(),
            **(extra or {}),
        }
        self.data["updated_at"] = datetime.now(timezone.utc).isoformat()

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")


class SourceChecker:
    """Multi-source update checker respecting anti-bot boundaries."""

    def __init__(self, timeout: int = 15) -> None:
        self.timeout = timeout
        self.session = requests.Session()
        self.web_headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        }
        self.gh_headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "EmulatorNewsBot/1.0",
        }
        gh_token = os.getenv("GITHUB_TOKEN", "").strip()
        if gh_token:
            self.gh_headers["Authorization"] = f"Bearer {gh_token}"

    def fetch_source(self, source: SourceEntry, max_items: int = 2) -> list[UpdateItem]:
        if source.type in ("blocked_or_site_only", "web_portal_only"):
            if source.verified_status == "blocked_by_anubis_pow":
                raise BotProtectionDetected(
                    f"{source.name}: Upstream repository ({source.url}) protected by Anubis PoW; skipped."
                )
            if source.verified_status == "github_dmca_451_portal_only":
                raise BotProtectionDetected(
                    f"{source.name}: GitHub releases unavailable (HTTP 451 DMCA); community portal only."
                )
            return []

        if source.type == "github_releases":
            return self._fetch_github_releases(source, max_items=max_items)
        if source.type == "github_commits":
            return self._fetch_github_atom_commits(source, max_items=max_items)
        if source.type == "github_tags":
            return self._fetch_github_atom_tags(source, max_items=max_items)
        if source.type == "forgejo_releases":
            return self._fetch_forgejo_releases(source, max_items=max_items)
        if source.type == "apkvision_ports":
            return self._fetch_apkvision_ports(source, max_items=max(max_items, 4))
        if source.type == "rss_filtered":
            return self._fetch_rss_filtered(source, max_items=max(max_items, 3))
        return []

    def _fetch_github_releases(self, source: SourceEntry, max_items: int = 2) -> list[UpdateItem]:
        if not source.repo:
            return []

        # Try REST API first when rate-limit allows (contains structured assets + full markdown)
        api_url = f"https://api.github.com/repos/{source.repo}/releases?per_page={max_items}"
        try:
            r = self.session.get(api_url, headers=self.gh_headers, timeout=self.timeout)
            _check_response_for_bot_block(r, source.name)
            remaining = r.headers.get("X-RateLimit-Remaining")
            if r.status_code == 200 and (remaining is None or int(remaining) >= 0):
                items: list[UpdateItem] = []
                for rel in r.json()[:max_items]:
                    tag = str(rel.get("tag_name") or rel.get("name") or "unknown").strip()
                    name = str(rel.get("name") or tag).strip()
                    body = str(rel.get("body") or "")
                    assets = [
                        {
                            "name": a.get("name"),
                            "size": a.get("size"),
                            "downloads": a.get("download_count"),
                        }
                        for a in rel.get("assets", [])
                    ]
                    items.append(
                        UpdateItem(
                            uid=f"{source.id}:{tag}",
                            source_id=source.id,
                            group=source.group,  # type: ignore[arg-type]
                            source_name=source.name,
                            platform=source.platform,
                            title=name,
                            version=tag,
                            published_at=_parse_iso_dt(rel.get("published_at") or rel.get("created_at")),
                            url=str(rel.get("html_url") or source.url),
                            raw_summary=body,
                            highlights=_extract_highlights(body),
                            assets=assets,
                            extra={
                                "prerelease": bool(rel.get("prerelease")),
                                "repo": source.repo,
                                "via": "github_api",
                            },
                        )
                    )
                return items
        except requests.RequestException:
            pass

        # Fallback: Atom RSS feed (does not consume GitHub REST API rate limit!)
        atom_url = source.atom_url or f"https://github.com/{source.repo}/releases.atom"
        r = self.session.get(atom_url, headers=self.web_headers, timeout=self.timeout)
        _check_response_for_bot_block(r, source.name)
        r.raise_for_status()
        root = ET.fromstring(r.text)
        items = []
        for entry in root.findall("atom:entry", ATOM_NS)[:max_items]:
            title = html.unescape((entry.findtext("atom:title", default="", namespaces=ATOM_NS) or "").strip())
            link_el = entry.find("atom:link", ATOM_NS)
            link = link_el.attrib.get("href", source.url) if link_el is not None else source.url
            tag = link.rstrip("/").split("/")[-1] if "/tag/" in link else title
            updated = _parse_iso_dt(entry.findtext("atom:updated", default="", namespaces=ATOM_NS))
            content_raw = entry.findtext("atom:content", default="", namespaces=ATOM_NS) or ""
            body_text = _strip_html(content_raw)
            items.append(
                UpdateItem(
                    uid=f"{source.id}:{tag}",
                    source_id=source.id,
                    group=source.group,  # type: ignore[arg-type]
                    source_name=source.name,
                    platform=source.platform,
                    title=title or tag,
                    version=tag,
                    published_at=updated,
                    url=link,
                    raw_summary=body_text,
                    highlights=_extract_highlights(body_text),
                    extra={"repo": source.repo, "via": "github_atom"},
                )
            )
        return items

    def _fetch_github_atom_commits(self, source: SourceEntry, max_items: int = 2) -> list[UpdateItem]:
        atom_url = source.atom_url or f"https://github.com/{source.repo}/commits.atom"
        r = self.session.get(atom_url, headers=self.web_headers, timeout=self.timeout)
        _check_response_for_bot_block(r, source.name)
        r.raise_for_status()
        root = ET.fromstring(r.text)
        entries = root.findall("atom:entry", ATOM_NS)[: max_items + 3]
        if not entries:
            return []

        first = entries[0]
        link_el = first.find("atom:link", ATOM_NS)
        link = link_el.attrib.get("href", source.url) if link_el is not None else source.url
        sha = link.rstrip("/").split("/")[-1][:7] if "/commit/" in link else "head"
        updated = _parse_iso_dt(first.findtext("atom:updated", default="", namespaces=ATOM_NS))
        titles = [
            html.unescape((e.findtext("atom:title", default="", namespaces=ATOM_NS) or "").strip())
            for e in entries
        ]
        summary = "\n".join(f"- {t}" for t in titles if t)
        return [
            UpdateItem(
                uid=f"{source.id}:{sha}",
                source_id=source.id,
                group=source.group,  # type: ignore[arg-type]
                source_name=source.name,
                platform=source.platform,
                title=f"{source.name} — Commit {sha}: {titles[0][:80]}",
                version=f"commit-{sha}",
                published_at=updated,
                url=link,
                raw_summary=summary,
                highlights=[t[:200] for t in titles[:6] if t],
                extra={"repo": source.repo, "via": "github_commits_atom"},
            )
        ]

    def _fetch_github_atom_tags(self, source: SourceEntry, max_items: int = 2) -> list[UpdateItem]:
        atom_url = source.atom_url or f"https://github.com/{source.repo}/tags.atom"
        r = self.session.get(atom_url, headers=self.web_headers, timeout=self.timeout)
        _check_response_for_bot_block(r, source.name)
        r.raise_for_status()
        root = ET.fromstring(r.text)
        items: list[UpdateItem] = []
        for entry in root.findall("atom:entry", ATOM_NS)[:max_items]:
            tag = html.unescape((entry.findtext("atom:title", default="", namespaces=ATOM_NS) or "").strip())
            link_el = entry.find("atom:link", ATOM_NS)
            link = link_el.attrib.get("href", source.url) if link_el is not None else source.url
            updated = _parse_iso_dt(entry.findtext("atom:updated", default="", namespaces=ATOM_NS))
            items.append(
                UpdateItem(
                    uid=f"{source.id}:{tag}",
                    source_id=source.id,
                    group=source.group,  # type: ignore[arg-type]
                    source_name=source.name,
                    platform=source.platform,
                    title=f"{source.name} {tag}",
                    version=tag,
                    published_at=updated,
                    url=link,
                    raw_summary=f"Official tag {tag} on {source.repo}",
                    highlights=[f"Tag {tag} published on {source.repo}"],
                    extra={"repo": source.repo, "via": "github_tags_atom"},
                )
            )
        return items

    def _fetch_forgejo_releases(self, source: SourceEntry, max_items: int = 2) -> list[UpdateItem]:
        api_url = source.api_url or f"{source.base_url}/api/v1/repos/{source.repo}/releases?limit={max_items}"
        r = self.session.get(api_url, headers=self.web_headers, timeout=self.timeout)
        _check_response_for_bot_block(r, source.name)
        r.raise_for_status()
        items: list[UpdateItem] = []
        for rel in r.json()[:max_items]:
            tag = str(rel.get("tag_name") or rel.get("name") or "unknown").strip()
            name = str(rel.get("name") or tag).strip()
            body = str(rel.get("body") or "")
            assets = [
                {"name": a.get("name"), "size": a.get("size"), "downloads": a.get("download_count")}
                for a in rel.get("assets", [])
            ]
            items.append(
                UpdateItem(
                    uid=f"{source.id}:{tag}",
                    source_id=source.id,
                    group=source.group,  # type: ignore[arg-type]
                    source_name=source.name,
                    platform=source.platform,
                    title=name,
                    version=tag,
                    published_at=_parse_iso_dt(rel.get("published_at") or rel.get("created_at")),
                    url=str(rel.get("html_url") or source.url),
                    raw_summary=body,
                    highlights=_extract_highlights(body),
                    assets=assets,
                    extra={"prerelease": bool(rel.get("prerelease")), "via": "forgejo_api"},
                )
            )
        return items

    def _fetch_apkvision_ports(self, source: SourceEntry, max_items: int = 4) -> list[UpdateItem]:
        ports_url = source.url or "https://apkvision.org/ports/"
        r = self.session.get(ports_url, headers=self.web_headers, timeout=self.timeout)
        _check_response_for_bot_block(r, source.name)
        r.raise_for_status()

        # Cross-reference RSS feed for accurate RFC2822 timestamps
        rss_dates: dict[str, datetime | None] = {}
        try:
            rf = self.session.get("https://apkvision.org/feed/", headers=self.web_headers, timeout=self.timeout)
            _check_response_for_bot_block(rf, source.name)
            if rf.status_code == 200 and "xml" in (rf.headers.get("content-type") or "").lower():
                root = ET.fromstring(rf.text)
                for item in root.findall("./channel/item"):
                    lnk = (item.findtext("link") or "").strip()
                    pub = _parse_iso_dt(item.findtext("pubDate"))
                    if lnk:
                        rss_dates[lnk] = pub
        except (requests.RequestException, ET.ParseError):
            pass

        card_pattern = re.compile(
            r'<a[^>]*class="[^"]*apk-games-card[^"]*"[^>]*href="(https://apkvision\.org/games/[^"]+)"[^>]*>'
            r'(.*?)</a>',
            re.S,
        )
        items: list[UpdateItem] = []
        for href, card_html in card_pattern.findall(r.text):
            if len(items) >= max_items:
                break
            title_m = re.search(r'apk-games-card__title[^>]*>(.*?)</span>', card_html, re.S)
            ver_m = re.search(r'apk-games-card__version[^>]*>(.*?)</span>', card_html, re.S)
            ed_m = re.search(r'apk-games-card__edition[^>]*>(.*?)</span>', card_html, re.S)
            title = html.unescape(re.sub(r"\s+", " ", title_m.group(1)).strip()) if title_m else href
            version = html.unescape(re.sub(r"\s+", " ", ver_m.group(1)).strip()) if ver_m else "latest"
            edition = html.unescape(re.sub(r"\s+", " ", ed_m.group(1)).strip()) if ed_m else "Port"
            slug = href.rstrip("/").split("/")[-1]

            detail_summary = ""
            highlights = [f"{title} ({edition} {version}) — Android Port"]
            pub_dt = rss_dates.get(href)
            # Fetch detail page only for the newest top 2 ports to get exact specs & date
            if len(items) < 2:
                try:
                    rd = self.session.get(href, headers=self.web_headers, timeout=self.timeout)
                    _check_response_for_bot_block(rd, source.name)
                    if rd.status_code == 200:
                        clean = _strip_html(re.sub(r"<style.*?</style>|<script.*?</script>", " ", rd.text, flags=re.S))
                        detail_summary = clean[:1600]
                        req_m = re.search(
                            r"System Requirements(.*?)(?:Installation Instructions|Screenshots|$)",
                            clean,
                            re.S,
                        )
                        if req_m:
                            highlights.append(re.sub(r"\s+", " ", req_m.group(1)).strip()[:200])
                        date_m = re.search(r"Date\s+(\d{2}\.\d{2}\.\d{4})", clean)
                        if date_m and not pub_dt:
                            pub_dt = datetime.strptime(date_m.group(1), "%d.%m.%Y").replace(tzinfo=timezone.utc)
                except requests.RequestException:
                    pass

            items.append(
                UpdateItem(
                    uid=f"{source.id}:{slug}:{version}",
                    source_id=source.id,
                    group=source.group,  # type: ignore[arg-type]
                    source_name=source.name,
                    platform=source.platform,
                    title=f"{title} {edition} {version} (Android Port)",
                    version=version,
                    published_at=pub_dt,
                    url=href,
                    raw_summary=detail_summary or f"APKVision Android Port: {title} {version}",
                    highlights=highlights,
                    extra={"edition": edition, "slug": slug, "via": "apkvision_ports"},
                )
            )
        return items

    def _fetch_rss_filtered(self, source: SourceEntry, max_items: int = 3) -> list[UpdateItem]:
        """Fetch RSS 2.0 / Atom news feed and strictly keep matching game-port articles."""
        if not source.url:
            return []
        r = self.session.get(source.url, headers=self.web_headers, timeout=self.timeout)
        _check_response_for_bot_block(r, source.name)
        r.raise_for_status()

        root = ET.fromstring(r.text)
        raw_entries = root.findall("./channel/item")
        is_atom = False
        if not raw_entries:
            raw_entries = root.findall("atom:entry", ATOM_NS)
            is_atom = True

        inc = [k.lower() for k in source.include_keywords]
        exc = [k.lower() for k in source.exclude_keywords]
        items: list[UpdateItem] = []

        for entry in raw_entries:
            if len(items) >= max_items:
                break
            if is_atom:
                title = html.unescape((entry.findtext("atom:title", default="", namespaces=ATOM_NS) or "").strip())
                link_el = entry.find("atom:link", ATOM_NS)
                link = link_el.attrib.get("href", source.url) if link_el is not None else source.url
                pub = _parse_iso_dt(entry.findtext("atom:updated", default="", namespaces=ATOM_NS))
                desc = _strip_html(entry.findtext("atom:summary", default="", namespaces=ATOM_NS) or "")
            else:
                title = html.unescape((entry.findtext("title") or "").strip())
                link = (entry.findtext("link") or source.url).strip()
                pub = _parse_iso_dt(entry.findtext("pubDate"))
                desc = _strip_html(entry.findtext("description") or "")

            if not title:
                continue
            blob = f"{title}\n{desc}".lower()
            if exc and any(bad in blob for bad in exc):
                continue
            if inc and not any(good in blob for good in inc):
                continue

            slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:48] or "news"
            pub_tag = pub.strftime("%Y%m%d") if pub else "latest"
            clean_title = re.sub(r"\s+-\s+[^-]{2,40}$", "", title).strip()
            publisher_hint = ""
            m_pub = re.search(r"\s+-\s+([^-]{2,40})$", title)
            if m_pub:
                publisher_hint = m_pub.group(1).strip()

            highlights = [clean_title[:200]]
            if desc:
                for chunk in _extract_highlights(desc, limit=3):
                    if chunk.lower() not in clean_title.lower():
                        highlights.append(chunk)
            if publisher_hint:
                highlights.append(f"Nguồn tin công khai: {publisher_hint}")

            items.append(
                UpdateItem(
                    uid=f"{source.id}:{slug}:{pub_tag}",
                    source_id=source.id,
                    group=source.group,  # type: ignore[arg-type]
                    source_name=source.name,
                    platform=source.platform,
                    title=clean_title,
                    version=pub_tag,
                    published_at=pub,
                    url=link,
                    raw_summary=f"{title}\n{desc}"[:1500],
                    highlights=highlights[:5],
                    extra={"via": "rss_filtered", "publisher": publisher_hint},
                )
            )
        return items
