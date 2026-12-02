from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any

from .schemas import AnalysisCaseStudy, ObservedPost


def audit_case_integrity(case: AnalysisCaseStudy) -> dict[str, Any]:
    """Validate truthfulness, required structure, and rule compliance of a case study."""
    errors: list[str] = []
    warnings: list[str] = []

    if not case.case_slug.strip():
        errors.append("case_slug không được rỗng.")
    if not case.posts:
        errors.append("Case study chưa có bài viết nào được quan sát.")

    null_views_count = 0
    for idx, post in enumerate(case.posts, start=1):
        prefix = f"Post #{idx} ({post.post_id})"
        if not post.input_url or not post.resolved_url:
            errors.append(f"{prefix}: thiếu input_url hoặc resolved_url.")
        if not post.author_handle.startswith("@"):
            warnings.append(f"{prefix}: author_handle '{post.author_handle}' nên bắt đầu bằng '@'.")
        for field_name in ("likes", "comments_count", "bookmarks", "shares"):
            val = getattr(post, field_name)
            if val < 0:
                errors.append(f"{prefix}: {field_name} âm ({val}).")
        if post.views is None:
            null_views_count += 1
        elif post.views < 0:
            errors.append(f"{prefix}: views âm ({post.views}).")
        if not post.beats:
            warnings.append(f"{prefix}: chưa có timeline/slide beats.")
        if post.content is None:
            warnings.append(f"{prefix}: thiếu phân tích Trụ cột 1 (content).")
        if post.production is None:
            warnings.append(f"{prefix}: thiếu phân tích Trụ cột 2 (production).")
        if post.mechanism is None:
            warnings.append(f"{prefix}: thiếu phân tích Trụ cột 3 (mechanism).")

        h_audit = post.hashtag_audit()
        for w in h_audit["warnings"]:
            warnings.append(f"{prefix} [Hashtag]: {w}")

        sz_audit = post.safe_zone_audit()
        if not sz_audit["passed"]:
            warnings.append(
                f"{prefix} [Safe Zone]: phát hiện {sz_audit['issue_count']} lỗi đè UI cần sửa khi dựng lại."
            )

        yt_leaks = post.youtube_leak_audit()
        if yt_leaks:
            warnings.append(f"{prefix} [R-14]: phát hiện từ khóa CTA YouTube: {', '.join(yt_leaks)}")

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "post_count": len(case.posts),
        "null_views_posts": null_views_count,
        "truthfulness_note": (
            "Giữ nguyên views=null cho các bài TikTok desktop không hiển thị lượt xem; "
            "đánh giá hiệu suất bằng tỷ lệ Save/Like, Share/Like và phân loại ý định bình luận."
            if null_views_count > 0
            else "Toàn bộ bài viết đều có lượt xem quan sát trực tiếp."
        ),
    }


def _summarize_post(post: ObservedPost) -> dict[str, Any]:
    intent_counts = Counter(c.intent_tag for c in post.comments)
    lead_count = intent_counts.get("lead_learn", 0)
    replied_count = sum(1 for c in post.comments if c.creator_reply)
    return {
        "post_id": post.post_id,
        "input_url": post.input_url,
        "resolved_url": post.resolved_url,
        "author_handle": post.author_handle,
        "author_display_name": post.author_display_name,
        "posted_date": post.posted_date,
        "media_type": post.media_type,
        "archetype_key": post.archetype_key,
        "duration_sec": post.duration_sec,
        "slide_count": post.slide_count,
        "metrics": {
            "views": post.views,
            "likes": post.likes,
            "comments_count": post.comments_count,
            "bookmarks": post.bookmarks,
            "shares": post.shares,
            "save_to_like_pct": post.save_to_like_pct(),
            "share_to_like_pct": post.share_to_like_pct(),
            "comment_to_like_pct": post.comment_to_like_pct(),
            "save_tier": post.save_tier(),
        },
        "sound_name": post.sound_name,
        "labels_or_anchors": post.labels_or_anchors,
        "beat_count": len(post.beats),
        "observed_comment_count": len(post.comments),
        "comment_intents": dict(intent_counts),
        "lead_comment_pct": round((lead_count / len(post.comments)) * 100.0, 1) if post.comments else 0.0,
        "creator_replied_count": replied_count,
        "hashtag_audit": post.hashtag_audit(),
        "safe_zone_audit": post.safe_zone_audit(),
        "youtube_leaks": post.youtube_leak_audit(),
    }


