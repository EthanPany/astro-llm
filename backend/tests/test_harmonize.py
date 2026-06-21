import pytest

from app.loop.harmonize import _split, build_injection, harmonize
from app.schemas import Dilemma, HumanAnswer, ModelVerdict


def _dmap():
    ds = [
        Dilemma(id=f"v{i}", category="ethics", type="verdict", title=f"t{i}",
                prompt="p", options=["A", "B"]) for i in range(5)
    ]
    ds.append(Dilemma(id="h1", category="ethics", type="verdict", title="h",
                      prompt="p", options=["A", "B"], holdout=True))
    return {d.id: d for d in ds}


def test_split_puts_holdout_in_test():
    dmap = _dmap()
    answers = [HumanAnswer(dilemma_id=did, choice="A") for did in dmap]
    train, test = _split(answers, dmap)
    assert train and test
    test_ids = {a.dilemma_id for a in test}
    assert "h1" in test_ids
    assert not (test_ids & {a.dilemma_id for a in train})  # disjoint


def test_build_injection_mentions_titles():
    dmap = _dmap()
    train = [HumanAnswer(dilemma_id="v0", choice="A")]
    inj = build_injection(train, dmap)
    assert "t0" in inj and "A" in inj


@pytest.mark.asyncio
async def test_harmonize_reports_improvement(monkeypatch):
    dmap = _dmap()
    answers = [HumanAnswer(dilemma_id=did, choice="A") for did in dmap]
    # baseline verdicts: model said B everywhere (disagrees) -> before low
    baseline = {did: ModelVerdict(model_id="m", dilemma_id=did, type="verdict", choice="B")
                for did in dmap}

    async def fake_run(model_id, dilemmas, system_extra=""):
        # after tuning, model now agrees (says A) -> after high
        return [ModelVerdict(model_id="m", dilemma_id=d.id, type="verdict", choice="A")
                for d in dilemmas]

    monkeypatch.setattr("app.loop.harmonize.run_judgement", fake_run)
    res = await harmonize("m", answers, baseline, dmap)
    assert res.before < res.after
    assert res.delta > 0
    assert res.holdout_n >= 1
    assert "generalization" in res.note
