from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

from emulator_bot.checker import BotProtectionDetected, SeenUpdatesStore, _check_response_for_bot_block
from emulator_bot.schemas import UpdateItem
from emulator_bot.scorer import rank_updates, score_update
from emulator_bot.scriptwriter import build_video_script
from emulator_bot.subtitles import split_narration_chunks


class _DummyResp:
    def __init__(self, status_code: int, text: str, url: str = "https://example.com", headers: dict | None = None):
        self.status_code = status_code
        self.text = text
        self.url = url
        self.headers = headers or {}


def test_bot_protection_detector_triggers_on_anubis_and_cloudflare() -> None:
    anubis = _DummyResp(200, "<html><title>Making sure you&#39;re not a bot!</title>/.within.website/</html>")
    try:
        _check_response_for_bot_block(anubis, "MeloNX")  # type: ignore[arg-type]
        assert False, "Expected BotProtectionDetected for Anubis"
    except BotProtectionDetected:
        pass

    cf = _DummyResp(403, "Just a moment... cf-turnstile", headers={"cf-mitigated": "challenge"})
    try:
        _check_response_for_bot_block(cf, "BlockedSite")  # type: ignore[arg-type]
        assert False, "Expected BotProtectionDetected for Cloudflare"
    except BotProtectionDetected:
        pass


def test_seen_updates_store_prevents_duplicates(tmp_path: Path) -> None:
    store_path = tmp_path / "seen.json"
    store = SeenUpdatesStore(store_path)
    item = UpdateItem(
        uid="peanuts_native:v0.1.9-1",
        source_id="peanuts_native",
        group="native_aot",
        source_name="Peanuts Native",
        platform="Android",
        title="Peanuts Native 0.1.9",
        version="v0.1.9-1",
        url="https://github.com/igawa6/peanuts-native/releases/tag/v0.1.9-1",
    )
    assert not store.is_seen(item.uid)
    store.mark_seen(item)
    store.save()

    reloaded = SeenUpdatesStore(store_path)
    assert reloaded.is_seen(item.uid)


def test_scorer_and_script_rubric_gate() -> None:
    now = datetime(2026, 11, 27, 4, 0, tzinfo=timezone.utc)
    hot = UpdateItem(
        uid="peanuts_native:v0.1.9-1",
        source_id="peanuts_native",
        group="native_aot",
        source_name="Peanuts Native",
        platform="Android (Switch AOT)",
        title="Peanuts Native 0.1.9",
        version="v0.1.9-1",
        published_at=now - timedelta(hours=2),
        url="https://github.com/igawa6/peanuts-native/releases/tag/v0.1.9-1",
        raw_summary="Peanuts Native 0.1.9 includes 87 games, 11 new games, One Piece Pirate Warriors 4 60 fps Turnip, Android 12, thermal fix.",
        highlights=["One Piece Pirate Warriors 4 60 fps", "Android 12 support", "Thermal pause & resume", "Sound fix", "In-game menus"],
        assets=[{"name": "PeanutsNative-0.1.9.apk", "size": 88178137}],
    )
    old = UpdateItem(
        uid="vita3k_android:v12",
        source_id="vita3k_android",
        group="android_ios_emulators",
        source_name="Vita3K Android",
        platform="Android",
        title="Release 12",
        version="v12",
        published_at=now - timedelta(days=400),
        url="https://github.com/Vita3K/Vita3K-Android/releases/tag/v12",
    )

    hot_score = score_update(hot, now=now)
    old_score = score_update(old, now=now)
    assert hot_score.total >= 85
    assert hot_score.total > old_score.total

    ranked = rank_updates([old, hot], seen_uids=set(), now=now)
    assert ranked[0].item.uid == hot.uid

    script = build_video_script(ranked[0])
    assert script.rubric.passed is True
    assert script.rubric.total_score >= 80
    assert 4 <= len(script.hashtags) <= 5
    assert not any(h in {"xuhuong", "viral", "hot"} for h in script.hashtags)


def test_subtitle_chunking_length() -> None:
    text = "Peanuts Native 0.1.9 vừa ra mắt hôm nay với 87 game Switch chạy thẳng trên Android cực mượt."
    chunks = split_narration_chunks(text, max_words=7)
    assert len(chunks) >= 2
    assert all(len(c.split()) <= 7 for c in chunks)


