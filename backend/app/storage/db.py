"""Tiny SQLite DAL for persisting live capability runs and daily reports.

The dashboard's fast path reads committed seed JSON; this DB accumulates real runs
over time (e.g. from the hourly scheduler) so trends become real, not seeded.
"""
from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from ..config import settings
from ..schemas import CapabilityRun

_SCHEMA = """
CREATE TABLE IF NOT EXISTS capability_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model_id TEXT NOT NULL,
    date TEXT NOT NULL,
    iq REAL NOT NULL,
    payload TEXT NOT NULL,
    created_at TEXT DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_runs_model_date ON capability_runs(model_id, date);

CREATE TABLE IF NOT EXISTS daily_report (
    date TEXT PRIMARY KEY,
    payload TEXT NOT NULL,
    updated_at TEXT DEFAULT (datetime('now'))
);
"""


def _ensure_dir() -> Path:
    p = settings.sqlite_path
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


@contextmanager
def _conn():
    path = _ensure_dir()
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    try:
        yield con
        con.commit()
    finally:
        con.close()


def init_db() -> None:
    with _conn() as con:
        con.executescript(_SCHEMA)


def save_run(run: CapabilityRun) -> None:
    with _conn() as con:
        con.execute(
            "INSERT INTO capability_runs(model_id, date, iq, payload) VALUES (?,?,?,?)",
            (run.model_id, run.date, run.iq, run.model_dump_json()),
        )


def get_latest_runs() -> dict[str, CapabilityRun]:
    """Most recent run per model."""
    out: dict[str, CapabilityRun] = {}
    with _conn() as con:
        rows = con.execute(
            """SELECT r.payload FROM capability_runs r
               JOIN (SELECT model_id, MAX(id) AS mid FROM capability_runs GROUP BY model_id) m
               ON r.id = m.mid"""
        ).fetchall()
    for row in rows:
        run = CapabilityRun.model_validate_json(row["payload"])
        out[run.model_id] = run
    return out


def get_trend(model_id: str, days: int = 8) -> list[CapabilityRun]:
    with _conn() as con:
        rows = con.execute(
            "SELECT payload FROM capability_runs WHERE model_id=? ORDER BY id DESC LIMIT ?",
            (model_id, days),
        ).fetchall()
    runs = [CapabilityRun.model_validate_json(r["payload"]) for r in rows]
    return list(reversed(runs))


def upsert_daily_report(date: str, payload: dict) -> None:
    with _conn() as con:
        con.execute(
            "INSERT INTO daily_report(date, payload) VALUES (?,?) "
            "ON CONFLICT(date) DO UPDATE SET payload=excluded.payload, updated_at=datetime('now')",
            (date, json.dumps(payload)),
        )


def get_daily_report(date: str) -> dict | None:
    with _conn() as con:
        row = con.execute("SELECT payload FROM daily_report WHERE date=?", (date,)).fetchone()
    return json.loads(row["payload"]) if row else None
