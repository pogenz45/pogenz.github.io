from __future__ import annotations

from pathlib import Path
import sys

import pytest

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

from tiktok_analyzer_bot.analyzer import analyze_case_study, audit_case_integrity
from tiktok_analyzer_bot.cli import main as cli_main
from tiktok_analyzer_bot.schemas import AnalysisCaseStudy
from tiktok_analyzer_bot.synthesizer import (
    render_deep_analysis_markdown,
    render_production_blueprint_markdown,
    synthesize_skill_bundle,
)

REAL_CASE_JSON = (
    WORKSPACE_ROOT
    / "training_data"
    / "deep_format_analyzer"
    / "faceless_stickman_youtube_ecosystem"
    / "videos_breakdown.json"
)


def test_real_case_loads_and_preserves_null_views() -> None:
    case = AnalysisCaseStudy.load_json(REAL_CASE_JSON)
    assert case.case_slug == "faceless_stickman_youtube_ecosystem"
    assert len(case.posts) == 3
    # Truthfulness: desktop view did not expose views, so views stay strictly None
    assert all(p.views is None for p in case.posts)
    assert case.posts[0].duration_sec == 62
    assert case.posts[1].duration_sec is None
    assert case.posts[2].media_type == "photo_carousel"
    assert case.posts[2].slide_count == 6


def test_quantitative_ratios_and_audits_on_real_dataset() -> None:
    case = AnalysisCaseStudy.load_json(REAL_CASE_JSON)
    link1, link2, link3 = case.posts

    assert link1.save_to_like_pct() == pytest.approx(62.21, abs=0.05)
    assert link1.save_tier() == "mega_save_trap"
    assert link2.save_to_like_pct() == pytest.approx(40.38, abs=0.05)
    assert link2.save_tier() == "high_save_blueprint"
    assert link3.save_to_like_pct() == pytest.approx(72.98, abs=0.05)
    assert link3.save_tier() == "mega_save_trap"

    # Link 1 hashtag audit must catch glued #hottiktok#xuhuong and banned generic tags
    h1 = link1.hashtag_audit()
    assert not h1["compliant"]
    assert "#hottiktok#xuhuong" in h1["glued_tags"]
    assert "#xuhuong" in h1["banned_tags"]
    assert "#tiktokviral" in h1["banned_tags"]

    # Link 2 hashtag audit must pass clean 4 niche tags
    h2 = link2.hashtag_audit()
    assert h2["compliant"]
    assert h2["glued_tags"] == []
    assert h2["banned_tags"] == []

    # Link 3 safe zone audit must flag observed bottom overlay clipping
    sz3 = link3.safe_zone_audit()
    assert not sz3["passed"]
    assert sz3["issue_count"] >= 5


def test_analyze_case_study_clusters_archetypes_and_comments() -> None:
    case = AnalysisCaseStudy.load_json(REAL_CASE_JSON)
    integrity = audit_case_integrity(case)
    assert integrity["valid"] is True
    assert integrity["null_views_posts"] == 3

    report = analyze_case_study(case)
    assert report["totals"]["posts"] == 3
    assert report["totals"]["unique_creators"] == 2
    assert report["totals"]["archetype_count"] == 2
    assert report["totals"]["weighted_save_to_like_pct"] == pytest.approx(67.06, abs=0.05)

    assert "faceless_youtube_case_study_video" in report["archetypes"]
    assert "dark_ai_tool_infographic_carousel" in report["archetypes"]
    assert report["archetypes"]["faceless_youtube_case_study_video"]["post_count"] == 2
    assert report["archetypes"]["dark_ai_tool_infographic_carousel"]["post_count"] == 1

    # Link 3 has 100% lead comments (6/6)
    link3_summary = next(p for p in report["posts"] if p["post_id"] == "7704991299694251282")
    assert link3_summary["lead_comment_pct"] == 100.0
    assert report["comment_psychology"]["lead_learn_pct"] > 50.0


def test_markdown_reports_and_skill_synthesizer(tmp_path: Path) -> None:
    case = AnalysisCaseStudy.load_json(REAL_CASE_JSON)
    report = analyze_case_study(case)

    md_report = render_deep_analysis_markdown(case, report)
    assert "@loglee846" in md_report
    assert "@marketingthucchien" in md_report
    assert "kaomei / stickman-video-director" in md_report
    assert "#hottiktok#xuhuong" in md_report

    md_blueprint = render_production_blueprint_markdown(case, report)
    assert "vi-VN-NamMinhNeural" in md_blueprint
    assert "#0E0E10" in md_blueprint
    assert "#DC2626" in md_blueprint

    written = synthesize_skill_bundle(
        case=case,
        report=report,
        skill_name="sample-extracted-carousel",
        archetype_filter="dark_ai_tool_infographic_carousel",
        output_dir=tmp_path / "sample-extracted-carousel",
    )
    assert written["skill_md"].exists()
    assert written["visual_spec"].exists()
    assert written["script_blueprints"].exists()
    skill_text = written["skill_md"].read_text(encoding="utf-8")
    assert "name: sample-extracted-carousel" in skill_text
    assert "Rubric Kiểm duyệt 100 Điểm" in skill_text
    assert ">= 22%" in skill_text


def test_cli_init_analyze_and_extract_end_to_end(tmp_path: Path) -> None:
    # Test init-case
    rc_init = cli_main(
        [
            "init-case",
            "--slug",
            "smoke_case",
            "--title",
            "Smoke Case",
            "--theme",
            "Test Theme",
            "--urls",
            "https://vt.tiktok.com/test1/",
            "--output-root",
            str(tmp_path),
        ]
    )
    assert rc_init == 0
    assert (tmp_path / "smoke_case" / "videos_breakdown.json").exists()

    # Test analyze into tmp_path
    out_dir = tmp_path / "analysis_out"
    rc_analyze = cli_main(["analyze", str(REAL_CASE_JSON), "--out-dir", str(out_dir)])
    assert rc_analyze == 0
    assert (out_dir / "analysis_summary.json").exists()
    assert (out_dir / "deep_analysis_report.md").exists()
    assert (out_dir / "production_blueprint.md").exists()

    # Test extract-skill into tmp_path
    skill_dir = tmp_path / "extracted_video_skill"
    rc_skill = cli_main(
        [
            "extract-skill",
            str(REAL_CASE_JSON),
            "--skill-name",
            "extracted-video-skill",
            "--archetype",
            "faceless_youtube_case_study_video",
            "--write-dir",
            str(skill_dir),
        ]
    )
    assert rc_skill == 0
    assert (skill_dir / "SKILL.md").exists()
