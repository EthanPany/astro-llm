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
from ..benchmarks.capability_tasks import all_tasks
from ..benchmarks.dilemmas import all_dilemmas
from ..benchmarks.judge import run_judgement
from ..benchmarks.scoring import iq_from
from ..config import SEED_DIR
from ..models_registry import all_models
from ..providers.registry import probe_availability
from ..schemas import CapabilityRun, Dilemma, ModelMeta, ModelVerdict, TaskResult
from ..service import assemble_dashboard, model_profile

TREND_DAYS = 8
TASK_COUNT = len(all_tasks())

# characteristic pass-count fraction by tier — baseline for SYNTHESIZED (no-key) models
_TIER_FRAC = {"flagship": 0.85, "reasoning": 0.85, "coding": 0.80, "balanced": 0.68, "fast": 0.52}


def _seed_int(*parts: str) -> int:
    return int(hashlib.sha256("|".join(parts).encode()).hexdigest()[:12], 16)


def _tier_center(meta: ModelMeta) -> int:
    return round(_TIER_FRAC.get(meta.tier, 0.7) * TASK_COUNT)


def _synth_run(meta: ModelMeta, on: str, passed: int | None = None) -> CapabilityRun:
    if passed is None:
        # wobble around the tier center (used for no-key models' "today")
        center = _tier_center(meta)
        passed = max(0, min(TASK_COUNT, center + (_seed_int(meta.id, on, "pass") % 7) - 3))
    base_lat = {"flagship": 4200, "reasoning": 9000, "coding": 3800, "balanced": 2600, "fast": 1500}
    lat = base_lat.get(meta.tier, 3000) + (_seed_int(meta.id, on, "lat") % 1500)
    tok = TASK_COUNT * (140 + _seed_int(meta.id, on, "tok") % 400)
    cost = round(tok / 1_000_000 * (meta.price_in + meta.price_out) / 2, 5)
    per_task = [
        TaskResult(task_id=t.id, ok=(i < passed), latency_ms=lat)
        for i, t in enumerate(all_tasks())
    ]
    return CapabilityRun(
        model_id=meta.id, date=on, total=TASK_COUNT, pass_count=passed,
        iq=iq_from(passed, TASK_COUNT), latency_ms_avg=lat, tokens_total=tok,
        cost_usd=cost, refusal_rate=0.0, resp_len_avg=40 + _seed_int(meta.id, on, "len") % 120,
        per_task=per_task,
    )


def _history_pass(meta: ModelMeta, on: str, anchor: int) -> int:
    """A day of synthetic history wobbling symmetrically around `anchor` (today's
    real pass count), so most days read 稳定 with the occasional spike/dip — not a
    permanent upward bias that makes every model look like it spiked today."""
    wob = (_seed_int(meta.id, on, "hist") % 5) - 2  # -2..+2, centered
    return max(0, min(TASK_COUNT, anchor + wob))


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

    print("[seed] probing availability ...")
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

    # ---- build trend series: synthesized history anchored on TODAY's real result
    #      (so deltas are small & believable), real/synth today as the last point
    trend_series: dict[str, list[float]] = {}
    capability_history: dict[str, list[dict]] = {}
    for meta in all_models():
        today_run = runs_today[meta.id]
        anchor = today_run.pass_count
        hist: list[CapabilityRun] = []
        for d in dates[:-1]:
            hist.append(_synth_run(meta, d, passed=_history_pass(meta, d, anchor)))
        hist.append(today_run)  # today (real if available)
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


def reassemble() -> None:
    """Recompute dashboard.json from the already-committed capability/verdict seed,
    WITHOUT calling any provider. Use after tweaking scoring/astrology so you don't
    re-spend tokens just to re-render."""
    cap = json.loads((SEED_DIR / "capability.json").read_text())
    verd_raw = json.loads((SEED_DIR / "verdicts.json").read_text())
    meta = json.loads((SEED_DIR / "meta.json").read_text())
    runs_today = {mid: CapabilityRun.model_validate(hist[-1]) for mid, hist in cap.items()}
    trend_series = {mid: [r["iq"] for r in hist] for mid, hist in cap.items()}
    verdicts = {
        did: {m: ModelVerdict.model_validate(v) for m, v in mv.items()}
        for did, mv in verd_raw.items()
    }
    dash = assemble_dashboard(
        date=meta["date"], generated_at=meta["generated_at"], runs=runs_today,
        verdicts=verdicts, trend_dates=meta["trend_dates"], trend_series=trend_series,
        availability=meta["available"], source="seed",
    )
    _write("dashboard.json", dash.model_dump())
    print("[seed] reassembled dashboard.json from existing data (no API calls)")


def _write(name: str, obj) -> None:
    path = SEED_DIR / name
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    import sys

    if "--reassemble" in sys.argv:
        reassemble()
    else:
        asyncio.run(generate_seed())
