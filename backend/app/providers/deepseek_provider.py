"""DeepSeek adapter (OpenAI-compatible).

v4 models reason and return `reasoning_content` alongside `content`; we keep only
`content` and budget generously so reasoning doesn't starve the answer.
"""
from __future__ import annotations

from ..schemas import ChatResult, ModelMeta
from .base import Provider


class DeepSeekProvider(Provider):
    name = "deepseek"

    async def _request(self, client, meta: ModelMeta, system, user, max_tokens, temperature):
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": user})

        resp = await client.post(
            f"{self.base_url}/chat/completions",
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={
                "model": meta.api_model,
                "messages": messages,
                # v4 are reasoners: pad the budget so the final answer survives.
                "max_tokens": max(max_tokens, 1024) + 2048,
                "temperature": temperature,
            },
        )
        resp.raise_for_status()
        data = resp.json()
        choices = data.get("choices") or []
        if not choices:
            return ChatResult(ok=False, error="deepseek: no choices in response")
        choice = choices[0]
        text = (choice.get("message", {}).get("content") or "").strip()
        usage = data.get("usage", {})
        details = usage.get("completion_tokens_details", {}) or {}
        return ChatResult(
            text=text,
            prompt_tokens=usage.get("prompt_tokens", 0),
            completion_tokens=usage.get("completion_tokens", 0),
            reasoning_tokens=details.get("reasoning_tokens", 0),
            raw_finish=choice.get("finish_reason"),
            ok=bool(text),
            error=None if text else "empty completion",
        )
