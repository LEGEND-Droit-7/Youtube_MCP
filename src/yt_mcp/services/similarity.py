"""Local similarity scoring for videos (FR-1.3) and channels (FR-2.2, FR-2.3). ADR-004.

score = sum(w_f * s_f for available features f) / sum(w_f for available features f)

Features that cannot be computed (no tags, unknown category, missing duration, hidden
subscriber counts) are skipped and the remaining weights are renormalised, so missing data
never causes failure (FR-1.3, FR-2.3). Scores are application-computed, not YouTube scores
(SRS 5.5).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from ..durations import seconds_to_minutes
from ..models import Video
from .text import TfidfModel, cosine, jaccard, shared_terms, tokenize

SCORE_LABEL = "application-computed similarity (0-1); not a YouTube metric"


@dataclass
class Scored:
    item_id: str
    score: float
    components: dict[str, float | None]
    reasons: list[str] = field(default_factory=list)


def _combine(components: dict[str, float | None], weights: dict[str, float]) -> float:
    total_w = sum(weights[k] for k, v in components.items() if v is not None and k in weights)
    if total_w <= 0:
        return 0.0
    raw = sum(weights[k] * v for k, v in components.items() if v is not None and k in weights)
    return round(raw / total_w, 4)


def video_doc(video: Video) -> list[str]:
    # Title is repeated so it weighs more than a long description.
    return tokenize(video.title) * 2 + tokenize(video.description) + tokenize(" ".join(video.tags))


def duration_similarity(a: int | None, b: int | None) -> float | None:
    if not a or not b:
        return None
    return round(min(a, b) / max(a, b), 4)


def rank_videos(
    source: Video, candidates: list[Video], weights: dict[str, float], min_score: float
) -> list[Scored]:
    docs = {v.id: video_doc(v) for v in [source, *candidates]}
    model = TfidfModel(docs.values())
    src_vec = model.vector(docs[source.id])
    src_tags = {t.lower() for t in source.tags}
    results: list[Scored] = []
    for cand in candidates:
        vec = model.vector(docs[cand.id])
        text = round(cosine(src_vec, vec), 4)
        cand_tags = {t.lower() for t in cand.tags}
        tags = round(jaccard(src_tags, cand_tags), 4) if src_tags and cand_tags else None
        category = (
            (1.0 if cand.category_id == source.category_id else 0.0)
            if source.category_id and cand.category_id
            else None
        )
        duration = duration_similarity(source.duration_seconds, cand.duration_seconds)
        comps = {"text": text, "tags": tags, "category": category, "duration": duration}
        score = _combine(comps, weights)
        if score < min_score:
            continue
        reasons = []
        terms = shared_terms(src_vec, vec)
        if terms:
            reasons.append("shares key terms: " + ", ".join(terms))
        if tags:
            common = sorted(src_tags & cand_tags)[:5]
            reasons.append(f"{len(src_tags & cand_tags)} shared tag(s): " + ", ".join(common))
        elif tags is None:
            reasons.append("tags unavailable for comparison (scored without tags)")
        if category == 1.0 and cand.category_name:
            reasons.append(f"same category ({cand.category_name})")
        if duration is not None and duration >= 0.6:
            reasons.append(
                f"similar length ({seconds_to_minutes(cand.duration_seconds)} vs "
                f"{seconds_to_minutes(source.duration_seconds)} min)"
            )
        results.append(Scored(cand.id, score, comps, reasons))
    results.sort(key=lambda s: (-s.score, s.item_id))
    return results
