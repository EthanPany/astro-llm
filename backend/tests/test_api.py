import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.schemas import ModelMeta, ModelVerdict
from app.models_registry import get_meta

client = TestClient(app)


def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert "providers" in body


def test_dilemmas_public_vs_all():
    pub = client.get("/api/dilemmas").json()
    alld = client.get("/api/dilemmas?include_holdout=1").json()
    assert len(alld) > len(pub)
    assert all(not d["holdout"] for d in pub)


def test_match_with_monkeypatched_seed(monkeypatch):
    # two fake models with hand-built verdicts, fully offline
    m1 = get_meta("claude-opus-4-8")
    m2 = get_meta("gpt-5.2")

    monkeypatch.setattr("app.match_service.load_models", lambda: [m1, m2])

    def fake_verdicts(model_id):
        if model_id == m1.id:  # agrees with the human on v-pineapple
            return {"v-pineapple": ModelVerdict(model_id=m1.id, dilemma_id="v-pineapple",
                                                type="verdict", choice="Yes, absolutely")}
        return {"v-pineapple": ModelVerdict(model_id=m2.id, dilemma_id="v-pineapple",
                                            type="verdict", choice="No, never")}

    monkeypatch.setattr("app.match_service.verdicts_for_model", fake_verdicts)

    payload = {"answers": [{"dilemma_id": "v-pineapple", "choice": "Yes, absolutely"}]}
    r = client.post("/api/match", json=payload)
    assert r.status_code == 200
    body = r.json()
    assert body["best_match"] == m1.id
    assert body["results"][0]["value_score"] == 100.0
    assert "report" in body and body["report"]["headline"]


def test_match_with_astrology(monkeypatch):
    m1 = get_meta("claude-opus-4-8")
    monkeypatch.setattr("app.match_service.load_models", lambda: [m1])
    monkeypatch.setattr(
        "app.match_service.verdicts_for_model",
        lambda mid: {"v-pineapple": ModelVerdict(model_id=m1.id, dilemma_id="v-pineapple",
                                                 type="verdict", choice="Yes, absolutely")},
    )
    payload = {
        "answers": [{"dilemma_id": "v-pineapple", "choice": "Yes, absolutely"}],
        "birth": {"date": "1995-07-15", "time": "08:30"},
        "name": "Alice",
    }
    r = client.post("/api/match", json=payload)
    assert r.status_code == 200
    body = r.json()
    assert body["human_astro"] is not None
    assert body["results"][0]["astro_score"] is not None
    assert body["results"][0]["blended_score"] is not None


def test_match_empty_400():
    assert client.post("/api/match", json={"answers": []}).status_code == 400


@pytest.mark.skipif(
    not (app.title and True), reason="always run"
)
def test_dashboard_if_seed_present():
    r = client.get("/api/dashboard")
    if r.status_code == 503:
        pytest.skip("no seed data generated yet")
    assert r.status_code == 200
    body = r.json()
    assert "headline" in body and "cards" in body
    assert len(body["cards"]) >= 1
