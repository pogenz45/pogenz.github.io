from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
from statistics import median
from typing import Any, Literal

import httpx
from pydantic import BaseModel, Field

from .collectors import _parse_iso8601_duration, _utc_now
from .config import DATA_ROOT, DEFAULT_USER_AGENT, get_youtube_radar_api_key

DEFAULT_YT_MATRIX_SEEDS_PATH = DATA_ROOT / "yt_niche_matrix_seeds.json"

NicheVerdict = Literal[
    "GO_SUPER_OPEN",
    "GO_OPEN",
    "WATCH_BORDERLINE",
    "TRAP_OLD_CHANNELS",
    "DEAD_LOW_AMMO",
]


class NicheCellSeed(BaseModel):
    cell_id: str
    topic: str
    market: str
    language: str = "en"
    native_queries: list[str] = Field(default_factory=list)
    recommended_studio: str = ""
    notes: str = ""


class NicheMatrixSeedConfig(BaseModel):
    schema_version: str = "1.0"
    updated_at: str = ""
    methodology: str = ""
    cells: list[NicheCellSeed] = Field(default_factory=list)

    @classmethod
    def load_json(cls, path: Path = DEFAULT_YT_MATRIX_SEEDS_PATH) -> "NicheMatrixSeedConfig":
        return cls.model_validate_json(path.read_text(encoding="utf-8"))


class NicheVideoSample(BaseModel):
    video_id: str
    title: str
    url: str
    channel_id: str
    channel_title: str
    published_at: str
    duration_sec: int
    views: int
    likes: int | None = None
    channel_published_at: str | None = None
    channel_age_months: float | None = None
    channel_subs: int | None = None
    view_to_sub_ratio: float | None = None
    matched_query: str = ""


class NicheCellEvaluation(BaseModel):
    cell_id: str
    topic: str
    market: str
    language: str
    recommended_studio: str = ""
    queries_used: list[str] = Field(default_factory=list)

    sample_longform_count: int = 0
    ammo_100k_count: int = 0
    unique_100k_channels: int = 0
    median_views: float = 0.0
    median_views_band: str = "SMALL_UNDER_150K"
    median_channel_age_months: float | None = None
    youngest_winner_months: float | None = None
    young_channel_pct_12m: float = 0.0
    instant_open_3m_test: bool = False
    median_view_to_sub_ratio: float | None = None
    estimated_vet_views_1_5pct: int = 0
    est_videos_for_250k_month: int | None = None

    passed_ammo_gate: bool = False  # >= 8 videos >= 100K
    passed_open_door_gate: bool = False  # >= 25% channels <= 12m
    passed_no_dead_niche_gate: bool = False  # >= 2 distinct channels >= 100K
    passed_sweet_spot_views: bool = False  # 150K - 600K sweet spot (04/08/2026 correction)

    openness_score: float = 0.0
    verdict: NicheVerdict = "WATCH_BORDERLINE"
    warnings: list[str] = Field(default_factory=list)
    top_young_winners: list[NicheVideoSample] = Field(default_factory=list)


