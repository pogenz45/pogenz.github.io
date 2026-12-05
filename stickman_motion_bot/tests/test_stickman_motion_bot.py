from __future__ import annotations

import math
from pathlib import Path
import sys

import numpy as np

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

from stickman_motion_bot.canvas_engine import find_headless_browser, render_canvas_motion_video
from stickman_motion_bot.cli import main as cli_main
from stickman_motion_bot.demo_scripts import build_bach_dang_938_demo, build_white_room_72h_demo
from stickman_motion_bot.ik_rig import compute_actor_world_pos, solve_2bone_ik
from stickman_motion_bot.renderer import render_motion_frame, render_motion_video, resolve_speech_state
from stickman_motion_bot.schemas import MOTION_OUTPUT_ROOT, MotionProject, RATIO_DIMENSIONS


def test_2bone_ik_preserves_exact_bone_lengths() -> None:
    root = (100.0, 200.0)
    target = (165.0, 255.0)
    l1, l2 = 54.0, 54.0
    joint, eff = solve_2bone_ik(root, target, l1, l2, bend_dir=1.0)
    d1 = math.hypot(joint[0] - root[0], joint[1] - root[1])
    d2 = math.hypot(eff[0] - joint[0], eff[1] - joint[1])
    assert abs(d1 - l1) < 1e-3
    assert abs(d2 - l2) < 1e-3
    assert math.hypot(eff[0] - target[0], eff[1] - target[1]) < 1e-3


def test_lip_sync_visemes_and_actor_motion_displacement() -> None:
    proj = build_bach_dang_938_demo(ratio="9:16", language="vi")
    assert proj.voice == "vi-VN-NamMinhNeural"
    assert len(proj.scenes) == 6
    assert "stickman_motion_demos" in str(MOTION_OUTPUT_ROOT)
    assert "stickman_videos" not in str(MOTION_OUTPUT_ROOT)

    # Actor in scene 1 must physically travel from start_x to end_x across the scene
    actor0 = proj.scenes[0].actors[0]
    x_start, _, _ = compute_actor_world_pos(actor0, 0.0, 6.0, 600.0)
    x_end, _, _ = compute_actor_world_pos(actor0, 6.0, 6.0, 600.0)
    assert abs(x_end - x_start) > 200.0

    # Lip-sync viseme changes according to spoken Vietnamese words
    sample_words = [
        {"text": "Bạch", "start_local": 0.2, "end_local": 0.6},
        {"text": "cọc", "start_local": 0.7, "end_local": 1.1},
    ]
    _, _, _, v_sil = resolve_speech_state(sample_words, 0.05)
    _, _, _, v_ah = resolve_speech_state(sample_words, 0.40)
    _, _, _, v_oh = resolve_speech_state(sample_words, 0.90)
    assert v_sil == "closed"
    assert v_ah == "wide_ah"
    assert v_oh == "round_oh"


def test_consecutive_motion_frames_differ_and_offline_render_succeeds(tmp_path: Path) -> None:
    proj = build_bach_dang_938_demo(ratio="9:16", language="vi")
    # Verify real motion delta between early and late frame of Scene 5 (Twist)
    w, h = RATIO_DIMENSIONS["9:16"]
    from stickman_motion_bot.renderer import _load_fonts
    fonts = _load_fonts(w, h)
    sky_cache = {}
    sc5 = proj.scenes[4]
    f_early = render_motion_frame(proj, sc5, 0.8, 5.0, 20.0, 35.0, sky_cache, fonts, w, h, frame_idx=24)
    f_late = render_motion_frame(proj, sc5, 3.8, 5.0, 23.0, 35.0, sky_cache, fonts, w, h, frame_idx=114)
    diff = np.mean(np.abs(np.asarray(f_early, dtype=np.float32) - np.asarray(f_late, dtype=np.float32)))
    assert diff > 3.5, f"Expected real frame motion delta > 3.5, got {diff:.2f}"

    # Fast offline full MP4 render test (shortened scenes + 10fps)
    proj.fps = 10
    proj.supersample = 1
    for sc in proj.scenes:
        sc.duration_hint = 1.4
    out_dir = tmp_path / proj.slug
    res = render_motion_video(proj, out_dir, use_synthetic_voice=True)
    assert Path(res["video_path"]).exists()
    assert Path(res["video_path"]).stat().st_size > 20_000
    assert Path(res["cover_path"]).exists()
    assert Path(res["qa_motion_strip_path"]).exists()
    craft = res["audio_craft"]
    assert craft["total_words_timed"] > 60
    assert len(craft["silence_windows"]) >= 1
    assert len(craft["payoff_hits"]) >= 1
    assert craft["payoff_hits"][0]["gain"] >= 1.4

    # Roundtrip JSON load
    loaded = MotionProject.load_json(out_dir / "project.json")
    assert loaded.slug == proj.slug
    assert len(loaded.scenes) == 6
    assert cli_main(["doctor"]) == 0
    assert cli_main(["list-demos"]) == 0


def test_canvas_skia_60fps_offline_render(tmp_path: Path) -> None:
    assert find_headless_browser().exists()
    proj = build_bach_dang_938_demo(ratio="9:16", language="vi")
    for sc in proj.scenes:
        sc.duration_hint = 0.8
    out_dir = tmp_path / "canvas_test"
    res = render_canvas_motion_video(
        proj,
        out_dir,
        fps=12,
        workers=2,
        use_synthetic_voice=True,
    )
    assert res["engine"] == "skia_html5_canvas_60fps"
    assert proj.boil_on_2s is False
    assert Path(res["video_path"]).exists()
    assert Path(res["video_path"]).stat().st_size > 25_000
    assert Path(res["cover_path"]).exists()
    assert Path(res["qa_motion_strip_path"]).exists()
    assert Path(res["stage_html_path"]).exists()


def test_white_room_72h_non_history_canvas_render(tmp_path: Path) -> None:
    proj = build_white_room_72h_demo(ratio="9:16", language="vi")
    assert proj.canvas_theme == "white_room_72h"
    assert proj.voice == "vi-VN-NamMinhNeural"
    for sc in proj.scenes:
        sc.duration_hint = 0.8
    out_dir = tmp_path / "white_room_test"
    res = render_canvas_motion_video(
        proj,
        out_dir,
        fps=12,
        workers=2,
        use_synthetic_voice=True,
    )
    assert res["engine"] == "skia_html5_canvas_60fps"
    assert Path(res["video_path"]).exists()
    assert Path(res["video_path"]).stat().st_size > 25_000
    assert Path(res["cover_path"]).exists()
    assert Path(res["qa_motion_strip_path"]).exists()
    assert res["audio_craft"]["payoff_hits"][0]["sfx"] == "neural_shock"
