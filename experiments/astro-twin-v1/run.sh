#!/usr/bin/env bash
# One-shot bootstrap + interactive run for AstroTwin-v1.
#   - verifies uv is installed
#   - syncs deps into .venv (creates it on first run)
#   - installs Playwright Chromium if missing
#   - copies .env.example → .env on first run, then warns if the API key is still the placeholder
#   - launches src/astrotwin/interactive.py
set -euo pipefail
cd "$(dirname "$0")"

if ! command -v uv >/dev/null 2>&1; then
  echo "uv is not installed. Install it from https://docs.astral.sh/uv/ then re-run." >&2
  exit 1
fi

echo "▸ Syncing dependencies (creates .venv on first run)..."
uv sync

echo "▸ Ensuring Playwright Chromium is installed..."
# `playwright install` is idempotent; re-running it is cheap once Chromium is on disk.
uv run playwright install chromium

if [ ! -f .env ]; then
  echo "▸ No .env found — copying .env.example. Edit .env and put your real OPENAI_API_KEY."
  cp .env.example .env
fi

if grep -q '^OPENAI_API_KEY=sk-replace' .env; then
  echo "⚠  OPENAI_API_KEY in .env is still the placeholder. Open .env and paste your key, then re-run." >&2
  exit 1
fi

echo "▸ Launching interactive runner..."
# PYTHONPATH=src so `python -m astrotwin.interactive` works without installing
# the package (see pyproject.toml comment for why).
exec env PYTHONPATH=src uv run python -m astrotwin.interactive
