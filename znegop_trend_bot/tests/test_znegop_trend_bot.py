from __future__ import annotations

import json
from pathlib import Path
import pytest

from custom_video_bot.auditor import audit_custom_script_rubric
from custom_video_bot.builder import build_video_script_from_brief
from custom_video_bot.schemas import CustomVideoBrief
from tiktok_trend_radar_bot.schemas import DailyRadarReport, ScoreBreakdown, ScoredTrend, TrendItem

from znegop_trend_bot.auditor import audit_znegop_episode
from znegop_trend_bot.cli import build_parser
from znegop_trend_bot.config import DEFAULT_SELECTION_MODE, FLOW_IMAGE_MODEL, ZNEGOP_CHANNEL_KEY
from znegop_trend_bot.publisher_bridge import validate_znegop_channels, write_znegop_publish_manifest
from znegop_trend_bot.script_studio import build_episode_plan
from znegop_trend_bot.selector import select_daily_two_trends
from znegop_trend_bot.state import ZnegopStateStore


def _make_sample_report() -> DailyRadarReport:
    op1 = ScoredTrend(
        item=TrendItem(
            item_id="yt_rss:nb3",
            source="youtube_rss",
            market="GLOBAL",
            title="Nano Banana 3 just raised the bar for AI images",
            url="https://www.youtube.com/watch?v=nb3test",
            author_name="Runway",
            author_handle="@RunwayML",
            views=103874,
        ),
        archetype="ai_tool_workflow_carousel",
        archetype_label="AI Tool / New Model / Open-Source Workflow Breakdown",
        recommended_studio="custom_video_bot",
        recommended_skill=".agents/skills/ai-tool-dark-carousel-deck/SKILL.md",
        score=ScoreBreakdown(total_score=78.5, outlier_ratio=20.4, views_per_hour=1200.0),
    )
    op2 = ScoredTrend(
        item=TrendItem(
            item_id="yt_api:farm1",
            source="youtube_api",
            market="GLOBAL",
            title="Abandoned Farmhouse to Dream Home! Renovation Timelapse",
            url="https://www.youtube.com/shorts/farmtest",
            author_name="Mono Build",
            views=1192699,
        ),
        archetype="miniature_asmr_timelapse",
        archetype_label="AI Miniature Construction ASMR / Timelapse",
        recommended_studio="Google Flow Ultra (Nano Banana 3.0 + Omni 1.2 Flash)",
        recommended_skill=".agents/skills/ai-miniature-construction-asmr/SKILL.md",
        score=ScoreBreakdown(total_score=82.7, breakout_ratio=377.4, views_per_hour=7503.0),
    )
    op3 = ScoredTrend(
        item=TrendItem(
            item_id="yt_rss:hack1",
            source="youtube_rss",
            market="GLOBAL",
            title="The Chipotle Bowl Ordering Hack",
            url="https://www.youtube.com/shorts/hacktest",
            author_name="Zack D. Films",
            author_handle="@ZackDFilms",
            views=26553481,
        ),
        archetype="faceless_explainer_3d_2d",
        archetype_label="Faceless Visual Explainer / Curiosity / Finance",
        recommended_studio="custom_video_bot",
        recommended_skill=".agents/skills/faceless-tech-explainer-video/SKILL.md",
        score=ScoreBreakdown(total_score=79.6, outlier_ratio=10.88, views_per_hour=1021288.0),
    )
    op4 = ScoredTrend(
        item=TrendItem(
            item_id="yt_api:pov1",
            source="youtube_api",
            market="GLOBAL",
            title="POV Waking Up in Ancient City AI Cinema",
            url="https://www.youtube.com/shorts/povtest",
            author_name="Cinema AI Lab",
            views=420000,
        ),
        archetype="pov_history_cinema_ai",
        archetype_label="POV Historical / Cinematic AI Short Film",
        recommended_studio="Google Flow Ultra (Nano Banana 3.0 + Omni 1.2 Flash)",
        recommended_skill=".agents/skills/znegop-trend-auto-studio/SKILL.md",
        score=ScoreBreakdown(total_score=80.1, breakout_ratio=120.0, views_per_hour=3200.0),
    )
    return DailyRadarReport(
        generated_at="2026-12-14 07:30:02",
        run_date="2026-12-14",
        top_opportunities=[op2, op4, op3, op1],
    )


def test_channel_lock_enforces_only_tiktok_3() -> None:
    assert validate_znegop_channels(["tiktok_3"]) == ["tiktok_3"]
    for bad in ("yt_main", "yt_stickman", "tiktok_1", "tiktok_2", "tiktok_mit_family"):
        with pytest.raises(ValueError):
            validate_znegop_channels([bad])


