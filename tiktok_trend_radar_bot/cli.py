from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime
import json
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tiktok_trend_radar_bot.collectors import (
    collect_google_news_ai_signals,
    collect_google_trends,
    collect_hackernews_ai_signals,
    collect_youtube_api_breakouts,
    collect_youtube_rss_watchlist,
    resolve_youtube_channel_id,
)
from tiktok_trend_radar_bot.config import (
    DEFAULT_WATCHLIST_PATH,
    ENV_PATH,
    OUTPUT_ROOT,
    get_youtube_radar_api_key,
)
from tiktok_trend_radar_bot.schemas import (
    DailyRadarReport,
    ScoredTrend,
    TikTokVerificationEntry,
    WatchlistConfig,
)
from tiktok_trend_radar_bot.scoring import score_trend_item
from tiktok_trend_radar_bot.upgrader import (
    build_upgrade_blueprint,
    render_daily_radar_markdown,
    render_upgrade_blueprint_markdown,
)


def _cmd_doctor(args: argparse.Namespace) -> int:
    watchlist_ok = DEFAULT_WATCHLIST_PATH.exists()
    yt_key_set = bool(get_youtube_radar_api_key())
    report = {
        "bot": "tiktok_trend_radar_bot",
        "mode": "$0 Free 3-Layer Combo",
        "watchlist_path": str(DEFAULT_WATCHLIST_PATH),
        "watchlist_exists": watchlist_ok,
        "output_root": str(OUTPUT_ROOT),
        "env_file_exists": ENV_PATH.exists(),
        "youtube_radar_api_key_configured": yt_key_set,
        "layer1_free_sources_always_ready": [
            "youtube_rss (0 API key, 0 quota)",
            "google_trends_rss (VN + US, 0 API key)",
            "google_news_rss (AI video radar, 0 API key)",
            "hackernews_api (emerging AI video models, 0 API key)",
        ],
        "layer1_optional_free_booster": (
            "youtube_api (READY)"
            if yt_key_set
            else "youtube_api (chưa gắn YOUTUBE_RADAR_API_KEY miễn phí — tùy chọn nâng cấp sau)"
        ),
        "layer2_tiktok_verification": "browser subagent (TikTok Creative Center + Watchlist, không vượt CAPTCHA)",
        "layer3_upgrade_engine": "Beat-the-Original 5-Axis Matrix -> liên thông Bot_tiktok_format_deep_analyzer & xưởng dựng sẵn có",
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if watchlist_ok else 1


def _cmd_watchlist(args: argparse.Namespace) -> int:
    wl = WatchlistConfig.load_json(Path(args.watchlist))
    print(f"Watchlist ({wl.updated_at}):")
    print(f"- YouTube Seed Channels (RSS Free): {len(wl.youtube_seed_channels)}")
    for ch in wl.youtube_seed_channels:
        print(f"  * {ch.handle} ({ch.channel_id}) [{ch.archetype_hint}]")
    print(f"- TikTok Seed Channels (Layer 2 Browser): {len(wl.tiktok_seed_channels)}")
    for tt in wl.tiktok_seed_channels:
        print(f"  * {tt.handle} [{tt.market} / {tt.archetype_hint}]")
    print(f"- YouTube API Keywords: {len(wl.youtube_api_keywords)}")
    print(f"- TikTok Search Keywords VN/Global: {len(wl.tiktok_search_keywords_vn)}/{len(wl.tiktok_search_keywords_global)}")
    return 0


def _cmd_resolve_yt(args: argparse.Namespace) -> int:
    cid = resolve_youtube_channel_id(args.handle)
    if not cid:
        print(f"Không tìm thấy channel_id RSS cho {args.handle}", file=sys.stderr)
        return 1
    print(json.dumps({"handle": args.handle, "channel_id": cid}, ensure_ascii=False))
    return 0


def _cmd_scan(args: argparse.Namespace) -> int:
    wl = WatchlistConfig.load_json(Path(args.watchlist))
    run_date = args.date or datetime.now().strftime("%Y-%m-%d")
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    source_status: dict[str, str] = {}
    sources_used: list[str] = []
    raw_video_items = []
    early_signals = []
    macro_trends: dict[str, list[dict[str, str]]] = {}

    # Layer 1A: YouTube RSS Watchlist (always $0, 0 quota)
    yt_rss_items, yt_rss_status = collect_youtube_rss_watchlist(
        wl.youtube_seed_channels,
        max_age_days=args.max_age_days,
    )
    source_status["youtube_rss"] = yt_rss_status
    sources_used.append("youtube_rss")
    raw_video_items.extend(yt_rss_items)

    # Layer 1B: Optional Free YouTube Data API v3 Breakout Search
    if not args.skip_youtube_api:
        yt_api_items, yt_api_status = collect_youtube_api_breakouts(
            wl.youtube_api_keywords,
            days_back=min(args.max_age_days, 14),
        )
        source_status["youtube_api"] = yt_api_status
        if yt_api_items:
            sources_used.append("youtube_api")
            raw_video_items.extend(yt_api_items)

    # Layer 1C: Google Trends RSS (VN + US)
    if not args.skip_macro:
        macro_trends, gt_status = collect_google_trends(wl.google_trends_geos)
        source_status["google_trends_rss"] = gt_status
        sources_used.append("google_trends_rss")

    # Layer 1D: Google News AI Video Radar
    if not args.skip_news and wl.google_news_queries:
        gnews_items, gnews_status = collect_google_news_ai_signals(wl.google_news_queries)
        source_status["google_news_rss"] = gnews_status
        sources_used.append("google_news_rss")
        early_signals.extend(gnews_items)

    # Layer 1E: HackerNews AI Video Tech Radar
    if not args.skip_hn and wl.hackernews_queries:
        hn_items, hn_status = collect_hackernews_ai_signals(wl.hackernews_queries)
        source_status["hackernews_api"] = hn_status
        sources_used.append("hackernews_api")
        early_signals.extend(hn_items)

    # Optional Layer 2: Merge existing TikTok verification JSON if supplied
    tiktok_verifications: list[TikTokVerificationEntry] = []
    if args.tiktok_json:
        tk_path = Path(args.tiktok_json)
        if tk_path.exists():
            payload = json.loads(tk_path.read_text(encoding="utf-8"))
            entries = payload if isinstance(payload, list) else payload.get("verifications", [])
            for raw_entry in entries:
                ver = TikTokVerificationEntry.model_validate(raw_entry)
                tiktok_verifications.append(ver)
                raw_video_items.extend(ver.observed_videos)
            source_status["tiktok_browser"] = f"OK ({len(tiktok_verifications)} cụm định dạng đã kiểm chứng trực tiếp)"
            sources_used.append("tiktok_browser")

    # Deduplicate by URL & Score
    deduped = {}
    for item in raw_video_items:
        if item.url not in deduped:
            deduped[item.url] = item

    lang_mode = args.lang_filter or wl.language_filter
    scored_all: list[ScoredTrend] = [
        score_trend_item(
            it,
            exclude_keywords=wl.exclude_noise_keywords,
            language_filter=lang_mode,
        )
        for it in deduped.values()
    ]
    noise_count = sum(1 for s in scored_all if s.is_noise)
    valid_scored = [s for s in scored_all if not s.is_noise]
    valid_scored.sort(key=lambda s: s.score.total_score, reverse=True)

    # Apply per-channel diversity cap so one mega-channel never hogs the radar Top list
    top_n: list[ScoredTrend] = []
    per_channel_count: dict[str, int] = {}
    for entry in valid_scored:
        ch_key = (entry.item.author_handle or entry.item.author_name or entry.item.item_id).lower()
        if args.max_per_channel > 0 and per_channel_count.get(ch_key, 0) >= args.max_per_channel:
            continue
        per_channel_count[ch_key] = per_channel_count.get(ch_key, 0) + 1
        top_n.append(entry)
        if len(top_n) >= args.top:
            break

    cluster_counts = dict(Counter(s.archetype for s in top_n))

    report = DailyRadarReport(
        generated_at=generated_at,
        run_date=run_date,
        sources_used=sources_used,
        source_status=source_status,
        total_raw_items=len(deduped),
        total_filtered_noise=noise_count,
        top_opportunities=top_n,
        archetype_clusters=cluster_counts,
        macro_google_trends=macro_trends,
        early_news_and_tech_signals=early_signals[:20],
        tiktok_verifications=tiktok_verifications,
    )

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / f"daily_radar_{run_date}.json"
    md_path = out_dir / f"daily_radar_{run_date}.md"
    report.save_json(json_path)
    md_path.write_text(render_daily_radar_markdown(report), encoding="utf-8")

    print(f"Saved Daily Radar JSON: {json_path}")
    print(f"Saved Daily Radar Markdown: {md_path}")
    print(f"Raw items: {report.total_raw_items} | Noise filtered: {report.total_filtered_noise} | Top saved: {len(top_n)}")
    for idx, entry in enumerate(top_n[:5], start=1):
        print(
            f"  #{idx} [{entry.score.total_score:.1f}/100] ({entry.archetype}) "
            f"{entry.item.title[:70]} — {entry.item.author_handle or entry.item.author_name}"
        )
    return 0


def _cmd_upgrade(args: argparse.Namespace) -> int:
    report = DailyRadarReport.load_json(Path(args.radar_json))
    if not report.top_opportunities:
        print("ERROR: Báo cáo radar không có cơ hội nào.", file=sys.stderr)
        return 1

    rank_idx = max(1, args.rank) - 1
    if rank_idx >= len(report.top_opportunities):
        print(f"ERROR: rank={args.rank} vượt quá số lượng top ({len(report.top_opportunities)}).", file=sys.stderr)
        return 1

    target = report.top_opportunities[rank_idx]
    matched_ver = None
    if report.tiktok_verifications:
        for ver in report.tiktok_verifications:
            if target.archetype == ver.format_slug or any(v.url == target.item.url for v in ver.observed_videos):
                matched_ver = ver
                break

    blueprint = build_upgrade_blueprint(target, verification=matched_ver)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    md_path = out_dir / f"upgrade_blueprint_{blueprint.slug}.md"
    json_path = out_dir / f"upgrade_blueprint_{blueprint.slug}.json"
    md_path.write_text(render_upgrade_blueprint_markdown(blueprint), encoding="utf-8")
    json_path.write_text(
        json.dumps(blueprint.model_dump(mode="json"), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Saved Upgrade Blueprint MD: {md_path}")
    print(f"Saved Upgrade Blueprint JSON: {json_path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tiktok_trend_radar_bot",
        description="3-Layer ($0 Free Combo) TikTok & Shorts AI Viral Trend Radar Bot",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_doc = sub.add_parser("doctor", help="Kiểm tra trạng thái nguồn miễn phí và cấu hình bot")
    p_doc.set_defaults(func=_cmd_doctor)

    p_wl = sub.add_parser("watchlist", help="Xem danh sách kênh hạt giống & từ khóa theo dõi")
    p_wl.add_argument("--watchlist", default=str(DEFAULT_WATCHLIST_PATH))
    p_wl.set_defaults(func=_cmd_watchlist)

    p_res = sub.add_parser("resolve-yt", help="Tra cứu channel_id RSS miễn phí từ YouTube @handle")
    p_res.add_argument("handle", help="Ví dụ: @IfverseTales")
    p_res.set_defaults(func=_cmd_resolve_yt)

    p_scan = sub.add_parser("scan", help="Chạy quét Radar Lớp 1 ($0) + gộp Lớp 2 TikTok (nếu có)")
    p_scan.add_argument("--watchlist", default=str(DEFAULT_WATCHLIST_PATH))
    p_scan.add_argument("--out-dir", default=str(OUTPUT_ROOT))
    p_scan.add_argument("--date", default="", help="YYYY-MM-DD (mặc định hôm nay)")
    p_scan.add_argument("--max-age-days", type=int, default=21)
    p_scan.add_argument("--top", type=int, default=20)
    p_scan.add_argument("--max-per-channel", type=int, default=2, help="Trần tối đa số video/kênh trong Top để giữ đa dạng")
    p_scan.add_argument("--lang-filter", choices=["vi_en_only", "all"], default="", help="Lọc ngôn ngữ (mặc định theo watchlist: vi_en_only)")
    p_scan.add_argument("--tiktok-json", default="", help="File JSON quan sát Lớp 2 từ TikTok")
    p_scan.add_argument("--skip-youtube-api", action="store_true")
    p_scan.add_argument("--skip-macro", action="store_true")
    p_scan.add_argument("--skip-news", action="store_true")
    p_scan.add_argument("--skip-hn", action="store_true")
    p_scan.set_defaults(func=_cmd_scan)

    p_upg = sub.add_parser("upgrade", help="Sinh Bản Thiết kế Nâng cấp 5 Trục (Lớp 3) từ báo cáo radar")
    p_upg.add_argument("radar_json", help="Đường dẫn tới daily_radar_YYYY-MM-DD.json")
    p_upg.add_argument("--rank", type=int, default=1, help="Thứ hạng cơ hội trong Top (1-based)")
    p_upg.add_argument("--out-dir", default=str(OUTPUT_ROOT))
    p_upg.set_defaults(func=_cmd_upgrade)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
