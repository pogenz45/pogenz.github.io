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


def test_publisher_bridge_locks_stickman_channels_and_blocks_emulator_channels(tmp_path: Path) -> None:
    import json
    from stickman_video_bot.publisher_bridge import build_stickman_upload_cmd

    cmd = build_stickman_upload_cmd(slug="demo_slug", live=False, watch_dir=tmp_path)
    joined = " ".join(cmd)
    assert "--channels tiktok_2,yt_stickman" in joined
    assert "--schedule-mode now" in joined
    assert "yt_main" not in joined
    assert "tiktok_1" not in joined
    assert "--live" not in cmd

    # Guard must hard-block emulator_bot channels
    with pytest.raises(ValueError):
        build_stickman_upload_cmd(slug="demo_slug", channels=["yt_main"], watch_dir=tmp_path)
    with pytest.raises(ValueError):
        build_stickman_upload_cmd(slug="demo_slug", channels=["tiktok_1"], watch_dir=tmp_path)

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
            "--fps",
            "12",
            "--workers",
            "2",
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
    assert manifest["target_channels"] == ["tiktok_2", "yt_stickman"]
    assert manifest["video_cover_timestamp_ms"] == 60
    assert "tiktok_2" in manifest["channel_overrides"]
    assert "yt_stickman" in manifest["channel_overrides"]
    # 16:9 horizontal video must not force #shorts and should prefer thumbnail_16x9.png
    assert "#shorts" not in manifest["title"].lower()
    assert str(manifest["thumbnail_path"]).endswith("thumbnail_16x9.png")
    assert (out_dir / "final_video.mp4").exists()
    seen_data = json.loads(seen_file.read_text(encoding="utf-8"))
    assert "smoke_auto_stickman" in seen_data["seen"]


def test_idea_generator_all_tiers_pass_rubric_and_never_repeat(tmp_path: Path) -> None:
    from stickman_video_bot.idea_generator import (
        FRESH_EPISODE_BLUEPRINTS,
        _COMBO_SEEDS,
        _build_combo_episode,
        _synthesize_matrix_episode,
        generate_sequel_episode,
        list_idea_pool_stats,
    )
    from stickman_video_bot.topic_bank import (
        DAILY_PILLAR_ROTATION,
        SeenEpisodesStore,
        episode_to_project,
        select_or_generate_next_episode,
    )

    stats = list_idea_pool_stats()
    assert stats["total_distinct_pre_sequel"] >= 40

    # 1. Every bespoke fresh blueprint must pass >= 90/100 with 0 fatal errors
    for ep in FRESH_EPISODE_BLUEPRINTS:
        proj = episode_to_project(ep, ratio="9:16", language="vi")
        assert proj.voice == "vi-VN-NamMinhNeural"
        audit = audit_stickman_project(proj)
        assert audit.passed is True, f"{ep['uid']} failed: {audit.fatal_errors} / {audit.warnings}"
        assert audit.total_score >= 90, f"{ep['uid']} low score {audit.total_score}: {audit.warnings}"

    # 2. Every combo seed must pass >= 90/100
    for pillar, seeds in _COMBO_SEEDS.items():
        for seed in seeds:
            ep = _build_combo_episode(seed, pillar, avoid_style=None)
            proj = episode_to_project(ep, ratio="9:16", language="vi")
            audit = audit_stickman_project(proj)
            assert audit.passed is True, f"{ep['uid']} failed: {audit.fatal_errors}"
            assert audit.total_score >= 90, f"{ep['uid']} low score {audit.total_score}: {audit.warnings}"

    # 3. Matrix concept & PART 2 sequel must pass >= 90/100
    mat = _synthesize_matrix_episode("what_if", set(), avoid_style=None)
    assert mat is not None
    mat_audit = audit_stickman_project(episode_to_project(mat, ratio="9:16", language="vi"))
    assert mat_audit.passed is True and mat_audit.total_score >= 90

    seq = generate_sequel_episode(
        [{"uid": "what_if_iq_500", "slug": "what_if_iq_500_24h", "title": "Điều gì xảy ra nếu bạn có IQ 500 trong 24 giờ?", "style_id": "S1_IFVERSE_NOIR", "archetype": "what_if"}],
        {"what_if_iq_500"},
    )
    assert seq is not None and seq["uid"] == "what_if_iq_500_part2"
    seq_audit = audit_stickman_project(episode_to_project(seq, ratio="9:16", language="vi"))
    assert seq_audit.passed is True and seq_audit.total_score >= 90

    # 4. 40 consecutive episodes across 4 pillars produce 40 distinct UIDs (bank -> auto_generated)
    store = SeenEpisodesStore(tmp_path / "seen_40.json")
    seen_uids_order: list[str] = []
    sources: set[str] = set()
    for i in range(40):
        pillar = DAILY_PILLAR_ROTATION[i % len(DAILY_PILLAR_ROTATION)]
        ep, src = select_or_generate_next_episode(store, preferred_pillar=pillar)
        assert ep is not None
        assert ep["uid"] not in seen_uids_order, f"Duplicate generated at step {i}: {ep['uid']}"
        proj = episode_to_project(ep, ratio="9:16", language="vi")
        audit = audit_stickman_project(proj)
        assert audit.passed is True and audit.total_score >= 90
        seen_uids_order.append(ep["uid"])
        sources.add(src)
        store.mark_seen(
            ep["uid"],
            {"slug": ep["slug"], "title": ep["title"], "style_id": ep["style_id"], "archetype": ep["story_archetype"]},
        )
    assert len(set(seen_uids_order)) == 40
    assert sources == {"bank", "auto_generated"}