def test_default_mode_is_flow_only_for_both_slots(tmp_path: Path) -> None:
    assert DEFAULT_SELECTION_MODE == "flow_only"
    parser = build_parser()
    assert parser.parse_args(["plan-today"]).mode == "flow_only"
    assert parser.parse_args(["run-daily"]).mode == "flow_only"

    report = _make_sample_report()
    state = ZnegopStateStore(state_path=tmp_path / "state.json", history_path=tmp_path / "history.jsonl")

    picks = select_daily_two_trends(report, state)
    assert len(picks) == 2
    assert picks[0].slot == "morning"
    assert picks[0].engine_track == "google_flow_ultra"
    assert picks[1].slot == "evening"
    assert picks[1].engine_track == "google_flow_ultra"
    assert picks[0].scored.item.url != picks[1].scored.item.url
    assert picks[0].scored.archetype != picks[1].scored.archetype

    date_dir = tmp_path / "2026-12-14"
    for pick in picks:
        ep = build_episode_plan(pick, run_date="2026-12-14", date_output_dir=date_dir)
        assert ep.flow_kit is not None
        assert ep.flow_kit.image_model == FLOW_IMAGE_MODEL == "Nano Banana 3.0"
        assert ep.status == "PENDING_FLOW_GEN"
        assert ep.rubric is not None and ep.rubric.passed and ep.rubric.total_score >= 85


def test_release_unpublished_planned_keeps_live_published(tmp_path: Path) -> None:
    state = ZnegopStateStore(state_path=tmp_path / "state.json", history_path=tmp_path / "history.jsonl")
    state.mark_planned("2026-12-14", "morning", "m_slug", "https://example.com/m", "local_remotion")
    state.mark_planned("2026-12-14", "evening", "e_slug", "https://example.com/e", "google_flow_ultra")
    state.mark_published("2026-12-14", "evening", "e_slug", "sha_e", "2026-12-14T20:00:00", live=True)

    released = state.release_unpublished_planned_for_date("2026-12-14")
    assert released == ["https://example.com/m"]
    assert not state.is_source_used("https://example.com/m")
    assert state.is_source_used("https://example.com/e")


def test_hybrid_selection_picks_local_morning_and_flow_evening(tmp_path: Path) -> None:
    report = _make_sample_report()
    state = ZnegopStateStore(state_path=tmp_path / "state.json", history_path=tmp_path / "history.jsonl")

    picks = select_daily_two_trends(report, state, mode="hybrid")
    assert len(picks) == 2
    assert picks[0].slot == "morning"
    assert picks[0].engine_track == "local_remotion"
    assert picks[1].slot == "evening"
    assert picks[1].engine_track == "google_flow_ultra"
    assert picks[0].scored.item.url != picks[1].scored.item.url
    assert picks[0].scored.archetype != picks[1].scored.archetype


def test_episode_plans_pass_qa_and_use_nano_banana_3_0(tmp_path: Path) -> None:
    report = _make_sample_report()
    state = ZnegopStateStore(state_path=tmp_path / "state.json", history_path=tmp_path / "history.jsonl")
    picks = select_daily_two_trends(report, state, mode="hybrid")

    date_dir = tmp_path / "2026-12-14"
    morning_ep = build_episode_plan(picks[0], run_date="2026-12-14", date_output_dir=date_dir)
    evening_ep = build_episode_plan(picks[1], run_date="2026-12-14", date_output_dir=date_dir)

    # Morning local slot passes both Znegop Rubric and custom_video_bot Rubric
    assert morning_ep.scheduled_time == "09:00"
    assert morning_ep.rubric is not None and morning_ep.rubric.passed
    assert morning_ep.rubric.total_score >= 85
    brief = CustomVideoBrief.model_validate_json(Path(morning_ep.brief_json_path).read_text(encoding="utf-8"))
    assert brief.target_channels == [ZNEGOP_CHANNEL_KEY]
    custom_audit = audit_custom_script_rubric(build_video_script_from_brief(brief))
    assert custom_audit.passed and custom_audit.total_score >= 85

    # Evening Flow slot uses Nano Banana 3.0 & passes Rubric
    assert evening_ep.scheduled_time == "20:00"
    assert evening_ep.flow_kit is not None
    assert evening_ep.flow_kit.image_model == FLOW_IMAGE_MODEL == "Nano Banana 3.0"
    assert all(sc.keyframe_model == "Nano Banana 3.0" for sc in evening_ep.flow_kit.scenes)
    assert evening_ep.rubric is not None and evening_ep.rubric.passed
    assert evening_ep.rubric.total_score >= 85

    # Auditor rejects forbidden legacy Nano Banana 2.1 or Omni 1.1 Flash
    evening_ep.flow_kit.image_model = "Nano Banana 2.1"
    bad_audit = audit_znegop_episode(evening_ep)
    assert not bad_audit.passed
    assert any("Nano Banana 3.0" in err for err in bad_audit.fatal_errors)


