from __future__ import annotations

import wave
from pathlib import Path

from dark_finance_bot.audio_engine import (
    WordTiming,
    extract_voice_envelope,
    generate_ambient_bgm_wav,
    resolve_sub_beat_frames,
)
from dark_finance_bot.auditor import audit_episode
from dark_finance_bot.config import PILOT_SCRIPTS_DIR
from dark_finance_bot.renderer import load_episode_json
from dark_finance_bot.schemas import SubBeatSpec


def test_all_pilot_scripts_pass_rubric_gate() -> None:
    scripts = sorted(PILOT_SCRIPTS_DIR.glob("*.json"))
    assert len(scripts) == 3, f"Expected 3 pilot scripts, found {len(scripts)}"
    for path in scripts:
        ep = load_episode_json(path)
        report = audit_episode(ep)
        assert report.passed, f"{ep.episode_id} failed QA: {report.fatal_flaws}"
        assert report.total_score >= 90, f"{ep.episode_id} score too low: {report.total_score}"
        assert report.fatal_flaws == []
        assert ep.source_label == ""
        assert ep.brand_label == ""
        for scene in ep.scenes:
            assert scene.custom_scene_key, f"{ep.episode_id}/{scene.id} missing v2 custom_scene_key"
            assert len(scene.sub_beats) >= 3, f"{ep.episode_id}/{scene.id} must have >= 3 v2 sub_beats"


def test_auditor_blocks_banned_hashtag_and_female_voice() -> None:
    ep = load_episode_json(PILOT_SCRIPTS_DIR / "ep01_billionaire_1_dollar_salary.json")
    ep.hashtags = ["#minhdongtien", "#xuhuong1212", "#fyp", "#trading"]
    ep.voice = "vi-VN-HoaiMyNeural"
    report = audit_episode(ep)
    assert not report.passed
    assert len(report.fatal_flaws) >= 2


def test_pure_python_ambient_bgm_generates_valid_stereo_wav(tmp_path: Path) -> None:
    out_wav = tmp_path / "test_bgm.wav"
    generate_ambient_bgm_wav(out_wav, duration_sec=2.0, mood="luxury_piano", scene_change_secs=[1.0])
    assert out_wav.exists()
    with wave.open(str(out_wav), "rb") as wf:
        assert wf.getnchannels() == 2
        assert wf.getframerate() == 44100
        assert wf.getnframes() >= 88200


def test_word_boundary_sub_beat_resolution_and_voice_envelope(tmp_path: Path) -> None:
    words = [
        WordTiming("Steve", 0.10, 0.45),
        WordTiming("Jobs", 0.50, 0.80),
        WordTiming("nhận", 0.90, 1.15),
        WordTiming("một", 1.20, 1.40),
        WordTiming("đô", 1.42, 1.60),
        WordTiming("la", 1.62, 1.80),
    ]
    beats = [
        SubBeatSpec(trigger_phrase="Steve Jobs", action="show_founders", label="Founders", fallback_pct=0.05),
        SubBeatSpec(trigger_phrase="một đô la", action="sign_check", label="$1", fallback_pct=0.5),
        SubBeatSpec(trigger_phrase="cụm không tồn tại", action="fallback_cue", label="Fallback", fallback_pct=0.8),
    ]
    resolved = resolve_sub_beat_frames(beats, words, speech_sec=3.0, duration_frames=100, fps=30)
    assert len(resolved) == 3
    assert resolved[0].matched_word and resolved[0].trigger_frame == 3
    assert resolved[1].matched_word and resolved[1].trigger_frame == 36
    assert (not resolved[2].matched_word) and resolved[2].trigger_frame >= 60

    wav = tmp_path / "env.wav"
    generate_ambient_bgm_wav(wav, duration_sec=1.0, mood="luxury_piano")
    env = extract_voice_envelope(wav, num_frames=30, fps=30)
    assert len(env) == 30
    assert max(env) > 0.5 and min(env) >= 0.0
