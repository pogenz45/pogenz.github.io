from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import re
from typing import Any

BANNED_SPAM_HASHTAGS = {
    "#viral",
    "#virals",
    "#viralvideos",
    "#xuhuong",
    "#fyp",
    "#foryou",
    "#foryoupage",
    "#hottiktok",
    "#tiktokviral",
    "#trending",
}

DEFAULT_CLEAN_HASHTAGS = [
    "#giadinhviet",
    "#doithuong",
    "#embe",
    "#haigiadinh",
    "#mitfamily",
]

PREFIX_CLEAN_RE = re.compile(
    r"^(?:(?:series|daily[\s_-]?life|mit[\s_-]?family|ep|tap|tập|video|clip|scene)[\s_-]*\d*[\s_-]*)+",
    re.IGNORECASE,
)


@dataclass
class ResolvedCaptionMeta:
    caption_body: str
    hashtags: list[str]
    full_caption: str
    privacy: str | None = None
    is_aigc: bool | None = None
    video_cover_timestamp_ms: int | None = None
    source: str = "filename"


def normalize_hashtags(raw_tags: list[str], fallback: list[str] | None = None) -> list[str]:
    clean: list[str] = []
    seen: set[str] = set()
    candidates = list(raw_tags) + list(fallback or DEFAULT_CLEAN_HASHTAGS)
    for item in candidates:
        token = str(item or "").strip()
        if not token:
            continue
        # Fix accidental double hash (e.g. ##cute) and spaces
        token = "#" + re.sub(r"^#+", "", token)
        token = re.sub(r"\s+", "", token)
        low = token.lower()
        if low in BANNED_SPAM_HASHTAGS or low in seen or len(token) <= 1:
            continue
        seen.add(low)
        clean.append(token)
        if len(clean) >= 5:
            break
    return clean


def filename_to_teasing_caption(video_path: Path) -> str:
    stem = video_path.stem
    # Remove trailing timestamp / random hex suffixes like _20261203 or _179626433
    stem = re.sub(r"[\s_-]+(?:20\d{6}|\d{9,}|[a-f0-9]{8})$", "", stem, flags=re.IGNORECASE)
    stem = PREFIX_CLEAN_RE.sub("", stem).strip(" _-.")
    stem = re.sub(r"[_]+", " ", stem)
    stem = re.sub(r"\s+", " ", stem).strip()
    if not stem:
        return "Khoảnh khắc vui nhà Mít"
    # Capitalize first letter while preserving Vietnamese diacritics
    return stem[0].upper() + stem[1:]


def resolve_video_caption(
    video_path: Path,
    default_hashtags: list[str] | None = None,
) -> ResolvedCaptionMeta:
    """Resolve caption/hashtags from optional .json or .txt sidecar, or auto-derive cleanly from filename."""
    json_sidecar = video_path.with_suffix(".json")
    txt_sidecar = video_path.with_suffix(".txt")

    if json_sidecar.exists():
        raw: dict[str, Any] = json.loads(json_sidecar.read_text(encoding="utf-8"))
        body = str(raw.get("caption") or raw.get("title") or "").strip()
        if not body:
            body = filename_to_teasing_caption(video_path)
        raw_tags = raw.get("hashtags") or []
        if isinstance(raw_tags, str):
            raw_tags = raw_tags.split()
        # Strip inline hashtags from body if hashtags array is provided
        inline_tags = re.findall(r"#[A-Za-z0-9_À-ỹ]+", body)
        tags = normalize_hashtags(list(raw_tags) + inline_tags, fallback=default_hashtags)
        clean_body = re.sub(r"(?:\s*#[A-Za-z0-9_À-ỹ]+)+$", "", body).strip()
        full_caption = f"{clean_body} {' '.join(tags)}".strip()[:2200]
        return ResolvedCaptionMeta(
            caption_body=clean_body,
            hashtags=tags,
            full_caption=full_caption,
            privacy=str(raw["privacy"]).strip() if raw.get("privacy") else None,
            is_aigc=bool(raw["is_aigc"]) if "is_aigc" in raw and raw["is_aigc"] is not None else None,
            video_cover_timestamp_ms=(
                int(raw["video_cover_timestamp_ms"])
                if raw.get("video_cover_timestamp_ms") is not None
                else None
            ),
            source="sidecar_json",
        )

    if txt_sidecar.exists():
        text = txt_sidecar.read_text(encoding="utf-8").strip()
        inline_tags = re.findall(r"#[A-Za-z0-9_À-ỹ]+", text)
        clean_body = re.sub(r"#[A-Za-z0-9_À-ỹ]+", "", text).strip()
        clean_body = re.sub(r"\s+", " ", clean_body).strip() or filename_to_teasing_caption(video_path)
        tags = normalize_hashtags(inline_tags, fallback=default_hashtags)
        full_caption = f"{clean_body} {' '.join(tags)}".strip()[:2200]
        return ResolvedCaptionMeta(
            caption_body=clean_body,
            hashtags=tags,
            full_caption=full_caption,
            source="sidecar_txt",
        )

    body = filename_to_teasing_caption(video_path)
    tags = normalize_hashtags([], fallback=default_hashtags)
    full_caption = f"{body} {' '.join(tags)}".strip()[:2200]
    return ResolvedCaptionMeta(
        caption_body=body,
        hashtags=tags,
        full_caption=full_caption,
        source="filename",
    )
