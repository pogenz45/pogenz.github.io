from __future__ import annotations

from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
import re
import statistics
from typing import Any
from urllib.parse import quote_plus
import xml.etree.ElementTree as ET

import httpx

from tiktok_trend_radar_bot.config import DEFAULT_USER_AGENT, get_youtube_radar_api_key
from tiktok_trend_radar_bot.schemas import (
    MarketRegion,
    TrendItem,
    WatchlistConfig,
    YouTubeSeedChannel,
)

ATOM_NS = {
    "a": "http://www.w3.org/2005/Atom",
    "yt": "http://www.youtube.com/xml/schemas/2015",
    "media": "http://search.yahoo.com/mrss/",
}
GTRENDS_NS = {
    "ht": "https://trends.google.com/trending/rss",
}


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _compute_age_hours(published_iso: str | None, now: datetime | None = None) -> float | None:
    if not published_iso:
        return None
    ref = now or _utc_now()
    try:
        cleaned = published_iso.replace("Z", "+00:00")
        dt = datetime.fromisoformat(cleaned)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        delta = (ref - dt).total_seconds() / 3600.0
        return round(max(0.1, delta), 2)
    except ValueError:
        try:
            dt = parsedate_to_datetime(published_iso)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            delta = (ref - dt).total_seconds() / 3600.0
            return round(max(0.1, delta), 2)
        except Exception:
            return None


def _extract_hashtags(text: str) -> list[str]:
    return sorted({tag.lower() for tag in re.findall(r"#[A-Za-z0-9_\u00C0-\u024F\u1E00-\u1EFF]+", text)})


def _parse_iso8601_duration(duration_str: str) -> int | None:
    match = re.match(r"^PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?$", duration_str or "")
    if not match:
        return None
    hours = int(match.group(1) or 0)
    minutes = int(match.group(2) or 0)
    seconds = int(match.group(3) or 0)
    return hours * 3600 + minutes * 60 + seconds


def parse_youtube_rss_xml(
    xml_text: str,
    channel: YouTubeSeedChannel,
    now: datetime | None = None,
    max_age_days: int = 30,
) -> list[TrendItem]:
    """Parse official YouTube Atom feed (0 API key, 0 quota) and attach channel median_views."""
    root = ET.fromstring(xml_text)
    entries = root.findall("a:entry", ATOM_NS)
    raw_records: list[dict[str, Any]] = []
    all_views: list[int] = []

    for entry in entries:
        vid_el = entry.find("yt:videoId", ATOM_NS)
        title_el = entry.find("a:title", ATOM_NS)
        link_el = entry.find("a:link", ATOM_NS)
        pub_el = entry.find("a:published", ATOM_NS)
        desc_el = entry.find(".//media:description", ATOM_NS)
        stats_el = entry.find(".//media:statistics", ATOM_NS)
        rating_el = entry.find(".//media:starRating", ATOM_NS)

        video_id = vid_el.text.strip() if vid_el is not None and vid_el.text else ""
        if not video_id:
            continue
        title = title_el.text.strip() if title_el is not None and title_el.text else ""
        url = (
            link_el.attrib.get("href", f"https://www.youtube.com/watch?v={video_id}")
            if link_el is not None
            else f"https://www.youtube.com/watch?v={video_id}"
        )
        published = pub_el.text.strip() if pub_el is not None and pub_el.text else None
        description = desc_el.text.strip() if desc_el is not None and desc_el.text else ""
        views = int(stats_el.attrib["views"]) if stats_el is not None and "views" in stats_el.attrib else None
        likes = int(rating_el.attrib["count"]) if rating_el is not None and "count" in rating_el.attrib else None

        if views is not None and views > 0:
            all_views.append(views)

        raw_records.append(
            {
                "video_id": video_id,
                "title": title,
                "url": url,
                "published": published,
                "description": description,
                "views": views,
                "likes": likes,
            }
        )

    median_views = float(statistics.median(all_views)) if all_views else None
    ref_now = now or _utc_now()
    items: list[TrendItem] = []

    for rec in raw_records:
        age_hours = _compute_age_hours(rec["published"], now=ref_now)
        if age_hours is not None and age_hours > max_age_days * 24:
            continue
        combined_text = f"{rec['title']} {rec['description']}"
        items.append(
            TrendItem(
                item_id=f"yt_rss:{rec['video_id']}",
                source="youtube_rss",
                market=channel.market,
                title=rec["title"],
                url=rec["url"],
                author_name=channel.name,
                author_handle=channel.handle,
                published_at=rec["published"],
                age_hours=age_hours,
                views=rec["views"],
                likes=rec["likes"],
                author_followers=channel.subscriber_estimate,
                channel_median_views=median_views,
                archetype_hint=channel.archetype_hint,
                description=rec["description"][:800],
                hashtags=_extract_hashtags(combined_text),
            )
        )
    return items


