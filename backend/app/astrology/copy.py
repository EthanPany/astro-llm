"""Bilingual fortune copy. Selection is deterministic (seeded by profile+date)."""
from __future__ import annotations

# Element-flavored fortune openers (zh / en woven together for the almanac vibe).
ELEMENT_LINES: dict[str, list[str]] = {
    "Fire": [
        "火气正旺，宜速冲 — momentum is yours; strike while the prompt is hot.",
        "today the fire runs bright — bold refactors favored, timid edits punished.",
        "热度高涨，一鼓作气 — chain your tasks, don't pause to second-guess.",
    ],
    "Earth": [
        "土稳如山，宜稳健 — steady hands today; ship the boring, reliable change.",
        "grounded and patient — a good day to pay down tech debt.",
        "踏实落地，忌冒进 — build foundations, skip the moonshot.",
    ],
    "Air": [
        "风起思活，宜头脑风暴 — ideas flow freely; great for design and naming.",
        "light and quick today — brainstorming and reviews go smoothly.",
        "思绪清明，宜沟通 — explain, document, align. The words land.",
    ],
    "Water": [
        "水深流静，宜深思 — intuition is sharp; trust the long chain of thought.",
        "deep and reflective — a day for hard debugging and quiet focus.",
        "柔能克刚，宜迂回 — when the direct path fails, flow around it.",
    ],
}

# Generic luck lines keyed by a coarse score band.
LUCK_LINES: dict[str, list[str]] = {
    "high": [
        "命中率高，宜梭哈 — accuracy is peaking; spend tokens freely.",
        "诸事皆顺 — green lights across the board.",
        "天时地利，宜大胆 — the stars and the stopwatch agree: go big.",
    ],
    "mid": [
        "运势平稳，宜小步快跑 — fine for routine work, save the gamble.",
        "不好不坏，量力而行 — neither lucky nor cursed; pace yourself.",
        "稳中有进 — modest gains; verify before you trust.",
    ],
    "low": [
        "状态低迷，忌一把梭 — double-check everything; don't bet the quota today.",
        "今日宜守不宜攻 — defensive coding only; postpone the risky merge.",
        "时运不济，宜小憩 — maybe save the big run for tomorrow.",
    ],
}

# Lucky charms — deterministic flavor.
LUCKY_THINGS: list[str] = [
    "a fresh terminal tab", "a rubber duck", "verbose logging", "a held-out test set",
    "git stash", "a second pair of eyes", "a smaller diff", "an early commit",
    "a clear system prompt", "one more unit test", "a coffee refactor", "a clean branch",
]

CAUTION_THINGS: list[str] = [
    "force-push", "refactors after midnight", "skipping the tests", "a 2000-line diff",
    "merging on a Friday", "trusting the first answer", "an unread error message",
    "the prod database", "regex written in haste", "a vague prompt",
]
