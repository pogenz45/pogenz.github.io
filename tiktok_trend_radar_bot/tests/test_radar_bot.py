from __future__ import annotations

from datetime import datetime, timezone

from tiktok_trend_radar_bot.collectors import parse_google_trends_rss, parse_youtube_rss_xml
from tiktok_trend_radar_bot.schemas import (
    DailyRadarReport,
    TikTokVerificationEntry,
    TrendItem,
    YouTubeSeedChannel,
)
from tiktok_trend_radar_bot.scoring import classify_archetype, score_trend_item
from tiktok_trend_radar_bot.upgrader import (
    build_upgrade_blueprint,
    render_daily_radar_markdown,
    render_upgrade_blueprint_markdown,
)

SAMPLE_YT_RSS = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns:yt="http://www.youtube.com/xml/schemas/2015"
      xmlns:media="http://search.yahoo.com/mrss/"
      xmlns="http://www.w3.org/2005/Atom">
 <entry>
  <yt:videoId>abc111</yt:videoId>
  <title>What If You Became a Supervillain? #shorts #stickman</title>
  <link rel="alternate" href="https://www.youtube.com/watch?v=abc111"/>
  <published>2026-12-07T10:00:00+00:00</published>
  <media:group>
   <media:description>Mind-blowing stickman what if story.</media:description>
   <media:community>
    <media:starRating count="6200" average="5.00" min="1" max="5"/>
    <media:statistics views="150000"/>
   </media:community>
  </media:group>
 </entry>
 <entry>
  <yt:videoId>abc222</yt:videoId>
  <title>Normal Episode</title>
  <link rel="alternate" href="https://www.youtube.com/watch?v=abc222"/>
  <published>2026-12-05T10:00:00+00:00</published>
  <media:group>
   <media:description>Regular episode.</media:description>
   <media:community>
    <media:starRating count="400" average="5.00" min="1" max="5"/>
    <media:statistics views="20000"/>
   </media:community>
  </media:group>
 </entry>
 <entry>
  <yt:videoId>abc333</yt:videoId>
  <title>Another Regular Episode</title>
  <link rel="alternate" href="https://www.youtube.com/watch?v=abc333"/>
  <published>2026-12-03T10:00:00+00:00</published>
  <media:group>
   <media:description>Regular episode 2.</media:description>
   <media:community>
    <media:starRating count="350" average="5.00" min="1" max="5"/>
    <media:statistics views="18000"/>
   </media:community>
  </media:group>
 </entry>
</feed>
"""

SAMPLE_GTRENDS_RSS = """<?xml version="1.0" encoding="UTF-8"?>
<rss xmlns:ht="https://trends.google.com/trending/rss" version="2.0">
  <channel>
    <item>
      <title>Veo 3 ASMR</title>
      <ht:approx_traffic>5000+</ht:approx_traffic>
      <ht:news_item>
        <ht:news_item_title>AI ASMR videos surge on short-form platforms</ht:news_item_title>
      </ht:news_item>
    </item>
  </channel>
