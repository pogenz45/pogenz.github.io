from __future__ import annotations

from pathlib import Path

from cinematic_3d_story_bot.audio_engine import (
    _synthesize_procedural_bgm_and_sfx,
    align_punctuation_to_words,
    export_srt,
)
from cinematic_3d_story_bot.full_eiffel_1925 import build_eiffel_1925_full_10min
from cinematic_3d_story_bot.pilot_eiffel_1925 import build_eiffel_1925_pilot


def test_eiffel_pilot_has_8_chapter_outline_and_3_world_kits() -> None:
    proj = build_eiffel_1925_pilot(ratio="16:9", language="vi")
    assert len(proj.full_8_chapter_outline) == 8
    assert len(proj.scenes) == 6
    kits = {s.world_kit for s in proj.scenes}
    assert kits == {"street_paris_1925", "table_map_paris_1925", "interior_crillon_1925"}
    twist_scenes = [s for s in proj.scenes if s.sfx_cue == "payoff_boom"]
    assert len(twist_scenes) == 1
    assert twist_scenes[0].silence_before_sec >= 0.4


def test_eiffel_full_10min_has_all_7_worlds_8_chapters_overlays_and_3_ab_thumbs() -> None:
    proj = build_eiffel_1925_full_10min(ratio="16:9", language="vi")
    assert len(proj.full_8_chapter_outline) == 8
    assert len(proj.scenes) == 31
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
        "chicago_1920s_night",
    }
    assert len(proj.thumbnail_variants) == 3
    for tv in proj.thumbnail_variants:
        idx = int(tv["scene_index"])
        assert 0 <= idx < len(proj.scenes)
    # Verify v2 features are wired into full episode
    assert any(s.sfx_cue == "train_whistle" for s in proj.scenes)
    assert any(s.sfx_cue == "payoff_boom" and s.silence_before_sec >= 0.4 for s in proj.scenes)
    assert sum(1 for s in proj.scenes if s.chapter_intro_sec > 0) == 7
    assert sum(1 for s in proj.scenes if s.camera_beat_cuts) >= 10
    info_kinds = {(s.infographic or {}).get("kind") for s in proj.scenes if s.infographic}
    assert info_kinds == {"timeline", "stat_card", "checklist", "elimination_grid", "three_pillars", "end_screen"}
    moods = {s.mood for s in proj.scenes}
    assert len(moods) >= 5
    assert any(s.foreground_desk for s in proj.scenes)
    assert any(c.is_female for s in proj.scenes for c in s.characters)


def test_punctuation_alignment_and_srt_export(tmp_path: Path) -> None:
    narration = "Tại Hôtel de Crillon, André Poisson thấy hàng loạt điểm phi lý. Tại sao lại quá bí mật?"
    # Simulate Edge TTS WordBoundary tokens (punctuation stripped + phonetic replacements)
    raw = [
        {"word": "Tại", "start": 0.0, "end": 0.2},
        {"word": "Hô", "start": 0.2, "end": 0.35},
        {"word": "ten", "start": 0.35, "end": 0.5},
        {"word": "de", "start": 0.5, "end": 0.65},
        {"word": "Crillon", "start": 0.65, "end": 0.9},
        {"word": "An", "start": 0.9, "end": 1.0},
        {"word": "đơ", "start": 1.0, "end": 1.1},
        {"word": "rê", "start": 1.1, "end": 1.25},
        {"word": "Poisson", "start": 1.25, "end": 1.5},
        {"word": "thấy", "start": 1.5, "end": 1.7},
        {"word": "hàng", "start": 1.7, "end": 1.9},
        {"word": "loạt", "start": 1.9, "end": 2.1},
        {"word": "điểm", "start": 2.1, "end": 2.3},
        {"word": "phi", "start": 2.3, "end": 2.5},
        {"word": "lý", "start": 2.5, "end": 2.75},
        {"word": "Tại", "start": 2.9, "end": 3.1},
        {"word": "sao", "start": 3.1, "end": 3.3},
        {"word": "lại", "start": 3.3, "end": 3.5},
        {"word": "quá", "start": 3.5, "end": 3.7},
        {"word": "bí", "start": 3.7, "end": 3.9},
        {"word": "mật", "start": 3.9, "end": 4.2},
    ]
    aligned = align_punctuation_to_words(narration, raw)
    words_out = [w["word"] for w in aligned]
    assert "Hôtel" in words_out
    assert "Crillon," in words_out
    assert "André" in words_out
    assert "lý." in words_out
    assert "mật?" in words_out

    srt_file = export_srt([{"words": aligned}], tmp_path / "subtitles.srt")
    srt_text = srt_file.read_text(encoding="utf-8")
    assert "00:00:00,000 -->" in srt_text
    assert "phi lý." in srt_text
    assert "Tại sao lại quá bí mật?" in srt_text


def test_procedural_bgm_and_sfx_writes_valid_wav(tmp_path: Path) -> None:
    out_wav = tmp_path / "test_bgm.wav"
    timings = [
        {
            "start": 0.0,
            "speech_start": 0.0,
            "speech_end": 1.0,
            "end": 1.2,
            "silence_before": 0.0,
            "mood": "mystery",
            "ambience": "paris_night",
            "has_walk_in": True,
            "sfx_cue": "paper",
        },
        {
            "start": 1.2,
            "speech_start": 1.62,
            "speech_end": 2.3,
            "end": 2.4,
            "silence_before": 0.42,
            "mood": "tension",
            "ambience": "tension_heartbeat",
            "sfx_cue": "payoff_boom",
        },
        {
            "start": 2.4,
            "speech_start": 2.4,
            "speech_end": 3.4,
            "end": 3.6,
            "silence_before": 0.0,
            "mood": "chase",
            "ambience": "train_ride",
            "chapter_intro_sec": 0.5,
            "sfx_cue": "train_whistle",
        },
    ]
    _synthesize_procedural_bgm_and_sfx(3.6, timings, out_wav)
    assert out_wav.exists()
    assert out_wav.stat().st_size > 100_000