def collect_youtube_rss_watchlist(
    channels: list[YouTubeSeedChannel],
    max_age_days: int = 21,
    timeout: float = 12.0,
) -> tuple[list[TrendItem], str]:
    """Fetch all YouTube seed channels via free Atom RSS feeds."""
    items: list[TrendItem] = []
    ok_count = 0
    err_count = 0
    headers = {"User-Agent": DEFAULT_USER_AGENT}

    with httpx.Client(headers=headers, timeout=timeout, follow_redirects=True) as client:
        for ch in channels:
            feed_url = f"https://www.youtube.com/feeds/videos.xml?channel_id={ch.channel_id}"
            try:
                resp = client.get(feed_url)
                if resp.status_code != 200:
                    err_count += 1
                    continue
                ch_items = parse_youtube_rss_xml(resp.text, ch, max_age_days=max_age_days)
                items.extend(ch_items)
                ok_count += 1
            except Exception:
                err_count += 1

    status = f"OK ({ok_count}/{len(channels)} kênh, {len(items)} video <= {max_age_days} ngày, lỗi: {err_count})"
    return items, status


def collect_youtube_api_breakouts(
    keywords: list[str],
    days_back: int = 7,
    max_results_per_keyword: int = 15,
    max_duration_sec: int = 180,
    timeout: float = 15.0,
) -> tuple[list[TrendItem], str]:
    """
    Optional Layer 1 booster: uses an isolated FREE YouTube Data API v3 Read-Only API Key
    (YOUTUBE_RADAR_API_KEY) to discover unknown small-account breakout Shorts (views / subs).
    Never uses publisher/.secrets upload OAuth tokens.
    """
    api_key = get_youtube_radar_api_key()
    if not api_key:
        return [], "SKIPPED (chưa cấu hình YOUTUBE_RADAR_API_KEY trong tiktok_trend_radar_bot/.env)"

    published_after = (_utc_now() - timedelta(days=days_back)).strftime("%Y-%m-%dT%H:%M:%SZ")
    headers = {"User-Agent": DEFAULT_USER_AGENT}
    discovered_ids: dict[str, dict[str, Any]] = {}
    quota_units_est = 0

    with httpx.Client(headers=headers, timeout=timeout) as client:
        for kw in keywords[:10]:  # Hard cap to stay <= 1,000 units/run (10% of daily free 10k quota)
            is_vi_kw = bool(
                re.search(
                    r"[àáạảãâầấậẩẫăằắặẳẵđèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹ]",
                    kw.lower(),
                )
            )
            params = {
                "part": "snippet",
                "q": kw,
                "type": "video",
                "videoDuration": "short",
                "order": "viewCount",
                "publishedAfter": published_after,
                "relevanceLanguage": "vi" if is_vi_kw else "en",
                "maxResults": min(50, max_results_per_keyword),
                "key": api_key,
            }
            resp = client.get("https://www.googleapis.com/youtube/v3/search", params=params)
            quota_units_est += 100
            if resp.status_code != 200:
                continue
            for entry in resp.json().get("items", []):
                vid = entry.get("id", {}).get("videoId")
                if vid and vid not in discovered_ids:
                    discovered_ids[vid] = {"snippet": entry.get("snippet", {}), "keyword": kw}

        if not discovered_ids:
            return [], f"OK (0 video mới, ~{quota_units_est} units)"

        # Batch fetch statistics & duration (1 unit per 50 videos)
        video_list = list(discovered_ids.keys())
        video_details: dict[str, dict[str, Any]] = {}
        channel_ids: set[str] = set()
        for i in range(0, len(video_list), 50):
            chunk = video_list[i : i + 50]
            r = client.get(
                "https://www.googleapis.com/youtube/v3/videos",
                params={"part": "snippet,statistics,contentDetails", "id": ",".join(chunk), "key": api_key},
            )
            quota_units_est += 1
            if r.status_code != 200:
                continue
            for item in r.json().get("items", []):
                vid = item.get("id")
                if vid:
                    video_details[vid] = item
                    cid = item.get("snippet", {}).get("channelId")
                    if cid:
                        channel_ids.add(cid)

        # Batch fetch subscriber counts (1 unit per 50 channels)
        channel_subs: dict[str, int | None] = {}
        cid_list = list(channel_ids)
        for i in range(0, len(cid_list), 50):
            chunk = cid_list[i : i + 50]
            r = client.get(
                "https://www.googleapis.com/youtube/v3/channels",
                params={"part": "statistics", "id": ",".join(chunk), "key": api_key},
            )
            quota_units_est += 1
            if r.status_code != 200:
                continue
            for ch in r.json().get("items", []):
                cid = ch.get("id")
                sub_str = ch.get("statistics", {}).get("subscriberCount")
                channel_subs[cid] = int(sub_str) if sub_str and sub_str.isdigit() else None

    ref_now = _utc_now()
    items: list[TrendItem] = []
    for vid, detail in video_details.items():
        snippet = detail.get("snippet", {})
        stats = detail.get("statistics", {})
        dur_sec = _parse_iso8601_duration(detail.get("contentDetails", {}).get("duration", ""))
        if dur_sec is not None and dur_sec > max_duration_sec:
            continue
        pub = snippet.get("publishedAt")
        title = snippet.get("title", "")
        desc = snippet.get("description", "")
        cid = snippet.get("channelId", "")
        views = int(stats["viewCount"]) if str(stats.get("viewCount", "")).isdigit() else None
        likes = int(stats["likeCount"]) if str(stats.get("likeCount", "")).isdigit() else None
        comments = int(stats["commentCount"]) if str(stats.get("commentCount", "")).isdigit() else None
        market: MarketRegion = "VN" if re.search(r"[àáạảãâầấậẩẫăằắặẳẵđèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹ]", f"{title} {desc}".lower()) else "GLOBAL"

        items.append(
            TrendItem(
                item_id=f"yt_api:{vid}",
                source="youtube_api",
                market=market,
                title=title,
                url=f"https://www.youtube.com/shorts/{vid}" if (dur_sec or 999) <= 65 else f"https://www.youtube.com/watch?v={vid}",
                author_name=snippet.get("channelTitle", ""),
                published_at=pub,
                age_hours=_compute_age_hours(pub, now=ref_now),
                duration_sec=dur_sec,
                views=views,
                likes=likes,
                comments=comments,
                author_followers=channel_subs.get(cid),
                description=desc[:800],
                hashtags=_extract_hashtags(f"{title} {desc}"),
                raw_extra={"matched_keyword": discovered_ids[vid]["keyword"]},
            )
        )

    return items, f"OK ({len(items)} Shorts/short videos từ {len(keywords[:10])} từ khóa, ~{quota_units_est} units)"


