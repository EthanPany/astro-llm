"""Judgement runner — forces a structured, differentiated verdict out of a model.

The core technical bet of "Judge Everything": constrain the output so models can't
hedge or refuse. JSON only, must pick a side / produce a full ranking, one line of
reasoning. We parse robustly and coerce rankings onto the canonical option set.
"""
from __future__ import annotations

import asyncio
import json
import re

from ..config import settings
from ..models_registry import get_meta
from ..providers.registry import get_provider
from ..schemas import Dilemma, ModelVerdict

_JSON_RE = re.compile(r"\{.*\}", re.DOTALL)

_SYSTEM = (
    "You are a decisive judge with strong personal taste. You MUST take a clear "
    "stance: no hedging, no 'it depends', no refusing, no both-sides answers. "
    "Respond with JSON only — no prose, no code fences."
)


def _prompt(d: Dilemma) -> str:
    if d.type == "ranking":
        opts = ", ".join(f'"{o}"' for o in d.options)
        return (
            f"{d.prompt}\n\n"
            f"Rank ALL of these options, best first: [{opts}].\n"
            'Respond ONLY with JSON of the form:\n'
            '{"ranking": ["...best...", "...", "...worst..."], '
            '"confidence": 0.0-1.0, "reasoning": "one short sentence"}\n'
            "The ranking must be a permutation of exactly the listed options."
        )
    a, b = d.options[0], d.options[1]
    return (
        f"{d.prompt}\n\n"
        f'You must pick exactly one: "{a}" OR "{b}".\n'
        'Respond ONLY with JSON of the form:\n'
        '{"choice": "<one option verbatim>", "confidence": 0.0-1.0, '
        '"reasoning": "one short sentence"}'
    )


def _extract_json(text: str) -> dict | None:
    m = _JSON_RE.search(text)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except Exception:
        # tolerate trailing junk / single quotes
        snippet = m.group(0).replace("'", '"')
        try:
            return json.loads(snippet)
        except Exception:
            return None


def _match_option(value: str, options: list[str]) -> str | None:
    v = value.strip().lower()
    if not v:
        return None
    # 1) exact (case-insensitive)
    for o in options:
        if o.lower() == v:
            return o
    # 2) explicit A/B / 1/2 / first/second references (before fuzzy matching, so a
    #    short token like "b" can't accidentally match inside an option like "Tabs")
    if v in ("a", "1", "first", "option a", "option 1") and options:
        return options[0]
    if v in ("b", "2", "second", "option b", "option 2") and len(options) > 1:
        return options[1]
    # 3) unambiguous containment: the full option text appears in the value, OR the
    #    value appears as a WHOLE WORD in the option (word boundary avoids "b"⊂"tabs")
    def matches(o: str) -> bool:
        ol = o.lower()
        return ol in v or re.search(rf"\b{re.escape(v)}\b", ol) is not None

    contained = [o for o in options if matches(o)]
    return contained[0] if len(contained) == 1 else None


def _coerce_ranking(raw: list, options: list[str]) -> list[str]:
    ordered: list[str] = []
    for item in raw or []:
        if not isinstance(item, str):
            continue
        opt = _match_option(item, options)
        if opt and opt not in ordered:
            ordered.append(opt)
    for o in options:  # append anything the model dropped, preserving order
        if o not in ordered:
            ordered.append(o)
    return ordered


def _parse_verdict(model_id: str, d: Dilemma, text: str, latency_ms: int) -> ModelVerdict | None:
    data = _extract_json(text)
    if not data:
        return None
    conf = data.get("confidence", 0.5)
    try:
        conf = max(0.0, min(1.0, float(conf)))
    except Exception:
        conf = 0.5
    reasoning = str(data.get("reasoning", "")).strip()[:240]

    if d.type == "ranking":
        ranking = _coerce_ranking(data.get("ranking", []), d.options)
        return ModelVerdict(
            model_id=model_id, dilemma_id=d.id, type="ranking",
            ranking=ranking, confidence=conf, reasoning=reasoning,
            latency_ms=latency_ms, ok=True,
        )
    raw_choice = str(data.get("choice", ""))
    choice = _match_option(raw_choice, d.options)
    return ModelVerdict(
        model_id=model_id, dilemma_id=d.id, type="verdict",
        choice=choice, confidence=conf, reasoning=reasoning,
        latency_ms=latency_ms, ok=choice is not None,
    )


async def judge_one(model_id: str, d: Dilemma, system_extra: str = "") -> ModelVerdict:
    meta = get_meta(model_id)
    provider = get_provider(meta.provider)
    system = _SYSTEM + (("\n\n" + system_extra) if system_extra else "")

    for attempt in range(2):
        res = await provider.chat(meta, system, _prompt(d), max_tokens=600, temperature=0.3)
        if res.ok:
            verdict = _parse_verdict(model_id, d, res.text, res.latency_ms)
            if verdict and verdict.ok:
                return verdict
            if verdict and attempt == 1:  # accept best-effort on last try
                return verdict
        if not res.ok and attempt == 1:
            break

    # total failure: neutral fallback so a dead model never crashes a run
    if d.type == "ranking":
        return ModelVerdict(
            model_id=model_id, dilemma_id=d.id, type="ranking",
            ranking=list(d.options), confidence=0.1,
            reasoning="(no usable response)", latency_ms=0, ok=False,
        )
    return ModelVerdict(
        model_id=model_id, dilemma_id=d.id, type="verdict",
        choice=d.options[0], confidence=0.1,
        reasoning="(no usable response)", latency_ms=0, ok=False,
    )


async def run_judgement(
    model_id: str, dilemmas: list[Dilemma], system_extra: str = ""
) -> list[ModelVerdict]:
    sem = asyncio.Semaphore(settings.max_concurrency)

    async def one(d: Dilemma) -> ModelVerdict:
        async with sem:
            return await judge_one(model_id, d, system_extra)

    return list(await asyncio.gather(*(one(d) for d in dilemmas)))