def test_daily_4_slot_rotation_and_limit_enforcement(tmp_path: Path) -> None:
    from datetime import datetime
    from stickman_video_bot.topic_bank import (
        DAILY_PILLAR_ROTATION,
        SeenEpisodesStore,
        decide_daily_stickman_slot,
    )

    seen_file = tmp_path / "seen_daily.json"
    store = SeenEpisodesStore(seen_file)
    fixed_now = datetime(2026, 12, 2, 10, 0, 0)

    # Yesterday's post must NOT count toward today's 4-slot quota
    store.mark_seen("old_ep", {"archetype": "what_if", "style_id": "S1_IFVERSE_NOIR"}, produced_at="2026-12-01T21:00:00")

    chosen_pillars: list[str] = []
    for slot_num in range(1, 5):
        slot = decide_daily_stickman_slot(store, daily_limit=4, now_dt=fixed_now)
        assert slot["limit_reached"] is False
        assert slot["slot_index"] == slot_num
        assert slot["count_today"] == slot_num - 1
        chosen_pillars.append(slot["preferred_pillar"])
        store.mark_seen(
            f"today_ep_{slot_num}",
            {"archetype": slot["preferred_pillar"], "style_id": f"STYLE_{slot_num}"},
            produced_at=f"2026-12-02T0{slot_num + 7}:30:00",
        )
    assert tuple(chosen_pillars) == DAILY_PILLAR_ROTATION

    # Slot #5 must be blocked cleanly
    slot5 = decide_daily_stickman_slot(store, daily_limit=4, now_dt=fixed_now)
    assert slot5["limit_reached"] is True
    assert slot5["count_today"] == 4
    assert slot5["remaining_today"] == 0

    # CLI run-once must exit 0 and skip rendering when 4/4 reached today
    store_today = SeenEpisodesStore(tmp_path / "seen_cli_cap.json")
    for idx, pillar in enumerate(DAILY_PILLAR_ROTATION, start=1):
        store_today.mark_seen(f"live_ep_{idx}", {"archetype": pillar, "style_id": "S1_IFVERSE_NOIR"})
    store_today.save()

    out_dir = tmp_path / "cap_out"
    rc_skip = cli_main(
        [
            "run-once",
            "--daily-limit",
            "4",
            "--seen-file",
            str(tmp_path / "seen_cli_cap.json"),
            "--output-root",
            str(out_dir),
            "--synthetic-voice",
        ]
    )
    assert rc_skip == 0
    assert not out_dir.exists()


def test_cli_slot_status_and_gen_ideas(tmp_path: Path) -> None:
    seen_file = tmp_path / "seen_status.json"
    assert cli_main(["slot-status", "--seen-file", str(seen_file)]) == 0
    assert cli_main(["gen-ideas", "--count", "4", "--pillar", "all", "--json", "--seen-file", str(seen_file)]) == 0