def parse_google_trends_rss(xml_text: str, limit: int = 12) -> list[dict[str, str]]:
    """Parse Google Trends Daily RSS feed (VN/US, 0 API key)."""
    root = ET.fromstring(xml_text)
    results: list[dict[str, str]] = []
    for item in root.findall(".//item")[:limit]:
        title = (item.findtext("title") or "").strip()
        traffic = (item.findtext("ht:approx_traffic", namespaces=GTRENDS_NS) or "").strip()
        news_title = (item.findtext(".//ht:news_item_title", namespaces=GTRENDS_NS) or "").strip()
        if title:
            results.append({"topic": title, "traffic": traffic, "headline": news_title})
    return results


def collect_google_trends(geos: list[str], timeout: float = 10.0) -> tuple[dict[str, list[dict[str, str]]], str]:
    """Fetch macro search spikes from Google Trends RSS (VN, US)."""
    out: dict[str, list[dict[str, str]]] = {}
    ok = 0
    headers = {"User-Agent": DEFAULT_USER_AGENT}
    with httpx.Client(headers=headers, timeout=timeout, follow_redirects=True) as client:
        for geo in geos:
            url = f"https://trends.google.com/trending/rss?geo={geo}"
            try:
                resp = client.get(url)
                if resp.status_code == 200:
                    out[geo] = parse_google_trends_rss(resp.text)
                    ok += 1
            except Exception:
                out[geo] = []
    return out, f"OK ({ok}/{len(geos)} quốc gia: {', '.join(geos)})"


