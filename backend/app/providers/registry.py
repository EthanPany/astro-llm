"""Maps model ids to provider instances and probes availability."""
from __future__ import annotations

import asyncio

from ..config import settings
from ..models_registry import get_meta, model_ids
from ..schemas import ModelMeta
from .anthropic_provider import AnthropicProvider
from .base import Provider
from .deepseek_provider import DeepSeekProvider
from .gemini_provider import GeminiProvider
from .openai_provider import OpenAIProvider
from .qwen_provider import QwenProvider

_PROVIDERS: dict[str, Provider] = {
    "anthropic": AnthropicProvider(),
    "openai": OpenAIProvider(),
    "deepseek": DeepSeekProvider(),
    "gemini": GeminiProvider(),
    "qwen": QwenProvider(),
}

_availability_cache: dict[str, bool] = {}


def get_provider(provider_name: str) -> Provider:
    return _PROVIDERS[provider_name]


def provider_configured(provider_name: str) -> bool:
    return _PROVIDERS[provider_name].configured


def configured_providers() -> dict[str, bool]:
    return {name: p.configured for name, p in _PROVIDERS.items()}


async def probe_model(model_id: str) -> bool:
    """One tiny call to confirm a model answers. Cached for the process lifetime."""
    if model_id in _availability_cache:
        return _availability_cache[model_id]
    meta: ModelMeta = get_meta(model_id)
    provider = _PROVIDERS[meta.provider]
    if not provider.configured:
        _availability_cache[model_id] = False
        return False
    # retry transient failures (rate-limit / overload) before declaring it dead
    ok = False
    for attempt in range(3):
        res = await provider.chat(meta, "", "Reply with the single word: PONG", max_tokens=64)
        if res.ok and "PONG" in res.text.upper():
            ok = True
            break
        await asyncio.sleep(1.5 * (attempt + 1))
    _availability_cache[model_id] = ok
    return ok


async def probe_availability() -> dict[str, bool]:
    """Probe every registered model (bounded concurrency)."""
    sem = asyncio.Semaphore(settings.max_concurrency)

    async def one(mid: str) -> tuple[str, bool]:
        async with sem:
            return mid, await probe_model(mid)

    results = await asyncio.gather(*(one(m) for m in model_ids()))
    return dict(results)
