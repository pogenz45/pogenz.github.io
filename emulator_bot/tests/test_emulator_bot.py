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