def test_remotion_bridge_cues_and_digit_weight() -> None:
    from emulator_bot.remotion_bridge import _build_scene_cues_frames, _speech_weight
    from emulator_bot.schemas import StoryboardBeat
    from emulator_bot.tts import BeatAudio

    assert _speech_weight("0.1.9") > _speech_weight("abcde")
    beat = StoryboardBeat(
        beat_index=1,
        label="Hook",
        card_style="hook_release",
        banner_top="PEANUTS NATIVE 0.1.9",
        banner_bottom="87 game Switch!",
        card_title="Peanuts Native",
        narration="Peanuts Native 0.1.9 vừa ra mắt với 87 game Switch chạy trên Android.",
    )
    fake_audio = BeatAudio(beat_index=1, audio_path=Path("dummy.mp3"), duration_sec=6.0, engine="test")
    cues = _build_scene_cues_frames(beat, fake_audio, speech_frames=180)
    assert len(cues) >= 2
    assert cues[0]["startFrame"] == 0
    assert cues[-1]["endFrame"] == 180


def test_build_uploader_bot_cmd_flags() -> None:
    from emulator_bot.pipeline import build_uploader_bot_cmd

    dry_cmd = build_uploader_bot_cmd(slug="peanuts_native_v0_1_9_1", live=False, schedule_mode="smart")
    assert "uploader_bot.bot" in dry_cmd
    assert "--slug" in dry_cmd and "peanuts_native_v0_1_9_1" in dry_cmd
    assert "--live" not in dry_cmd

    live_cmd = build_uploader_bot_cmd(
        slug="peanuts_native_v0_1_9_1",
        live=True,
        schedule_mode="now",
        privacy_override="private",
    )
    assert "--live" in live_cmd
    assert "--privacy-override" in live_cmd and "private" in live_cmd


def test_registry_focuses_only_on_switch_and_mobile_ports() -> None:
    from emulator_bot.checker import load_registry

    active = load_registry(enabled_only=True)
    active_ids = {s.id for s in active}
    # Active must focus on Switch emulators/AOT, Android Ports & iOS Ports
    assert {"peanuts_native", "nxnative", "banana_native", "nx2android", "eden", "apkvision_ports", "ios_ports_news"} <= active_ids
    # Non-focus emulators (3DS, PC Winlator, PSP, PS3, Vita) must be paused
    for paused in ("azahar", "winlator", "gamenative", "ppsspp", "rpcsx_android", "vita3k_android", "dolphin"):
        assert paused not in active_ids

    # All entries still preserved non-destructively when enabled_only=False
    all_entries = load_registry(enabled_only=False)
    assert len(all_entries) > len(active)


def test_gta6_fallback_selects_unseen_topic_and_passes_rubric() -> None:
    from emulator_bot.gta6_fallback import select_gta6_fallback_candidate

    mock_yt = [
        {
            "platform": "youtube",
            "video_id": "V9JgeA64VYE",
            "title": "30 Secrets & Easter Eggs In GTA 6! Vice City Portal & Cool Dog",
            "channel": "T5G",
            "url": "https://www.youtube.com/watch?v=V9JgeA64VYE",
            "thumbnail_url": "https://i.ytimg.com/vi/V9JgeA64VYE/hqdefault.jpg",
            "views": 2082293,
            "description": "Vice City time travel portal Malibu Club and Cool Dog jet ski rescue",
            "tags": ["gta 6", "easter eggs"],
        }
    ]
    mock_fb = [
        {
            "platform": "facebook",
            "title": "GTA 6 Vice City Portal Easter Egg breakdown - Facebook",
            "channel": "Facebook Public Index",
            "url": "https://www.facebook.com/example",
            "description": "Vice City time travel portal Malibu Club",
        }
    ]

    cand1 = select_gta6_fallback_candidate(
        seen_uids=set(),
        save_snapshot=False,
        yt_sources=mock_yt,
        fb_sources=mock_fb,
    )
    assert cand1 is not None
    assert cand1.item.uid.startswith("gta6_fallback:")
    assert cand1.score.total >= 80

    script = build_video_script(cand1)
    assert script.rubric.passed is True
    assert script.rubric.total_score >= 80
    assert 4 <= len(script.hashtags) <= 5
    assert "YouTube" in script.youtube_description or "YOUTUBE" in script.youtube_description

    # Marking first topic as seen must move to a different topic next time
    cand2 = select_gta6_fallback_candidate(
        seen_uids={cand1.item.uid},
        save_snapshot=False,
        yt_sources=mock_yt,
        fb_sources=mock_fb,
    )
    assert cand2 is not None
    assert cand2.item.uid != cand1.item.uid


