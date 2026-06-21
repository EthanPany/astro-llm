"""Anthropic Messages API adapter."""
from __future__ import annotations

from ..schemas import ChatResult, ModelMeta
from .base import Provider


class AnthropicProvider(Provider):
    name = "anthropic"

    async def _request(self, client, meta: ModelMeta, system, user, max_tokens, temperature):
        body: dict = {
            "model": meta.api_model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": [{"role": "user", "content": user}],
        }
        if system:
            body["system"] = system
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        }

        resp = await client.post(f"{self.base_url}/messages", headers=headers, json=body)
        # newer models (e.g. Opus 4.8) deprecate `temperature` — retry without it
        if resp.status_code == 400 and "temperature" in resp.text.lower():
            body.pop("temperature", None)
            resp = await client.post(f"{self.base_url}/messages", headers=headers, json=body)
        resp.raise_for_status()
        data = resp.json()
        parts = [b.get("text", "") for b in data.get("content", []) if b.get("type") == "text"]
        text = "".join(parts).strip()
        usage = data.get("usage", {})
        return ChatResult(
            text=text,
            prompt_tokens=usage.get("input_tokens", 0),
            completion_tokens=usage.get("output_tokens", 0),
            raw_finish=data.get("stop_reason"),
            ok=bool(text),
            error=None if text else "empty completion",
        )
