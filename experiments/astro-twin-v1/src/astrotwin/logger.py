"""Append-only CSV logger.

One file, one row per (round × pipeline). The schema is locked in
``CSV_FIELDS``; if you add a field you must add it there too — DictWriter will
otherwise raise so silent drift is impossible.

Column order is deliberate: timestamp + pipeline come first so a researcher
scanning the file with `column -ts,` knows immediately which row is which.
"""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable

from .config import RUNS_CSV_PATH
from .pipeline import RoundResult

CSV_FIELDS: tuple[str, ...] = (
    "timestamp",
    "pipeline",
    "round_id",
    "note",
    "input_raw",
    "stage0_scraped",
    "stage1_output",
    "stage2_output",
    "stage3_output",
    "stage4_raw",
    "overview",
    "card_title",
    "card_industry",
    "card_path_details",
    "closing",
    "error",
)


def _ensure_file(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        with path.open("w", newline="", encoding="utf-8") as fh:
            csv.DictWriter(fh, fieldnames=list(CSV_FIELDS)).writeheader()


def append_rounds(rounds: Iterable[RoundResult], path: Path | None = None) -> Path:
    """Append every round's row to runs.csv, creating the file/header on first
    write. Returns the absolute path written to."""
    target = path or RUNS_CSV_PATH
    _ensure_file(target)
    with target.open("a", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(CSV_FIELDS))
        for r in rounds:
            row = r.as_csv_row()
            missing = set(CSV_FIELDS) - set(row.keys())
            extra = set(row.keys()) - set(CSV_FIELDS)
            if missing or extra:
                raise RuntimeError(f"CSV schema drift. missing={missing} extra={extra}")
            writer.writerow(row)
    return target