def test_new_mit_animate_styles_story_grammar_and_audio_craft(tmp_path: Path) -> None:
    from stickman_video_bot.animator import _smooth_manim, _spring_step, render_stickman_video
    from stickman_video_bot.config import STORY_FORMATS

    assert len(CODE_ENGINE_STYLES) == 8
    assert len(STORY_FORMATS) == 8
    assert CODE_ENGINE_STYLES["S6_CROSSHATCH_INK"].boil_on_2s is True
    assert CODE_ENGINE_STYLES["S7_CUT_PAPER"].boil_on_2s is True
    assert CODE_ENGINE_STYLES["S8_MATH_STAGE"].boil_on_2s is False
    assert CODE_ENGINE_STYLES["S8_MATH_STAGE"].paper_grain is False

    # Spring physics & Manim sigmoid sanity
    assert _spring_step(0.0) == 0.0
    assert max(_spring_step(t * 0.05) for t in range(1, 16)) > 1.01
    assert abs(_spring_step(1.5) - 1.0) < 1e-6
    assert abs(_smooth_manim(0.0) - 0.0) < 1e-6
    assert abs(_smooth_manim(0.5) - 0.5) < 1e-6
    assert abs(_smooth_manim(1.0) - 1.0) < 1e-6

    # Render fast offline verification across the 3 new styles + verify Silence->Payoff & word timings
    for style_id, arch, fmt in (
        ("S6_CROSSHATCH_INK", "explainer", "F1_MACHINE_STATIONS"),
        ("S7_CUT_PAPER", "prehistoric_satire", "F8_CLAIM_PROOF_TRAILER"),
        ("S8_MATH_STAGE", "explainer", "F6_PROCESS_LOOP"),
    ):
        proj = build_project_from_topic(
            topic="quy luật 4 phần trăm giúp đột phá hiệu suất",
            slug=f"test_{style_id.lower()}",
            style_id=style_id,
            archetype=arch,
            ratio="9:16",
            language="vi",
            story_format=fmt,
        )
        assert proj.story_format == fmt
        assert proj.validation_brief.get("pre_script_locked") is True
        assert proj.color_semantic_meaning
        assert proj.the_one_constant
        assert proj.silence_before_twist is True
        assert any(s.role in ("twist", "climax") and s.silence_lead_sec >= 0.4 for s in proj.shots)

        audit = audit_stickman_project(proj)
        assert audit.passed is True and audit.total_score >= 90
        assert audit.metrics["story_format"] == fmt
        assert audit.metrics["has_silence_before_twist"] is True
        assert audit.metrics["validation_brief_ready"] is True

        pub_md = export_publishing_kit(proj)
        assert "Validation-First Brief" in pub_md
        assert fmt in pub_md

        # Shorten duration for fast test render of full arc including Twist
        proj.fps = 10
        for s in proj.shots:
            s.duration_hint = 1.5
        out_dir = tmp_path / proj.slug
        res = render_stickman_video(proj, out_dir, preview_only=False, use_synthetic_voice=True)
        assert Path(res["video_path"]).exists()
        assert Path(res["qa_sheet_path"]).exists()
        craft = res["audio_craft"]
        assert craft["total_words_timed"] > 20
        assert len(craft["silence_windows"]) >= 1
        assert len(craft["payoff_hits"]) >= 1
        assert craft["payoff_hits"][0]["gain"] >= 1.4


def test_default_2x_daily_rotation_and_episode_specific_captions(tmp_path: Path) -> None:
    from datetime import datetime
    from stickman_video_bot.publisher_bridge import write_publish_manifest
    from stickman_video_bot.topic_bank import (
        DAILY_PILLAR_ROTATION,
        DAILY_SLOT_TIMES,
        DEFAULT_STICKMAN_DAILY_LIMIT,
        SeenEpisodesStore,
        decide_daily_stickman_slot,
        episode_to_project,
        load_topic_bank,
    )

    assert DEFAULT_STICKMAN_DAILY_LIMIT == 4
    assert DAILY_SLOT_TIMES == ("08:30", "12:00", "17:30", "21:00")

    # Explicit daily_limit=2 must still smoothly cover all 4 pillars over 2 consecutive days
    store = SeenEpisodesStore(tmp_path / "seen_2x.json")
    day1 = datetime(2026, 12, 5, 11, 45, 0)
    day2 = datetime(2026, 12, 6, 11, 45, 0)

    picked_2days: list[str] = []
    for slot_num in range(1, 3):
        s = decide_daily_stickman_slot(store, daily_limit=2, now_dt=day1)
        assert s["limit_reached"] is False
        assert s["daily_limit"] == 2
        picked_2days.append(s["preferred_pillar"])
        store.mark_seen(
            f"d1_ep_{slot_num}",
            {"archetype": s["preferred_pillar"], "style_id": f"S{slot_num}"},
            produced_at=f"2026-12-05T{11 + slot_num * 4}:00:00",
        )
    # 3rd slot on Day 1 must hit the 2/2 cap when daily_limit=2
    s3_day1 = decide_daily_stickman_slot(store, daily_limit=2, now_dt=day1)
    assert s3_day1["limit_reached"] is True
    assert s3_day1["count_today"] == 2

    # Day 2 must continue to the remaining 2 pillars (prehistoric_satire, survival_clock)
    for slot_num in range(1, 3):
        s = decide_daily_stickman_slot(store, daily_limit=2, now_dt=day2)
        assert s["limit_reached"] is False
        picked_2days.append(s["preferred_pillar"])
        store.mark_seen(
            f"d2_ep_{slot_num}",
            {"archetype": s["preferred_pillar"], "style_id": f"S{slot_num + 2}"},
            produced_at=f"2026-12-06T{11 + slot_num * 4}:00:00",
        )
    assert tuple(picked_2days) == DAILY_PILLAR_ROTATION

    # Every bank episode must emit a tailored caption/pinned_comment (never the old boilerplate)
    old_boilerplate = "Bạn chọn số 1 hay số 2? Bình luận nhiều like nhất mình làm ngay Phần 2!"
    seen_pinned: set[str] = set()
    for ep in load_topic_bank():
        proj = episode_to_project(ep, ratio="9:16", language="vi")
        assert proj.pinned_comment != old_boilerplate
        seen_pinned.add(proj.pinned_comment)
        dummy_dir = tmp_path / ep["slug"]
        dummy_dir.mkdir(parents=True, exist_ok=True)
        dummy_mp4 = dummy_dir / "final_video.mp4"
        dummy_mp4.write_bytes(b"00")
        man_path = write_publish_manifest(proj, dummy_mp4, dummy_dir)
        import json
        man = json.loads(man_path.read_text(encoding="utf-8"))
        cap = man["channel_overrides"]["tiktok_2"]["caption"]
        assert old_boilerplate not in cap
        assert len(cap) <= 245
        if ep["uid"] == "what_if_never_sleep":
            assert "(1)" in cap and "(2)" in cap
            assert "ngủ nướng" in cap.lower()
    assert len(seen_pinned) >= 7


