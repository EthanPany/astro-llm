"""Deterministic astrology computations.

All randomness is replaced by a stable hash of (key, date) so the same inputs
always produce the same chart and fortune — important for a benchmark that must
be reproducible. We use hashlib (not builtin hash(), which is salted per process).
"""
from __future__ import annotations

import hashlib
from datetime import date

from ..schemas import AstroProfile, Birth, HQ, Zodiac
from . import copy as _copy

# ---- western zodiac -------------------------------------------------------- #
# (start_month, start_day, sign, element, symbol). A date belongs to the last
# entry whose (month, day) it is >= , wrapping Capricorn around year-end.
_SIGNS = [
    (1, 1, "Capricorn", "Earth", "♑"),
    (1, 20, "Aquarius", "Air", "♒"),
    (2, 19, "Pisces", "Water", "♓"),
    (3, 21, "Aries", "Fire", "♈"),
    (4, 20, "Taurus", "Earth", "♉"),
    (5, 21, "Gemini", "Air", "♊"),
    (6, 21, "Cancer", "Water", "♋"),
    (7, 23, "Leo", "Fire", "♌"),
    (8, 23, "Virgo", "Earth", "♍"),
    (9, 23, "Libra", "Air", "♎"),
    (10, 23, "Scorpio", "Water", "♏"),
    (11, 22, "Sagittarius", "Fire", "♐"),
    (12, 22, "Capricorn", "Earth", "♑"),
]

_CHINESE_ANIMALS = [
    "Rat", "Ox", "Tiger", "Rabbit", "Dragon", "Snake",
    "Horse", "Goat", "Monkey", "Rooster", "Dog", "Pig",
]
# heavenly-stem element by (year % 10): 4,5->Wood 6,7->Fire 8,9->Earth 0,1->Metal 2,3->Water
_STEM_ELEMENT = {
    0: "Metal", 1: "Metal", 2: "Water", 3: "Water", 4: "Wood",
    5: "Wood", 6: "Fire", 7: "Fire", 8: "Earth", 9: "Earth",
}

# element synastry weights (0..1)
_ELEMENT_AFFINITY = {
    ("Fire", "Fire"): 0.85, ("Earth", "Earth"): 0.85, ("Air", "Air"): 0.85, ("Water", "Water"): 0.85,
    ("Fire", "Air"): 0.95, ("Air", "Fire"): 0.95,
    ("Earth", "Water"): 0.95, ("Water", "Earth"): 0.95,
    ("Fire", "Earth"): 0.55, ("Earth", "Fire"): 0.55,
    ("Air", "Water"): 0.55, ("Water", "Air"): 0.55,
    ("Fire", "Water"): 0.35, ("Water", "Fire"): 0.35,
    ("Earth", "Air"): 0.45, ("Air", "Earth"): 0.45,
}


def _parse(d: str) -> date:
    y, m, day = (int(x) for x in d.split("-"))
    return date(y, m, day)


def _seed(*parts: str) -> int:
    h = hashlib.sha256("|".join(parts).encode()).hexdigest()
    return int(h[:12], 16)


def sun_sign(d: str | date) -> dict:
    dt = d if isinstance(d, date) else _parse(d)
    chosen = _SIGNS[0]
    for entry in _SIGNS:
        if (dt.month, dt.day) >= (entry[0], entry[1]):
            chosen = entry
    _, _, sign, element, symbol = chosen
    return {"sign": sign, "element": element, "symbol": symbol}


def chinese_zodiac(year: int) -> dict:
    animal = _CHINESE_ANIMALS[(year - 2020) % 12]
    element = _STEM_ELEMENT[year % 10]
    return {"animal": animal, "element": element}


def _reduce(n: int, keep_masters: bool = True) -> int:
    while n > 9:
        if keep_masters and n in (11, 22, 33):
            return n
        n = sum(int(c) for c in str(n))
    return n


def life_path(d: str) -> int:
    digits = [int(c) for c in d if c.isdigit()]
    return _reduce(sum(digits))


