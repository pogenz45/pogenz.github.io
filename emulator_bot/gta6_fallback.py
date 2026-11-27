from __future__ import annotations

import html
import json
import os
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any

import requests

from emulator_bot.config import GTA6_TOPICS_BANK_PATH, OUTPUT_ROOT, PUBLISHER_DIR
from emulator_bot.schemas import ScoreBreakdown, ScoredUpdate, UpdateItem

YOUTUBE_TOKEN_PATH = PUBLISHER_DIR / ".secrets" / "youtube_token.json"
YOUTUBE_CLIENT_SECRET_PATH = PUBLISHER_DIR / ".secrets" / "youtube_client_secret.json"

DEFAULT_YT_QUERIES: tuple[str, ...] = (
    "GTA 6 easter eggs hidden details",
    "GTA 6 hidden mechanics cool features",
)

DEFAULT_FB_PUBLIC_RSS_URLS: tuple[tuple[str, str], ...] = (
    (
        "facebook_public_gta6",
        "https://news.google.com/rss/search?q=site:facebook.com+%22GTA+6%22&hl=en-US&gl=US&ceid=US:en",
    ),
    (
        "community_gta6_breakdowns",
        "https://news.google.com/rss/search?q=%22GTA+6%22+(%22easter+egg%22+OR+%22hidden+detail%22+OR+%22feature%22)+when:14d&hl=en-US&gl=US&ceid=US:en",
    ),
)

PUBLIC_YOUTUBE_FALLBACK_FEEDS: tuple[tuple[str, str], ...] = (
    ("IGN", "https://www.youtube.com/feeds/videos.xml?channel_id=UCKy1dAqELo0zrOtPkf0eTMw"),
)

ATOM_NS = {"atom": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}


def _parse_dt(raw: str | None) -> datetime | None:
    if not raw:
        return None
    s = raw.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(s)
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        pass
    try:
        dt = parsedate_to_datetime(s)
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return None


