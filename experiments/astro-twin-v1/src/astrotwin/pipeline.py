"""Pipeline orchestration.

Two pipelines, four LLM stages each (Pipeline A also has a Stage 0 scrape):

  Pipeline A:  birth_data ─► [Stage 0] cafeastrology scrape ─► chart text
                            ─► [Stage 1] A.prompt_1
                            ─► [Stage 2] A.prompt_2
                            ─► [Stage 3] shared.prompt_3   (INTERNAL PROFILE)
                            ─► [Stage 4] shared.prompt_4   (final JSON card)

  Pipeline B:  work_values ─► [Stage 1] B.prompt_1
                            ─► [Stage 2] B.prompt_2
                            ─► [Stage 3] shared.prompt_3   (INTERNAL PROFILE)
                            ─► [Stage 4] shared.prompt_4   (final JSON card)

The chain is dead simple: each stage's response becomes the next stage's user
message. We never carry conversation history across stages — each call is a
fresh system+user pair so the prompts in `settings.json` are the *only* thing
shaping the model's behavior.

Pipeline A and B are independent and can be run in parallel from `main.py` or
`interactive.py`.

Returned ``RoundResult`` is the contract the logger writes to CSV.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Literal

from .config import Settings
from .inputs import BirthData, FinalOutput, WorkValues
from .llm_client import call_stage
from .scraper import chart_to_prompt_text, scrape_natal_chart


@dataclass
class StageRecord:
    stage: str
    model: str
    temperature: float
    output: str  # raw text returned by the LLM (or scrape JSON for stage 0)


@dataclass
class RoundResult:
    """Everything one row in runs.csv needs."""

    timestamp: str
    pipeline: Literal["A", "B"]
    round_id: int
    note: str
    input_raw: str  # JSON dump of the input model
    stage0_scraped: str = ""  # JSON dump of cafeastrology scrape (A only)
    stage1_output: str = ""
    stage2_output: str = ""
    stage3_output: str = ""  # INTERNAL PROFILE block
    stage4_raw: str = ""     # final JSON string
    overview: str = ""
    card_title: str = ""
    card_industry: str = ""
    card_path_details: str = ""
    closing: str = ""
    error: str = ""
    stages: list[StageRecord] = field(default_factory=list)

    def as_csv_row(self) -> dict[str, str]:
        """Return the dict used by csv.DictWriter. Keep keys + order in sync
        with logger.CSV_FIELDS."""
        return {
            "timestamp": self.timestamp,
            "pipeline": self.pipeline,
            "round_id": str(self.round_id),
            "note": self.note,
            "input_raw": self.input_raw,
            "stage0_scraped": self.stage0_scraped,
            "stage1_output": self.stage1_output,
            "stage2_output": self.stage2_output,
            "stage3_output": self.stage3_output,
            "stage4_raw": self.stage4_raw,
            "overview": self.overview,
            "card_title": self.card_title,
            "card_industry": self.card_industry,
            "card_path_details": self.card_path_details,
            "closing": self.closing,
            "error": self.error,
        }


def _now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _try_parse_final(raw: str) -> tuple[FinalOutput | None, str]:
    """Best-effort parse of stage 4. Returns (model, error_msg).

    On parse failure we keep going — the raw text is still in `stage4_raw`
    and the error column tells the researcher what to look at.
    """
    try:
        data = json.loads(raw)
        return FinalOutput.model_validate(data), ""
    except Exception as exc:  # noqa: BLE001 (log everything for the researcher)
        return None, f"final_json_parse_error: {exc}"


def run_pipeline_a(
    settings: Settings,
    birth: BirthData,
    round_id: int,
    note: str,
    headless: bool = True,
) -> RoundResult:
    """5-stage astrology pipeline."""
    result = RoundResult(
        timestamp=_now_iso(),
        pipeline="A",
        round_id=round_id,
        note=note,
        input_raw=birth.model_dump_json(),
    )
    try:
        # Stage 0 — scrape -----------------------------------------------------
        chart = scrape_natal_chart(birth, headless=headless)
        result.stage0_scraped = json.dumps(chart, ensure_ascii=False)
        chart_text = chart_to_prompt_text(chart)

        # Stage 1 — A.prompt_1 -------------------------------------------------
        s1_cfg = settings.resolve_stage("pipeline_a.prompt_1")
        s1 = call_stage(s1_cfg, settings.prompt("pipeline_a.prompt_1"), chart_text)
        result.stage1_output = s1.response
        result.stages.append(StageRecord("pipeline_a.prompt_1", s1.model, s1.temperature, s1.response))

        # Stage 2 — A.prompt_2 -------------------------------------------------
        s2_cfg = settings.resolve_stage("pipeline_a.prompt_2")
        s2 = call_stage(s2_cfg, settings.prompt("pipeline_a.prompt_2"), s1.response)
        result.stage2_output = s2.response
        result.stages.append(StageRecord("pipeline_a.prompt_2", s2.model, s2.temperature, s2.response))

        # Stage 3 — shared.prompt_3 (INTERNAL PROFILE) ------------------------
        s3_cfg = settings.resolve_stage("shared.prompt_3")
        s3 = call_stage(s3_cfg, settings.prompt("shared.prompt_3"), s2.response)
        result.stage3_output = s3.response
        result.stages.append(StageRecord("shared.prompt_3", s3.model, s3.temperature, s3.response))

        # Stage 4 — shared.prompt_4 (final JSON card) -------------------------
        s4_cfg = settings.resolve_stage("shared.prompt_4")
        s4 = call_stage(s4_cfg, settings.prompt("shared.prompt_4"), s3.response)
        result.stage4_raw = s4.response
        result.stages.append(StageRecord("shared.prompt_4", s4.model, s4.temperature, s4.response))

        parsed, parse_err = _try_parse_final(s4.response)
        if parsed:
            result.overview = parsed.overviewParagraph
            result.card_title = parsed.card.title
            result.card_industry = parsed.card.industry
            result.card_path_details = parsed.card.pathDetails
            result.closing = parsed.closingInstruction
        if parse_err:
            result.error = parse_err
    except Exception as exc:  # noqa: BLE001
        result.error = f"{type(exc).__name__}: {exc}"
    return result


def run_pipeline_b(
    settings: Settings,
    work: WorkValues,
    round_id: int,
    note: str,
) -> RoundResult:
    """4-stage work-values pipeline (no scrape)."""
    result = RoundResult(
        timestamp=_now_iso(),
        pipeline="B",
        round_id=round_id,
        note=note,
        input_raw=work.model_dump_json(),
    )
    try:
        # Stage 1 — B.prompt_1 -------------------------------------------------
        s1_cfg = settings.resolve_stage("pipeline_b.prompt_1")
        s1 = call_stage(s1_cfg, settings.prompt("pipeline_b.prompt_1"), work.model_dump_json(indent=2))
        result.stage1_output = s1.response
        result.stages.append(StageRecord("pipeline_b.prompt_1", s1.model, s1.temperature, s1.response))

        # Stage 2 — B.prompt_2 -------------------------------------------------
        s2_cfg = settings.resolve_stage("pipeline_b.prompt_2")
        s2 = call_stage(s2_cfg, settings.prompt("pipeline_b.prompt_2"), s1.response)
        result.stage2_output = s2.response
        result.stages.append(StageRecord("pipeline_b.prompt_2", s2.model, s2.temperature, s2.response))

        # Stage 3 — shared.prompt_3 -------------------------------------------
        s3_cfg = settings.resolve_stage("shared.prompt_3")
        s3 = call_stage(s3_cfg, settings.prompt("shared.prompt_3"), s2.response)
        result.stage3_output = s3.response
        result.stages.append(StageRecord("shared.prompt_3", s3.model, s3.temperature, s3.response))

        # Stage 4 — shared.prompt_4 -------------------------------------------
        s4_cfg = settings.resolve_stage("shared.prompt_4")
        s4 = call_stage(s4_cfg, settings.prompt("shared.prompt_4"), s3.response)
        result.stage4_raw = s4.response
        result.stages.append(StageRecord("shared.prompt_4", s4.model, s4.temperature, s4.response))

        parsed, parse_err = _try_parse_final(s4.response)
        if parsed:
            result.overview = parsed.overviewParagraph
            result.card_title = parsed.card.title
            result.card_industry = parsed.card.industry
            result.card_path_details = parsed.card.pathDetails
            result.closing = parsed.closingInstruction
        if parse_err:
            result.error = parse_err
    except Exception as exc:  # noqa: BLE001
        result.error = f"{type(exc).__name__}: {exc}"
    return result


def to_jsonable(result: RoundResult) -> dict[str, Any]:
    """Useful for printing the round result back to the terminal."""
    return asdict(result)
