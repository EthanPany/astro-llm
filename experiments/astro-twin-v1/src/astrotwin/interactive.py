"""Interactive runner — prompts the researcher for each input field at the
terminal, runs both pipelines, prints the results, and appends to runs.csv.

This is the entry point bound to the ``astrotwin`` console script (see
pyproject.toml). ``run.sh`` launches it after bootstrapping the environment so
a fresh clone can run end-to-end with one command.
"""

from __future__ import annotations

import concurrent.futures as cf
import sys
from typing import Callable

from .config import load_settings
from .inputs import (
    PRONOUNS,
    VALUES_VOCAB,
    BirthData,
    WorkEnvironmentSliders,
    WorkValues,
)
from .logger import append_rounds
from .pipeline import RoundResult, run_pipeline_a, run_pipeline_b


# ── Prompt helpers ───────────────────────────────────────────────────────────

def _ask(label: str, default: str | None = None, cast: Callable[[str], object] | None = None,
         validate: Callable[[object], bool] | None = None, error_msg: str = "Invalid input.") -> object:
    """Prompt until the answer parses + validates."""
    suffix = f" [{default}]" if default is not None else ""
    while True:
        raw = input(f"{label}{suffix}: ").strip()
        if not raw and default is not None:
            raw = default
        try:
            value = cast(raw) if cast else raw
        except Exception as exc:  # noqa: BLE001
            print(f"  ↳ couldn't parse: {exc}. {error_msg}")
            continue
        if validate and not validate(value):
            print(f"  ↳ {error_msg}")
            continue
        return value


def _ask_int(label: str, lo: int, hi: int, default: int | None = None) -> int:
    return _ask(  # type: ignore[return-value]
        label,
        default=str(default) if default is not None else None,
        cast=int,
        validate=lambda v: lo <= v <= hi,  # type: ignore[operator]
        error_msg=f"Enter an integer between {lo} and {hi}.",
    )


def _ask_yes_no(label: str, default: bool = False) -> bool:
    default_str = "y" if default else "n"
    raw = _ask(  # type: ignore[assignment]
        label,
        default=default_str,
        cast=lambda s: s.strip().lower(),
        validate=lambda v: v in {"y", "yes", "n", "no"},  # type: ignore[operator]
        error_msg='Answer y/yes or n/no.',
    )
    return raw in {"y", "yes"}  # type: ignore[operator]


def _ask_choice(label: str, choices: tuple[str, ...], default: str | None = None) -> str:
    return _ask(  # type: ignore[return-value]
        label + f" ({'/'.join(choices)})",
        default=default,
        cast=lambda s: s.strip().lower(),
        validate=lambda v: v in choices,  # type: ignore[operator]
        error_msg=f"Choose one of: {choices}.",
    )


# ── Input collection ─────────────────────────────────────────────────────────

def collect_birth_data(defaults: dict | None = None) -> BirthData:
    d = defaults or {}
    print("\n── Birth Data ──")
    name = _ask("Name (or initial)", default=d.get("name"))
    pronoun = _ask_choice("Pronoun", PRONOUNS, default=d.get("pronoun", "they"))
    year = _ask_int("Birth year", 1900, 2100, default=d.get("year"))
    month = _ask_int("Birth month (1-12)", 1, 12, default=d.get("month"))
    day = _ask_int("Birth day (1-31)", 1, 31, default=d.get("day"))
    knows_time = _ask_yes_no("Do you know your birth time?", default=not d.get("unknownTime", False))
    if knows_time:
        hour = _ask_int("Birth hour (0-23, 24h)", 0, 23, default=d.get("hour", 12))
        minute = _ask_int("Birth minute (0-59)", 0, 59, default=d.get("minute", 0))
    else:
        hour, minute = 12, 0
    city = _ask("Birth city", default=d.get("city"))
    return BirthData(
        name=str(name), pronoun=str(pronoun),
        year=int(year), month=int(month), day=int(day),
        hour=int(hour), minute=int(minute),
        unknownTime=not knows_time, city=str(city),
    )