def _get_youtube_access_token(session: requests.Session, timeout: int = 12) -> str | None:
    """Refresh OAuth2 access token via official Google OAuth2 endpoint using existing youtube.readonly token."""
    if not YOUTUBE_TOKEN_PATH.exists():
        return None
    try:
        tok = json.loads(YOUTUBE_TOKEN_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None

    client_id = tok.get("client_id")
    client_secret = tok.get("client_secret")
    refresh_token = tok.get("refresh_token")

    if (not client_id or not client_secret) and YOUTUBE_CLIENT_SECRET_PATH.exists():
        try:
            cs = json.loads(YOUTUBE_CLIENT_SECRET_PATH.read_text(encoding="utf-8"))
            block = cs.get("installed") or cs.get("web") or {}
            client_id = client_id or block.get("client_id")
            client_secret = client_secret or block.get("client_secret")
        except (OSError, json.JSONDecodeError):
            pass

    if refresh_token and client_id and client_secret:
        try:
            r = session.post(
                "https://oauth2.googleapis.com/token",
                data={
                    "client_id": client_id,
                    "client_secret": client_secret,
                    "refresh_token": refresh_token,
                    "grant_type": "refresh_token",
                },
                timeout=timeout,
            )
            if r.status_code == 200:
                access = r.json().get("access_token")
                if access:
                    return str(access)
        except requests.RequestException:
            pass

    return str(tok.get("token") or "") or None


def fetch_youtube_gta6_sources(
    session: requests.Session | None = None,
    *,
    queries: tuple[str, ...] = DEFAULT_YT_QUERIES,
    max_per_query: int = 5,
    timeout: int = 12,
) -> list[dict[str, Any]]:
    """
    Phân tích các video GTA 6 Easter Eggs & Hidden Features nổi bật trên YouTube
    qua YouTube Data API v3 chính thức (youtube.readonly), fallback sang public YouTube Atom RSS.
    """
    sess = session or requests.Session()
    results: list[dict[str, Any]] = []
    seen_ids: set[str] = set()

    access_token = _get_youtube_access_token(sess, timeout=timeout)
    if access_token:
        headers = {"Authorization": f"Bearer {access_token}"}
        published_after = (datetime.now(timezone.utc) - timedelta(days=45)).strftime("%Y-%m-%dT%H:%M:%SZ")
        video_ids: list[str] = []

        for q in queries:
            try:
                r = sess.get(
                    "https://www.googleapis.com/youtube/v3/search",
                    headers=headers,
                    params={
                        "part": "snippet",
                        "q": q,
                        "type": "video",
                        "order": "relevance",
                        "maxResults": max_per_query,
                        "publishedAfter": published_after,
                    },
                    timeout=timeout,
                )
                if r.status_code != 200:
                    continue
                for item in r.json().get("items", []):
                    vid = item.get("id", {}).get("videoId")
                    if vid and vid not in seen_ids:
                        seen_ids.add(vid)
                        video_ids.append(vid)
            except requests.RequestException:
                continue

        if video_ids:
            try:
                rv = sess.get(
                    "https://www.googleapis.com/youtube/v3/videos",
                    headers=headers,
                    params={
                        "part": "snippet,statistics",
                        "id": ",".join(video_ids[:15]),
                    },
                    timeout=timeout,
                )
                if rv.status_code == 200:
                    for v in rv.json().get("items", []):
                        sn = v.get("snippet", {})
                        st = v.get("statistics", {})
                        vid = str(v.get("id", ""))
                        thumbs = sn.get("thumbnails", {})
                        thumb_url = (
                            (thumbs.get("maxres") or {}).get("url")
                            or (thumbs.get("high") or {}).get("url")
                            or f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"
                        )
                        results.append(
                            {
                                "platform": "youtube",
                                "video_id": vid,
                                "title": str(sn.get("title") or ""),
                                "channel": str(sn.get("channelTitle") or "YouTube"),
                                "url": f"https://www.youtube.com/watch?v={vid}",
                                "thumbnail_url": thumb_url,
                                "published_at": sn.get("publishedAt"),
                                "views": int(st.get("viewCount") or 0),
                                "likes": int(st.get("likeCount") or 0),
                                "description": str(sn.get("description") or "")[:900],
                                "tags": list(sn.get("tags") or [])[:12],
                                "via": "youtube_data_api_v3",
                            }
                        )
            except requests.RequestException:
                pass

    # Fallback: public YouTube Atom RSS if OAuth API was unavailable
    if not results:
        for ch_name, feed_url in PUBLIC_YOUTUBE_FALLBACK_FEEDS:
            try:
                r = sess.get(feed_url, headers={"User-Agent": "EmulatorNewsBot/1.2"}, timeout=timeout)
                if r.status_code != 200:
                    continue
                root = ET.fromstring(r.text)
                for entry in root.findall("atom:entry", ATOM_NS):
                    title = html.unescape((entry.findtext("atom:title", default="", namespaces=ATOM_NS) or "").strip())
                    if "gta" not in title.lower() and "grand theft auto" not in title.lower():
                        continue
                    vid = (entry.findtext("yt:videoId", default="", namespaces=ATOM_NS) or "").strip()
                    pub = entry.findtext("atom:published", default="", namespaces=ATOM_NS)
                    results.append(
                        {
                            "platform": "youtube",
                            "video_id": vid,
                            "title": title,
                            "channel": ch_name,
                            "url": f"https://www.youtube.com/watch?v={vid}" if vid else feed_url,
                            "thumbnail_url": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg" if vid else "",
                            "published_at": pub,
                            "views": 0,
                            "likes": 0,
                            "description": title,
                            "tags": ["gta6"],
                            "via": "youtube_public_atom",
                        }
                    )
            except (requests.RequestException, ET.ParseError):
                continue

    results.sort(key=lambda x: x.get("views", 0), reverse=True)
    return results


def fetch_facebook_gta6_sources(
    session: requests.Session | None = None,
    *,
    max_items: int = 8,
    timeout: int = 12,
) -> list[dict[str, Any]]:
    """
    Phân tích chủ đề GTA 6 Easter Eggs / Features nổi bật trên Facebook & cộng đồng:
    - Nếu người dùng cấu hình META_ACCESS_TOKEN + GTA6_FB_PAGE_IDS -> gọi chính thức Meta Graph API.
    - Mặc định luôn dùng nguồn công khai được lập chỉ mục hợp lệ (Google News RSS site:facebook.com + bài tổng hợp).
    - Tuyệt đối KHÔNG vượt login wall hay CAPTCHA của facebook.com.
    """
    sess = session or requests.Session()
    results: list[dict[str, Any]] = []

    meta_token = os.getenv("META_ACCESS_TOKEN", "").strip()
    page_ids = [p.strip() for p in os.getenv("GTA6_FB_PAGE_IDS", "").split(",") if p.strip()]
    if meta_token and page_ids:
        for pid in page_ids[:5]:
            try:
                r = sess.get(
                    f"https://graph.facebook.com/v20.0/{pid}/posts",
                    params={
                        "fields": "message,permalink_url,created_time",
                        "limit": 10,
                        "access_token": meta_token,
                    },
                    timeout=timeout,
                )
                if r.status_code != 200:
                    continue
                for post in r.json().get("data", []):
                    msg = str(post.get("message") or "").strip()
                    if not msg or ("gta 6" not in msg.lower() and "gta vi" not in msg.lower()):
                        continue
                    results.append(
                        {
                            "platform": "facebook",
                            "title": msg.splitlines()[0][:140],
                            "channel": f"Facebook Page {pid}",
                            "url": str(post.get("permalink_url") or f"https://www.facebook.com/{pid}"),
                            "published_at": post.get("created_time"),
                            "description": msg[:600],
                            "via": "meta_graph_api",
                        }
                    )
            except requests.RequestException:
                continue

    # Public indexed Facebook posts + community GTA 6 easter-egg breakdowns (sanctioned RSS)
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    for tag, rss_url in DEFAULT_FB_PUBLIC_RSS_URLS:
        try:
            r = sess.get(rss_url, headers=headers, timeout=timeout)
            if r.status_code != 200:
                continue
            root = ET.fromstring(r.text)
            for item in root.findall("./channel/item")[:max_items]:
                title = html.unescape((item.findtext("title") or "").strip())
                link = (item.findtext("link") or "").strip()
                pub = item.findtext("pubDate") or ""
                if not title:
                    continue
                is_fb = tag == "facebook_public_gta6" or "facebook" in title.lower()
                results.append(
                    {
                        "platform": "facebook" if is_fb else "web_breakdown",
                        "title": title,
                        "channel": "Facebook Public Index" if is_fb else "Gaming Breakdown",
                        "url": link,
                        "published_at": pub,
                        "description": title,
                        "via": tag,
                    }
                )
        except (requests.RequestException, ET.ParseError):
            continue

    return results[: max_items * 2]


def load_gta6_topics_bank(bank_path: Path = GTA6_TOPICS_BANK_PATH) -> list[dict[str, Any]]:
    if not bank_path.exists():
        return []
    raw = json.loads(bank_path.read_text(encoding="utf-8"))
    topics = raw.get("topics", [])
    return topics if isinstance(topics, list) else []


def _score_topic_against_sources(
    topic: dict[str, Any],
    yt_sources: list[dict[str, Any]],
    fb_sources: list[dict[str, Any]],
) -> tuple[int, list[dict[str, Any]], list[str]]:
    """Chấm mức độ cộng hưởng giữa 1 chủ đề GTA 6 và các nguồn YouTube/Facebook thực tế vừa quét."""
    kws = [k.lower() for k in topic.get("match_keywords", [])]
    matched_sources: list[dict[str, Any]] = []
    matched_signals: list[str] = []
    bonus = 0

    for src in yt_sources:
        blob = f"{src.get('title', '')} {src.get('description', '')} {' '.join(src.get('tags', []))}".lower()
        hits = [kw for kw in kws if kw in blob]
        if hits:
            matched_sources.append(src)
            views = int(src.get("views") or 0)
            bonus += 10 if views >= 500_000 else 6
            matched_signals.append(f"YouTube '{src.get('channel')}' ({views:,} views)")
            if len(matched_sources) >= 3:
                break

    fb_matches = 0
    for src in fb_sources:
        blob = f"{src.get('title', '')} {src.get('description', '')}".lower()
        hits = [kw for kw in kws if kw in blob]
        if hits:
            matched_sources.append(src)
            fb_matches += 1
            bonus += 6 if src.get("platform") == "facebook" else 4
            matched_signals.append(f"{src.get('channel')}: {src.get('title', '')[:48]}")
            if fb_matches >= 2:
                break

    # If no keyword overlap, still cite the top trending YouTube & Facebook sources analyzed in this session
    if not matched_sources:
        if yt_sources:
            matched_sources.append(yt_sources[0])
            matched_signals.append(f"YouTube top trend: {yt_sources[0].get('channel')}")
        if fb_sources:
            matched_sources.append(fb_sources[0])
            matched_signals.append(f"Facebook/Web trend: {fb_sources[0].get('channel')}")

    return min(25, bonus), matched_sources, matched_signals


def select_gta6_fallback_candidate(
    *,
    seen_uids: set[str],
    bank_path: Path = GTA6_TOPICS_BANK_PATH,
    save_snapshot: bool = True,
    yt_sources: list[dict[str, Any]] | None = None,
    fb_sources: list[dict[str, Any]] | None = None,
) -> ScoredUpdate | None:
    """
    Khi quét nguồn Switch / Android Port / iOS Port không thấy tin mới đạt ngưỡng,
    tự động phân tích nguồn YouTube + Facebook về Easter Eggs & Tính năng hay của GTA 6,
    chọn 1 chủ đề chưa từng làm video và trả về ScoredUpdate sẵn sàng render Remotion v4.
    """
    sess = requests.Session()
    live_yt = yt_sources if yt_sources is not None else fetch_youtube_gta6_sources(sess)
    live_fb = fb_sources if fb_sources is not None else fetch_facebook_gta6_sources(sess)

    if save_snapshot:
        OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
        snapshot_path = OUTPUT_ROOT / "latest_gta6_sources.json"
        snapshot_path.write_text(
            json.dumps(
                {
                    "analyzed_at": datetime.now(timezone.utc).isoformat(),
                    "youtube_count": len(live_yt),
                    "facebook_and_breakdown_count": len(live_fb),
                    "youtube_sources": live_yt[:10],
                    "facebook_sources": live_fb[:10],
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )

    topics = load_gta6_topics_bank(bank_path)
    best_pair: tuple[int, dict[str, Any], list[dict[str, Any]], list[str]] | None = None

    for topic in topics:
        uid = f"gta6_fallback:{topic['slug']}"
        if uid in seen_uids:
            continue
        bonus, matched_srcs, signals = _score_topic_against_sources(topic, live_yt, live_fb)
        # Base score 78..98 depending on live YouTube + Facebook resonance
        total = min(98, 76 + bonus)
        if best_pair is None or total > best_pair[0]:
            best_pair = (total, topic, matched_srcs, signals)

    if best_pair is not None:
        total_score, topic, matched_srcs, signals = best_pair
        top_yt = next((s for s in matched_srcs if s.get("platform") == "youtube"), None) or (live_yt[0] if live_yt else None)
        primary_url = (top_yt or {}).get("url") or "https://www.youtube.com/results?search_query=GTA+6+easter+eggs"
        thumb_url = (top_yt or {}).get("thumbnail_url") or ""

        item = UpdateItem(
            uid=f"gta6_fallback:{topic['slug']}",
            source_id="gta6_fallback",
            group="gta6_fallback",
            source_name="GTA 6 Secrets & Features (YouTube + Facebook)",
            platform="GTA 6 · YouTube & Facebook",
            title=topic["title"],
            version="gta6",
            published_at=datetime.now(timezone.utc),
            url=primary_url,
            raw_summary=topic["beat1_narration"] + "\n" + topic["beat2_narration"],
            highlights=[b.lstrip("• ").strip() for b in topic.get("card1_bullets", [])],
            extra={
                "fallback_mode": True,
                "category": topic.get("category", "easter_egg"),
                "topic_data": topic,
                "thumbnail_url": thumb_url,
                "analyzed_sources": [
                    {
                        "platform": s.get("platform"),
                        "channel": s.get("channel"),
                        "title": s.get("title"),
                        "url": s.get("url"),
                        "views": s.get("views", 0),
                    }
                    for s in matched_srcs[:5]
                ],
                "youtube_analyzed_count": len(live_yt),
                "facebook_analyzed_count": len(live_fb),
            },
        )
        score = ScoreBreakdown(
            freshness=23,
            platform_heat=25,
            user_value=min(35, 22 + len(signals) * 3),
            visual_proof=14 if thumb_url else 11,
            total=max(82, total_score),
            matched_signals=["Fallback GTA 6 (YouTube + Facebook)", *signals[:4]],
        )
        return ScoredUpdate(item=item, score=score, is_seen=False)

    # Dynamic fallback if all bank topics have already been published: pick newest unseen YouTube video!
    for yt_src in live_yt:
        vid = yt_src.get("video_id")
        if not vid:
            continue
        uid = f"gta6_fallback:yt_{vid}"
        if uid in seen_uids:
            continue
        fb_cite = live_fb[0] if live_fb else None
        item = UpdateItem(
            uid=uid,
            source_id="gta6_fallback",
            group="gta6_fallback",
            source_name="GTA 6 Secrets & Features (YouTube + Facebook)",
            platform="GTA 6 · YouTube & Facebook",
            title=str(yt_src.get("title") or "GTA 6 Easter Eggs & Hidden Features"),
            version=vid[:8],
            published_at=_parse_dt(yt_src.get("published_at")) or datetime.now(timezone.utc),
            url=str(yt_src.get("url") or ""),
            raw_summary=str(yt_src.get("description") or yt_src.get("title") or ""),
            highlights=[
                f"Nguồn YouTube: {yt_src.get('channel')} ({int(yt_src.get('views') or 0):,} lượt xem)",
                str(yt_src.get("title") or "")[:140],
                f"Đối chiếu cộng đồng: {(fb_cite or {}).get('title', 'GTA 6 Leonida Breakdown')[:120]}",
            ],
            extra={
                "fallback_mode": True,
                "dynamic_youtube": True,
                "thumbnail_url": yt_src.get("thumbnail_url", ""),
                "analyzed_sources": [yt_src] + ([fb_cite] if fb_cite else []),
                "youtube_analyzed_count": len(live_yt),
                "facebook_analyzed_count": len(live_fb),
            },
        )
        score = ScoreBreakdown(
            freshness=22,
            platform_heat=25,
            user_value=24,
            visual_proof=13,
            total=84,
            matched_signals=[
                "Dynamic GTA 6 YouTube + Facebook",
                f"YouTube {yt_src.get('channel')} ({int(yt_src.get('views') or 0):,} views)",
            ],
        )
        return ScoredUpdate(item=item, score=score, is_seen=False)

    return None
