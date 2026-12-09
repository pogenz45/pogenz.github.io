from __future__ import annotations

from pathlib import Path

from cinematic_3d_story_bot.audio_engine import _synthesize_procedural_bgm_and_sfx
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


def test_procedural_bgm_and_sfx_writes_valid_wav(tmp_path: Path) -> None:
    out_wav = tmp_path / "test_bgm.wav"
    timings = [
        {"start": 0.0, "speech_start": 0.0, "end": 1.2, "silence_before": 0.0, "sfx_cue": "paper"},
        {"start": 1.2, "speech_start": 1.62, "end": 3.0, "silence_before": 0.42, "sfx_cue": "payoff_boom"},
    ]
    _synthesize_procedural_bgm_and_sfx(3.0, timings, out_wav)
    assert out_wav.exists()
    assert out_wav.stat().st_size > 100_000
