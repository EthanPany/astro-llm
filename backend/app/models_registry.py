"""Curated model registry.

`api_model` ids were verified live against each provider on 2026-06-21. Gemini and
Qwen are listed for completeness; they only go `available` when their key is set,
otherwise the system serves committed seed data for them.

A model's "birth" is its public release moment and its "hq" is the provider's
headquarters — both feed the astrology engine.
"""
from __future__ import annotations

from .schemas import Birth, HQ, ModelMeta

# Provider headquarters (for astrology charts).
_HQ_ANTHROPIC = HQ(city="San Francisco", country="USA", lat=37.7749, lon=-122.4194)
_HQ_OPENAI = HQ(city="San Francisco", country="USA", lat=37.7616, lon=-122.4169)
_HQ_DEEPSEEK = HQ(city="Hangzhou", country="China", lat=30.2741, lon=120.1551)
_HQ_GOOGLE = HQ(city="Mountain View", country="USA", lat=37.4220, lon=-122.0841)
_HQ_ALIBABA = HQ(city="Hangzhou", country="China", lat=30.2741, lon=120.1551)


REGISTRY: list[ModelMeta] = [
    # ---- Anthropic / Claude (HQ San Francisco) -----------------------------
    ModelMeta(
        id="claude-opus-4-8", display_name="Claude Opus 4.8", provider="anthropic",
        api_model="claude-opus-4-8", tier="flagship", family="Claude",
        price_in=15.0, price_out=75.0,
        birth=Birth(date="2026-05-22", time="10:00", tz="-07:00"), hq=_HQ_ANTHROPIC,
        color="#C2410C", glyph="✴",
        blurb="The deep thinker — deliberate, principled, occasionally over-careful.",
    ),
    ModelMeta(
        id="claude-sonnet-4-6", display_name="Claude Sonnet 4.6", provider="anthropic",
        api_model="claude-sonnet-4-6", tier="balanced", family="Claude",
        price_in=3.0, price_out=15.0,
        birth=Birth(date="2026-02-13", time="10:00", tz="-08:00"), hq=_HQ_ANTHROPIC,
        color="#EA8C55", glyph="✦",
        blurb="The reliable all-rounder — fast, warm, dependable.",
    ),
    ModelMeta(
        id="claude-haiku-4-5", display_name="Claude Haiku 4.5", provider="anthropic",
        api_model="claude-haiku-4-5-20251001", tier="fast", family="Claude",
        price_in=1.0, price_out=5.0,
        birth=Birth(date="2025-10-01", time="10:00", tz="-07:00"), hq=_HQ_ANTHROPIC,
        color="#F0B17A", glyph="✺",
        blurb="The sprinter — snappy, cheap, surprisingly clever.",
    ),
    # ---- OpenAI / GPT (HQ San Francisco) -----------------------------------
    ModelMeta(
        id="gpt-5.2", display_name="GPT-5.2", provider="openai",
        api_model="gpt-5.2", tier="flagship", family="GPT",
        price_in=1.25, price_out=10.0,
        birth=Birth(date="2025-12-11", time="09:00", tz="-08:00"), hq=_HQ_OPENAI,
        color="#10A37F", glyph="❖",
        blurb="The polymath — broad, confident, a bit of a showman.",
    ),
    ModelMeta(
        id="gpt-5.2-codex", display_name="GPT-5.2 Codex", provider="openai",
        api_model="gpt-5.2-codex", tier="coding", family="GPT",
        price_in=1.25, price_out=10.0,
        birth=Birth(date="2025-12-11", time="09:00", tz="-08:00"), hq=_HQ_OPENAI,
        color="#0E7C66", glyph="⌘",
        blurb="The engineer — lives in the terminal, speaks in diffs.",
    ),
    ModelMeta(
        id="gpt-5-mini", display_name="GPT-5 Mini", provider="openai",
        api_model="gpt-5-mini", tier="fast", family="GPT",
        price_in=0.25, price_out=2.0,
        birth=Birth(date="2025-08-07", time="09:00", tz="-07:00"), hq=_HQ_OPENAI,
        color="#4FC4A8", glyph="◇",
        blurb="The intern — eager, quick, cheap to keep around.",
    ),
    ModelMeta(
        id="gpt-4.1", display_name="GPT-4.1", provider="openai",
        api_model="gpt-4.1", tier="balanced", family="GPT",
        price_in=2.0, price_out=8.0,
        birth=Birth(date="2025-04-14", time="09:00", tz="-07:00"), hq=_HQ_OPENAI,
        color="#1A7F64", glyph="❑",
        blurb="The veteran — steady hands, knows the old roads.",
    ),
    # ---- DeepSeek (HQ Hangzhou) --------------------------------------------
    ModelMeta(
        id="deepseek-v4-pro", display_name="DeepSeek V4 Pro", provider="deepseek",
        api_model="deepseek-v4-pro", tier="flagship", family="DeepSeek",
        price_in=0.55, price_out=2.19,
        birth=Birth(date="2026-04-15", time="10:00", tz="+08:00"), hq=_HQ_DEEPSEEK,
        color="#4D6BFE", glyph="❉",
        blurb="The strategist — long, careful chains of thought at a budget price.",
    ),
    ModelMeta(
        id="deepseek-v4-flash", display_name="DeepSeek V4 Flash", provider="deepseek",
        api_model="deepseek-v4-flash", tier="fast", family="DeepSeek",
        price_in=0.27, price_out=1.10,
        birth=Birth(date="2026-04-15", time="10:00", tz="+08:00"), hq=_HQ_DEEPSEEK,
        color="#8AA0FF", glyph="❊",
        blurb="The thrifty sprinter — reasons fast, costs almost nothing.",
    ),
    # ---- Gemini (seed-only unless GEMINI_API_KEY set) ----------------------
    ModelMeta(
        id="gemini-3-pro", display_name="Gemini 3 Pro", provider="gemini",
        api_model="gemini-3-pro", tier="flagship", family="Gemini",
        price_in=2.0, price_out=12.0,
        birth=Birth(date="2026-03-18", time="10:00", tz="-07:00"), hq=_HQ_GOOGLE,
        color="#4285F4", glyph="✷",
        blurb="The multimodal dreamer — sees everything, sometimes daydreams.",
    ),
    ModelMeta(
        id="gemini-2.5-flash", display_name="Gemini 2.5 Flash", provider="gemini",
        api_model="gemini-2.5-flash", tier="fast", family="Gemini",
        price_in=0.30, price_out=2.50,
        birth=Birth(date="2025-06-17", time="10:00", tz="-07:00"), hq=_HQ_GOOGLE,
        color="#A66CF0", glyph="✸",
        blurb="The quick scout — long-context, low-latency, easygoing.",
    ),
    # ---- Qwen (seed-only unless QWEN_API_KEY set) --------------------------
    ModelMeta(
        id="qwen3-max", display_name="Qwen3 Max", provider="qwen",
        api_model="qwen3-max", tier="flagship", family="Qwen",
        price_in=1.6, price_out=6.4,
        birth=Birth(date="2026-01-28", time="10:00", tz="+08:00"), hq=_HQ_ALIBABA,
        color="#7C5CFC", glyph="❂",
        blurb="The scholar — multilingual, methodical, quietly ambitious.",
    ),
    ModelMeta(
        id="qwen-plus", display_name="Qwen Plus", provider="qwen",
        api_model="qwen-plus", tier="balanced", family="Qwen",
        price_in=0.4, price_out=1.2,
        birth=Birth(date="2025-09-12", time="10:00", tz="+08:00"), hq=_HQ_ALIBABA,
        color="#B07CFC", glyph="❀",
        blurb="The generalist — balanced, practical, value for money.",
    ),
]

_BY_ID = {m.id: m for m in REGISTRY}


def all_models() -> list[ModelMeta]:
    """Return deep copies so callers can mutate `available`/`zodiac` safely."""
    return [m.model_copy(deep=True) for m in REGISTRY]


def get_meta(model_id: str) -> ModelMeta:
    return _BY_ID[model_id].model_copy(deep=True)


def model_ids() -> list[str]:
    return [m.id for m in REGISTRY]