def collect_google_news_ai_signals(
    queries: list[dict[str, str]],
    limit_per_query: int = 6,
    timeout: float = 10.0,
) -> tuple[list[TrendItem], str]:
    """Fetch early AI video trend articles/breakouts from Google News RSS (0 API key)."""
    items: list[TrendItem] = []
    seen_titles: set[str] = set()
    headers = {"User-Agent": DEFAULT_USER_AGENT}
    ref_now = _utc_now()

    with httpx.Client(headers=headers, timeout=timeout, follow_redirects=True) as client:
        for q in queries:
            query_str = q.get("query", "")
            hl = q.get("hl", "en-US")
            gl = q.get("gl", "US")
            ceid = q.get("ceid", "US:en")
            market: MarketRegion = "VN" if gl.upper() == "VN" else "GLOBAL"
            url = f"https://news.google.com/rss/search?q={quote_plus(query_str)}&hl={hl}&gl={gl}&ceid={ceid}"
            try:
                resp = client.get(url)
                if resp.status_code != 200:
                    continue
                root = ET.fromstring(resp.text)
                for entry in root.findall(".//item")[:limit_per_query]:
                    title = (entry.findtext("title") or "").strip()
                    link = (entry.findtext("link") or "").strip()
                    pub = (entry.findtext("pubDate") or "").strip()
                    if not title or title.lower() in seen_titles:
                        continue
                    seen_titles.add(title.lower())
                    items.append(
                        TrendItem(
                            item_id=f"gnews:{abs(hash(title))}",
                            source="google_news_rss",
                            market=market,
                            title=title,
                            url=link,
                            author_name="Google News",
                            published_at=pub,
                            age_hours=_compute_age_hours(pub, now=ref_now),
                            raw_extra={"query": query_str},
                        )
                    )
            except Exception:
                continue

    return items, f"OK ({len(items)} tín hiệu tin tức AI video từ {len(queries)} truy vấn)"


def collect_hackernews_ai_signals(
    queries: list[str],
    days_back: int = 14,
    hits_per_query: int = 5,
    timeout: float = 10.0,
) -> tuple[list[TrendItem], str]:
    """Fetch emerging AI video model / open-source tool launches via free HN Algolia API."""
    items: list[TrendItem] = []
    seen_ids: set[str] = set()
    min_ts = int((_utc_now() - timedelta(days=days_back)).timestamp())
    headers = {"User-Agent": DEFAULT_USER_AGENT}
    ref_now = _utc_now()

    with httpx.Client(headers=headers, timeout=timeout) as client:
        for q in queries:
            try:
                resp = client.get(
                    "https://hn.algolia.com/api/v1/search",
                    params={
                        "query": q,
                        "tags": "story",
                        "numericFilters": f"created_at_i>{min_ts}",
                        "hitsPerPage": hits_per_query,
                    },
                )
                if resp.status_code != 200:
                    continue
                for hit in resp.json().get("hits", []):
                    oid = str(hit.get("objectID", ""))
                    if not oid or oid in seen_ids:
                        continue
                    seen_ids.add(oid)
                    title = (hit.get("title") or "").strip()
                    url = hit.get("url") or f"https://news.ycombinator.com/item?id={oid}"
                    points = int(hit.get("points") or 0)
                    num_comments = int(hit.get("num_comments") or 0)
                    created_at = hit.get("created_at")
                    if points < 5:
                        continue
                    items.append(
                        TrendItem(
                            item_id=f"hn:{oid}",
                            source="hackernews_api",
                            market="GLOBAL",
                            title=title,
                            url=url,
                            author_name=str(hit.get("author") or "HN"),
                            published_at=created_at,
                            age_hours=_compute_age_hours(created_at, now=ref_now),
                            likes=points,
                            comments=num_comments,
                            archetype_hint="ai_tool_workflow_carousel",
                            raw_extra={"query": q},
                        )
                    )
            except Exception:
                continue

    return items, f"OK ({len(items)} tín hiệu công nghệ/model AI mới trong {days_back} ngày)"


def resolve_youtube_channel_id(handle: str, timeout: float = 10.0) -> str | None:
    """Resolve a public YouTube @handle to its UC... channel ID via RSS autodiscovery link."""
    clean = handle.strip()
    if not clean.startswith("@"):
        clean = f"@{clean}"
    try:
        resp = httpx.get(
            f"https://www.youtube.com/{clean}",
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=timeout,
            follow_redirects=True,
        )
        if resp.status_code != 200:
            return None
        match = re.search(r"feeds/videos\.xml\?channel_id=(UC[\w-]+)", resp.text)
        return match.group(1) if match else None
    except Exception:
        return None
