from __future__ import annotations

from pathlib import Path
import sys

import pytest

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

from stickman_video_bot.auditor import audit_stickman_project
from stickman_video_bot.cli import main as cli_main
from stickman_video_bot.config import CODE_ENGINE_STYLES, RATIO_DIMENSIONS
from stickman_video_bot.schemas import StickmanProject
from stickman_video_bot.story_engine import (
    build_project_from_topic,
    export_model_a_prompt_pack,
    export_publishing_kit,
)


def test_build_projects_for_all_styles_and_languages() -> None:
    for style_id in CODE_ENGINE_STYLES:
        proj = build_project_from_topic(
            topic="phản xạ nhanh gấp 10 lần",
            style_id=style_id,
            archetype="what_if",
            ratio="9:16",
            language="vi",
        )
        assert proj.voice == "vi-VN-NamMinhNeural"
        audit = audit_stickman_project(proj)
        assert audit.passed is True, f"Style {style_id} failed audit: {audit.fatal_errors} / {audit.warnings}"
        assert audit.total_score >= 90

    en_proj = build_project_from_topic(
        topic="your reaction time was 10x faster",
        style_id="S1_IFVERSE_NOIR",
        archetype="what_if",
        ratio="16:9",
        language="en",
    )
    assert en_proj.voice == "en-US-AndrewMultilingualNeural"
    assert len(en_proj.title_variants) == 5
    en_audit = audit_stickman_project(en_proj)
    assert en_audit.passed is True


def test_auditor_blocks_female_vietnamese_voice_and_banned_hashtags() -> None:
    proj = build_project_from_topic("phản xạ nhanh gấp 10 lần", language="vi")
    proj.voice = "vi-VN-HoaiMyNeural"
    proj.hashtags = ["#xuhuong", "#viral", "#stickman", "#hot"]
    audit = audit_stickman_project(proj)
    assert audit.passed is False
    assert any("vi-VN-NamMinhNeural" in err for err in audit.fatal_errors)
    assert any("hashtag rác" in err for err in audit.fatal_errors)


def test_model_a_prompt_pack_and_publishing_kit_exports() -> None:
    proj = build_project_from_topic(
        topic="mọi người đều có đồng hồ đếm ngược trên đầu",
        style_id="S4_SURVIVAL_CLOCK",
        archetype="survival_clock",
        ratio="16:9",
        language="vi",
    )
    prompts_md = export_model_a_prompt_pack(proj)
    assert "[1. CHARACTER LOCK]" in prompts_md
    assert "[2. STYLE LOCK]" in prompts_md
    assert "Google Flow" in prompts_md
    assert "Shot 01" in prompts_md

    pub_md = export_publishing_kit(proj)
    assert "5 Biến thể Tiêu đề" in pub_md
    assert proj.pinned_comment in pub_md


def test_cli_plan_audit_preview_and_full_render_offline(tmp_path: Path) -> None:
    # Verify full offline end-to-end render pipeline (synthetic voice -> 3-layer mix -> FFmpeg MP4 + Thumbnails)
    rc_plan = cli_main(
        [
            "plan",
            "--topic",
            "quy luật 4 phần trăm thay đổi cuộc đời",
            "--slug",
            "test_explainer_16x9",
            "--style",
            "S2_MINIMAL_WHITEBOARD",
            "--archetype",
            "explainer",
            "--ratio",
            "16:9",
            "--lang",
            "vi",
            "--output-root",
            str(tmp_path),
        ]
    )
    assert rc_plan == 0
    proj_dir = tmp_path / "test_explainer_16x9"
    proj_json = proj_dir / "project.json"
    assert proj_json.exists()
    assert (proj_dir / "model_a_prompts.md").exists()
    assert (proj_dir / "publishing_kit.md").exists()

    # Shorten shots to 1.6s each for ultra-fast unit test encoding
    proj = StickmanProject.load_json(proj_json)
    proj.fps = 15
    for shot in proj.shots:
        shot.duration_hint = 1.6
    proj.save_json(proj_json)

    assert cli_main(["audit", str(proj_json)]) == 0
    assert cli_main(["preview", str(proj_json), "--seconds", "4.0", "--synthetic-voice"]) == 0
    assert (proj_dir / "preview_20s.mp4").exists()
    assert (proj_dir / "preview_20s.mp4").stat().st_size > 10_000
    assert (proj_dir / "qa_preview_sheet.png").exists()

    assert cli_main(["render", str(proj_json), "--synthetic-voice"]) == 0
    assert (proj_dir / "final_video.mp4").exists()
    assert (proj_dir / "final_video.mp4").stat().st_size > 15_000
    assert (proj_dir / "thumbnail_16x9.png").exists()
    assert (proj_dir / "cover_9x16.png").exists()
    assert (proj_dir / "qa_contact_sheet.png").exists()


def test_supported_ratios_match_standard_dimensions() -> None:
    assert RATIO_DIMENSIONS["9:16"] == (1080, 1920)
    assert RATIO_DIMENSIONS["16:9"] == (1280, 720)
    assert RATIO_DIMENSIONS["1:1"] == (1080, 1080)


def test_topic_bank_all_episodes_pass_rubric_and_rotate_styles(tmp_path: Path) -> None:
    from stickman_video_bot.topic_bank import (
        SeenEpisodesStore,
        episode_to_project,
        load_topic_bank,
        select_next_episode,
    )

    episodes = load_topic_bank()
    assert len(episodes) >= 8
    for ep in episodes:
        proj = episode_to_project(ep, ratio="9:16", language="vi")
        assert proj.voice == "vi-VN-NamMinhNeural"
        audit = audit_stickman_project(proj)
        assert audit.passed is True, f"Episode {ep['uid']} failed audit: {audit.fatal_errors} / {audit.warnings}"
        assert audit.total_score >= 90

    store = SeenEpisodesStore(tmp_path / "seen.json")
    first = select_next_episode(store)
    assert first is not None
    store.mark_seen(first["uid"], {"style_id": first["style_id"]})
    second = select_next_episode(store)
    assert second is not None
    assert second["uid"] != first["uid"]
    # Rotation should pick a different style than the one just produced
    assert second["style_id"] != first["style_id"]


def test_publisher_bridge_strictly_locks_tiktok_2_and_run_once_offline(tmp_path: Path) -> None:
    import json
    from stickman_video_bot.publisher_bridge import build_stickman_upload_cmd

    cmd = build_stickman_upload_cmd(slug="demo_slug", live=False, watch_dir=tmp_path)
    joined = " ".join(cmd)
    assert "--channels tiktok_2" in joined
    assert "yt_main" not in joined
    assert "tiktok_1" not in joined
    assert "--live" not in cmd

    seen_file = tmp_path / "seen_episodes.json"
    rc = cli_main(
        [
            "run-once",
            "--topic",
            "bạn có 1 triệu mỗi bước đi",
            "--slug",
            "smoke_auto_stickman",
            "--ratio",
            "16:9",
            "--skip-preview",
            "--commit-seen",
            "--synthetic-voice",
            "--seen-file",
            str(seen_file),
            "--output-root",
            str(tmp_path),
        ]
    )
    assert rc == 0
    out_dir = tmp_path / "smoke_auto_stickman"
    manifest = json.loads((out_dir / "publish_manifest.json").read_text(encoding="utf-8"))
    assert manifest["target_channels"] == ["tiktok_2"]
    assert manifest["video_cover_timestamp_ms"] == 60
    assert (out_dir / "final_video.mp4").exists()
    seen_data = json.loads(seen_file.read_text(encoding="utf-8"))
    assert "smoke_auto_stickman" in seen_data["seen"]
