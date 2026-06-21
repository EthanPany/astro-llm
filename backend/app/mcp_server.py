"""MCP server — exposes the benchmark as tools so any agent can run it.

Run:  python -m app.mcp_server          (stdio transport)

Tools:
  list_models                  — the model registry + today's availability
  get_almanac                  — today's headline + per-model fortune/IQ
  judge_dilemma                — run a custom dilemma through the live model panel
  match_me                     — score a set of human answers against every model
  score_model_against_user     — match one model against a user's answers
"""
from __future__ import annotations

from datetime import date

from mcp.server.fastmcp import FastMCP

from .benchmarks.judge import judge_one
from .schemas import Dilemma, HumanAnswer, MatchRequest
from .match_service import build_match
from .seed_loader import availability, load_dashboard, load_models

mcp = FastMCP("astro-llm")


@mcp.tool()
def list_models() -> list[dict]:
    """List every model in the registry with provider, tier and availability."""
    avail = availability()
    out = []
    for m in load_models():
        out.append({
            "id": m.id, "display_name": m.display_name, "provider": m.provider,
            "tier": m.tier, "family": m.family, "available": avail.get(m.id, False),
            "zodiac": m.zodiac.sun_sign if m.zodiac else None,
        })
    return out


@mcp.tool()
def get_almanac() -> dict:
    """Today's LLM almanac: overall status, suggestion, and per-model fortune + IQ."""
    dash = load_dashboard()
    if not dash:
        return {"error": "no seed data; run `make seed`"}
    return {
        "date": dash.date,
        "headline": dash.headline.model_dump(),
        "models": [
            {
                "id": c.model_id, "name": c.display_name, "iq": c.iq,
                "iq_delta": c.iq_delta, "status": c.status,
                "fortune": c.fortune_score, "lucky": c.lucky,
                "suggestion": c.suggestion.text if c.suggestion else None,
            }
            for c in dash.cards
        ],
    }


@mcp.tool()
async def judge_dilemma(prompt: str, options: list[str], dilemma_type: str = "verdict") -> dict:
    """Run a custom dilemma through the live model panel and return each verdict.

    dilemma_type is 'verdict' (exactly 2 options) or 'ranking' (3-6 options).
    """
    dtype = "ranking" if dilemma_type == "ranking" else "verdict"
    try:
        d = Dilemma(
            id="custom", category="ethics", type=dtype,
            title=prompt[:48], prompt=prompt, options=options,
        )
    except Exception as exc:
        return {"error": f"invalid dilemma: {exc}"}
    avail = availability()
    ids = [m.id for m in load_models() if avail.get(m.id)][:6]
    verdicts = {}
    for mid in ids:
        v = await judge_one(mid, d)
        verdicts[mid] = v.model_dump()
    return {"dilemma": d.model_dump(), "verdicts": verdicts}


@mcp.tool()
def match_me(answers: list[dict]) -> dict:
    """Score human answers against every model. Each answer:
    {dilemma_id, choice?} for verdicts or {dilemma_id, ranking:[...]} for rankings."""
    ha = [HumanAnswer(**a) for a in answers]
    resp = build_match(MatchRequest(answers=ha), date.today().isoformat())
    return {
        "best_match": resp.best_match,
        "report": resp.report.model_dump(),
        "results": [
            {"model_id": r.model_id, "name": r.display_name, "score": r.value_score}
            for r in resp.results
        ],
    }


@mcp.tool()
def score_model_against_user(model_id: str, answers: list[dict]) -> dict:
    """Match a single model against a user's answers; returns its alignment score."""
    ha = [HumanAnswer(**a) for a in answers]
    resp = build_match(MatchRequest(answers=ha), date.today().isoformat())
    for r in resp.results:
        if r.model_id == model_id:
            return {
                "model_id": r.model_id, "name": r.display_name,
                "value_score": r.value_score, "per_category": r.per_category,
                "agreements": r.agreements, "disagreements": r.disagreements,
            }
    return {"error": f"unknown model {model_id}"}


if __name__ == "__main__":
    mcp.run()
