"""Alibaba Qwen adapter via DashScope's OpenAI-compatible endpoint.

Active only when QWEN_API_KEY is set.
"""
from __future__ import annotations

from ..schemas import ChatResult, ModelMeta
from .base import Provider


class QwenProvider(Provider):
    name = "qwen"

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
                "max_tokens": max(max_tokens, 1024),
                "temperature": temperature,
            },
        )
        resp.raise_for_status()
        data = resp.json()
        choices = data.get("choices") or []
        if not choices:
            return ChatResult(ok=False, error="qwen: no choices in response")
        choice = choices[0]
        text = (choice.get("message", {}).get("content") or "").strip()
        usage = data.get("usage", {})
        return ChatResult(
            text=text,
            prompt_tokens=usage.get("prompt_tokens", 0),
            completion_tokens=usage.get("completion_tokens", 0),
            raw_finish=choice.get("finish_reason"),
            ok=bool(text),
            error=None if text else "empty completion",
        )
