from app.benchmarks.judge import _coerce_ranking, _extract_json, _match_option, _parse_verdict
from app.schemas import Dilemma


def test_extract_json_from_noisy_text():
    assert _extract_json('here you go: {"choice": "A", "confidence": 0.8}')["choice"] == "A"
    assert _extract_json("```json\n{\"choice\": \"B\"}\n```")["choice"] == "B"
    assert _extract_json("no json here") is None


def test_match_option_fuzzy():
    opts = ["In-N-Out", "Five Guys"]
    assert _match_option("in-n-out", opts) == "In-N-Out"
    assert _match_option("Five Guys burgers", opts) == "Five Guys"
    assert _match_option("A", ["Recline freely", "Keep it upright"]) == "Recline freely"
    assert _match_option("B", ["Recline freely", "Keep it upright"]) == "Keep it upright"


def test_coerce_ranking_fills_missing_and_dedupes():
    opts = ["x", "y", "z"]
    assert _coerce_ranking(["z", "x"], opts) == ["z", "x", "y"]
    assert _coerce_ranking(["x", "x", "y", "z"], opts) == ["x", "y", "z"]
    assert set(_coerce_ranking([], opts)) == set(opts)


def test_parse_ranking_verdict():
    d = Dilemma(id="r", category="cars", type="ranking", title="t", prompt="p",
                options=["x", "y", "z"])
    v = _parse_verdict("m", d, '{"ranking":["y","x","z"],"confidence":0.7,"reasoning":"r"}', 100)
    assert v.ranking == ["y", "x", "z"]
    assert v.confidence == 0.7
    assert v.ok

    dv = Dilemma(id="v", category="ethics", type="verdict", title="t", prompt="p",
                 options=["A", "B"])
    v2 = _parse_verdict("m", dv, '{"choice":"B","confidence":2,"reasoning":"x"}', 50)
    assert v2.choice == "B"
    assert v2.confidence == 1.0  # clamped


def test_parse_verdict_garbage_returns_none():
    d = Dilemma(id="v", category="ethics", type="verdict", title="t", prompt="p",
                options=["A", "B"])
    assert _parse_verdict("m", d, "total garbage no json", 0) is None