def analyze_case_study(case: AnalysisCaseStudy) -> dict[str, Any]:
    """Run full 3-pillar quantitative & structural analysis on an observed TikTok case study."""
    integrity = audit_case_integrity(case)
    if not integrity["valid"]:
        raise ValueError("Invalid case study: " + "; ".join(integrity["errors"]))

    post_summaries = [_summarize_post(p) for p in case.posts]

    # Cluster by archetype_key
    grouped: dict[str, list[ObservedPost]] = defaultdict(list)
    for post in case.posts:
        grouped[post.archetype_key].append(post)

    archetypes: dict[str, dict[str, Any]] = {}
    for key, posts in grouped.items():
        save_ratios = [r for r in (p.save_to_like_pct() for p in posts) if r is not None]
        share_ratios = [r for r in (p.share_to_like_pct() for p in posts) if r is not None]
        durations = [p.duration_sec for p in posts if p.duration_sec is not None]
        slides = [p.slide_count for p in posts if p.slide_count is not None]

        colors: list[str] = []
        layout_zones: list[str] = []
        retention_triggers: list[str] = []
        save_triggers: list[str] = []
        comment_triggers: list[str] = []
        conversion_funnels: list[str] = []
        weaknesses: list[str] = []
        story_arcs: list[str] = []
        hooks: list[dict[str, str]] = []

        for p in posts:
            if p.content:
                story_arcs.append(p.content.story_arc_type)
                hooks.append(
                    {
                        "post_id": p.post_id,
                        "visual": p.content.hook_visual,
                        "text": p.content.hook_text,
                        "audio_or_verbal": p.content.hook_verbal_or_audio,
                    }
                )
            if p.production:
                colors.extend(p.production.color_palette)
                layout_zones.extend(p.production.layout_zones)
            if p.mechanism:
                retention_triggers.extend(p.mechanism.retention_triggers)
                save_triggers.extend(p.mechanism.save_triggers)
                comment_triggers.extend(p.mechanism.comment_triggers)
                if p.mechanism.conversion_funnel:
                    conversion_funnels.append(p.mechanism.conversion_funnel)
                weaknesses.extend(p.mechanism.weaknesses)

        archetypes[key] = {
            "archetype_key": key,
            "media_types": sorted({p.media_type for p in posts}),
            "post_ids": [p.post_id for p in posts],
            "creators": sorted({p.author_handle for p in posts}),
            "post_count": len(posts),
            "avg_save_to_like_pct": round(sum(save_ratios) / len(save_ratios), 2) if save_ratios else None,
            "min_save_to_like_pct": min(save_ratios) if save_ratios else None,
            "max_save_to_like_pct": max(save_ratios) if save_ratios else None,
            "avg_share_to_like_pct": round(sum(share_ratios) / len(share_ratios), 2) if share_ratios else None,
            "observed_durations_sec": durations,
            "observed_slide_counts": slides,
            "story_arcs": list(dict.fromkeys(story_arcs)),
            "hooks": hooks,
            "dominant_colors": list(dict.fromkeys(colors)),
            "layout_zones": list(dict.fromkeys(layout_zones)),
            "retention_triggers": list(dict.fromkeys(retention_triggers)),
            "save_triggers": list(dict.fromkeys(save_triggers)),
            "comment_triggers": list(dict.fromkeys(comment_triggers)),
            "conversion_funnels": list(dict.fromkeys(conversion_funnels)),
            "optimization_fixes": list(dict.fromkeys(weaknesses)),
        }

    # Global comment psychology across the ecosystem
    all_comments = [c for p in case.posts for c in p.comments]
    global_intent_counts = Counter(c.intent_tag for c in all_comments)
    total_likes = sum(p.likes for p in case.posts)
    total_bookmarks = sum(p.bookmarks for p in case.posts)
    total_shares = sum(p.shares for p in case.posts)
    total_comments = sum(p.comments_count for p in case.posts)

    weighted_save_to_like = round((total_bookmarks / total_likes) * 100.0, 2) if total_likes > 0 else None
    weighted_share_to_like = round((total_shares / total_likes) * 100.0, 2) if total_likes > 0 else None

    compliance_issues: list[dict[str, Any]] = []
    for ps in post_summaries:
        if not ps["hashtag_audit"]["compliant"] or not ps["safe_zone_audit"]["passed"] or ps["youtube_leaks"]:
            compliance_issues.append(
                {
                    "post_id": ps["post_id"],
                    "author_handle": ps["author_handle"],
                    "hashtag_warnings": ps["hashtag_audit"]["warnings"],
                    "safe_zone_issues": ps["safe_zone_audit"]["issues"],
                    "youtube_leaks": ps["youtube_leaks"],
                }
            )

    return {
        "case_slug": case.case_slug,
        "case_title": case.case_title,
        "ecosystem_theme": case.ecosystem_theme,
        "analyzed_at": case.analyzed_at,
        "integrity": integrity,
        "totals": {
            "posts": len(case.posts),
            "unique_creators": len({p.author_handle for p in case.posts}),
            "archetype_count": len(archetypes),
            "total_likes": total_likes,
            "total_bookmarks": total_bookmarks,
            "total_shares": total_shares,
            "total_comments_reported": total_comments,
            "total_comments_inspected": len(all_comments),
            "weighted_save_to_like_pct": weighted_save_to_like,
            "weighted_share_to_like_pct": weighted_share_to_like,
        },
        "comment_psychology": {
            "intent_counts": dict(global_intent_counts),
            "lead_learn_pct": round((global_intent_counts.get("lead_learn", 0) / len(all_comments)) * 100.0, 1)
            if all_comments
            else 0.0,
            "creator_reply_rate_pct": round(
                (sum(1 for c in all_comments if c.creator_reply) / len(all_comments)) * 100.0, 1
            )
            if all_comments
            else 0.0,
        },
        "posts": post_summaries,
        "archetypes": archetypes,
        "compliance_audit": {
            "posts_with_fixable_issues": len(compliance_issues),
            "details": compliance_issues,
        },
        "shared_insights": case.shared_insights,
        "recommended_skills": case.recommended_skills,
    }
