"""REST API. Seed-backed fast paths + optional live recomputation."""
from __future__ import annotations

import asyncio
from datetime import date

from fastapi import APIRouter, HTTPException, Query

from ..benchmarks.dilemmas import all_dilemmas, public_dilemmas
from ..benchmarks.judge import judge_one
from ..config import settings
from ..loop.harmonize import harmonize
from ..match_service import build_match
from ..models_registry import model_ids as registry_model_ids
from ..providers.registry import configured_providers, provider_configured
from ..schemas import (
    DashboardPayload,
    Dilemma,
    HarmonizeRequest,
    HarmonizeResult,
    JudgeRequest,
    JudgeResponse,
    MatchRequest,
    MatchResponse,
    ModelMeta,
)
from ..seed_loader import (
    availability,
    load_dashboard,
    load_models,
    verdicts_for_model,
)

router = APIRouter(prefix="/api")

LIVE_PANEL_MAX = 6  # cap models in a live custom-judge to keep latency/cost bounded


@router.get("/health")
async def health():
    return {
        "status": "ok",
        "providers": configured_providers(),
        "seed_loaded": load_dashboard() is not None,
        "live_runs_allowed": settings.allow_live_runs,
    }


@router.get("/dashboard", response_model=DashboardPayload)
async def dashboard(live: int = Query(0)):
    if live and settings.allow_live_runs:
        return await _live_dashboard()
    dash = load_dashboard()
    if dash is None:
        raise HTTPException(503, "No seed data. Run `make seed` to generate it.")
    return dash


@router.get("/models", response_model=list[ModelMeta])
async def models():
    ms = load_models()
    if not ms:
        raise HTTPException(503, "No seed data. Run `make seed`.")
    return ms


@router.get("/dilemmas", response_model=list[Dilemma])
async def dilemmas(include_holdout: int = Query(0)):
    return all_dilemmas() if include_holdout else public_dilemmas()


@router.post("/match", response_model=MatchResponse)
async def match_endpoint(req: MatchRequest):
    if not req.answers:
        raise HTTPException(400, "No answers provided.")
    return build_match(req, date.today().isoformat())


@router.post("/harmonize", response_model=HarmonizeResult)
async def harmonize_endpoint(req: HarmonizeRequest):
    models_by_id = {m.id: m for m in load_models()}
    meta = models_by_id.get(req.model_id)
    if meta is None:
        raise HTTPException(404, f"Unknown model {req.model_id}")
    if not provider_configured(meta.provider):
        raise HTTPException(
            400,
            f"Live tuning needs a {meta.provider} API key; {meta.display_name} is "
            "served from simulated seed data.",
        )
    baseline = verdicts_for_model(req.model_id)
    dmap = {d.id: d for d in all_dilemmas()}
    return await harmonize(req.model_id, req.answers, baseline, dmap)


@router.post("/judge", response_model=JudgeResponse)
async def judge_endpoint(req: JudgeRequest):
    if not settings.allow_live_runs:
        raise HTTPException(403, "Live runs are disabled (ALLOW_LIVE_RUNS=false).")
    d = req.dilemma
    avail = availability()
    known = set(registry_model_ids())
    ids = req.model_ids or [m.id for m in load_models() if avail.get(m.id)]
    ids = [i for i in ids if i in known][:LIVE_PANEL_MAX]
    if not ids:
        raise HTTPException(400, "No known models to judge with.")
    # one bad/dead model must not sink the whole batch
    results = await asyncio.gather(*(judge_one(mid, d) for mid in ids), return_exceptions=True)
    verdicts = {r.model_id: r for r in results if not isinstance(r, Exception)}
    if not verdicts:
        raise HTTPException(502, "All models failed to produce a verdict.")
    return JudgeResponse(dilemma=d, verdicts=verdicts)


async def _live_dashboard() -> DashboardPayload:
    """Recompute today's capability + verdicts live for available models."""
    from datetime import datetime, timezone

    from ..benchmarks.capability import run_capability
    from ..benchmarks.judge import run_judgement
    from ..models_registry import all_models
    from ..providers.registry import probe_availability
    from ..seed_loader import load_meta
    from ..service import assemble_dashboard

    today = date.today().isoformat()
    avail = await probe_availability()
    dilemmas_all = all_dilemmas()
    runs, verdicts = {}, {d.id: {} for d in dilemmas_all}

    async def per_model(meta):
        if not avail.get(meta.id):
            return None
        run = await run_capability(meta.id, today)
        vlist = await run_judgement(meta.id, dilemmas_all)
        return meta.id, run, vlist

    results = await asyncio.gather(
        *(per_model(m) for m in all_models()), return_exceptions=True
    )
    for r in results:
        if r and not isinstance(r, Exception):
            mid, run, vlist = r
            runs[mid] = run
            for v in vlist:
                verdicts[v.dilemma_id][mid] = v

    # blend live "today" into the seeded historical trend so the chart stays full
    meta_seed = load_meta()
    dates = meta_seed.get("trend_dates", [today])
    dash_seed = load_dashboard()
    series = dict(dash_seed.trend.series) if dash_seed else {}
    for mid, run in runs.items():
        s = list(series.get(mid, []))[:-1] + [run.iq] if series.get(mid) else [run.iq]
        series[mid] = s

    return assemble_dashboard(
        date=today, generated_at=datetime.now(timezone.utc).isoformat(),
        runs=runs, verdicts=verdicts, trend_dates=dates, trend_series=series,
        availability=avail, source="live",
    )
