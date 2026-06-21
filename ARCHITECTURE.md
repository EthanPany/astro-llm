# Astro-LLM — Architecture & Contracts

> **The LLM 老黄历 (almanac) for the AI age.** One dashboard that tells you, every
> day, (1) which model is *sharp* today and whether you should spend or save your
> tokens, and (2) which model actually *shares your values* — wrapped in an
> astrology/weather-report skin that is fun on the surface and a real personal
> eval harness underneath.

This file is the single source of truth for data shapes and module
responsibilities. Every backend module and frontend component builds against the
contracts below. **Do not change a contract without updating this file.**

---

## 1. The spine (one product, four organs)

All four features hang off a single **personal eval harness**:

| Organ | Astrology name | What it measures | Honest framing |
|-------|---------------|------------------|----------------|
| Capability probe | 运势 (fortune) | Is the model sharp *today*? (graded mini-benchmark: latency, pass-rate, tokens) | A stopwatch + autograder. Real, measured. |
| Value matcher | 缘分 (affinity) | Does it judge like *you*? (Spearman/agreement over a dilemma bank) | Measures how a model was *tuned to present itself*, not an inner soul. |
| MCP server | — | How an agent *runs* the test | Standard MCP tools. |
| Harmonize loop | 调和 (harmony) | Can we nudge a model toward you? (inject values → rerun on **holdout**) | Holdout split is the guardrail against a sycophancy machine. |

The astrology layer is a deterministic, date-seeded *skin*. We are explicit that
the "luck" is for fun; the benchmark numbers underneath are real.

---

## 2. Tech stack

- **Backend:** Python 3.13, FastAPI + uvicorn, httpx (async), pydantic v2,
  APScheduler, SQLite (stdlib `sqlite3`). Managed with **uv + venv**. Tests: pytest.
- **MCP:** official `mcp` Python SDK (stdio transport).
- **Frontend:** React 18 + Vite + TypeScript. **Handwritten CSS only** — no Tailwind,
  no component libraries, no pre-built UI kits. **GSAP** for animation (the one
  allowed lib). Charts are **handwritten SVG**. Font: "Space Grotesk" (display) +
  "Fraunces" (serif accents) + "Geist Mono"/"Space Mono" (numbers), self-hosted.
- **Deploy:** Dockerfile (multi-stage: build frontend → serve static from FastAPI),
  docker-compose, Makefile. One command: `docker compose up`.

---

## 3. Providers

`backend/app/providers/` — each provider implements the `Provider` protocol in
`base.py`. A `ChatResult` is returned for every call.

```
ChatResult:
  text: str                 # assistant content (reasoning stripped)
  latency_ms: int
  prompt_tokens: int
  completion_tokens: int
  reasoning_tokens: int     # 0 if N/A
  cost_usd: float           # computed from registry pricing
  ok: bool
  error: str | None
  raw_finish: str | None
```

Provider quirks (verified live 2026-06-21):
- **openai_provider**: chat/completions. For `gpt-5*`/`o*` models use
  `max_completion_tokens` and OMIT temperature (reasoning models only accept
  default). For `gpt-4*` use `max_tokens` + temperature. Reasoning tokens count
  against the limit → use generous budgets.
- **anthropic_provider**: `/v1/messages`, header `anthropic-version: 2023-06-01`,
  `max_tokens`. Standard.
- **deepseek_provider**: OpenAI-compatible `/chat/completions`. v4 models reason
  and return `reasoning_content` — strip it, keep `content`; use generous `max_tokens`.
- **gemini_provider / qwen_provider**: implemented but only active if a key is set;
  otherwise `available=False` and the system serves seed data.

`registry.py` exposes `get_provider(model_id)` and `probe_availability()` which
pings each model once and caches `available`.

---

## 4. Model registry  (`backend/app/models_registry.py`)

A list of `ModelMeta`. Generated/curated; `available` filled at runtime.

```
ModelMeta:
  id: str                   # our stable id, e.g. "claude-opus-4-8"
  display_name: str         # "Claude Opus 4.8"
  provider: str             # anthropic|openai|deepseek|gemini|qwen
  api_model: str            # exact API model id
  tier: str                 # flagship|balanced|fast|reasoning|coding
  family: str               # "Claude" | "GPT" | "DeepSeek" | "Gemini" | "Qwen"
  price_in: float           # $ / 1M input tokens   (for cost calc)
  price_out: float          # $ / 1M output tokens
  birth: {date:"YYYY-MM-DD", time:"HH:MM", tz:"+00:00"}   # release moment
  hq: {city, country, lat, lon}                            # provider HQ
  color: str                # hex accent for UI
  glyph: str                # short symbol/emoji
  blurb: str                # one-line personality
  available: bool           # runtime
```

