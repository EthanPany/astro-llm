"""Capability scoring + the daily suggestion (宜/忌).

IQ is calibrated so the pass-rate maps cleanly to familiar values:
  10/12 -> 125.0,  8/12 -> 100.0,  6/12 -> 75.0,  5/12 -> 62.5   (rate * 150).
"""
from __future__ import annotations

from ..schemas import Suggestion

IQ_SCALE = 150.0


def iq_from(pass_count: int, total: int, latency_ms_avg: int = 0) -> float:
    if total <= 0:
        return 0.0
    return round(pass_count / total * IQ_SCALE, 1)


def status_from(iq: float, baseline_iq: float) -> str:
    """Compare today's IQ against a model's recent baseline."""
    delta = iq - baseline_iq
    if delta >= 12:
        return "智商夯爆"   # genius spike
    if delta <= -12:
        return "低迷"       # sluggish
    return "稳定"           # stable


def blended_strength(iq: float, fortune_score: float) -> float:
    """0..1 blend of measured capability (60%) and astrology fortune (40%)."""
    return max(0.0, min(1.0, (iq / IQ_SCALE) * 0.6 + (fortune_score / 100.0) * 0.4))


def suggestion_from(iq: float, iq_delta: float, fortune_score: float) -> Suggestion:
    strength = blended_strength(iq, fortune_score)
    rising = iq_delta >= 8
    if strength >= 0.72 or (rising and strength >= 0.62):
        return Suggestion(
            action="speed_up",
            text="宜速冲 — sharp today, spend tokens freely on hard tasks.",
        )
    if strength <= 0.50 or (iq_delta <= -12):
        return Suggestion(
            action="conserve",
            text="忌梭哈 — off day; verify everything and save the quota for later.",
        )
    return Suggestion(
        action="hold",
        text="宜稳健 — steady; fine for routine work, hold the big gamble.",
    )
