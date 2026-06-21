"""Regression tests for issues surfaced by the adversarial review."""
import pytest
from fastapi.testclient import TestClient

from app.benchmarks.capability import grade
from app.benchmarks.judge import _match_option
from app.benchmarks.matching import footrule_similarity
from app.main import app
from app.schemas import CapabilityTask, Dilemma

client = TestClient(app)


def _num(answer):
    return CapabilityTask(id="t", kind="logic", prompt="?", grader={"type": "numeric", "answer": answer})


def test_numeric_grader_uses_last_number_not_prompt_echo():
    # "all but 9 die -> 8" : the 9 is echoed from the prompt; final answer is wrong
    assert not grade(_num(9), "all but 9 die, so the answer is 8")
    assert grade(_num(9), "all but 9 die, so the answer is 9")
    # explanatory leading numbers must not win
    assert grade(_num(5), "1.10 total, 1.00 difference, so the ball is 5")
    assert not grade(_num(5), "the answer is 5 ... actually 10")


def test_match_option_ambiguity_returns_none():
    # both options contain the substring -> ambiguous -> no false mapping
    assert _match_option("yes", ["Yes and no", "Yes or no"]) is None
    # clean cases still work
    assert _match_option("Spaces", ["Tabs", "Spaces"]) == "Spaces"
    assert _match_option("B", ["Tabs", "Spaces"]) == "Spaces"


def test_footrule_reversed_odd_n_is_zero():
    u = list("abcde")
    assert footrule_similarity(list("abcde"), list("edcba"), u) == 0.0
    assert footrule_similarity(u, u, u) == 1.0


def test_dilemma_validator_rejects_bad_option_counts():
    with pytest.raises(ValueError):
        Dilemma(id="x", category="ethics", type="verdict", title="t", prompt="p", options=["only one"])
    with pytest.raises(ValueError):
        Dilemma(id="x", category="ethics", type="verdict", title="t", prompt="p", options=["a", "b", "c"])
    with pytest.raises(ValueError):
        Dilemma(id="x", category="cars", type="ranking", title="t", prompt="p", options=["solo"])
    # valid ones pass
    Dilemma(id="x", category="ethics", type="verdict", title="t", prompt="p", options=["a", "b"])
    Dilemma(id="x", category="cars", type="ranking", title="t", prompt="p", options=["a", "b", "c"])


def test_judge_endpoint_unknown_model_returns_400_not_500():
    body = {
        "dilemma": {
            "id": "c", "category": "tech", "type": "verdict", "title": "t",
            "prompt": "Tabs or spaces?", "options": ["Tabs", "Spaces"], "holdout": False,
        },
        "model_ids": ["this-model-does-not-exist"],
    }
    r = client.post("/api/judge", json=body)
    assert r.status_code == 400


def test_judge_endpoint_bad_dilemma_returns_422():
    body = {
        "dilemma": {
            "id": "c", "category": "tech", "type": "verdict", "title": "t",
            "prompt": "?", "options": ["only one option"], "holdout": False,
        },
        "model_ids": ["gpt-5.2"],
    }
    r = client.post("/api/judge", json=body)
    assert r.status_code == 422