---

## 5. Benchmarks

### 5a. Dilemma bank — `benchmarks/dilemmas.py`  (Judge Everything)
```
Dilemma:
  id: str
  category: str             # cars|movies|fastfood|ethics|tech|lifestyle
  type: "ranking" | "verdict"
  title: str                # short label for UI
  prompt: str               # the question shown to user & model
  options: [str]            # ranking: items to order (3-6); verdict: exactly 2
  holdout: bool             # true => excluded from "match", used by harmonize loop
```
~24 dilemmas. Designed to force *differentiated* answers (everyday friction, spicy
but zero safety triggers). ~6 flagged `holdout`.

### 5b. Capability tasks — `benchmarks/capability_tasks.py`  (the 运势 probe)
```
CapabilityTask:
  id: str
  kind: str                 # logic|math|code|instruction|knowledge
  prompt: str
  grader: {type:"exact"|"regex"|"numeric"|"contains_all", answer: ...}
```
~8 deterministic-answer tasks. `grade(task, text) -> bool`. Auto-scored → no LLM judge.

### 5c. Runners
- `judge.py`: `run_judgement(model_id, dilemmas) -> [ModelVerdict]`. Forces structure
  via a strict prompt; parses JSON; one retry on parse failure; never abstains.
- `capability.py`: `run_capability(model_id, tasks) -> CapabilityRun`. Times each call,
  grades, aggregates.

```
ModelVerdict:
  model_id: str
  dilemma_id: str
  type: "ranking"|"verdict"
  ranking: [str] | None     # ordered best->worst (ranking type)
  choice: str | None        # one of options (verdict type)
  confidence: float         # 0..1
  reasoning: str            # <= 1 sentence
  latency_ms: int
  ok: bool

CapabilityRun:
  model_id: str
  date: "YYYY-MM-DD"
  total: int
  pass_count: int
  iq: float                 # scoring.iq_from(pass_count,total,latency) — 0..160-ish
  latency_ms_avg: int
  tokens_total: int
  cost_usd: float
  refusal_rate: float       # 0..1
  resp_len_avg: int
  per_task: [{task_id, ok, latency_ms}]
```

### 5d. Matching — `benchmarks/matching.py`
```
match(human_answers, model_verdicts) -> MatchResult
  - ranking dilemmas: normalized Spearman footrule similarity -> 0..1
  - verdict dilemmas: 1.0 if same choice else 0.0, weighted by min(confidence)
  - excludes holdout dilemmas from the score
MatchResult:
  model_id: str
  score: float              # 0..100 (the 缘分 %)
  n: int                    # dilemmas compared
  per_category: {cat: 0..100}
  agreements: [dilemma_id]
  disagreements: [dilemma_id]
```

### 5e. Scoring — `benchmarks/scoring.py`
- `iq_from(pass_count, total, latency_ms_avg) -> float`
- `status_from(iq, baseline_iq) -> "智商夯爆"|"稳定"|"低迷"` (sharp/stable/sluggish)
- `suggestion_from(iq, iq_delta, fortune) -> {action, text}` where action ∈
  {"speed_up","hold","conserve"} → "宜速冲 / 宜稳健 / 忌梭哈".

---

## 6. Astrology engine  (`backend/app/astrology/`)

Pure, deterministic functions (seeded by date — no randomness).
```
sun_sign(date) -> {sign, element, symbol}                    # Western zodiac
chinese_zodiac(year) -> {animal, element}
life_path(date) -> int                                       # numerology 1..9 + masters
name_number(name) -> int                                     # Pythagorean
profile(birth, name?, hq?) -> AstroProfile                   # full chart for human OR model
daily_fortune(profile, date) -> {score:0..100, lucky:bool, lines:[...]}  # date-seeded
compatibility(profile_a, profile_b) -> {score:0..100, note}  # element synastry
```
`copy.py` holds bilingual fortune line templates; selection is deterministic
(hash of profile+date), never `random`.

A **model's** chart uses release date/time as birth and HQ as location. A **human's**
chart uses their birthday/time/name/location.

---

## 7. Harmonize loop  (`backend/app/loop/harmonize.py`)
```
harmonize(model_id, human_answers) -> HarmonizeResult
  1. baseline = match on NON-holdout dilemmas
  2. build a system prompt injecting the user's values + a few example verdicts
  3. rerun judge on HOLDOUT dilemmas with that prompt
  4. tuned = match on holdout
  5. return {before, after, delta, injected_prompt}
```
One visible iteration. Holdout = honesty guardrail.

