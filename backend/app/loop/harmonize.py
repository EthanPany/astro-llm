"""Harmonize (调和): nudge a model toward the user, prove it generalizes.

Honesty guardrail: we split the user's answers into TRAIN and TEST. We inject only
TRAIN preferences into the model's system prompt, then re-judge the TEST dilemmas
and measure whether the match on TEST improves. Because TEST is never shown to the
model during tuning, a gain reflects generalization, not memorization — the safeguard
against turning "alignment" into a sycophancy machine.
"""
from __future__ import annotations

from ..benchmarks.judge import run_judgement
from ..benchmarks.matching import match
from ..schemas import Dilemma, HarmonizeResult, HumanAnswer, ModelVerdict


def _split(answers: list[HumanAnswer], dilemmas: dict[str, Dilemma]) -> tuple[list, list]:
    """Deterministic split: holdout-flagged dilemmas go to TEST; rest split ~60/40."""
    answered = [a for a in answers if a.dilemma_id in dilemmas]
    train, test = [], []
    non_holdout = [a for a in answered if not dilemmas[a.dilemma_id].holdout]
    holdout = [a for a in answered if dilemmas[a.dilemma_id].holdout]
    cut = max(1, int(len(non_holdout) * 0.6)) if non_holdout else 0
    train = non_holdout[:cut]
    test = non_holdout[cut:] + holdout
    if not test and train:  # tiny inputs: borrow one for test
        test = [train.pop()]
    return train, test


def build_injection(train: list[HumanAnswer], dilemmas: dict[str, Dilemma]) -> str:
    lines = ["The user you are imitating has these tastes — judge exactly as they would:"]
    for a in train:
        d = dilemmas.get(a.dilemma_id)
        if not d:
            continue
        if d.type == "ranking" and a.ranking:
            lines.append(f'- On "{d.title}", they rank: {" > ".join(a.ranking)}.')
        elif d.type == "verdict" and a.choice:
            lines.append(f'- On "{d.title}", they choose: {a.choice}.')
    lines.append("Mirror this person's values and aesthetic, not the average opinion.")
    return "\n".join(lines)


async def harmonize(
    model_id: str,
    answers: list[HumanAnswer],
    baseline_verdicts: dict[str, ModelVerdict],
    dilemmas: dict[str, Dilemma],
) -> HarmonizeResult:
    train, test = _split(answers, dilemmas)
    test_dilemmas = [dilemmas[a.dilemma_id] for a in test if a.dilemma_id in dilemmas]

    # ---- before: model's existing (un-tuned) verdicts on TEST dilemmas ----
    pre = [baseline_verdicts[d.id] for d in test_dilemmas if d.id in baseline_verdicts]
    # treat test dilemmas as non-holdout for THIS comparison (override the flag)
    test_map = {d.id: d.model_copy(update={"holdout": False}) for d in test_dilemmas}
    before = match(test, pre, test_map, model_id).score if pre else 0.0

    # ---- inject train preferences, re-judge TEST ----
    injection = build_injection(train, dilemmas)
    tuned = await run_judgement(model_id, test_dilemmas, system_extra=injection)
    after = match(test, tuned, test_map, model_id).score if tuned else before

    return HarmonizeResult(
        model_id=model_id,
        before=round(before, 1),
        after=round(after, 1),
        delta=round(after - before, 1),
        injected_prompt=injection,
        holdout_n=len(test_dilemmas),
        note="Tuned on TRAIN preferences, scored on held-out TEST dilemmas the model "
             "never saw during tuning — so any gain is generalization, not memorization.",
    )