def test_tts_locks_southern_male_voice_and_never_uses_female_or_gtts_cache(tmp_path: Path, monkeypatch) -> None:
    import json
    from emulator_bot.schemas import StoryboardBeat
    from emulator_bot import tts

    assert tts.enforce_southern_male_voice("vi-VN-HoaiMyNeural") == "vi-VN-NamMinhNeural"
    assert tts.enforce_southern_male_voice("") == "vi-VN-NamMinhNeural"

    beat = StoryboardBeat(
        beat_index=2,
        label="Decomp",
        card_style="editorial_code_flow",
        banner_top="DECOMP",
        banner_bottom="Sub",
        card_title="Decomp",
        narration="Test khóa cứng giọng nam miền Nam.",
    )
    out_base = tmp_path / "beat_02"
    mp3_path = out_base.with_suffix(".mp3")
    meta_path = out_base.with_suffix(".meta.json")
    mp3_path.write_bytes(b"0" * 2048)

    # Giả lập file cache cũ bị nhiễm gTTS giọng nữ với cùng fingerprint
    fp = tts._cache_fingerprint(beat.narration, "edge", "vi-VN-NamMinhNeural", "+14%")
    meta_path.write_text(
        json.dumps({"fingerprint": fp, "engine": "gTTS-fallback (after NoAudioReceived)", "duration_sec": 9.9}),
        encoding="utf-8",
    )

    calls: list[str] = []

    async def fake_edge_fail(text: str, out_path: Path, voice: str, rate: str, *, boundary: str = "WordBoundary"):
        calls.append(f"{voice}:{boundary}")
        raise RuntimeError("simulated NoAudioReceived")

    monkeypatch.setattr(tts, "_synth_edge_tts_once", fake_edge_fail)
    monkeypatch.setattr(tts.time, "sleep", lambda _s: None)

    try:
        tts.synthesize_beat_audio(beat, out_base, provider="edge", voice="vi-VN-HoaiMyNeural", rate="+14%", retries=3)
        assert False, "Phải báo lỗi RuntimeError thay vì rơi sang gTTS giọng nữ hoặc dùng cache gTTS cũ!"
    except RuntimeError as exc:
        assert "không fallback sang gTTS giọng nữ" in str(exc)
        assert len(calls) == 3
        assert all(c.startswith("vi-VN-NamMinhNeural:") for c in calls)