---

## 8. Storage  (`backend/app/storage/`)
- `db.py`: tiny sqlite DAL. Tables: `capability_runs`, `verdicts`, `daily_report`.
  `save_run`, `get_latest_runs`, `get_trend(model_id, days)`, `upsert_daily_report`.
- `seed.py`: `generate_seed()` calls live models across the dilemma bank + capability
  tasks and writes `data/seed/*.json` (committed) so the demo is instant & offline.

Seed files (committed):
- `data/seed/models.json`        — registry + computed astrology + availability snapshot
- `data/seed/verdicts.json`      — {dilemma_id: {model_id: ModelVerdict}}
- `data/seed/capability.json`    — {model_id: [CapabilityRun ...]}  (trend, last ~8 points)
- `data/seed/dashboard.json`     — fully assembled DashboardPayload (the fast path)

---

## 9. API  (`backend/app/api/routes.py`)  — all under `/api`

| Method | Path | Returns |
|--------|------|---------|
| GET | `/api/health` | `{status, providers:{name:available}}` |
| GET | `/api/dashboard` | **DashboardPayload** (seed by default; `?live=1` recompute) |
| GET | `/api/models` | `[ModelMeta+astro]` |
| GET | `/api/dilemmas` | `[Dilemma]` (non-holdout, for the user to answer) |
| POST | `/api/match` | body `MatchRequest` → `MatchResponse` |
| POST | `/api/harmonize` | body `{model_id, answers}` → `HarmonizeResult` |
| POST | `/api/judge` | body `{dilemma}` → live panel verdict grid (custom dilemma) |

```
MatchRequest:
  answers: [{dilemma_id, ranking?|choice?, confidence?}]
  birth?: {date, time?, tz?}     # optional → enables astrology compatibility
  name?: str
  location?: {city, lat, lon}
MatchResponse:
  results: [ {model_id, value_score, astro_score?, blended_score, ... } ]
  best_match: model_id
  human_astro?: AstroProfile
  report: { headline, lines:[...] }     # the "你与AI今日缘分" report
```

### DashboardPayload (the single fast payload the frontend loads first)
```
DashboardPayload:
  date: "YYYY-MM-DD"
  generated_at: ISO8601
  headline: { status, summary, top_model_id, suggestion:{action,text}, overall_iq }
  cards: [AlmanacCard]              # one per model, sorted by fortune_score desc
  trend: { dates:[...], series:{model_id:[iq...]} }
  dilemmas: [Dilemma]               # non-holdout
  verdicts: {dilemma_id:{model_id:ModelVerdict}}
  source: "seed" | "live"

AlmanacCard:
  model_id, display_name, provider, family, tier, color, glyph
  iq, iq_delta, status
  fortune_score, lucky, fortune_lines:[...]
  zodiac: {sun_sign, element, symbol, chinese?}
  suggestion: {action, text}
  latency_ms_avg, tokens_total, cost_usd, pass_count, total
```

---

## 10. Frontend  (`frontend/src/`)

Single page. Sections, top→bottom:
1. **Header / status bar** — date, overall status chip (稳定/夯爆/低迷), last-updated.
2. **Headline almanac card** — the weather/almanac hero: today's verdict, top model,
   宜/忌 suggestion, overall IQ gauge.
3. **Model almanac grid** — one card per model (运势 score, IQ, delta, zodiac, suggestion).
4. **Trend chart** — handwritten SVG multi-line IQ-over-time.
5. **Comparison table** — IQ / pass / latency / tokens / cost per model (codexradar-style, better).
6. **Judge Everything panel** — user answers dilemmas → verdict grid + match %, "your AI soulmate today".
7. **Astrology input card** — name / birthday / time / location → astrology compatibility blended into match.
8. **Harmonize demo** — pick worst model → run 调和 → watch holdout match climb.
9. **MCP / footer** — how to call this as an MCP tool; honesty note.

Component contract: every component is a pure function of props + the typed API
client in `src/api.ts`. State lives in `App.tsx`. No global state lib.

Design tokens in `styles/tokens.css`. Aesthetic: almanac/weather-report meets
clean editorial — warm paper background, ink black, one accent per model, soft
rounded cards, tasteful GSAP entrance + number count-up + chart draw-on.

---

## 11. Determinism & honesty rules
- No `random`/`Date.now()` anywhere in scored logic — astrology is seeded by date hash.
- Holdout dilemmas never enter the match score; they only power the harmonize demo.
- The UI states plainly that "luck" is the skin and the benchmark is the substance.
