# Devpost submission — Astro-LLM (大模型黄历)

Paste these into the Devpost form for **UC Berkeley AI Hackathon 2026**.
Repo: https://github.com/EthanPany/astro-llm · Live: https://2-actual-hack.vercel.app

---

## Project name
Astro-LLM · 大模型黄历 (The LLM Almanac)

## Elevator pitch (≤200 chars)
The LLM almanac: a daily reading of which model is sharp today, which one shares your values, and whether to spend or save your tokens — a real eval harness in astrology's clothing.

## Tracks
- **Primary: Ddoski's Toolbox** (a tool that helps devs/creators decide *which model to trust today* and whether to spend their weekly token budget).
- Also a strong fit for **Ddoski's Playground** (the astrology skin / generative fun) and **Best UI/UX** (5 fully distinct themed interfaces).
- Sponsor: **Anthropic** & **The Token Company** — built end-to-end with Claude Code; it benchmarks model behavior and value-alignment.

## Built with
python · fastapi · react · typescript · vite · recharts · framer-motion · gsap ·
mcp · anthropic-claude · openai · deepseek · vercel · claude-code

---

## Inspiration
Coding plans like Claude Code and Codex feel slightly different day to day — some days the same model thinks longer, some days it's sharper, some days worse. And *which* model "gets" your taste is deeply personal. We wanted one place that turns both into a daily reading you'd actually open — like an old almanac (黄历) that tells you what's auspicious today.

## What it does
A single dashboard with four organs hanging off one **personal eval harness**:
- **运势 — Capability fortune.** 18 deterministic, auto-graded tasks run against every model → a daily IQ, latency, cost, and an 8-day trend. Tells you if today is a "spend tokens" or "save tokens" day.
- **缘分 — Value match.** A short questionnaire of subjective dilemmas (rank car brands, recline the seat?, tabs vs spaces…). We force a real verdict out of each model, then match them to *you* — revealing your "AI soulmate" on a radar chart.
- **Astrology skin.** Each model is charted from its release date + provider HQ; you enter your birthday. Fun on the surface, honest underneath (we say so).
- **调和 — Harmonize loop.** Inject your taste into the least-aligned model, then re-score on **held-out** dilemmas it never saw — a gain means generalization, not memorization (the guardrail against a sycophancy machine).
- Plus an **MCP server** so any agent can score itself against the benchmark, **5 completely different themed layouts**, and **12 languages**.

## How we built it
- **Backend:** Python + FastAPI, async httpx to Claude / GPT / DeepSeek (Gemini/Qwen ready). A deterministic astrology engine, footrule + agreement matching, an autograder, and an MCP server. 40 passing tests.
- **Frontend:** React + Vite + TypeScript. Five *bespoke* layouts (not recolors): a woodblock almanac, a celestial natal-chart oracle, a brutalist court docket, a zen-ink scroll, and a modern glass dashboard — each its own components/CSS. Real provider brand SVGs, Recharts, Framer Motion.
- **Deploy:** Vercel (FastAPI as a serverless function + static SPA), runs keyless from committed seed data.
- Built start-to-finish with **Claude Code**.

## Challenges we ran into
- **Making models commit.** Models are tuned to hedge; the core bet was forcing differentiated verdicts (strict JSON, no abstaining) so the match signal doesn't collapse into diplomatic mush.
- **Honest measurement vs. noise.** We split "today's reading" (real stopwatch + autograder) from the astrology skin, and used a held-out set so "alignment" can't become flattery.
- **Five real layouts, not five palettes.** Each theme is its own React layout + CSS.
- **Provider quirks:** Codex needs the Responses API, Opus rejects `temperature`, GPT-5/DeepSeek-v4 are reasoners — all handled.

## Accomplishments we're proud of
Five genuinely distinct, animated UIs; a real personal eval harness with a held-out honesty guardrail; an MCP surface; 12-language support; and a keyless public deploy that judges can click.

## What we learned
Models hedge unless you constrain them; small daily benchmarks are mostly noise unless you're honest about it; and a fun skin can carry a serious idea (model value-alignment) further than a dry chart.

## What's next
Crowdsource the daily probe (so nobody pays the full token cost), hunt for real weekly periodicity near quota resets, add Gemini/Qwen/Grok live, and expand the harmonize loop.

---

## Demo video — 3-min pitch outline
1. **Hook (20s):** "Which AI is sharp today, and which one actually shares your values? Astro-LLM is the LLM almanac." Show the Oracle dashboard.
2. **Capability fortune (30s):** point at the IQ trend + per-model 运势 + the spend/save suggestion.
3. **Theme switch (20s):** flip through Almanac / Court / Ink / Aurora — "same data, five different worlds."
4. **The quiz (50s):** answer a few dilemmas → Reveal → soulmate + radar. "It measures how a model was tuned to present itself — and we're honest about that."
5. **Harmonize (30s):** tune the worst model, watch it improve on held-out questions.
6. **MCP + close (20s):** "It's also an MCP server, so an agent can score itself. Built entirely with Claude Code."

> Note: rotate the API keys before sharing the repo widely — they were entered locally only and are gitignored.
