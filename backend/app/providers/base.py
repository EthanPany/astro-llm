"""Provider protocol + shared helpers.

Every provider exposes one async method:

    async def chat(self, meta, system, user, *, max_tokens, temperature) -> ChatResult

`meta` is the ModelMeta (so the provider knows the exact api_model + pricing).
Cost is computed from the registry pricing. Errors never raise — they come back
as ChatResult(ok=False, error=...), so a single dead model can't break a run.
"""
from __future__ import annotations

import time
from typing import Optional

import httpx

from ..config import settings
from ..schemas import ChatResult, ModelMeta


def compute_cost(meta: ModelMeta, prompt_tokens: int, completion_tokens: int) -> float:
    return round(
        prompt_tokens / 1_000_000 * meta.price_in
        + completion_tokens / 1_000_000 * meta.price_out,
        6,
    )


class Provider:
    """Base class. Subclasses implement `_request`."""

    name: str = "base"

    def __init__(self) -> None:
        self.api_key = settings.key_for(self.name)
        self.base_url = settings.base_url_for(self.name).rstrip("/")

    @property
    def configured(self) -> bool:
        return bool(self.api_key)

    async def chat(
        self,
        meta: ModelMeta,
        system: str,
        user: str,
        *,
        max_tokens: int = 1024,
        temperature: float = 0.0,
    ) -> ChatResult:
        if not self.configured:
            return ChatResult(ok=False, error=f"{self.name}: no API key configured")
        start = time.perf_counter()
        try:
            async with httpx.AsyncClient(timeout=settings.request_timeout) as client:
                result = await self._request(
                    client, meta, system, user, max_tokens, temperature
                )
            result.latency_ms = int((time.perf_counter() - start) * 1000)
            result.cost_usd = compute_cost(
                meta, result.prompt_tokens, result.completion_tokens
            )
            return result
        except httpx.HTTPStatusError as exc:  # pragma: no cover - network
            body = exc.response.text[:300] if exc.response is not None else ""
            return ChatResult(
                ok=False,
                latency_ms=int((time.perf_counter() - start) * 1000),
                error=f"{self.name} HTTP {exc.response.status_code}: {body}",
            )
        except Exception as exc:  # pragma: no cover - network
            return ChatResult(
                ok=False,
                latency_ms=int((time.perf_counter() - start) * 1000),
                error=f"{self.name}: {type(exc).__name__}: {exc}",
            )

    async def _request(
        self,
        client: httpx.AsyncClient,
        meta: ModelMeta,
        system: str,
        user: str,
        max_tokens: int,
        temperature: float,
    ) -> ChatResult:  # pragma: no cover - abstract
        raise NotImplementedError


def _u(text: Optional[str]) -> str:
    return text or ""
