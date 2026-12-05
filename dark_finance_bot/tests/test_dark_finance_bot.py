from __future__ import annotations

import wave
from pathlib import Path

from dark_finance_bot.audio_engine import generate_ambient_bgm_wav
from dark_finance_bot.auditor import audit_episode
from dark_finance_bot.config import PILOT_SCRIPTS_DIR
from dark_finance_bot.renderer import load_episode_json


def test_all_pilot_scripts_pass_rubric_gate() -> None:
    scripts = sorted(PILOT_SCRIPTS_DIR.glob("*.json"))
    assert len(scripts) == 3, f"Expected 3 pilot scripts, found {len(scripts)}"
    for path in scripts:
        ep = load_episode_json(path)
        report = audit_episode(ep)
        assert report.passed, f"{ep.episode_id} failed QA: {report.fatal_flaws}"
        assert report.total_score >= 90, f"{ep.episode_id} score too low: {report.total_score}"
        assert report.fatal_flaws == []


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