def test_dynamic_flow_themes_do_not_repeat_across_different_trends(tmp_path: Path) -> None:
    state = ZnegopStateStore(state_path=tmp_path / "state.json", history_path=tmp_path / "history.jsonl")
    op_pond = ScoredTrend(
        item=TrendItem(
            item_id="yt_api:pond1",
            source="youtube_api",
            market="GLOBAL",
            title="Building a Miniature Fish Pond",
            url="https://www.youtube.com/watch?v=pondtest",
            author_name="Sano Creator Shorts",
            views=11861558,
        ),
        archetype="miniature_asmr_timelapse",
        archetype_label="AI Miniature Construction ASMR / Timelapse",
        recommended_studio="Google Flow Ultra",
        recommended_skill=".agents/skills/ai-miniature-construction-asmr/SKILL.md",
        score=ScoreBreakdown(total_score=84.0),
    )
    op_coast = ScoredTrend(
        item=TrendItem(
            item_id="yt_api:coast1",
            source="youtube_api",
            market="GLOBAL",
            title="Abandoned Coastal Cottage to Dream Home!",
            url="https://www.youtube.com/shorts/coasttest",
            author_name="Mono Build",
            views=61483,
        ),
        archetype="miniature_asmr_timelapse",
        archetype_label="AI Miniature Construction ASMR / Timelapse",
        recommended_studio="Google Flow Ultra",
        recommended_skill=".agents/skills/ai-miniature-construction-asmr/SKILL.md",
        score=ScoreBreakdown(total_score=80.0),
    )
    op_cat = ScoredTrend(
        item=TrendItem(
            item_id="yt_api:cat1",
            source="youtube_api",
            market="GLOBAL",
            title="The Tiny Gift That Made Mom Cry Kitten",
            url="https://www.youtube.com/shorts/cattest",
            author_name="Shadow Paws",
            views=183328,
        ),
        archetype="ai_daily_life_family",
        archetype_label="AI Daily Life / Emotional Micro-Story",
        recommended_studio="Google Flow Ultra",
        recommended_skill=".agents/skills/ai-daily-life-family-video/SKILL.md",
        score=ScoreBreakdown(total_score=78.0),
    )
    report = DailyRadarReport(
        generated_at="2026-12-15 07:30:00",
        run_date="2026-12-15",
        top_opportunities=[op_pond, op_coast, op_cat],
    )
    picks = select_daily_two_trends(report, state, mode="flow_only")
    assert len(picks) == 2
    date_dir = tmp_path / "2026-12-15"
    ep1 = build_episode_plan(picks[0], run_date="2026-12-15", date_output_dir=date_dir)
    ep2 = build_episode_plan(picks[1], run_date="2026-12-15", date_output_dir=date_dir)

    assert "Koi" in ep1.title_vi or "hồ cá" in ep1.title_vi.lower()
    assert "mèo con" in ep2.title_vi.lower()
    assert ep1.flow_kit is not None and ep2.flow_kit is not None
    assert ep1.flow_kit.dna_lock_sheet != ep2.flow_kit.dna_lock_sheet
    assert ep1.rubric is not None and ep1.rubric.passed and ep1.rubric.total_score >= 95
    assert ep2.rubric is not None and ep2.rubric.passed and ep2.rubric.total_score >= 95


def test_publish_manifest_is_locked_to_tiktok_3_and_dry_run_default(tmp_path: Path) -> None:
    report = _make_sample_report()
    state = ZnegopStateStore(state_path=tmp_path / "state.json", history_path=tmp_path / "history.jsonl")
    picks = select_daily_two_trends(report, state, mode="hybrid")
    ep = build_episode_plan(picks[0], run_date="2026-12-14", date_output_dir=tmp_path / "2026-12-14")

    fake_mp4 = Path(ep.output_dir) / "video.mp4"
    fake_mp4.write_bytes(b"fake_mp4_header")
    manifest_path = write_znegop_publish_manifest(ep, fake_mp4, live=False)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    assert manifest["target_channels"] == ["tiktok_3"]
    assert manifest["dry_run"] is True
    assert manifest["scheduled_at"] == "2026-12-14T09:00:00"
    assert "tiktok_3" in manifest["channel_overrides"]
    assert "tiktok_1" not in manifest["channel_overrides"]
    assert "tiktok_2" not in manifest["channel_overrides"]


def test_focus_archetypes_niche_lock_and_self_contained_poll_captions(tmp_path: Path) -> None:
    report = _make_sample_report()
    state = ZnegopStateStore(state_path=tmp_path / "state.json", history_path=tmp_path / "history.jsonl")

    picks = select_daily_two_trends(
        report,
        state,
        mode="flow_only",
        focus_archetypes=frozenset({"miniature_asmr_timelapse"}),
    )
    assert len(picks) == 2
    # Slot 1 must honor focused timelapse archetype first
    assert picks[0].scored.archetype == "miniature_asmr_timelapse"

    date_dir = tmp_path / "2026-12-14-focus"
    for pick in picks:
        ep = build_episode_plan(pick, run_date="2026-12-14", date_output_dir=date_dir)
        # Caption must explicitly explain options (1) and (2), never dangling "chọn (1) hay (2)?"
        assert "chọn (1) hay (2)?" not in ep.tiktok_caption.lower()
        assert "(1)" in ep.tiktok_caption and "(2)" in ep.tiktok_caption