def test_universal_skia_canvas_engine_and_pillow_fallback(tmp_path: Path) -> None:
    from stickman_video_bot.animator import render_stickman_video
    from stickman_video_bot.canvas_renderer import find_headless_browser

    assert find_headless_browser() is not None
    proj = build_project_from_topic(
        topic="bạn nghe được suy nghĩ mọi người trong 10 mét",
        slug="test_canvas_read_minds",
        style_id="S1_IFVERSE_NOIR",
        archetype="what_if",
        ratio="9:16",
        language="vi",
    )
    for s in proj.shots:
        s.duration_hint = 1.0

    out_canvas = tmp_path / "canvas_out"
    res_c = render_stickman_video(
        proj,
        out_canvas,
        preview_only=False,
        use_synthetic_voice=True,
        render_engine="canvas",
        fps_override=12,
        workers=2,
    )
    assert res_c["render_engine"] == "skia_html5_canvas"
    assert Path(res_c["video_path"]).exists()
    assert Path(res_c["video_path"]).stat().st_size > 20_000
    assert Path(res_c["cover_9x16_path"]).exists()
    assert Path(res_c["thumbnail_16x9_path"]).exists()
    assert Path(res_c["qa_sheet_path"]).exists()
    assert Path(res_c["stage_html_path"]).exists()

    # Legacy Pillow engine remains cleanly available on demand
    out_pillow = tmp_path / "pillow_out"
    res_p = render_stickman_video(
        proj,
        out_pillow,
        preview_only=True,
        preview_seconds=3.0,
        use_synthetic_voice=True,
        render_engine="pillow",
        fps_override=10,
    )
    assert Path(res_p["video_path"]).exists()
    assert cli_main(["doctor"]) == 0


def test_generate_fresh_episode_disables_repetitive_part2_and_truncates_cleanly() -> None:
    from stickman_video_bot.idea_generator import (
        _truncate_words,
        generate_fresh_episode,
        generate_sequel_episode,
    )

    # Word-boundary truncation must never slice a Vietnamese word in half
    long_title = "Vì sao lướt điện thoại 2 tiếng không chán nhưng học 10 phút đã buồn ngủ?"
    cut = _truncate_words(long_title, 46)
    assert len(cut) <= 46
    assert not cut.endswith("nhưn")
    assert cut.endswith("chán") or cut.endswith("nhưng")

    # Even with prior seen PART 1 records, daily auto-generation must NEVER emit repetitive _part2 templates
    seen_records = [
        {
            "uid": "orig_1",
            "slug": "orig_1",
            "title": long_title,
            "style_id": "S1_IFVERSE_NOIR",
            "archetype": "explainer",
        }
    ]
    used: set[str] = {"orig_1"}
    pillars = ("what_if", "explainer", "prehistoric_satire", "survival_clock")
    for idx in range(28):
        ep = generate_fresh_episode(
            pillar=pillars[idx % 4],
            seen_uids=used,
            seen_records=seen_records,
        )
        assert not ep["uid"].endswith("_part2"), f"Auto-gen must not emit repetitive part2: {ep['uid']}"
        assert not ep["title"].startswith("Phần 2: 30 ngày sau khi")
        used.add(ep["uid"])

    # Direct explicit call still works and truncates cleanly at word boundary
    seq = generate_sequel_episode(seen_records, {"orig_1"}, preferred_pillar="explainer")
    assert seq is not None and "nhưn!" not in seq["title"]
