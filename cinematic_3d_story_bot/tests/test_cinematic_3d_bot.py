from __future__ import annotations

from pathlib import Path

from cinematic_3d_story_bot.audio_engine import _synthesize_procedural_bgm_and_sfx
from cinematic_3d_story_bot.full_eiffel_1925 import build_eiffel_1925_full_10min
from cinematic_3d_story_bot.pilot_eiffel_1925 import build_eiffel_1925_pilot


def test_eiffel_pilot_has_8_chapter_outline_and_3_world_kits() -> None:
    proj = build_eiffel_1925_pilot(ratio="16:9", language="vi")
    assert len(proj.full_8_chapter_outline) == 8
    assert len(proj.scenes) == 6
    kits = {s.world_kit for s in proj.scenes}
    assert kits == {"street_paris_1925", "table_map_paris_1925", "interior_crillon_1925"}
    # Verify Silence -> Loudest Payoff is present on the psychological twist scene
    twist_scenes = [s for s in proj.scenes if s.sfx_cue == "payoff_boom"]
    assert len(twist_scenes) == 1
    assert twist_scenes[0].silence_before_sec >= 0.4


def test_eiffel_full_10min_has_all_6_worlds_8_chapters_and_3_ab_thumbs() -> None:
    proj = build_eiffel_1925_full_10min(ratio="16:9", language="vi")
    assert len(proj.full_8_chapter_outline) == 8
    assert len(proj.scenes) >= 28
    chapters = {s.chapter_index for s in proj.scenes}
    assert chapters == {1, 2, 3, 4, 5, 6, 7, 8}
    kits = {s.world_kit for s in proj.scenes}
    assert kits == {
        "street_paris_1925",
        "table_map_paris_1925",
        "interior_crillon_1925",
        "eiffel_plaza_1925",
        "train_europe_1925",
        "police_office_paris_1925",
    }
    assert len(proj.thumbnail_variants) == 3
    for tv in proj.thumbnail_variants:
        idx = int(tv["scene_index"])
        assert 0 <= idx < len(proj.scenes)
    assert any(s.sfx_cue == "train_whistle" for s in proj.scenes)
    assert any(s.sfx_cue == "payoff_boom" and s.silence_before_sec >= 0.4 for s in proj.scenes)


def test_procedural_bgm_and_sfx_writes_valid_wav(tmp_path: Path) -> None:
    out_wav = tmp_path / "test_bgm.wav"
    timings = [
        {"start": 0.0, "speech_start": 0.0, "end": 1.2, "silence_before": 0.0, "sfx_cue": "paper"},
        {"start": 1.2, "speech_start": 1.62, "end": 2.4, "silence_before": 0.42, "sfx_cue": "payoff_boom"},
        {"start": 2.4, "speech_start": 2.4, "end": 3.6, "silence_before": 0.0, "sfx_cue": "train_whistle"},
    ]
    _synthesize_procedural_bgm_and_sfx(3.6, timings, out_wav)
    assert out_wav.exists()
    assert out_wav.stat().st_size > 100_000
