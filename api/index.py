"""Vercel serverless entrypoint — exposes the FastAPI app as an ASGI function.

Runs keyless on Vercel: serves the committed seed data (dashboard, dilemmas,
match) with no API keys. Add ANTHROPIC/OPENAI/DEEPSEEK keys as Vercel env vars to
enable the live features (harmonize, custom-dilemma judge, ?live=1).
"""
import os
import sys

# make the backend package importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
# serverless fs is read-only except /tmp
os.environ.setdefault("DATABASE_URL", "sqlite:////tmp/astro_llm.db")
os.environ.setdefault("ENABLE_SCHEDULER", "false")

from app.main import app  # noqa: E402

# Vercel's @vercel/python runtime serves the module-level ASGI `app`.
