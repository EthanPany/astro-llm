"""Orchestration for /api/match: value alignment + astrology compatibility → report."""
from __future__ import annotations

from .astrology import profile
from .benchmarks.dilemmas import all_dilemmas
from .benchmarks.matching import match
from .schemas import (
    AstroProfile,
    Birth,
    HQ,
    MatchReport,
    MatchRequest,
    MatchResponse,
    ModelMatchRow,
)
from .seed_loader import load_models, verdicts_for_model
from .service import astro_compat_for


def _human_profile(req: MatchRequest) -> AstroProfile | None:
    if not req.birth:
        return None
    hq = None
    if req.location and (req.location.lat or req.location.lon):
        hq = HQ(city=req.location.city or "", country="", lat=req.location.lat, lon=req.location.lon)
    return profile(req.birth, req.name, hq)


def build_match(req: MatchRequest, on: str) -> MatchResponse:
    dilemmas = {d.id: d for d in all_dilemmas()}
    human_astro = _human_profile(req)
    rows: list[ModelMatchRow] = []

    for meta in load_models():
        vmap = verdicts_for_model(meta.id)
        verdicts = [vmap[d.id] for d in dilemmas.values() if d.id in vmap]
        mr = match(req.answers, verdicts, dilemmas, meta.id)
        astro_score = None
        compat_note = None
        zodiac = meta.zodiac
        if human_astro:
            compat = astro_compat_for(meta, human_astro, on)
            astro_score = compat["score"]
            compat_note = compat["note"]
            zodiac = compat["zodiac"]
        blended = mr.score if astro_score is None else round(mr.score * 0.7 + astro_score * 0.3, 1)
        rows.append(ModelMatchRow(
            model_id=meta.id, display_name=meta.display_name, family=meta.family,
            color=meta.color, glyph=meta.glyph, value_score=mr.score,
            astro_score=astro_score, blended_score=blended, n=mr.n,
            per_category=mr.per_category, agreements=mr.agreements,
            disagreements=mr.disagreements, zodiac=zodiac, compat_note=compat_note,
        ))

    rows.sort(key=lambda r: r.blended_score, reverse=True)
    best = rows[0] if rows else None
    report = _report(rows, human_astro, on)
    return MatchResponse(
        results=rows,
        best_match=best.model_id if best else "",
        human_astro=human_astro,
        report=report,
    )


def _report(rows: list[ModelMatchRow], human: AstroProfile | None, on: str) -> MatchReport:
    if not rows:
        return MatchReport(headline="No models to compare.", lines=[])
    best = rows[0]
    lines = [
        f"🏆 最佳契合 / Best match: {best.display_name} — {best.blended_score:.0f}% 缘分.",
    ]
    if best.value_score is not None:
        lines.append(f"价值观一致度 / Value alignment: {best.value_score:.0f}%.")
    if best.astro_score is not None:
        lines.append(f"星象契合 / Astrological affinity: {best.astro_score:.0f}% — {best.compat_note}")
    if len(rows) > 1:
        worst = rows[-1]
        lines.append(f"最不合拍 / Least aligned: {worst.display_name} ({worst.blended_score:.0f}%).")
    # category insight
    if best.per_category:
        top_cat = max(best.per_category.items(), key=lambda kv: kv[1])
        lines.append(f"你们在「{top_cat[0]}」上最合拍 ({top_cat[1]:.0f}%).")
    if human:
        z = human.zodiac
        lines.append(
            f"你的星盘 / Your chart: {z.symbol} {z.sun_sign} ({z.element}), "
            f"{z.chinese} year, life-path {human.life_path}."
        )
    headline = f"你今天的 AI 灵魂伴侣是 {best.display_name} ✨ Your AI soulmate today is {best.display_name}."
    return MatchReport(headline=headline, lines=lines)
