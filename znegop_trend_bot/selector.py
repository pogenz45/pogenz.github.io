from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from tiktok_trend_radar_bot.schemas import DailyRadarReport, ScoredTrend, TikTokVerificationEntry

from .config import DEFAULT_SELECTION_MODE, FLOW_ARCHETYPES, LOCAL_CODE_ARCHETYPES, RADAR_OUTPUT_ROOT
from .schemas import EngineTrack, SelectionMode, SlotName
from .state import ZnegopStateStore, load_external_stickman_titles_readonly


@dataclass
class SelectedSlotCandidate:
    slot: SlotName
    engine_track: EngineTrack
    scored: ScoredTrend
    verification: TikTokVerificationEntry | None
    selection_reason: str


def find_radar_json(date_str: str | None = None, radar_dir: Path = RADAR_OUTPUT_ROOT) -> Path:
    """Locate daily_radar_YYYY-MM-DD.json for a specific date or the latest available file."""
    if date_str:
        exact = radar_dir / f"daily_radar_{date_str}.json"
        if exact.exists():
            return exact
    candidates = sorted(radar_dir.glob("daily_radar_*.json"), reverse=True)
    if not candidates:
        raise FileNotFoundError(f"Không tìm thấy báo cáo daily_radar_*.json nào trong {radar_dir}")
    return candidates[0]


def _match_verification(
    report: DailyRadarReport,
    scored: ScoredTrend,
) -> TikTokVerificationEntry | None:
    for ver in report.tiktok_verifications or []:
        if scored.archetype == ver.format_slug or any(v.url == scored.item.url for v in ver.observed_videos):
            return ver
    return None


def _author_key(scored: ScoredTrend) -> str:
    return (scored.item.author_handle or scored.item.author_name or scored.item.item_id).strip().lower()


def _is_stickman_overlap(scored: ScoredTrend, external_titles: set[str]) -> bool:
    if scored.archetype != "stickman_what_if_story" or not external_titles:
        return False
    low = scored.item.title.lower()
    for ext in external_titles:
        if len(ext) >= 12 and (ext in low or low in ext):
            return True
    return False


def _pick_best_candidate(
    pool: list[ScoredTrend],
    *,
    preferred_archetypes: frozenset[str] | None,
    used_urls: set[str],
    used_authors: set[str],
    used_archetypes: set[str],
    external_stickman_titles: set[str],
) -> ScoredTrend | None:
    def _eligible(require_pref: bool, require_new_arch: bool, require_new_author: bool) -> ScoredTrend | None:
        for cand in pool:
            if cand.is_noise:
                continue
            if cand.item.url in used_urls:
                continue
            if _is_stickman_overlap(cand, external_stickman_titles):
                continue
            if require_pref and preferred_archetypes is not None and cand.archetype not in preferred_archetypes:
                continue
            if require_new_arch and cand.archetype in used_archetypes:
                continue
            if require_new_author and _author_key(cand) in used_authors:
                continue
            return cand
        return None

    # Progressive fallback while preserving URL uniqueness & channel diversity
    for req_pref, req_arch, req_auth in (
        (True, True, True),
        (True, False, True),
        (True, False, False),
        (False, True, True),
        (False, False, True),
        (False, False, False),
    ):
        found = _eligible(req_pref, req_arch, req_auth)
        if found is not None:
            return found
    return None