def collect_work_values(defaults: dict | None = None) -> WorkValues:
    d = defaults or {}
    print("\n── Work Experience & Values ──")
    work_history = _ask("Work history (one or two sentences)", default=d.get("work_history"))
    education = _ask("Education (one sentence)", default=d.get("education"))

    print("Top values — pick up to 5 from this list (comma-separated):")
    for i, v in enumerate(VALUES_VOCAB, start=1):
        print(f"  {i}. {v}")
    default_vals = ",".join(d.get("top_values") or [])
    while True:
        raw = input(f"Your picks [{default_vals}]: ").strip() or default_vals
        picks = [p.strip() for p in raw.split(",") if p.strip()]
        # allow either name or 1-based index
        normalized: list[str] = []
        ok = True
        for p in picks:
            if p.isdigit() and 1 <= int(p) <= len(VALUES_VOCAB):
                normalized.append(VALUES_VOCAB[int(p) - 1])
            elif p in VALUES_VOCAB:
                normalized.append(p)
            else:
                print(f"  ↳ unknown value: {p!r}")
                ok = False
                break
        if ok and 1 <= len(normalized) <= 5:
            break
        print("  ↳ pick 1-5 values, by name or list index.")

    print("Work environment sliders — integers from -2 (left) to +2 (right):")
    env_defaults = d.get("work_environment") or {}
    structure = _ask_int(
        "  structured (-2) ↔ unstructured (+2)", -2, 2,
        default=env_defaults.get("structured_unstructured", 0),
    )
    social = _ask_int(
        "  solo (-2) ↔ collaborative (+2)", -2, 2,
        default=env_defaults.get("solo_collaborative", 0),
    )
    pace = _ask_int(
        "  steady (-2) ↔ fast-paced (+2)", -2, 2,
        default=env_defaults.get("steady_fast_paced", 0),
    )

    energizing = _ask("Energizing moment (one sentence)", default=d.get("energizing_moment"))

    return WorkValues(
        work_history=str(work_history),
        education=str(education),
        top_values=normalized,
        work_environment=WorkEnvironmentSliders(
            structured_unstructured=int(structure),
            solo_collaborative=int(social),
            steady_fast_paced=int(pace),
        ),
        energizing_moment=str(energizing),
    )


# ── Result printing ──────────────────────────────────────────────────────────

def _print_result(r: RoundResult) -> None:
    print(f"\n── Pipeline {r.pipeline} (round {r.round_id}) ──")
    if r.error:
        print(f"  ERROR: {r.error}")
        return
    print(f"  Stage 1 output:\n{_indent(r.stage1_output)}")
    print(f"\n  Stage 2 output:\n{_indent(r.stage2_output)}")
    print(f"\n  Stage 3 INTERNAL PROFILE:\n{_indent(r.stage3_output)}")
    print(f"\n  Final card:")
    print(f"    title:    {r.card_title}")
    print(f"    industry: {r.card_industry}")
    print(f"    details:  {r.card_path_details}")
    print(f"\n  Overview:\n{_indent(r.overview)}")
    print(f"\n  Closing:\n{_indent(r.closing)}")


def _indent(text: str, n: int = 4) -> str:
    pad = " " * n
    return "\n".join(pad + line for line in (text or "").splitlines())


# ── Entry point ──────────────────────────────────────────────────────────────

def main(argv: list[str] | None = None) -> int:
    settings = load_settings()
    note = input("\nOptional note for this round (e.g. 'temp=0 v2 prompt'): ").strip()
    use_defaults = _ask_yes_no("Use the fixture from settings.json instead of typing inputs?", default=False)

    if use_defaults:
        birth_defaults = settings.birth_input_fixture
        work_defaults = settings.work_input_fixture
        birth = BirthData.model_validate(birth_defaults)
        env = WorkEnvironmentSliders.model_validate(work_defaults["work_environment"])
        work = WorkValues.model_validate({**work_defaults, "work_environment": env})
    else:
        birth = collect_birth_data(settings.birth_input_fixture)
        work = collect_work_values(settings.work_input_fixture)

    from .config import RUNS_CSV_PATH
    from .main import _next_round_id
    rid = _next_round_id(RUNS_CSV_PATH)
    print(f"\nRunning round {rid}. Pipeline A may take ~30s for the scrape …")

    with cf.ThreadPoolExecutor(max_workers=2) as ex:
        fa = ex.submit(run_pipeline_a, settings, birth, rid, note)
        fb = ex.submit(run_pipeline_b, settings, work, rid, note)
        ra, rb = fa.result(), fb.result()

    _print_result(ra)
    _print_result(rb)
    written = append_rounds([ra, rb])
    print(f"\nAppended 2 rows to {written}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
