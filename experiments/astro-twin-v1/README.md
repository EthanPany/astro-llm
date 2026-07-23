# AstroTwin-v1 — Prompt Testing Harness

Two parallel "twin" pipelines, each chained through 4 LLM stages, sharing the
last 2 prompts so they can be edited in one place. Pipeline A also scrapes
[Cafe Astrology](https://astro.cafeastrology.com/natal.php) before its first
LLM call. Every (round × pipeline) appends one row to `data/runs/runs.csv` so
prompt edits can be diffed against each other.

```
                          INPUT                    PROMPT CHAIN              OUTPUT
                                                                              (one CSV
                                                                               row per
                                                                               pipeline
                                                                               per round)

  Pipeline A  ─►  Birth Data  ─►  [Stage 0] Cafe scrape (Playwright)   ────┐
                                  [Stage 1] pipeline_a.prompt_1            │
                                  [Stage 2] pipeline_a.prompt_2            ├──►  Suggested Path A
                                  [Stage 3] shared.prompt_3   ◄─ shared    │
                                  [Stage 4] shared.prompt_4   ◄─ shared    │
                                                                           │
  Pipeline B  ─►  Work + Values ─► [Stage 1] pipeline_b.prompt_1           │
                                   [Stage 2] pipeline_b.prompt_2           ├──►  Suggested Path B
                                   [Stage 3] shared.prompt_3  ◄─ shared    │
                                   [Stage 4] shared.prompt_4  ◄─ shared    │
                                                                           ▼
                                                                       runs.csv
```

## Quick start

```bash
./run.sh
```

That script:

1. Calls `uv sync` (creates `.venv` and installs `openai`, `playwright`, `pydantic`, `python-dotenv`).
2. Runs `uv run playwright install chromium` so the scraper has a browser.
3. Copies `.env.example` → `.env` on first run; you must edit `.env` and put your real `OPENAI_API_KEY` before continuing.
4. Launches the interactive runner — type each input field, watch the chain run, see the result printed in the terminal.

## Files

| Path | Purpose |
|---|---|
| `settings.json` | Single source of truth: 6 prompts (4 pipeline-specific + 2 shared), default model + temperature, per-stage overrides, input fixtures. |
| `.env` | `OPENAI_API_KEY=...` (gitignored). Copy from `.env.example`. |
| `data/runs/runs.csv` | Append-only log. 2 rows per round (one A, one B). Columns are documented in `src/astrotwin/logger.py`. |
| `src/astrotwin/scraper.py` | Playwright port of `stars/web-scraper/natal-chart.js`. |
| `src/astrotwin/pipeline.py` | Stage chains for Pipeline A (5 stages) and Pipeline B (4 stages). |
| `src/astrotwin/interactive.py` | Terminal prompt loop — entry point used by `run.sh`. |
| `src/astrotwin/main.py` | Batch runner that reuses the fixture in `settings.json`. `uv run astrotwin-batch --rounds 3 --note "v2 prompt"`. |
| `src/astrotwin/llm_client.py` | Thin OpenAI Chat Completions wrapper (retries, optional `response_format=json_object`). |
| `src/astrotwin/inputs.py` | Pydantic schemas for `BirthData`, `WorkValues`, and the final JSON card. |
| `src/astrotwin/config.py` | Loads `settings.json` + `.env`. |
| `src/astrotwin/logger.py` | CSV append-only writer. |

## Design choices

* **Single CSV, two rows per round.** Same column schema for A and B so you can pivot / diff. Pipeline B leaves `stage0_scraped` empty.
* **Shared prompts live in one config key.** `prompts.shared.prompt_3` and `prompts.shared.prompt_4` are read by both pipelines; you can never accidentally let them drift.
* **Each LLM call is a fresh system+user pair.** No conversation history is carried across stages — the only thing shaping the model's behavior is the prompt in `settings.json`. Easy to reason about, easy to diff.
* **Default model `gpt-4o-mini`, temperature `0`.** Lite + deterministic, with `gpt-4o` as the override option for the heavier stages. Per-stage overrides go in `models.per_stage_overrides`.
* **Pipeline A and B run in parallel** (one OS thread each) — they're independent so we don't pay the latency of running them serially.
* **Stage 4 uses OpenAI `response_format=json_object`** so we can reliably parse the final card. The raw JSON string is also kept in `stage4_raw` in case the parse fails.

## Editing prompts

Open `settings.json`, change a string under `prompts`, save, run again. The CSV will show the new output side-by-side with previous rounds.

## Failure modes

* **Scrape failure** (timeout, missing city, Cafe Astrology layout change): the row's `error` column gets the message; stages 1-4 stay empty for that round.
* **Final JSON parse failure**: `stage4_raw` still has the model's text; `error` says `final_json_parse_error: ...`.
* **Missing API key**: `run.sh` aborts before launching the interactive runner.

## Module size

Every Python module is well under 1,500 LOC; `pipeline.py` and `scraper.py`
are the longest at ~190 lines each.