def select_daily_two_trends(
    report: DailyRadarReport,
    state: ZnegopStateStore,
    *,
    mode: SelectionMode = DEFAULT_SELECTION_MODE,  # type: ignore[assignment]
    ignore_used: bool = False,
    focus_archetypes: frozenset[str] | None = None,
) -> list[SelectedSlotCandidate]:
    """
    Pick 2 diverse high-viral candidates from DailyRadarReport (default: `flow_only` — 100% Google Flow Ultra):
    - Morning (09:00):
      * flow_only (default) -> best Google Flow Ultra (Nano Banana 3.0 + Omni 1.2 Flash / Veo 3.1 - Lite) candidate
      * hybrid / local_only (legacy optional) -> best Local Code Engine ($0) candidate
    - Evening (20:00):
      * flow_only (default) / hybrid -> second diverse Google Flow Ultra (Nano Banana 3.0 + Omni 1.2 Flash / Veo 3.1 - Lite) candidate
      * local_only (legacy optional) -> second diverse Local Code Engine ($0) candidate
    """
    pool = sorted(
        [op for op in report.top_opportunities if not op.is_noise],
        key=lambda op: op.score.total_score,
        reverse=True,
    )
    if not pool:
        raise ValueError("Báo cáo Radar không có cơ hội hợp lệ nào để chọn.")

    used_urls = set() if ignore_used else set(state.data.get("used_source_urls", []))
    external_stickman_titles = load_external_stickman_titles_readonly()
    used_authors: set[str] = set()
    used_archetypes: set[str] = set()
    selected: list[SelectedSlotCandidate] = []

    if mode == "hybrid":
        slot_specs: list[tuple[SlotName, EngineTrack, frozenset[str], str]] = [
            (
                "morning",
                "local_remotion",
                LOCAL_CODE_ARCHETYPES,
                "Slot Sáng (09:00) — Tự động dựng cục bộ $0 (Remotion v4) ngay lúc 07:45",
            ),
            (
                "evening",
                "google_flow_ultra",
                FLOW_ARCHETYPES,
                "Slot Tối (20:00) — Google Flow Ultra (Nano Banana 3.0 + Omni 1.2 Flash / Veo 3.1 - Lite)",
            ),
        ]
    elif mode == "local_only":
        slot_specs = [
            (
                "morning",
                "local_remotion",
                LOCAL_CODE_ARCHETYPES,
                "Slot Sáng (09:00) — Tự động dựng cục bộ $0 (Remotion v4)",
            ),
            (
                "evening",
                "local_remotion",
                LOCAL_CODE_ARCHETYPES,
                "Slot Tối (20:00) — Tự động dựng cục bộ $0 (Remotion v4, khác định dạng/kênh)",
            ),
        ]
    else:  # flow_only
        flow_prefs = focus_archetypes if focus_archetypes else FLOW_ARCHETYPES
        slot_specs = [
            (
                "morning",
                "google_flow_ultra",
                flow_prefs,
                "Slot Sáng (09:00) — Google Flow Ultra (Nano Banana 3.0 + Omni 1.2 Flash / Veo 3.1 - Lite)",
            ),
            (
                "evening",
                "google_flow_ultra",
                flow_prefs,
                "Slot Tối (20:00) — Google Flow Ultra (Nano Banana 3.0 + Omni 1.2 Flash / Veo 3.1 - Lite, cùng ngách chính giữ tệp)",
            ),
        ]

    for slot_name, track, pref_archs, reason in slot_specs:
        cand = _pick_best_candidate(
            pool,
            preferred_archetypes=pref_archs,
            used_urls=used_urls,
            used_authors=used_authors,
            used_archetypes=used_archetypes,
            external_stickman_titles=external_stickman_titles,
        )
        if cand is None:
            # If all URLs were historically used, allow fallback on fresh non-duplicate within today's batch
            cand = _pick_best_candidate(
                pool,
                preferred_archetypes=pref_archs,
                used_urls={s.scored.item.url for s in selected},
                used_authors=used_authors,
                used_archetypes=used_archetypes,
                external_stickman_titles=external_stickman_titles,
            )
        if cand is None:
            continue

        used_urls.add(cand.item.url)
        used_authors.add(_author_key(cand))
        used_archetypes.add(cand.archetype)
        selected.append(
            SelectedSlotCandidate(
                slot=slot_name,
                engine_track=track,
                scored=cand,
                verification=_match_verification(report, cand),
                selection_reason=reason,
            )
        )

    return selected
