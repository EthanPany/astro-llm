"""Loads ``settings.json`` and ``.env`` so the rest of the package can pull
configuration through one entry point.

Design notes
------------
* The whole config is mirrored into typed dataclasses so callers get attribute
  access (and IDE autocomplete) instead of dict gymnastics.
* `Settings.resolve_stage(...)` merges the global model defaults with the
  per-stage overrides found in `models.per_stage_overrides`. This is what lets
  `settings.json` keep one global default while still letting the JSON-format
  stage (`shared.prompt_4`) request `response_format = json_object`.
* The shared prompts are accessed through `Settings.prompt(stage_key)` so both
  pipelines literally read the same string in memory — there is no opportunity
  for them to drift.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

# Path constants ---------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]
SETTINGS_PATH = PROJECT_ROOT / "settings.json"
ENV_PATH = PROJECT_ROOT / ".env"
RUNS_CSV_PATH = PROJECT_ROOT / "data" / "runs" / "runs.csv"

# Stage key registry. Anything outside this set is rejected so typos in
# `per_stage_overrides` blow up loudly instead of silently being ignored.
STAGE_KEYS = (
    "pipeline_a.prompt_1",
    "pipeline_a.prompt_2",
    "pipeline_b.prompt_1",
    "pipeline_b.prompt_2",
    "shared.prompt_3",
    "shared.prompt_4",
)


@dataclass(frozen=True)
class StageConfig:
    """Effective per-stage LLM call config after merging global defaults."""

    model: str
    temperature: float
    response_format: str | None = None  # e.g. "json_object" for the final JSON stage


@dataclass(frozen=True)
class Settings:
    raw: dict[str, Any] = field(repr=False)

    # ----- accessors ---------------------------------------------------------
    @property
    def default_model(self) -> str:
        return self.raw["models"]["default_model"]

    @property
    def default_temperature(self) -> float:
        return float(self.raw["models"]["default_temperature"])

    def prompt(self, stage_key: str) -> str:
        """Return the prompt body for a stage key, e.g. `shared.prompt_3`."""
        section, name = stage_key.split(".")
        return self.raw["prompts"][section][name]

    def resolve_stage(self, stage_key: str) -> StageConfig:
        if stage_key not in STAGE_KEYS:
            raise KeyError(f"Unknown stage key: {stage_key!r}")
        overrides = self.raw["models"]["per_stage_overrides"].get(stage_key, {}) or {}
        return StageConfig(
            model=overrides.get("model", self.default_model),
            temperature=float(overrides.get("temperature", self.default_temperature)),
            response_format=overrides.get("response_format"),
        )

    # ----- inputs ------------------------------------------------------------
    @property
    def birth_input_fixture(self) -> dict[str, Any]:
        return self.raw["inputs"]["birth_data"]

    @property
    def work_input_fixture(self) -> dict[str, Any]:
        return self.raw["inputs"]["work_values"]


def load_settings(path: Path | None = None) -> Settings:
    """Read ``settings.json`` from disk.

    Raises ``FileNotFoundError`` with a friendly hint if the file is missing.
    """
    target = path or SETTINGS_PATH
    if not target.exists():
        raise FileNotFoundError(
            f"settings.json not found at {target}. "
            "It ships with the repo — did you delete it?"
        )
    with target.open() as fh:
        return Settings(raw=json.load(fh))


def load_env() -> str:
    """Load ``.env`` and return ``OPENAI_API_KEY`` or raise a helpful error."""
    load_dotenv(ENV_PATH)
    key = os.environ.get("OPENAI_API_KEY")
    if not key or key.startswith("sk-replace"):
        raise RuntimeError(
            "OPENAI_API_KEY is missing. "
            "Copy .env.example to .env and put your real key there."
        )
    return key