def name_number(name: str) -> int:
    total = 0
    for ch in name.lower():
        if ch.isalpha():
            total += (ord(ch) - ord("a")) % 9 + 1
    return _reduce(total) if total else 0


def _zodiac(birth: Birth, name: str | None = None) -> Zodiac:
    s = sun_sign(birth.date)
    year = _parse(birth.date).year
    cz = chinese_zodiac(year)
    return Zodiac(
        sun_sign=s["sign"],
        element=s["element"],
        symbol=s["symbol"],
        chinese=cz["animal"],
        chinese_element=cz["element"],
        life_path=life_path(birth.date),
    )


def profile(birth: Birth, name: str | None = None, hq: HQ | None = None) -> AstroProfile:
    z = _zodiac(birth, name)
    return AstroProfile(
        name=name,
        birth=birth,
        hq=hq,
        zodiac=z,
        life_path=z.life_path or 0,
        name_number=name_number(name) if name else None,
    )


def _band(score: float) -> str:
    return "high" if score >= 70 else ("mid" if score >= 45 else "low")


def daily_fortune(prof: AstroProfile, on: str) -> dict:
    """Date-seeded daily fortune. `on` is YYYY-MM-DD."""
    key = f"{prof.name or prof.zodiac.sun_sign}-{prof.birth.date}"
    base = _seed(key, on) % 1000 / 1000.0  # 0..1
    # element + life-path nudge the base a little so signs feel distinct
    nudge = ((prof.life_path * 7) % 11) / 100.0
    score = round(min(99.0, max(8.0, base * 84 + 12 + nudge * 100 * 0.05)), 1)
    band = _band(score)

    el = prof.zodiac.element
    el_pool = _copy.ELEMENT_LINES.get(el, _copy.ELEMENT_LINES["Air"])
    luck_pool = _copy.LUCK_LINES[band]
    lucky_thing = _copy.LUCKY_THINGS[_seed(key, on, "lucky") % len(_copy.LUCKY_THINGS)]
    caution = _copy.CAUTION_THINGS[_seed(key, on, "caution") % len(_copy.CAUTION_THINGS)]

    lines = [
        el_pool[_seed(key, on, "el") % len(el_pool)],
        luck_pool[_seed(key, on, "luck") % len(luck_pool)],
        f"宜 (do): {lucky_thing}.",
        f"忌 (avoid): {caution}.",
    ]
    return {"score": score, "lucky": band == "high", "band": band, "lines": lines}


def compatibility(a: AstroProfile, b: AstroProfile) -> dict:
    """Element synastry + life-path resonance. Deterministic, 0..100."""
    ea, eb = a.zodiac.element, b.zodiac.element
    aff = _ELEMENT_AFFINITY.get((ea, eb), 0.5)
    # life-path resonance: closeness modulo 9
    lpa, lpb = a.life_path or 1, b.life_path or 1
    dist = min((lpa - lpb) % 9, (lpb - lpa) % 9)
    lp_res = 1.0 - dist / 4.5  # 0..1, 1 when equal
    lp_res = max(0.0, lp_res)
    # chinese animal harmony (same triad = bonus)
    triads = {0, 4, 8}, {1, 5, 9}, {2, 6, 10}, {3, 7, 11}
    ia = _CHINESE_ANIMALS.index(a.zodiac.chinese) if a.zodiac.chinese else 0
    ib = _CHINESE_ANIMALS.index(b.zodiac.chinese) if b.zodiac.chinese else 0
    triad_bonus = 0.1 if any(ia in t and ib in t for t in triads) else 0.0

    raw = aff * 0.6 + lp_res * 0.3 + triad_bonus
    score = round(min(99.0, max(20.0, raw * 100)), 1)

    if score >= 75:
        note = f"{ea}×{eb}: 天作之合 — strong elemental harmony."
    elif score >= 55:
        note = f"{ea}×{eb}: 颇为投缘 — workable, with give and take."
    else:
        note = f"{ea}×{eb}: 需要磨合 — opposites; expect friction."
    return {"score": score, "note": note}