def test_daily_slot_policy_enforces_1_news_and_3_editorial_rotating_pillars(tmp_path: Path) -> None:
    from zoneinfo import ZoneInfo
    from emulator_bot.editorial_bank import (
        build_editorial_video_script,
        decide_daily_slot,
        select_editorial_topic_candidate,
    )

    vn = ZoneInfo("Asia/Ho_Chi_Minh")
    store = SeenUpdatesStore(tmp_path / "seen.json")

    # 1) 02:00 sáng VN -> chạy Editorial #1 (explainer_tip), dành suất 1 tin mới cho 08:00 sáng (chế độ legacy 1+3)
    d1 = decide_daily_slot(store, now=datetime(2026, 12, 1, 2, 0, tzinfo=vn), news_daily_limit=1, editorial_daily_limit=3)
    assert d1.slot_type == "editorial"
    assert d1.preferred_pillar == "explainer_tip"

    ed1 = select_editorial_topic_candidate(seen_uids=set(), preferred_pillar=d1.preferred_pillar)
    assert ed1 is not None
    sc1 = build_editorial_video_script(ed1)
    assert sc1.visual_theme == "editorial"
    assert sc1.rubric.passed is True and sc1.rubric.total_score >= 95
    store.mark_seen(ed1.item, extra={"slot_type": "editorial", "pillar": "explainer_tip"})
    store.data["seen"][ed1.item.uid]["recorded_at"] = datetime(2026, 12, 1, 2, 2, tzinfo=vn).astimezone(timezone.utc).isoformat()

    # 2) 08:00 sáng VN -> mở suất duy nhất 1 tin mới/ngày
    d2 = decide_daily_slot(store, now=datetime(2026, 12, 1, 8, 0, tzinfo=vn), news_daily_limit=1, editorial_daily_limit=3)
    assert d2.slot_type == "news"
    news_item = UpdateItem(
        uid="peanuts_native:v0.2.0",
        source_id="peanuts_native",
        group="native_aot",
        source_name="Peanuts Native",
        platform="Android",
        title="Peanuts Native 0.2.0",
        version="v0.2.0",
        url="https://github.com/igawa6/peanuts-native/releases/tag/v0.2.0",
    )
    store.mark_seen(news_item, extra={"slot_type": "news"})
    store.data["seen"][news_item.uid]["recorded_at"] = datetime(2026, 12, 1, 8, 3, tzinfo=vn).astimezone(timezone.utc).isoformat()

    # 3) 14:00 chiều VN -> đã đủ 1/1 tin mới -> khóa tin mới, xoay sang Editorial #2 (head_to_head)
    d3 = decide_daily_slot(store, now=datetime(2026, 12, 1, 14, 0, tzinfo=vn), news_daily_limit=1, editorial_daily_limit=3)
    assert d3.slot_type == "editorial"
    assert d3.preferred_pillar == "head_to_head"
    ed2 = select_editorial_topic_candidate(seen_uids=set(store.data["seen"].keys()), preferred_pillar=d3.preferred_pillar)
    assert ed2 is not None
    store.mark_seen(ed2.item, extra={"slot_type": "editorial", "pillar": "head_to_head"})
    store.data["seen"][ed2.item.uid]["recorded_at"] = datetime(2026, 12, 1, 14, 2, tzinfo=vn).astimezone(timezone.utc).isoformat()

    # 4) 20:00 tối VN -> Editorial #3 (impossible_story)
    d4 = decide_daily_slot(store, now=datetime(2026, 12, 1, 20, 0, tzinfo=vn), news_daily_limit=1, editorial_daily_limit=3)
    assert d4.slot_type == "editorial"
    assert d4.preferred_pillar == "impossible_story"
    ed3 = select_editorial_topic_candidate(seen_uids=set(store.data["seen"].keys()), preferred_pillar=d4.preferred_pillar)
    assert ed3 is not None
    store.mark_seen(ed3.item, extra={"slot_type": "editorial", "pillar": "impossible_story"})
    store.data["seen"][ed3.item.uid]["recorded_at"] = datetime(2026, 12, 1, 20, 2, tzinfo=vn).astimezone(timezone.utc).isoformat()

    # 5) Lượt thứ 5 trong cùng ngày -> chạm trần 4 video/ngày (quota_reached)
    d5 = decide_daily_slot(store, now=datetime(2026, 12, 1, 23, 0, tzinfo=vn), news_daily_limit=1, editorial_daily_limit=3)
    assert d5.slot_type == "quota_reached"
    assert d5.counts.news_count == 1
    assert d5.counts.editorial_count == 3


