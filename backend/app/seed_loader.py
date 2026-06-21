"""Loads the committed seed JSON into typed objects (cached, hot-reloadable)."""
from __future__ import annotations

import json
from functools import lru_cache

from .config import SEED_DIR
from .schemas import DashboardPayload, ModelMeta, ModelVerdict


def _read(name: str):
    path = SEED_DIR / name
    if not path.exists():
        return None
    return json.loads(path.read_text())


@lru_cache(maxsize=1)
def load_dashboard() -> DashboardPayload | None:
    raw = _read("dashboard.json")
    return DashboardPayload.model_validate(raw) if raw else None


@lru_cache(maxsize=1)
def load_models() -> list[ModelMeta]:
    raw = _read("models.json") or []
    return [ModelMeta.model_validate(m) for m in raw]


@lru_cache(maxsize=1)
def load_verdicts() -> dict[str, dict[str, ModelVerdict]]:
    raw = _read("verdicts.json") or {}
    return {
        did: {mid: ModelVerdict.model_validate(v) for mid, v in mv.items()}
        for did, mv in raw.items()
    }


@lru_cache(maxsize=1)
def load_meta() -> dict:
    return _read("meta.json") or {}


def availability() -> dict[str, bool]:
    return load_meta().get("available", {})


def verdicts_for_model(model_id: str) -> dict[str, ModelVerdict]:
    """{dilemma_id: verdict} for one model."""
    out: dict[str, ModelVerdict] = {}
    for did, mv in load_verdicts().items():
        if model_id in mv:
            out[did] = mv[model_id]
    return out


def reload() -> None:
    load_dashboard.cache_clear()
    load_models.cache_clear()
    load_verdicts.cache_clear()
    load_meta.cache_clear()
