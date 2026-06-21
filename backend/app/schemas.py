"""Shared pydantic contracts. The single source of truth for data shapes.

Every module imports types from here. See ARCHITECTURE.md for the prose spec.
"""
from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field, model_validator

# --------------------------------------------------------------------------- #
#  Providers
# --------------------------------------------------------------------------- #


class ChatResult(BaseModel):
    text: str = ""
    latency_ms: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    reasoning_tokens: int = 0
    cost_usd: float = 0.0
    ok: bool = True
    error: Optional[str] = None
    raw_finish: Optional[str] = None


# --------------------------------------------------------------------------- #
#  Model registry + astrology
# --------------------------------------------------------------------------- #


class Birth(BaseModel):
    date: str  # YYYY-MM-DD
    time: str = "12:00"
    tz: str = "+00:00"


class HQ(BaseModel):
    city: str
    country: str
    lat: float
    lon: float


class Zodiac(BaseModel):
    sun_sign: str
    element: str
    symbol: str
    chinese: Optional[str] = None
    chinese_element: Optional[str] = None
    life_path: Optional[int] = None


class AstroProfile(BaseModel):
    name: Optional[str] = None
    birth: Birth
    hq: Optional[HQ] = None
    zodiac: Zodiac
    life_path: int = 0
    name_number: Optional[int] = None


class ModelMeta(BaseModel):
    id: str
    display_name: str
    provider: Literal["anthropic", "openai", "deepseek", "gemini", "qwen"]
    api_model: str
    tier: Literal["flagship", "balanced", "fast", "reasoning", "coding"]
    family: str
    price_in: float = 0.0  # $ / 1M input tokens
    price_out: float = 0.0  # $ / 1M output tokens
    birth: Birth
    hq: HQ
    color: str
    glyph: str
    blurb: str = ""
    available: bool = False
    zodiac: Optional[Zodiac] = None


# --------------------------------------------------------------------------- #
#  Benchmarks
# --------------------------------------------------------------------------- #


class Dilemma(BaseModel):
    id: str
    category: Literal["cars", "movies", "fastfood", "ethics", "tech", "lifestyle"]
    type: Literal["ranking", "verdict"]
    title: str
    prompt: str
    options: list[str]
    holdout: bool = False

    @model_validator(mode="after")
    def _check_options(self) -> "Dilemma":
        if self.type == "verdict" and len(self.options) != 2:
            raise ValueError("verdict dilemmas must have exactly 2 options")
        if self.type == "ranking" and len(self.options) < 2:
            raise ValueError("ranking dilemmas must have at least 2 options")
        return self


class CapabilityTask(BaseModel):
    id: str
    kind: Literal["logic", "math", "code", "instruction", "knowledge"]
    prompt: str
    grader: dict  # {type: "exact"|"regex"|"numeric"|"contains_all", answer: ...}


class ModelVerdict(BaseModel):
    model_id: str
    dilemma_id: str
    type: Literal["ranking", "verdict"]
    ranking: Optional[list[str]] = None
    choice: Optional[str] = None
    confidence: float = 0.5
    reasoning: str = ""
    latency_ms: int = 0
    ok: bool = True


class TaskResult(BaseModel):
    task_id: str
    ok: bool
    latency_ms: int = 0


class CapabilityRun(BaseModel):
    model_id: str
    date: str
    total: int = 0
    pass_count: int = 0
    iq: float = 0.0
    latency_ms_avg: int = 0
    tokens_total: int = 0
    cost_usd: float = 0.0
    refusal_rate: float = 0.0
    resp_len_avg: int = 0
    per_task: list[TaskResult] = Field(default_factory=list)


# --------------------------------------------------------------------------- #
#  Matching
# --------------------------------------------------------------------------- #


class HumanAnswer(BaseModel):
    dilemma_id: str
    ranking: Optional[list[str]] = None
    choice: Optional[str] = None
    confidence: float = 1.0


class MatchResult(BaseModel):
    model_id: str
    score: float = 0.0  # 0..100
    n: int = 0
    per_category: dict[str, float] = Field(default_factory=dict)
    agreements: list[str] = Field(default_factory=list)
    disagreements: list[str] = Field(default_factory=list)


# --------------------------------------------------------------------------- #
#  Suggestion / fortune / dashboard
# --------------------------------------------------------------------------- #


class Suggestion(BaseModel):
    action: Literal["speed_up", "hold", "conserve"]
    text: str


class AlmanacCard(BaseModel):
    model_id: str
    display_name: str
    provider: str
    family: str
    tier: str
    color: str
    glyph: str
    iq: float = 0.0
    iq_delta: float = 0.0
    status: str = "稳定"
    fortune_score: float = 0.0
    lucky: bool = False
    fortune_lines: list[str] = Field(default_factory=list)
    zodiac: Optional[Zodiac] = None
    suggestion: Optional[Suggestion] = None
    latency_ms_avg: int = 0
    tokens_total: int = 0
    cost_usd: float = 0.0
    pass_count: int = 0
    total: int = 0
    available: bool = False


class Headline(BaseModel):
    status: str
    summary: str
    top_model_id: str
    suggestion: Suggestion
    overall_iq: float


class Trend(BaseModel):
    dates: list[str] = Field(default_factory=list)
    series: dict[str, list[float]] = Field(default_factory=dict)


class DashboardPayload(BaseModel):
    date: str
    generated_at: str
    headline: Headline
    cards: list[AlmanacCard] = Field(default_factory=list)
    trend: Trend = Field(default_factory=Trend)
    dilemmas: list[Dilemma] = Field(default_factory=list)
    verdicts: dict[str, dict[str, ModelVerdict]] = Field(default_factory=dict)
    source: Literal["seed", "live"] = "seed"


# --------------------------------------------------------------------------- #
#  API request/response bodies
# --------------------------------------------------------------------------- #


class Location(BaseModel):
    city: Optional[str] = None
    lat: float = 0.0
    lon: float = 0.0


class MatchRequest(BaseModel):
    answers: list[HumanAnswer]
    birth: Optional[Birth] = None
    name: Optional[str] = None
    location: Optional[Location] = None


class ModelMatchRow(BaseModel):
    model_id: str
    display_name: str
    family: str
    color: str
    glyph: str
    value_score: float = 0.0
    astro_score: Optional[float] = None
    blended_score: float = 0.0
    n: int = 0
    per_category: dict[str, float] = Field(default_factory=dict)
    agreements: list[str] = Field(default_factory=list)
    disagreements: list[str] = Field(default_factory=list)
    zodiac: Optional[Zodiac] = None
    compat_note: Optional[str] = None


class MatchReport(BaseModel):
    headline: str
    lines: list[str] = Field(default_factory=list)


class MatchResponse(BaseModel):
    results: list[ModelMatchRow]
    best_match: str
    human_astro: Optional[AstroProfile] = None
    report: MatchReport


class HarmonizeRequest(BaseModel):
    model_id: str
    answers: list[HumanAnswer]


class HarmonizeResult(BaseModel):
    model_id: str
    before: float
    after: float
    delta: float
    injected_prompt: str
    holdout_n: int
    note: str = ""


class JudgeRequest(BaseModel):
    dilemma: Dilemma
    model_ids: Optional[list[str]] = None


class JudgeResponse(BaseModel):
    dilemma: Dilemma
    verdicts: dict[str, ModelVerdict]
