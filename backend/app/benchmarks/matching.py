"""Value matching — how closely a model's verdicts track a human's (the 缘分 %).

Ranking dilemmas use a normalized Spearman footrule similarity; verdict dilemmas
use plain agreement. Holdout dilemmas are excluded from the score.
"""
from __future__ import annotations

from ..schemas import Dilemma, HumanAnswer, MatchResult, ModelVerdict

AGREE_THRESHOLD = 0.6  # ranking similarity at/above which we call it an "agreement"


def footrule_similarity(order_a: list[str], order_b: list[str], universe: list[str]) -> float:
    """1.0 = identical order, 0.0 = maximally reversed. Robust to missing items."""
    n = len(universe)
    if n < 2:
        return 1.0
    worst = n  # missing items are pushed to the bottom

    def positions(order: list[str]) -> dict[str, int]:
        pos = {item: worst for item in universe}
        rank = 0
        for item in order:
            if item in pos and pos[item] == worst:
                pos[item] = rank
                rank += 1
        return pos

    pa, pb = positions(order_a), positions(order_b)
    dist = sum(abs(pa[i] - pb[i]) for i in universe)
    max_dist = (n * n) // 2  # max footrule distance for a permutation of n
    if max_dist == 0:
        return 1.0
    return max(0.0, 1.0 - dist / max_dist)


def _compare_one(dilemma: Dilemma, human: HumanAnswer, verdict: ModelVerdict) -> float | None:
    if dilemma.type == "ranking":
        if not human.ranking or not verdict.ranking:
            return None
        return footrule_similarity(human.ranking, verdict.ranking, dilemma.options)
    # verdict
    if human.choice is None or verdict.choice is None:
        return None
    return 1.0 if _norm(human.choice) == _norm(verdict.choice) else 0.0


def _norm(s: str) -> str:
    return s.strip().lower()


def match(
    human_answers: list[HumanAnswer],
    verdicts: list[ModelVerdict],
    dilemmas: dict[str, Dilemma],
    model_id: str,
) -> MatchResult:
    by_human = {a.dilemma_id: a for a in human_answers}
    by_verdict = {v.dilemma_id: v for v in verdicts}

    sims: list[float] = []
    cats: dict[str, list[float]] = {}
    agreements: list[str] = []
    disagreements: list[str] = []

    for did, human in by_human.items():
        dilemma = dilemmas.get(did)
        verdict = by_verdict.get(did)
        if dilemma is None or verdict is None or dilemma.holdout:
            continue
        sim = _compare_one(dilemma, human, verdict)
        if sim is None:
            continue
        sims.append(sim)
        cats.setdefault(dilemma.category, []).append(sim)
        (agreements if sim >= AGREE_THRESHOLD else disagreements).append(did)

    score = round(sum(sims) / len(sims) * 100, 1) if sims else 0.0
    per_category = {c: round(sum(v) / len(v) * 100, 1) for c, v in cats.items()}
    return MatchResult(
        model_id=model_id,
        score=score,
        n=len(sims),
        per_category=per_category,
        agreements=agreements,
        disagreements=disagreements,
    )
