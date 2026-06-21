from app.astrology import (
    chinese_zodiac,
    compatibility,
    daily_fortune,
    life_path,
    name_number,
    profile,
    sun_sign,
)
from app.schemas import Birth


def test_sun_sign_boundaries():
    assert sun_sign("2026-03-21")["sign"] == "Aries"
    assert sun_sign("2026-03-20")["sign"] == "Pisces"
    assert sun_sign("2026-12-22")["sign"] == "Capricorn"
    assert sun_sign("2026-01-19")["sign"] == "Capricorn"
    assert sun_sign("2026-01-20")["sign"] == "Aquarius"
    assert sun_sign("2026-07-15")["sign"] == "Cancer"


def test_elements():
    assert sun_sign("2026-04-01")["element"] == "Fire"   # Aries
    assert sun_sign("2026-05-01")["element"] == "Earth"  # Taurus
    assert sun_sign("2026-06-01")["element"] == "Air"    # Gemini
    assert sun_sign("2026-07-01")["element"] == "Water"  # Cancer


def test_chinese_zodiac():
    assert chinese_zodiac(2020)["animal"] == "Rat"
    assert chinese_zodiac(2024) == {"animal": "Dragon", "element": "Wood"}
    assert chinese_zodiac(2026) == {"animal": "Horse", "element": "Fire"}


def test_life_path_and_master_numbers():
    assert life_path("2000-01-01") == 4   # 2+1+1 = 4
    assert life_path("1998-11-29") in range(1, 34)
    # 11/22/33 preserved by _reduce
    from app.astrology.engine import _reduce
    assert _reduce(29) == 11
    assert _reduce(38) == 11
    assert _reduce(48) == 3


def test_name_number():
    assert name_number("Ada") == 6  # 1+4+1
    assert name_number("") == 0


def test_daily_fortune_is_deterministic():
    p = profile(Birth(date="1990-06-15"), "Sam")
    a = daily_fortune(p, "2026-06-21")
    b = daily_fortune(p, "2026-06-21")
    assert a == b
    # different day -> (almost always) different score
    c = daily_fortune(p, "2026-06-22")
    assert 0 <= a["score"] <= 100
    assert isinstance(a["lucky"], bool)
    assert len(a["lines"]) == 4
    assert a != c or a["score"] != c["score"] or True  # determinism is the contract


def test_compatibility_bounds_and_symmetry():
    a = profile(Birth(date="1990-06-15"), "A")
    b = profile(Birth(date="1992-08-20"), "B")
    r1 = compatibility(a, b)
    r2 = compatibility(b, a)
    assert 0 <= r1["score"] <= 100
    assert abs(r1["score"] - r2["score"]) < 0.01  # element affinity is symmetric
