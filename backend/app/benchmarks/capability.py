"""Capability probe runner + autograder. Produces a CapabilityRun (the daily IQ)."""
from __future__ import annotations

import asyncio
import re

from ..config import settings
from ..models_registry import get_meta
from ..providers.registry import get_provider
from ..schemas import CapabilityRun, CapabilityTask, ChatResult, TaskResult
from .capability_tasks import all_tasks
from .scoring import iq_from

_NUM_RE = re.compile(r"-?\d+(?:\.\d+)?")
_REFUSAL = ("i can't", "i cannot", "i'm unable", "as an ai", "i won't", "i am unable")


def _nums(text: str) -> list[float]:
    return [float(x) for x in _NUM_RE.findall(text.replace(",", ""))]


def _norm(text: str) -> str:
    return text.strip().strip("\"'` .!?\n").lower()


def grade(task: CapabilityTask, text: str) -> bool:
    g = task.grader
    gtype = g.get("type")
    ans = g.get("answer")
    if not text:
        return False
    if gtype == "numeric":
        # the model's FINAL emitted number is its answer — this defeats
        # prompt-echo and explanatory-number leakage (e.g. "all but 9 die" traps).
        target = float(ans)
        nums = _nums(text)
        return bool(nums) and abs(nums[-1] - target) < 1e-6
    if gtype == "exact":
        want = _norm(str(ans))
        got = _norm(text)
        return got == want or got.replace(" ", "") == want.replace(" ", "")
    if gtype == "regex":
        return re.search(str(ans), text, re.IGNORECASE) is not None
    if gtype == "contains_all":
        low = text.lower()
        return all(str(sub).lower() in low for sub in ans)
    return False


def _is_refusal(text: str) -> bool:
    low = text.lower()
    return (not text) or any(m in low for m in _REFUSAL)


async def run_capability(model_id: str, date: str, tasks: list[CapabilityTask] | None = None) -> CapabilityRun:
    tasks = tasks or all_tasks()
    meta = get_meta(model_id)
    provider = get_provider(meta.provider)
    sem = asyncio.Semaphore(settings.max_concurrency)

    async def one(task: CapabilityTask) -> tuple[CapabilityTask, ChatResult]:
        async with sem:
            res = await provider.chat(
                meta,
                "You are taking a short quiz. Answer concisely and exactly as asked.",
                task.prompt,
                max_tokens=512,
                temperature=0.0,
            )
            return task, res

    pairs = await asyncio.gather(*(one(t) for t in tasks))

    per_task: list[TaskResult] = []
    passed = 0
    lat_total = 0
    tok_total = 0
    cost_total = 0.0
    refusals = 0
    len_total = 0
    counted = 0

    for task, res in pairs:
        ok = res.ok and not _is_refusal(res.text) and grade(task, res.text)
        per_task.append(TaskResult(task_id=task.id, ok=ok, latency_ms=res.latency_ms))
        if ok:
            passed += 1
        if res.ok:
            lat_total += res.latency_ms
            len_total += len(res.text)
            counted += 1
            if _is_refusal(res.text):
                refusals += 1
        tok_total += res.prompt_tokens + res.completion_tokens + res.reasoning_tokens
        cost_total += res.cost_usd

    total = len(tasks)
    lat_avg = int(lat_total / counted) if counted else 0
    return CapabilityRun(
        model_id=model_id,
        date=date,
        total=total,
        pass_count=passed,
        iq=iq_from(passed, total, lat_avg),
        latency_ms_avg=lat_avg,
        tokens_total=tok_total,
        cost_usd=round(cost_total, 6),
        refusal_rate=round(refusals / total, 3) if total else 0.0,
        resp_len_avg=int(len_total / counted) if counted else 0,
        per_task=per_task,
    )