def test_quality_2x_daily_policy_alpha_filter_dynamic_captions_and_all_editorial_bank(tmp_path: Path) -> None:
    from zoneinfo import ZoneInfo
    from emulator_bot.config import DEFAULT_DAILY_TOTAL_CAP, DEFAULT_MAJOR_NEWS_MIN_SCORE
    from emulator_bot.editorial_bank import (
        build_editorial_video_script,
        decide_daily_slot,
        load_editorial_topics_bank,
        select_editorial_topic_candidate,
    )

    assert DEFAULT_DAILY_TOTAL_CAP == 2
    assert DEFAULT_MAJOR_NEWS_MIN_SCORE == 85

    # 1) Alpha/beta & small indie APKVision patches must be penalized below 85 to stop changelog spam
    now = datetime(2026, 12, 5, 4, 0, tzinfo=timezone.utc)
    alpha_noise = UpdateItem(
        uid="nx2android_x:v0.4.1-alpha05",
        source_id="nx2android_x",
        group="native_aot",
        source_name="nx2androidX",
        platform="Android",
        title="nx2androidX v0.4.1-alpha05",
        version="v0.4.1-alpha05",
        published_at=now - timedelta(hours=2),
        url="https://github.com/example/nx2androidX/releases/tag/v0.4.1-alpha05",
        raw_summary="Minor build fix for Android test",
        highlights=["Minor crash fix", "Updated build scripts"],
        assets=[{"name": "app.apk", "size": 123456}],
        extra={"prerelease": True},
    )
    small_apk = UpdateItem(
        uid="apkvision_ports:indie_0_2",
        source_id="apkvision_ports",
        group="apkvision",
        source_name="APKVision",
        platform="Android",
        title="Random Indie Puzzle v0.2",
        version="v0.2",
        published_at=now - timedelta(hours=3),
        url="https://apkvision.org/games/random-indie",
        raw_summary="Android port v0.2 minor fix",
        highlights=["Initial Android port v0.2", "Touch controls"],
    )
    assert score_update(alpha_noise, now=now).total < DEFAULT_MAJOR_NEWS_MIN_SCORE
    assert score_update(small_apk, now=now).total < DEFAULT_MAJOR_NEWS_MIN_SCORE

    # 2) News captions must be dynamic & non-repetitive (no old boilerplate!)
    sc_alpha = build_video_script(rank_updates([alpha_noise], now=now)[0])
    sc_apk = build_video_script(rank_updates([small_apk], now=now)[0])
    assert "vừa ra mắt — máy bạn dùng chip gì, test chung nhé!" not in sc_alpha.tiktok_caption
    assert "vừa ra mắt — máy bạn dùng chip gì, test chung nhé!" not in sc_apk.tiktok_caption
    assert sc_alpha.tiktok_caption != sc_apk.tiktok_caption
    assert sc_alpha.rubric.passed is True
    assert sc_apk.rubric.passed is True

    # 3) 2x/day quality policy: 11:00 -> Editorial #1 (explainer_tip), 19:00 -> Major News check (fallback Editorial), 3rd -> quota_reached
    vn = ZoneInfo("Asia/Ho_Chi_Minh")
    store = SeenUpdatesStore(tmp_path / "seen_2x.json")
    s1 = decide_daily_slot(store, now=datetime(2026, 12, 5, 11, 0, tzinfo=vn), total_daily_limit=2)
    assert s1.slot_type == "editorial"
    assert s1.preferred_pillar == "explainer_tip"

    ed1 = select_editorial_topic_candidate(seen_uids=set(), preferred_pillar=s1.preferred_pillar)
    assert ed1 is not None
    store.mark_seen(ed1.item, extra={"slot_type": "editorial", "pillar": s1.preferred_pillar})
    store.data["seen"][ed1.item.uid]["recorded_at"] = datetime(2026, 12, 5, 11, 5, tzinfo=vn).astimezone(timezone.utc).isoformat()

    s2 = decide_daily_slot(store, now=datetime(2026, 12, 5, 19, 0, tzinfo=vn), total_daily_limit=2)
    assert s2.slot_type == "news"
    assert s2.preferred_pillar == "head_to_head"
    ed2 = select_editorial_topic_candidate(seen_uids=set(store.data["seen"].keys()), preferred_pillar=s2.preferred_pillar)
    assert ed2 is not None
    store.mark_seen(ed2.item, extra={"slot_type": "editorial", "pillar": s2.preferred_pillar})
    store.data["seen"][ed2.item.uid]["recorded_at"] = datetime(2026, 12, 5, 19, 5, tzinfo=vn).astimezone(timezone.utc).isoformat()

    s3 = decide_daily_slot(store, now=datetime(2026, 12, 5, 22, 0, tzinfo=vn), total_daily_limit=2)
    assert s3.slot_type == "quota_reached"
    assert s3.counts.total_count == 2

    # 4) All 24 editorial topics (including the 4 new practical guides) must pass Rubric >= 90
    all_topics = load_editorial_topics_bank()
    assert len(all_topics) >= 24
    seen_ids: set[str] = set()
    for t in all_topics:
        cand = select_editorial_topic_candidate(seen_uids=seen_ids, preferred_pillar=t["pillar"])
        assert cand is not None
        sc = build_editorial_video_script(cand)
        assert sc.rubric.passed is True, f"Editorial {cand.item.uid} failed: {sc.rubric.fatal_errors}"
        assert sc.rubric.total_score >= 90
        seen_ids.add(cand.item.uid)
