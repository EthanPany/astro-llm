"""Assembly layer: turn raw runs + verdicts + astrology into the DashboardPayload.

Pure, deterministic given its inputs. Used by both the seed generator (offline)
and the live API path.
"""
from __future__ import annotations

from .astrology import compatibility, daily_fortune, profile
from .benchmarks.dilemmas import public_dilemmas
from .benchmarks.scoring import blended_strength, status_from, suggestion_from
from .models_registry import all_models
from .schemas import (
    AlmanacCard,
    AstroProfile,
    CapabilityRun,
    DashboardPayload,
    Dilemma,
    Headline,
    ModelMeta,
    ModelVerdict,
    Trend,
)


def model_profile(meta: ModelMeta) -> AstroProfile:
    return profile(meta.birth, meta.display_name, meta.hq)


def build_card(
    meta: ModelMeta,
    run: CapabilityRun | None,
    baseline_iq: float,
    date: str,
) -> AlmanacCard:
    prof = model_profile(meta)
    fortune = daily_fortune(prof, date)
    iq = run.iq if run else 0.0
    iq_delta = round(iq - baseline_iq, 1) if run else 0.0
    status = status_from(iq, baseline_iq) if run else "未知"
    suggestion = suggestion_from(iq, iq_delta, fortune["score"])
    return AlmanacCard(
        model_id=meta.id,
        display_name=meta.display_name,
        provider=meta.provider,
        family=meta.family,
        tier=meta.tier,
        color=meta.color,
        glyph=meta.glyph,
        iq=iq,
        iq_delta=iq_delta,
        status=status,
        fortune_score=fortune["score"],
        lucky=fortune["lucky"],
        fortune_lines=fortune["lines"],
        zodiac=prof.zodiac,
        suggestion=suggestion,
        latency_ms_avg=run.latency_ms_avg if run else 0,
        tokens_total=run.tokens_total if run else 0,
        cost_usd=run.cost_usd if run else 0.0,
        pass_count=run.pass_count if run else 0,
        total=run.total if run else 0,
        available=meta.available,
    )


def _baseline_from_series(series: list[float] | None, today_iq: float) -> float:
    if not series or len(series) < 2:
        return today_iq
    prior = series[:-1]
    return round(sum(prior) / len(prior), 1)


def assemble_dashboard(
    date: str,
    generated_at: str,
    runs: dict[str, CapabilityRun],
    verdicts: dict[str, dict[str, ModelVerdict]],
    trend_dates: list[str],
    trend_series: dict[str, list[float]],
    availability: dict[str, bool],
    source: str = "seed",
) -> DashboardPayload:
    models = all_models()
    cards: list[AlmanacCard] = []
    for meta in models:
        meta.available = availability.get(meta.id, False)
        run = runs.get(meta.id)
        baseline = _baseline_from_series(trend_series.get(meta.id), run.iq if run else 0.0)
        cards.append(build_card(meta, run, baseline, date))

    # sort by blended strength (capability + fortune), luckiest+sharpest first
    cards.sort(key=lambda c: blended_strength(c.iq, c.fortune_score), reverse=True)

    rated = [c for c in cards if c.total > 0]
    overall_iq = round(sum(c.iq for c in rated) / len(rated), 1) if rated else 0.0
    top = cards[0] if cards else None

    if rated:
        sharp = [c for c in rated if c.status == "智商夯爆"]
        sluggish = [c for c in rated if c.status == "低迷"]
        if sharp:
            status = "夯爆"
            summary = (
                f"今日 {len(sharp)} 个模型智商夯爆，{top.display_name} 一马当先。"
                f" {len(sharp)} model(s) spiking today — lead by {top.display_name}."
            )
        elif sluggish and len(sluggish) >= len(rated) / 2:
            status = "低迷"
            summary = (
                "多数模型今日状态低迷，宜守不宜攻。"
                " Most models are sluggish today — play it safe."
            )
        else:
            status = "稳定"
            summary = (
                f"整体平稳，{top.display_name} 运势最佳。"
                f" Steady overall; {top.display_name} has the best fortune today."
            )
        headline = Headline(
            status=status,
            summary=summary,
            top_model_id=top.model_id,
            suggestion=top.suggestion,
            overall_iq=overall_iq,
        )
    else:
        from .schemas import Suggestion
        headline = Headline(
            status="未知", summary="No live data yet — showing registry only.",
            top_model_id=cards[0].model_id if cards else "",
            suggestion=Suggestion(action="hold", text="宜稳健 — awaiting first probe."),
            overall_iq=0.0,
        )

    return DashboardPayload(
        date=date,
        generated_at=generated_at,
        headline=headline,
        cards=cards,
        trend=Trend(dates=trend_dates, series=trend_series),
        dilemmas=public_dilemmas(),
        verdicts=verdicts,
        source=source,  # type: ignore[arg-type]
    )


# --------------------------------------------------------------------------- #
#  Match report (used by /api/match)
# --------------------------------------------------------------------------- #


def astro_compat_for(meta: ModelMeta, human: AstroProfile, date: str) -> dict:
    mp = model_profile(meta)
    base = compatibility(human, mp)
    # blend in today's fortune of the model so "today's affinity" moves daily
    fortune = daily_fortune(mp, date)
    score = round(base["score"] * 0.7 + fortune["score"] * 0.3, 1)
    return {"score": score, "note": base["note"], "zodiac": mp.zodiac}
