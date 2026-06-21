"""Capability scoring + the daily suggestion (宜/忌).

IQ is rate-based (pass_rate * 150), so it is independent of how many tasks are in
the bank. With the current 18-task bank: 18/18 -> 150, 15/18 -> 125, 12/18 -> 100.
status/suggestion thresholds operate on absolute IQ deltas, also count-independent.
"""
from __future__ import annotations

from ..schemas import Suggestion

IQ_SCALE = 150.0


def iq_from(pass_count: int, total: int, latency_ms_avg: int = 0) -> float:
    if total <= 0:
        return 0.0
    return round(pass_count / total * IQ_SCALE, 1)


SPIKE_THRESHOLD = 6.0  # IQ points (~0.7 tasks) above/below recent baseline to flag

def status_from(iq: float, baseline_iq: float) -> str:
    """Compare today's IQ against a model's recent baseline. ~0.7-task moves count
    as a 'noticeably sharper/duller day' — fitting for a daily almanac reading."""
    delta = iq - baseline_iq
    if delta >= SPIKE_THRESHOLD:
        return "智商夯爆"   # genius spike
    if delta <= -SPIKE_THRESHOLD:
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
