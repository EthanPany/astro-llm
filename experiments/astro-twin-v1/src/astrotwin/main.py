"""Batch runner — uses the fixtures stored in ``settings.json`` so a researcher
can replay the same input N times to test prompt edits.

Run with:
    uv run astrotwin-batch --rounds 3 --note "tweak temp"

For a fresh interactive round (type each field at the prompt) use
``uv run astrotwin`` instead — that's the file ``interactive.py``.
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import sys
from pathlib import Path

from .config import load_settings
from .inputs import BirthData, WorkValues, WorkEnvironmentSliders
from .logger import append_rounds
from .pipeline import RoundResult, run_pipeline_a, run_pipeline_b


def _pretty_summary(result: RoundResult) -> str:
    head = f"[Pipeline {result.pipeline}] round={result.round_id} ts={result.timestamp}"
    if result.error:
        return head + f"\n  ERROR: {result.error}\n"
    return (
        f"{head}\n"
        f"  card.title:    {result.card_title}\n"
        f"  card.industry: {result.card_industry}\n"
        f"  overview:      {result.overview[:160]}{'…' if len(result.overview) > 160 else ''}\n"
    )


def _next_round_id(csv_path: Path) -> int:
    """Round ids continue from wherever runs.csv left off so reruns keep order."""
    if not csv_path.exists():
        return 1
    import csv as _csv
    last = 0
    with csv_path.open(newline="", encoding="utf-8") as fh:
        reader = _csv.DictReader(fh)
        for row in reader:
            try:
                last = max(last, int(row.get("round_id") or 0))
            except ValueError:
                continue
    return last + 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the AstroTwin pipeline against the fixture in settings.json.")
    parser.add_argument("--rounds", type=int, default=1, help="how many rounds to run with the same input")
    parser.add_argument("--note", default="", help="free-text label written to every CSV row this run")
    parser.add_argument("--pipeline", choices=["A", "B", "both"], default="both")
    parser.add_argument("--no-headless", action="store_true", help="show the scraper browser window for debugging")
    args = parser.parse_args(argv)

    settings = load_settings()
    birth = BirthData.model_validate(settings.birth_input_fixture)
    work_raw = dict(settings.work_input_fixture)
    work_raw["work_environment"] = WorkEnvironmentSliders.model_validate(work_raw["work_environment"])
    work = WorkValues.model_validate(work_raw)

    from .config import RUNS_CSV_PATH
    next_id = _next_round_id(RUNS_CSV_PATH)

    all_results: list[RoundResult] = []
    for offset in range(args.rounds):
        rid = next_id + offset
        print(f"\n=== Round {rid} ===")
        # Run A and B in parallel — they don't share state.
        with cf.ThreadPoolExecutor(max_workers=2) as ex:
            futures = {}
            if args.pipeline in ("A", "both"):
                futures["A"] = ex.submit(
                    run_pipeline_a, settings, birth, rid, args.note, not args.no_headless
                )
            if args.pipeline in ("B", "both"):
                futures["B"] = ex.submit(run_pipeline_b, settings, work, rid, args.note)
            for tag, fut in futures.items():
                res = fut.result()
                all_results.append(res)
                print(_pretty_summary(res))

    written = append_rounds(all_results)
    print(f"\nAppended {len(all_results)} row(s) to {written}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
