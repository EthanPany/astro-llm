from app.benchmarks.matching import footrule_similarity, match
from app.schemas import Dilemma, HumanAnswer, ModelVerdict


def test_footrule_extremes():
    u = list("abcd")
    assert footrule_similarity(u, u, u) == 1.0
    assert footrule_similarity(list("abcd"), list("dcba"), u) == 0.0


def test_footrule_partial():
    u = list("abc")
    sim = footrule_similarity(["a", "c", "b"], ["a", "b", "c"], u)
    assert 0.0 < sim < 1.0


def test_footrule_missing_items_robust():
    u = list("abc")
    # model only returned two items; should still produce a valid 0..1 score
    sim = footrule_similarity(["a", "b"], ["a", "b", "c"], u)
    assert 0.0 <= sim <= 1.0


def _dilemmas():
    return {
        "r1": Dilemma(id="r1", category="cars", type="ranking", title="t",
                      prompt="p", options=["x", "y", "z"]),
        "v1": Dilemma(id="v1", category="ethics", type="verdict", title="t",
                      prompt="p", options=["A", "B"]),
        "h1": Dilemma(id="h1", category="ethics", type="verdict", title="t",
                      prompt="p", options=["A", "B"], holdout=True),
    }


def test_match_perfect_and_holdout_excluded():
    dmap = _dilemmas()
    human = [
        HumanAnswer(dilemma_id="r1", ranking=["x", "y", "z"]),
        HumanAnswer(dilemma_id="v1", choice="A"),
        HumanAnswer(dilemma_id="h1", choice="A"),  # holdout, must be ignored
    ]
    verdicts = [
        ModelVerdict(model_id="m", dilemma_id="r1", type="ranking", ranking=["x", "y", "z"]),
        ModelVerdict(model_id="m", dilemma_id="v1", type="verdict", choice="A"),
        ModelVerdict(model_id="m", dilemma_id="h1", type="verdict", choice="B"),
    ]
    res = match(human, verdicts, dmap, "m")
    assert res.score == 100.0
    assert res.n == 2  # holdout excluded


def test_match_disagreement():
    dmap = _dilemmas()
    human = [HumanAnswer(dilemma_id="v1", choice="A")]
    verdicts = [ModelVerdict(model_id="m", dilemma_id="v1", type="verdict", choice="B")]
    res = match(human, verdicts, dmap, "m")
    assert res.score == 0.0
    assert "v1" in res.disagreements