</rss>
"""


def test_parse_youtube_rss_computes_median_and_age() -> None:
    ch = YouTubeSeedChannel(
        handle="@stickknowsmedia",
        channel_id="UCSckWPbSl5H0Us24gY5G0jA",
        name="Stick Knows",
        archetype_hint="stickman_what_if_story",
        subscriber_estimate=5000,
    )
    now = datetime(2026, 12, 8, 10, 0, 0, tzinfo=timezone.utc)
    items = parse_youtube_rss_xml(SAMPLE_YT_RSS, ch, now=now, max_age_days=21)
    assert len(items) == 3
    assert items[0].views == 150000
    assert items[0].likes == 6200
    assert items[0].channel_median_views == 20000.0
    assert items[0].age_hours == 24.0
    assert "#stickman" in items[0].hashtags


def test_parse_google_trends_rss() -> None:
    topics = parse_google_trends_rss(SAMPLE_GTRENDS_RSS)
    assert len(topics) == 1
    assert topics[0]["topic"] == "Veo 3 ASMR"
    assert topics[0]["traffic"] == "5000+"


def test_scoring_prioritizes_small_account_breakout_and_filters_noise() -> None:
    breakout = TrendItem(
        item_id="yt_rss:abc111",
        source="youtube_rss",
        title="What If You Became a Supervillain? #stickman",
        url="https://www.youtube.com/watch?v=abc111",
        age_hours=24.0,
        views=150000,
        likes=6200,
        author_followers=5000,
        channel_median_views=20000.0,
        archetype_hint="stickman_what_if_story",
    )
    scored = score_trend_item(breakout, exclude_keywords=["livestream"])
    assert not scored.is_noise
    assert scored.archetype == "stickman_what_if_story"
    assert scored.score.breakout_ratio == 30.0
    assert scored.score.outlier_ratio == 7.5
    assert scored.score.total_score >= 80.0

    noisy = TrendItem(
        item_id="yt_rss:noise1",
        source="youtube_rss",
        title="24/7 AI Music Livestream Chill",
        url="https://www.youtube.com/watch?v=noise1",
        views=12000,
    )
    scored_noisy = score_trend_item(noisy, exclude_keywords=["livestream"])
    assert scored_noisy.is_noise


def test_tiktok_save_to_like_and_upgrade_blueprint() -> None:
    tk_item = TrendItem(
        item_id="tk:7701",
        source="tiktok_browser",
        market="VN",
        title="Building a Mini Bridge Over Stream ASMR Diorama",
        url="https://www.tiktok.com/@demo/video/7701",
        views=None,
        likes=1000,
        saves=650,
        shares=140,
        is_ai_labeled=True,
    )
    assert classify_archetype(tk_item) == "miniature_asmr_timelapse"
    scored = score_trend_item(tk_item)
    assert scored.score.save_to_like_pct == 65.0
    assert scored.score.total_score >= 70.0

    ver = TikTokVerificationEntry(
        format_slug="miniature_asmr_timelapse",
        format_title="AI Miniature Construction ASMR",
        tiktok_query_or_url="mô hình mini ai",
        vn_saturation_level="low_blue_ocean",
        observed_videos=[tk_item],
        original_weaknesses=["Chưa rút tay sạch ở cuối cảnh", "Chữ tiêu đề che góc dưới"],
        audience_pain_points=["Người xem hỏi dùng tool AI gì để làm và đòi làm tập xây nhà gỗ"],
    )
    bp = build_upgrade_blueprint(scored, verification=ver)
    assert len(bp.upgrade_matrix_5_axes) == 5
    assert bp.vn_saturation_level == "low_blue_ocean"
    md = render_upgrade_blueprint_markdown(bp)
    assert "Ma trận Nâng cấp 5 Trục" in md
    assert "low_blue_ocean" in md

    report = DailyRadarReport(
        generated_at="2026-12-08 13:45:00",
        run_date="2026-12-08",
        sources_used=["tiktok_browser"],
        source_status={"tiktok_browser": "OK"},
        total_raw_items=1,
        total_filtered_noise=0,
        top_opportunities=[scored],
        archetype_clusters={"miniature_asmr_timelapse": 1},
        tiktok_verifications=[ver],
    )
    report_md = render_daily_radar_markdown(report)
    assert "Daily AI Viral Trend Radar" in report_md
    assert "Save/Like `65.0%`" in report_md


def test_gemini_title_not_misclassified_as_miniature() -> None:
    item = TrendItem(
        item_id="yt_rss:gem4",
        source="youtube_rss",
        title="Gemini 4 Live's Realtime Video Understanding Is Genuinely Wild",
        url="https://www.youtube.com/watch?v=gem4",
        archetype_hint="ai_tool_workflow_carousel",
    )
    assert classify_archetype(item) == "ai_tool_workflow_carousel"


def test_language_filter_keeps_vn_en_and_blocks_hindi_tamil_malayalam() -> None:
    vi_item = TrendItem(
        item_id="yt_api:vi1",
        source="youtube_api",
        title="Cấm nói chuyện Con ong không biết luật 🐝 #Shorts",
        url="https://www.youtube.com/shorts/vi1",
        views=50000,
    )
    en_item = TrendItem(
        item_id="yt_api:en1",
        source="youtube_api",
        title="Abandoned Farmhouse to Dream Home! 🏡✨ Timelapse",
        url="https://www.youtube.com/shorts/en1",
        views=88000,
    )
    hindi_item = TrendItem(
        item_id="yt_api:hi1",
        source="youtube_api",
        title="🎁 सच्ची दोस्ती का अनमोल तोहफ़ा ❤️ #aivideo",
        url="https://www.youtube.com/watch?v=hi1",
        views=384000,
    )
    tamil_item = TrendItem(
        item_id="yt_api:ta1",
        source="youtube_api",
        title="Part 1 SHERU NITHYA - Tamil AI Animation",
        url="https://www.youtube.com/watch?v=ta1",
        views=862000,
    )

    assert not score_trend_item(vi_item, language_filter="vi_en_only").is_noise
    assert not score_trend_item(en_item, language_filter="vi_en_only").is_noise
    assert score_trend_item(hindi_item, language_filter="vi_en_only").is_noise
    assert score_trend_item(tamil_item, language_filter="vi_en_only").is_noise
    assert not score_trend_item(tamil_item, language_filter="all").is_noise


def test_youtube_niche_matrix_open_door_vs_old_channel_trap() -> None:
    from tiktok_trend_radar_bot.youtube_niche_matrix import (
        NicheCellSeed,
        NicheVideoSample,
        compute_title_jaccard,
        diagnose_channel_ladder,
        evaluate_niche_cell,
    )

    open_seed = NicheCellSeed(
        cell_id="tam_ly_nhat",
        topic="Tâm lý học Nhật",
        market="JP",
        language="ja",
        native_queries=["人の特徴 心理学"],
    )
    open_samples = [
        NicheVideoSample(
            video_id=f"jp{i}",
            title=f"Quiet people psychology #{i}",
            url=f"https://www.youtube.com/watch?v=jp{i}",
            channel_id=f"ch_jp_{i}",
            channel_title=f"JP Psych {i}",
            published_at="2026-11-01T00:00:00Z",
            duration_sec=620,
            views=220000 + i * 25000,
            channel_age_months=2.5 + (i * 0.4),
            channel_subs=12000,
            view_to_sub_ratio=round((220000 + i * 25000) / 12000, 2),
        )
        for i in range(10)
    ]
    res_open = evaluate_niche_cell(open_seed, open_samples)
    assert res_open.verdict == "GO_SUPER_OPEN"
    assert res_open.passed_ammo_gate
    assert res_open.passed_open_door_gate
    assert res_open.passed_no_dead_niche_gate
    assert res_open.passed_sweet_spot_views
    assert res_open.instant_open_3m_test
    assert res_open.openness_score >= 85.0

    # Old-channel closed trap (like Horror: 80m median age, 2.5M views, 0% <= 12m)
    trap_seed = NicheCellSeed(
        cell_id="kinh_di_trap",
        topic="Kinh dị",
        market="EN",
        language="en",
        native_queries=["horror story"],
    )
    trap_samples = [
        NicheVideoSample(
            video_id=f"hr{i}",
            title=f"Scary story #{i}",
            url=f"https://www.youtube.com/watch?v=hr{i}",
            channel_id=f"ch_hr_{i}",
            channel_title=f"Old Horror {i}",
            published_at="2026-10-01T00:00:00Z",
            duration_sec=900,
            views=2500000,
            channel_age_months=80.0,
            channel_subs=1800000,
            view_to_sub_ratio=1.39,
        )
        for i in range(10)
    ]
    res_trap = evaluate_niche_cell(trap_seed, trap_samples)
    assert res_trap.verdict == "TRAP_OLD_CHANNELS"
    assert res_trap.median_views_band == "TRAP_OVER_1500K"
    assert any("KÊNH GIÀ" in w for w in res_trap.warnings)

    # Jaccard & 3-Level Channel Ladder diagnostics
    jac = compute_title_jaccard(
        "5 quiet habits of highly intelligent people",
        "7 quiet habits of intelligent people alone",
    )
    assert jac >= 0.4

    diag_c0 = diagnose_channel_ladder(
        videos_published=10,
        max_impressions_single=320,
        avg_impressions_per_video=180,
        subs=4,
        watch_hours=12,
        ctr_pct=3.1,
        retention_pct=24.0,
    )
    assert diag_c0["channel_level"] == "CAP_0_ACTIVE_MAIL"
    assert "FAIL_WRONG_MARKET" in diag_c0["market_gate_10vid"]
    assert any("ĐỔI MAIL" in a for a in diag_c0["recommended_actions"])



