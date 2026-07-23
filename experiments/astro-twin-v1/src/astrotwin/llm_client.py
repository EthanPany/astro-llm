"""Thin wrapper around the OpenAI Chat Completions API.

We deliberately keep this *thin*: one function (`call_stage`) that takes a
``StageConfig``, a system prompt, and a user message, and returns the raw
text. The rest of the package only ever talks to this function so swapping
providers later is one file's worth of work.

A small retry loop (2 attempts, exponential backoff) handles transient 5xx /
rate-limit errors without bringing in tenacity.
"""

from __future__ import annotations

import time
from dataclasses import dataclass

from openai import APIConnectionError, APIError, OpenAI, RateLimitError

from .config import StageConfig, load_env

_client: OpenAI | None = None


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI(api_key=load_env())
    return _client


@dataclass(frozen=True)
class LLMCall:
    """Captured prompt + response so the logger can record everything."""

    model: str
    temperature: float
    system: str
    user: str
    response: str


def call_stage(
    stage: StageConfig,
    system_prompt: str,
    user_content: str,
    max_retries: int = 2,
) -> LLMCall:
    """Run one chat completion. Returns the raw response text wrapped in
    ``LLMCall`` for logging.

    The ``response_format`` field on `StageConfig` is honored when set to
    "json_object" — that's how we make the final stage emit strict JSON.
    """
    client = _get_client()
    kwargs: dict = {
        "model": stage.model,
        "temperature": stage.temperature,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ],
    }
    if stage.response_format == "json_object":
        kwargs["response_format"] = {"type": "json_object"}

    last_err: Exception | None = None
    for attempt in range(max_retries + 1):
        try:
            resp = client.chat.completions.create(**kwargs)
            text = resp.choices[0].message.content or ""
            return LLMCall(
                model=stage.model,
                temperature=stage.temperature,
                system=system_prompt,
                user=user_content,
                response=text,
            )
        except (RateLimitError, APIConnectionError, APIError) as exc:
            last_err = exc
            if attempt == max_retries:
                break
            time.sleep(1.5 * (attempt + 1))
    assert last_err is not None  # for type-checkers
    raise last_err
