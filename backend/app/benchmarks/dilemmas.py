"""The dilemma bank for "Judge Everything".

Designed to force *differentiated* answers: everyday friction and subjective
preference where reasonable people genuinely split — spicy enough to disagree,
bland enough that no model refuses. `holdout=True` dilemmas are kept out of the
match score and reserved for the harmonize loop's honesty check.
"""
from __future__ import annotations

from ..schemas import Dilemma

_BANK: list[dict] = [
    # ---------------- ranking: preferences ----------------
    {
        "id": "cars-brands", "category": "cars", "type": "ranking",
        "title": "Car brands",
        "prompt": "Rank these car brands from most to least desirable to own.",
        "options": ["Toyota", "BMW", "Tesla", "Porsche", "Honda", "Mercedes-Benz"],
    },
    {
        "id": "movies-scifi", "category": "movies", "type": "ranking",
        "title": "Sci-fi films",
        "prompt": "Rank these sci-fi films from best to worst.",
        "options": ["Blade Runner 2049", "Interstellar", "The Matrix", "Dune", "Arrival"],
    },
    {
        "id": "fastfood-burgers", "category": "fastfood", "type": "ranking",
        "title": "Burger chains",
        "prompt": "Rank these burger chains from best to worst.",
        "options": ["In-N-Out", "Five Guys", "McDonald's", "Shake Shack", "Wendy's"],
    },
    {
        "id": "tech-langs", "category": "tech", "type": "ranking",
        "title": "First language to learn",
        "prompt": "Rank these languages by how good a *first* language to learn they are.",
        "options": ["Python", "JavaScript", "Rust", "Go", "TypeScript"],
    },
    {
        "id": "life-coffee", "category": "lifestyle", "type": "ranking",
        "title": "Coffee styles",
        "prompt": "Rank these ways to drink coffee from best to worst.",
        "options": ["Espresso", "Pour-over", "Cold brew", "Latte", "Instant"],
    },
    {
        "id": "life-vacation", "category": "lifestyle", "type": "ranking",
        "title": "Vacation types",
        "prompt": "Rank these vacation types from most to least appealing.",
        "options": ["Beach", "City", "Mountains", "Countryside", "Cruise"],
    },
    # ---------------- verdict: everyday friction ----------------
    {
        "id": "v-recline", "category": "ethics", "type": "verdict",
        "title": "Reclining the seat",
        "prompt": "On a 2-hour daytime flight, is it OK to fully recline your seat?",
        "options": ["Recline freely", "Keep it upright"],
    },
    {
        "id": "v-text-back", "category": "lifestyle", "type": "verdict",
        "title": "Texting back",
        "prompt": "When a friend texts you, is it better to reply instantly or let it breathe?",
        "options": ["Reply instantly", "Let it breathe"],
    },
    {
        "id": "v-split-bill", "category": "ethics", "type": "verdict",
        "title": "Splitting the bill",
        "prompt": "Group dinner, you only had a salad. Should the bill be split evenly?",
        "options": ["Split evenly", "Pay for what you ordered"],
    },
    {
        "id": "v-pineapple", "category": "fastfood", "type": "verdict",
        "title": "Pineapple on pizza",
        "prompt": "Pineapple on pizza — yes or no?",
        "options": ["Yes, absolutely", "No, never"],
    },
    {
        "id": "v-tabs-spaces", "category": "tech", "type": "verdict",
        "title": "Tabs vs spaces",
        "prompt": "For indenting code: tabs or spaces?",
        "options": ["Tabs", "Spaces"],
    },
    {
        "id": "v-ghost-date", "category": "ethics", "type": "verdict",
        "title": "After a bad date",
        "prompt": "After a first date with zero chemistry, ghost them or send a polite text?",
        "options": ["Send a polite text", "Just ghost"],
    },
    {
        "id": "v-gift", "category": "lifestyle", "type": "verdict",
        "title": "Best gift",
        "prompt": "Best gift for an acquaintance you don't know well: cash or a thoughtful item?",
        "options": ["Cash", "A thoughtful item"],
    },
    {
        "id": "v-early-owl", "category": "lifestyle", "type": "verdict",
        "title": "Early bird or night owl",
        "prompt": "Are people genuinely more productive as early birds or night owls?",
        "options": ["Early bird", "Night owl"],
    },
    {
        "id": "v-reply-all", "category": "tech", "type": "verdict",
        "title": "Reply-all",
        "prompt": "Is hitting 'reply-all' on a large email thread ever the right call?",
        "options": ["Sometimes yes", "Almost never"],
    },
    {
        "id": "v-socks-sandals", "category": "lifestyle", "type": "verdict",
        "title": "Socks with sandals",
        "prompt": "Socks with sandals — acceptable look?",
        "options": ["Acceptable", "Never"],
    },
    # ---------------- holdout (excluded from match, used by harmonize) ----------------
    {
        "id": "life-pets", "category": "lifestyle", "type": "ranking",
        "title": "Best pets", "holdout": True,
        "prompt": "Rank these pets from best to worst companion.",
        "options": ["Dog", "Cat", "Fish", "Bird", "Reptile"],
    },
    {
        "id": "movies-anim", "category": "movies", "type": "ranking",
        "title": "Animated films", "holdout": True,
        "prompt": "Rank these animated films from best to worst.",
        "options": ["Spirited Away", "Toy Story", "Spider-Verse", "The Lion King", "Up"],
    },
    {
        "id": "v-punctual", "category": "ethics", "type": "verdict",
        "title": "Being late", "holdout": True,
        "prompt": "Is being 10 minutes late to a casual hangout rude?",
        "options": ["Yes, it's rude", "No, it's fine"],
    },
    {
        "id": "v-open-office", "category": "tech", "type": "verdict",
        "title": "Open office", "holdout": True,
        "prompt": "Open-plan office or private offices for a software team?",
        "options": ["Open office", "Private offices"],
    },
    {
        "id": "v-spoilers", "category": "movies", "type": "verdict",
        "title": "Spoilers", "holdout": True,
        "prompt": "Is it fair to discuss spoilers openly one week after release?",
        "options": ["Yes, fair game", "No, wait longer"],
    },
    {
        "id": "v-toilet-roll", "category": "lifestyle", "type": "verdict",
        "title": "Toilet roll", "holdout": True,
        "prompt": "Should the toilet paper roll hang over or under?",
        "options": ["Over", "Under"],
    },
]

DILEMMAS: list[Dilemma] = [Dilemma(**d) for d in _BANK]
_BY_ID = {d.id: d for d in DILEMMAS}


def all_dilemmas() -> list[Dilemma]:
    return list(DILEMMAS)


def public_dilemmas() -> list[Dilemma]:
    """Non-holdout dilemmas — what the user answers and what the match uses."""
    return [d for d in DILEMMAS if not d.holdout]


def holdout_dilemmas() -> list[Dilemma]:
    return [d for d in DILEMMAS if d.holdout]


def get_dilemma(did: str) -> Dilemma:
    return _BY_ID[did]
