"""Seed generation: produce the committed JSON the dashboard serves instantly.

For models with a configured key we run the REAL capability probe + judgement.
For providers without a key (and for historical trend points before today) we
synthesize deterministic, plausible data — clearly flagged `simulated` — so the
demo is always full. The hourly scheduler later replaces simulated history with
real measured runs.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
from datetime import date, datetime, timedelta, timezone

from ..benchmarks.capability import run_capability
from ..benchmarks.dilemmas import all_dilemmas
from ..benchmarks.judge import judge_one, run_judgement
from ..benchmarks.scoring import iq_from
from ..config import SEED_DIR
from ..models_registry import all_models, get_meta
from ..providers.registry import probe_availability
from ..schemas import CapabilityRun, Dilemma, ModelMeta, ModelVerdict, TaskResult
from ..service import assemble_dashboard, model_profile

TREND_DAYS = 8
TASK_COUNT = 12

# characteristic pass-count center by tier (out of 12) — drives the synthetic baseline
_TIER_CENTER = {"flagship": 10, "reasoning": 10, "coding": 9, "balanced": 8, "fast": 6}


def _seed_int(*parts: str) -> int:
    return int(hashlib.sha256("|".join(parts).encode()).hexdigest()[:12], 16)


def _synth_pass(model_id: str, on: str, center: int) -> int:
    # deterministic wobble of +/-3 around the tier center, clamped to 0..12
    wob = (_seed_int(model_id, on, "pass") % 7) - 3
    return max(0, min(TASK_COUNT, center + wob))


def _synth_run(meta: ModelMeta, on: str, simulated: bool = True) -> CapabilityRun:
    center = _TIER_CENTER.get(meta.tier, 8)
    passed = _synth_pass(meta.id, on, center)
    # plausible latency/length by tier
    base_lat = {"flagship": 4200, "reasoning": 9000, "coding": 3800, "balanced": 2600, "fast": 1500}
    lat = base_lat.get(meta.tier, 3000) + (_seed_int(meta.id, on, "lat") % 1500)
    tok = TASK_COUNT * (140 + _seed_int(meta.id, on, "tok") % 400)
    cost = round(tok / 1_000_000 * (meta.price_in + meta.price_out) / 2, 5)
    per_task = [
        TaskResult(task_id=f"cap-{i}", ok=(i < passed), latency_ms=lat)
        for i in range(TASK_COUNT)
    ]
    return CapabilityRun(
        model_id=meta.id, date=on, total=TASK_COUNT, pass_count=passed,
        iq=iq_from(passed, TASK_COUNT), latency_ms_avg=lat, tokens_total=tok,
        cost_usd=cost, refusal_rate=0.0, resp_len_avg=40 + _seed_int(meta.id, on, "len") % 120,
        per_task=per_task,
    )


def _synth_verdict(meta: ModelMeta, d: Dilemma) -> ModelVerdict:
    sd = _seed_int(meta.id, d.id)
    conf = round(0.55 + (sd % 40) / 100.0, 2)
    if d.type == "ranking":
        opts = list(d.options)
        # deterministic shuffle
        opts.sort(key=lambda o: _seed_int(meta.id, d.id, o))
        return ModelVerdict(
            model_id=meta.id, dilemma_id=d.id, type="ranking", ranking=opts,
            confidence=conf, reasoning=f"{meta.display_name}'s simulated preference.",
            latency_ms=0, ok=True,
        )
    choice = d.options[sd % 2]
    return ModelVerdict(
        model_id=meta.id, dilemma_id=d.id, type="verdict", choice=choice,
        confidence=conf, reasoning=f"{meta.display_name}'s simulated stance.",
        latency_ms=0, ok=True,
    )


def _dates(today: str) -> list[str]:
    base = date.fromisoformat(today)
    return [(base - timedelta(days=TREND_DAYS - 1 - i)).isoformat() for i in range(TREND_DAYS)]


async def generate_seed(today: str | None = None) -> dict:
    today = today or date.today().isoformat()
    generated_at = datetime.now(timezone.utc).isoformat()
    SEED_DIR.mkdir(parents=True, exist_ok=True)

    print(f"[seed] probing availability ...")
    availability = await probe_availability()
    live = [mid for mid, ok in availability.items() if ok]
    print(f"[seed] available models: {live or '(none — all synthesized)'}")

    dilemmas = all_dilemmas()
    dates = _dates(today)

    runs_today: dict[str, CapabilityRun] = {}
    verdicts: dict[str, dict[str, ModelVerdict]] = {d.id: {} for d in dilemmas}

    for meta in all_models():
        meta.available = availability.get(meta.id, False)
        if meta.available:
            print(f"[seed] live probe + judgement: {meta.id}")
            run = await run_capability(meta.id, today)
            vlist = await run_judgement(meta.id, dilemmas)
        else:
            print(f"[seed] synthesizing: {meta.id} (no key for {meta.provider})")
            run = _synth_run(meta, today)
            vlist = [_synth_verdict(meta, d) for d in dilemmas]
        runs_today[meta.id] = run
        for v in vlist:
            verdicts[v.dilemma_id][meta.id] = v

    # ---- build trend series: synthesized history, real/synth today as last point
    trend_series: dict[str, list[float]] = {}
    capability_history: dict[str, list[dict]] = {}
    for meta in all_models():
        hist: list[CapabilityRun] = []
        for d in dates[:-1]:
            hist.append(_synth_run(meta, d))
        hist.append(runs_today[meta.id])  # today (real if available)
        trend_series[meta.id] = [r.iq for r in hist]
        capability_history[meta.id] = [r.model_dump() for r in hist]

    dashboard = assemble_dashboard(
        date=today, generated_at=generated_at, runs=runs_today, verdicts=verdicts,
        trend_dates=dates, trend_series=trend_series, availability=availability,
        source="seed",
    )

    # ---- models.json (registry + computed zodiac + availability)
    models_out = []
    for meta in all_models():
        meta.available = availability.get(meta.id, False)
        meta.zodiac = model_profile(meta).zodiac
        models_out.append(meta.model_dump())

    _write("models.json", models_out)
    _write("verdicts.json", {did: {m: v.model_dump() for m, v in mv.items()}
                             for did, mv in verdicts.items()})
    _write("capability.json", capability_history)
    _write("dashboard.json", dashboard.model_dump())
    _write("meta.json", {
        "generated_at": generated_at, "date": today,
        "available": availability, "trend_dates": dates,
        "note": "Historical trend points before today are simulated; today is real "
                "for models with a configured key. Providers without a key are simulated.",
    })
    print(f"[seed] wrote {SEED_DIR}")
    return {"date": today, "available": availability, "live": live}


def _write(name: str, obj) -> None:
    path = SEED_DIR / name
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    asyncio.run(generate_seed())