class YouTubeNicheMatrixReport(BaseModel):
    generated_at: str
    run_date: str
    days_back: int = 365
    quota_units_est: int = 0
    cells_evaluated: list[NicheCellEvaluation] = Field(default_factory=list)

    def save_json(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(self.model_dump(mode="json"), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )


def compute_title_jaccard(title_a: str, title_b: str) -> float:
    """
    Compute token-level Jaccard similarity between two titles.
    Per @anongvn / ShopAPI sidebar recommendation data (n=1,667 videos):
    target Jaccard 0.20 (~4 shared words) to >= 0.50 lifts right-sidebar appearance up to 18.2%.
    """
    toks_a = set(re.findall(r"[^\W_]{2,}", title_a.lower()))
    toks_b = set(re.findall(r"[^\W_]{2,}", title_b.lower()))
    if not toks_a or not toks_b:
        return 0.0
    return round(len(toks_a & toks_b) / len(toks_a | toks_b), 4)


def evaluate_niche_cell(
    seed: NicheCellSeed,
    samples: list[NicheVideoSample],
    *,
    queries_used: list[str] | None = None,
) -> NicheCellEvaluation:
    """
    Apply @anongvn + ShopAPI Open-Door YouTube Long-Form Market Filters:
      1. ĐỦ ĐẠN: >= 8 videos >= 100K views (in top 20 long-form within past year)
      2. CỬA MỞ: >= 25% winning channels <= 12 months old (strongest predictor: age rho=-0.756)
      3. NGƯỠNG VIEW TRUNG VỊ CHUẨN (04/08/2026 fix): 150K - 600K sweet spot; warn > 1.5M (rho=-0.472)
      4. CHỐNG TUYẾN CHẾT: >= 2 distinct channels >= 100K views (avoid "label by others" flat trap)
      5. TỶ LỆ VIEW/SUB TRUNG VỊ (rho=+0.558) + Phép thử nhanh <= 3 tháng tuổi
    """
    long_samples = [s for s in samples if s.duration_sec >= 240]
    long_samples.sort(key=lambda s: s.views, reverse=True)
    top20 = long_samples[:20]

    winners_100k = [s for s in top20 if s.views >= 100_000]
    ammo_count = len(winners_100k)
    unique_100k_ch = len({s.channel_id for s in winners_100k})

    # Base pool for medians: use >=100K winners if >= 3 exist, else top20
    stat_pool = winners_100k if len(winners_100k) >= 3 else top20
    views_list = [s.views for s in stat_pool]
    med_views = float(median(views_list)) if views_list else 0.0

    # Channel age stats (deduplicated by channel_id within stat_pool)
    ch_ages: dict[str, float] = {}
    for s in stat_pool:
        if s.channel_age_months is not None and s.channel_id not in ch_ages:
            ch_ages[s.channel_id] = s.channel_age_months
    age_vals = list(ch_ages.values())
    med_age = round(float(median(age_vals)), 1) if age_vals else None
    youngest_winner = round(min(age_vals), 1) if age_vals else None
    young_12m_pct = (
        round((sum(1 for a in age_vals if a <= 12.0) / len(age_vals)) * 100.0, 1)
        if age_vals
        else 0.0
    )
    instant_3m = any(
        s.views >= 100_000 and s.channel_age_months is not None and s.channel_age_months <= 3.0
        for s in top20
    )

    v2s_vals = [s.view_to_sub_ratio for s in stat_pool if s.view_to_sub_ratio is not None]
    med_v2s = round(float(median(v2s_vals)), 2) if v2s_vals else None

    if med_views < 150_000:
        band = "SMALL_UNDER_150K"
    elif med_views <= 600_000:
        band = "SWEET_SPOT_150K_600K"
    elif med_views <= 1_500_000:
        band = "HIGH_600K_1500K"
    else:
        band = "TRAP_OVER_1500K"

    est_vet = int(round(med_views * 0.015))
    est_vids_250k = int(round(250_000 / est_vet)) if est_vet >= 500 else None

    passed_ammo = ammo_count >= 8
    passed_open = young_12m_pct >= 25.0
    passed_no_dead = unique_100k_ch >= 2
    passed_sweet = 150_000 <= med_views <= 600_000

    # Transparent 100-point Openness Score
    # 1. Open door & young channel age (/35)
    open_pts = 0.0
    if young_12m_pct >= 60.0:
        open_pts += 22.0
    elif young_12m_pct >= 40.0:
        open_pts += 18.0
    elif young_12m_pct >= 25.0:
        open_pts += 13.0
    elif young_12m_pct > 0:
        open_pts += 5.0

    if med_age is not None:
        if med_age <= 8.0:
            open_pts += 10.0
        elif med_age <= 16.0:
            open_pts += 8.0
        elif med_age <= 30.0:
            open_pts += 4.0
    if instant_3m:
        open_pts += 3.0
    open_pts = min(35.0, open_pts)

    # 2. Ammo >= 100K & >= 2 distinct channels (/25)
    ammo_pts = min(15.0, (ammo_count / 10.0) * 15.0)
    if unique_100k_ch >= 5:
        ammo_pts += 10.0
    elif unique_100k_ch >= 2:
        ammo_pts += 7.0
    elif unique_100k_ch == 1:
        ammo_pts += 2.0

    # 3. Median views sweet spot 150K-600K (/20) — penalizes >1.5M closed traps
    if band == "SWEET_SPOT_150K_600K":
        view_pts = 20.0
    elif band == "HIGH_600K_1500K":
        view_pts = 14.0
    elif band == "SMALL_UNDER_150K":
        view_pts = 8.0 if med_views >= 80_000 else 4.0
    else:  # TRAP_OVER_1500K
        view_pts = 4.0

    # 4. Median View/Sub ratio (/20)
    v2s_pts = 0.0
    if med_v2s is not None:
        if med_v2s >= 15.0:
            v2s_pts = 20.0
        elif med_v2s >= 6.0:
            v2s_pts = 15.0
        elif med_v2s >= 2.5:
            v2s_pts = 10.0
        elif med_v2s >= 1.0:
            v2s_pts = 5.0

    score = round(open_pts + ammo_pts + view_pts + v2s_pts, 1)

    warnings: list[str] = []
    if med_age is not None and med_age > 48.0:
        warnings.append(f"CẢNH BÁO CÁI BẪY KÊNH GIÀ: tuổi kênh trung vị {med_age:.1f} tháng (> 48 tháng).")
    if band == "TRAP_OVER_1500K":
        warnings.append(f"View trung vị quá cao ({med_views:,.0f} > 1.5M) — tương quan âm với cửa mở kênh mới.")
    if not passed_no_dead:
        warnings.append(f"Nguy cơ 'Tuyến Chết' (chỉ có {unique_100k_ch} kênh đạt >= 100K; cần >= 2 kênh khác nhau).")
    if not passed_ammo:
        warnings.append(f"Chưa đủ đạn ({ammo_count}/20 video >= 100K; chuẩn >= 8).")

    if (med_age is not None and med_age > 48.0) or (young_12m_pct < 15.0 and band == "TRAP_OVER_1500K"):
        verdict: NicheVerdict = "TRAP_OLD_CHANNELS"
    elif ammo_count < 4 or not passed_no_dead:
        verdict = "DEAD_LOW_AMMO"
    elif score >= 75.0 and young_12m_pct >= 40.0 and passed_no_dead:
        verdict = "GO_SUPER_OPEN"
    elif score >= 58.0 and passed_open and passed_no_dead:
        verdict = "GO_OPEN"
    else:
        verdict = "WATCH_BORDERLINE"

    young_winners = sorted(
        [s for s in top20 if s.channel_age_months is not None and s.channel_age_months <= 12.0],
        key=lambda s: (s.channel_age_months or 999.0, -s.views),
    )[:5]
    if not young_winners:
        young_winners = top20[:3]

    return NicheCellEvaluation(
        cell_id=seed.cell_id,
        topic=seed.topic,
        market=seed.market,
        language=seed.language,
        recommended_studio=seed.recommended_studio,
        queries_used=list(queries_used or seed.native_queries[:1]),
        sample_longform_count=len(top20),
        ammo_100k_count=ammo_count,
        unique_100k_channels=unique_100k_ch,
        median_views=round(med_views, 1),
        median_views_band=band,
        median_channel_age_months=med_age,
        youngest_winner_months=youngest_winner,
        young_channel_pct_12m=young_12m_pct,
        instant_open_3m_test=instant_3m,
        median_view_to_sub_ratio=med_v2s,
        estimated_vet_views_1_5pct=est_vet,
        est_videos_for_250k_month=est_vids_250k,
        passed_ammo_gate=passed_ammo,
        passed_open_door_gate=passed_open,
        passed_no_dead_niche_gate=passed_no_dead,
        passed_sweet_spot_views=passed_sweet,
        openness_score=score,
        verdict=verdict,
        warnings=warnings,
        top_young_winners=young_winners,
    )


def scan_youtube_niche_matrix(
    seeds: list[NicheCellSeed],
    *,
    days_back: int = 365,
    queries_per_cell: int = 1,
    timeout: float = 15.0,
) -> YouTubeNicheMatrixReport:
    """
    Live scanner using isolated YOUTUBE_RADAR_API_KEY (never touches publisher/.secrets).
    Defaults to 1 native query per cell (~102 units/cell) -> 4 cells = ~408 / 10,000 daily free units.
    """
    api_key = get_youtube_radar_api_key()
    if not api_key:
        raise RuntimeError("Thiếu YOUTUBE_RADAR_API_KEY trong tiktok_trend_radar_bot/.env để chạy yt-niche-scan.")

    now = _utc_now()
    published_after = (now - timedelta(days=days_back)).strftime("%Y-%m-%dT%H:%M:%SZ")
    headers = {"User-Agent": DEFAULT_USER_AGENT}
    quota_units = 0
    evaluations: list[NicheCellEvaluation] = []

    with httpx.Client(headers=headers, timeout=timeout) as client:
        for seed in seeds:
            active_queries = seed.native_queries[: max(1, queries_per_cell)]
            discovered: dict[str, str] = {}  # video_id -> matched_query

            for q in active_queries:
                params = {
                    "part": "snippet",
                    "q": q,
                    "type": "video",
                    "videoDuration": "medium",  # 4-20 min Long-Form sweet spot
                    "order": "viewCount",
                    "publishedAfter": published_after,
                    "relevanceLanguage": seed.language,
                    "maxResults": 20,
                    "key": api_key,
                }
                resp = client.get("https://www.googleapis.com/youtube/v3/search", params=params)
                quota_units += 100
                if resp.status_code != 200:
                    continue
                for entry in resp.json().get("items", []):
                    vid = entry.get("id", {}).get("videoId")
                    if vid and vid not in discovered:
                        discovered[vid] = q

            if not discovered:
                evaluations.append(evaluate_niche_cell(seed, [], queries_used=active_queries))
                continue

            video_ids = list(discovered.keys())
            video_meta: dict[str, dict[str, Any]] = {}
            channel_ids: set[str] = set()
            for i in range(0, len(video_ids), 50):
                chunk = video_ids[i : i + 50]
                r = client.get(
                    "https://www.googleapis.com/youtube/v3/videos",
                    params={"part": "snippet,statistics,contentDetails", "id": ",".join(chunk), "key": api_key},
                )
                quota_units += 1
                if r.status_code != 200:
                    continue
                for item in r.json().get("items", []):
                    vid = item.get("id")
                    if vid:
                        video_meta[vid] = item
                        cid = item.get("snippet", {}).get("channelId")
                        if cid:
                            channel_ids.add(cid)

            ch_info: dict[str, tuple[str | None, float | None, int | None]] = {}
            cid_list = list(channel_ids)
            for i in range(0, len(cid_list), 50):
                chunk = cid_list[i : i + 50]
                r = client.get(
                    "https://www.googleapis.com/youtube/v3/channels",
                    params={"part": "snippet,statistics", "id": ",".join(chunk), "key": api_key},
                )
                quota_units += 1
                if r.status_code != 200:
                    continue
                for ch in r.json().get("items", []):
                    cid = ch.get("id")
                    if not cid:
                        continue
                    pub_raw = ch.get("snippet", {}).get("publishedAt")
                    age_m: float | None = None
                    if pub_raw:
                        try:
                            dt = datetime.fromisoformat(pub_raw.replace("Z", "+00:00"))
                            age_m = round(max(0.1, (now - dt).total_seconds() / (86400.0 * 30.4375)), 2)
                        except ValueError:
                            age_m = None
                    subs_raw = ch.get("statistics", {}).get("subscriberCount")
                    subs = int(subs_raw) if subs_raw is not None and str(subs_raw).isdigit() else None
                    ch_info[cid] = (pub_raw, age_m, subs)

            samples: list[NicheVideoSample] = []
            for vid, item in video_meta.items():
                snip = item.get("snippet", {})
                stats = item.get("statistics", {})
                dur = _parse_iso8601_duration(item.get("contentDetails", {}).get("duration", ""))
                if dur is None or dur < 240:
                    continue
                views = int(stats.get("viewCount", 0) or 0)
                likes = int(stats["likeCount"]) if "likeCount" in stats and str(stats["likeCount"]).isdigit() else None
                cid = snip.get("channelId", "")
                ch_pub, ch_age, ch_subs = ch_info.get(cid, (None, None, None))
                v2s = round(views / ch_subs, 2) if (ch_subs and ch_subs > 0) else None
                samples.append(
                    NicheVideoSample(
                        video_id=vid,
                        title=snip.get("title", ""),
                        url=f"https://www.youtube.com/watch?v={vid}",
                        channel_id=cid,
                        channel_title=snip.get("channelTitle", ""),
                        published_at=snip.get("publishedAt", ""),
                        duration_sec=dur,
                        views=views,
                        likes=likes,
                        channel_published_at=ch_pub,
                        channel_age_months=ch_age,
                        channel_subs=ch_subs,
                        view_to_sub_ratio=v2s,
                        matched_query=discovered.get(vid, ""),
                    )
                )

            evaluations.append(evaluate_niche_cell(seed, samples, queries_used=active_queries))

    evaluations.sort(key=lambda e: e.openness_score, reverse=True)
    return YouTubeNicheMatrixReport(
        generated_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        run_date=datetime.now().strftime("%Y-%m-%d"),
        days_back=days_back,
        quota_units_est=quota_units,
        cells_evaluated=evaluations,
    )


def diagnose_channel_ladder(
    *,
    videos_published: int,
    max_impressions_single: int,
    avg_impressions_per_video: float,
    subs: int,
    watch_hours: float,
    max_video_views: int = 0,
    ctr_pct: float | None = None,
    retention_pct: float | None = None,
    sub_rate_pct: float | None = None,
) -> dict[str, Any]:
    """
    Apply @anongvn's 3-Level Channel Ladder + ShopAPI 10/20-Video Market Gates & 3 Content Gates.
    """
    actions: list[str] = []
    content_gates: dict[str, str] = {}

    if subs >= 1000 and watch_hours >= 4000:
        level = "CAP_3_YPP_READY"
        actions.append("Đủ điều kiện BKT (1.000 sub + 4.000 giờ): Nộp YPP, nối GA theo cụm riêng (ưu tiên GA cứng), giữ nhịp 1.5-4 video/tuần đúng tệp gốc để không gãy view sau BKT.")
        actions.append("Kênh đã thắng → Có thể nhân bản sang kênh kế tiếp (tỷ lệ 5/7 sau khi kênh 1 BKT) và kéo kênh mới bằng 4 Thẻ video + 1 Thẻ Playlist chia đều nửa sau video.")
    elif subs >= 100:
        level = "CAP_2_PUSH_YPP"
        actions.append(f"Đang ở CẤP 2 ({subs}/1.000 sub · {watch_hours:.0f}/4.000 giờ): Subs là nút thắt thật — soi Studio -> Video đề xuất để nhân bản tuyến thắng và kéo độ giống tiêu đề Jaccard 0.20–0.50.")
    elif max_impressions_single > 500:
        level = "CAP_1_FIND_AUDIENCE"
        if videos_published >= 10:
            actions.append("LUẬT CẮT LỖ CẤP 1: Đã >= 10 video nhưng chưa đạt 100 sub → ĐỔI TUYẾN NỘI DUNG (nhắm 7/10 video vào 1 tiểu tuyến hẹp có >= 2 kênh đối thủ đạt 100K).")
        else:
            actions.append(f"Đang ở CẤP 1 ({videos_published}/10 video, {subs}/100 sub): Đánh tập trung 7/10 video đầu vào ĐÚNG 1 tiểu tuyến bé để YouTube hiểu tệp.")
    else:
        level = "CAP_0_ACTIVE_MAIL"
        if videos_published >= 10:
            actions.append("LUẬT CẮT LỖ CẤP 0: Đã >= 10 video nhưng không video nào > 500 hiển thị → ĐỔI MAIL / CÁCH LY HỒ SƠ MỚI (3-3-3: Brand Account + 3 Gmail + 3 IPv6 + 3 MoreLogin).")
        else:
            actions.append(f"Đang ở CẤP 0 ({videos_published}/10 video): Tiếp tục test tới mốc 10 video để kiểm tra Active Mail (> 500 hiển thị).")

    # 10-video Market Gate (Impressions/video)
    if videos_published >= 10:
        if avg_impressions_per_video >= 20_000:
            market_gate = "PASS_RIGHT_MARKET (>=20K imp/vid)"
        elif avg_impressions_per_video >= 5_000:
            market_gate = "BORDERLINE (5K-20K imp/vid)"
            actions.append("Cổng Thị trường vùng biên (5K–20K imp/vid): Tối ưu mạnh bao bì (CTR >= 6%) và kiểm tra lại độ mở thị trường.")
        else:
            market_gate = "FAIL_WRONG_MARKET (<5K imp/vid)"
            actions.append("CỔNG THỊ TRƯỜNG ĐỎ (< 5.000 imp/video sau 10 clip): Sai thị trường → ĐỔI NGÔN NGỮ / NGÁCH NGAY, không cố sửa nội dung.")
    else:
        market_gate = "PENDING (<10 videos)"

    # 20-video Hard Stop Gate
    if videos_published >= 20 and max_video_views < 50_000:
        actions.append("CỔNG DỪNG CỨNG VIDEO #20: Đã >= 20 video nhưng chưa có clip nào bung > 50K view (100% kênh thắng bung trong 20 clip đầu) → DỪNG KÊNH / ĐỔI HƯỚNG.")

    # 3 Content Gates
    if ctr_pct is not None:
        if ctr_pct >= 6.0:
            content_gates["ctr"] = f"PASS ({ctr_pct:.1f}% >= 6%)"
        elif ctr_pct >= 4.0:
            content_gates["ctr"] = f"BORDERLINE ({ctr_pct:.1f}%)"
            actions.append("CTR 4-6%: Test 3 thumbnail A/B rõ ở cỡ điện thoại + Jaccard tiêu đề 0.20–0.50.")
        else:
            content_gates["ctr"] = f"FAIL ({ctr_pct:.1f}% < 4%)"
            actions.append("CTR vùng chết (< 4%): Làm lại hoàn toàn bao bì (tiêu đề + thumbnail) trước khi ra tập tiếp.")

    if retention_pct is not None:
        if retention_pct >= 45.0:
            content_gates["retention"] = f"STRONG ({retention_pct:.1f}% >= 45%)"
        elif retention_pct >= 30.0:
            content_gates["retention"] = f"OK_LONGFORM ({retention_pct:.1f}% >= 30%)"
        else:
            content_gates["retention"] = f"FAIL ({retention_pct:.1f}% < 30%)"
            actions.append("Giữ chân vùng chết (< 30%): Sửa 30s đầu theo chuẩn 21 đối thủ (chữ ngay giây 0, <= 1 đổi hình 0-10s, hình khớp danh từ/con số, không nhạc dạo trước giọng).")

    if sub_rate_pct is not None:
        if sub_rate_pct >= 1.2:
            content_gates["sub_rate"] = f"PASS ({sub_rate_pct:.2f}% >= 1.2%)"
        elif sub_rate_pct >= 0.8:
            content_gates["sub_rate"] = f"BORDERLINE ({sub_rate_pct:.2f}%)"
        else:
            content_gates["sub_rate"] = f"FAIL ({sub_rate_pct:.2f}% < 0.8%)"
            actions.append("Sub-rate vùng chết (< 0.8%): Tập trung 1 tiểu tuyến duy nhất và cài CTA gợi ý tập tiếp theo.")

    return {
        "channel_level": level,
        "market_gate_10vid": market_gate,
        "content_gates": content_gates,
        "recommended_actions": actions,
    }


def render_niche_matrix_markdown(report: YouTubeNicheMatrixReport) -> str:
    lines: list[str] = [
        f"# YouTube Long-Form Open-Door Niche Matrix — {report.run_date} (Chuẩn `@anongvn` & ShopAPI)",
        "",
        f"> **Thời điểm quét:** `{report.generated_at}` · **Cửa sổ:** `{report.days_back}` ngày · **Quota ước tính:** `~{report.quota_units_est}` units (`YOUTUBE_RADAR_API_KEY` độc lập)",
        "> **Bộ lọc khoa học:** `Đủ đạn >= 8 vid >= 100K` · `Cửa mở >= 25% kênh <= 12 tháng` (`rho = -0.756`) · `Ngưỡng view chuẩn 150K–600K` (cảnh báo `> 1.5M`) · `>= 2 kênh khác nhau >= 100K`",
        "",
        "## 1. Xếp hạng Ô Thị trường (Chủ đề × Quốc gia)",
        "",
        "| Hạng | Điểm | Phán quyết | Ô thị trường | Đạn `>=100K` (Kênh) | View trung vị | Tuổi kênh TB | `% <= 12th` | Phép thử `<= 3th` | View/Sub TB | Vét `1.5%` / clip |",
        "|---:|---:|---|---|---:|---:|---:|---:|---|---:|---:|",
    ]
    for idx, c in enumerate(report.cells_evaluated, start=1):
        age_str = f"{c.median_channel_age_months:.1f}th" if c.median_channel_age_months is not None else "—"
        v2s_str = f"{c.median_view_to_sub_ratio:.1f}x" if c.median_view_to_sub_ratio is not None else "—"
        test_3m = "PASS" if c.instant_open_3m_test else "NO"
        lines.append(
            f"| {idx} | **{c.openness_score:.1f}** | `{c.verdict}` | **{c.topic}** (`{c.market}`) | "
            f"`{c.ammo_100k_count}/{c.sample_longform_count}` (`{c.unique_100k_channels}` kênh) | "
            f"{c.median_views:,.0f} | {age_str} | **{c.young_channel_pct_12m:.0f}%** | {test_3m} | {v2s_str} | ~{c.estimated_vet_views_1_5pct:,} |"
        )

    lines.extend(["", "## 2. Chi tiết Kênh Trẻ Bứt Phá & Cảnh báo từng Ô", ""])
    for c in report.cells_evaluated:
        lines.append(f"### `{c.cell_id}` — {c.topic} (`{c.market}`) · **`{c.openness_score:.1f}/100`** (`{c.verdict}`)")
        lines.append(f"- **Từ khóa bản địa đã quét:** {', '.join(f'`{q}`' for q in c.queries_used)}")
        if c.recommended_studio:
            lines.append(f"- **Xưởng phù hợp trong dự án:** {c.recommended_studio}")
        if c.est_videos_for_250k_month:
            lines.append(f"- **Ước tính tốc độ chạm `250K` view/tháng (tỷ lệ vét `1.5%`):** ~`{c.est_videos_for_250k_month}` video")
        if c.warnings:
            lines.append(f"- **Cảnh báo:** {' | '.join(c.warnings)}")
        if c.top_young_winners:
            lines.append("- **Kênh trẻ nổi bật để mở Chrome trắng 30 phút & học đối thủ:**")
            for w in c.top_young_winners[:4]:
                age_lbl = f"{w.channel_age_months:.1f}th" if w.channel_age_months is not None else "?"
                sub_lbl = f"{w.channel_subs:,} sub" if w.channel_subs is not None else "? sub"
                lines.append(
                    f"  - [{w.title[:72]}]({w.url}) — `{w.channel_title}` (`{age_lbl}`, `{sub_lbl}`, **{w.views:,} views**, `{w.duration_sec // 60}m{w.duration_sec % 60:02d}s`)"
                )
        lines.append("")

    lines.extend(
        [
            "## 3. Quy chuẩn Dựng Long-Form & Quản trị Đa Kênh (`@anongvn`)",
            "",
            "- **Chắc 1 kênh BKT trước khi nhân bản** (số liệu thực nghiệm: `5/7` vs `1/100` nếu dàn trải sớm).",
            "- **30 giây đầu chuẩn `21` đối thủ triệu view:** Chữ neo ngay giây `0`, tối đa `1` đổi hình giây `0–10`, `4` đổi hình giây `10–30`, hình khớp sát danh từ/con số lời thoại, vào thẳng giọng (không dạo nhạc trước), tải kèm file `.srt` SEO.",
            "- **Thang 3 Cấp:** `Cấp 0 > 500 imp` (`10` vid chưa qua → đổi mail) → `Cấp 1 >= 100 sub` (`7/10` vid cùng 1 tiểu tuyến bé; `10` vid chưa qua → đổi tuyến) → `Cấp 2: 1.000 sub + 4.000 giờ` (cổng dừng cứng ở video `#20` nếu chưa có clip `> 50K`).",
            "",
        ]
    )
    return "\n".join(lines)
