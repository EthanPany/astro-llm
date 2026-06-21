"""Hourly capability probe scheduler (APScheduler).

Disabled by default (ENABLE_SCHEDULER=false). When on, it probes available models
on an interval, persists real runs to SQLite, and refreshes the daily report so
the trend chart becomes real measured data over time.
"""
from __future__ import annotations

import asyncio
from datetime import date, datetime, timezone

from apscheduler.schedulers.asyncio import AsyncIOScheduler

from .benchmarks.capability import run_capability
from .config import settings
from .models_registry import all_models
from .providers.registry import probe_availability
from .storage.db import save_run, upsert_daily_report


async def probe_once() -> dict:
    today = date.today().isoformat()
    avail = await probe_availability()
    saved = []
    for meta in all_models():
        if not avail.get(meta.id):
            continue
        run = await run_capability(meta.id, today)
        save_run(run)
        saved.append({"model_id": meta.id, "iq": run.iq, "pass": run.pass_count})
    report = {"date": today, "ran_at": datetime.now(timezone.utc).isoformat(), "runs": saved}
    upsert_daily_report(today, report)
    return report


def start_scheduler() -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler(timezone="UTC")
    scheduler.add_job(
        lambda: asyncio.create_task(probe_once()),
        "interval",
        minutes=settings.probe_interval_minutes,
        id="hourly_probe",
        next_run_time=None,  # don't fire immediately on boot
    )
    scheduler.start()
    return scheduler
