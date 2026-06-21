"""OpenAI chat-completions adapter.

Quirks (verified 2026-06-21):
- gpt-5* / o* are reasoning models: use `max_completion_tokens`, OMIT temperature
  (only the default is accepted), and reasoning tokens count against the limit, so
  we pad the budget generously.
- gpt-4* / gpt-3.5*: classic `max_tokens` + temperature.
"""
from __future__ import annotations


from ..schemas import ChatResult, ModelMeta
from .base import Provider


def _is_reasoning(api_model: str) -> bool:
    m = api_model.lower()
    return m.startswith("gpt-5") or m.startswith("o1") or m.startswith("o3") or m.startswith("o4")


def _is_responses_only(api_model: str) -> bool:
    # Codex models are served via the Responses API, not chat/completions.
    return "codex" in api_model.lower()


class OpenAIProvider(Provider):
    name = "openai"

    async def _request(self, client, meta: ModelMeta, system, user, max_tokens, temperature):
        if _is_responses_only(meta.api_model):
            return await self._responses(client, meta, system, user, max_tokens)
        return await self._chat(client, meta, system, user, max_tokens, temperature)

    async def _responses(self, client, meta: ModelMeta, system, user, max_tokens):
        body: dict = {
            "model": meta.api_model,
            "input": user,
            "max_output_tokens": max(max_tokens, 1024) + 2048,
        }
        if system:
            body["instructions"] = system
        resp = await client.post(
            f"{self.base_url}/responses",
            headers={"Authorization": f"Bearer {self.api_key}"},
            json=body,
        )
        resp.raise_for_status()
        data = resp.json()
        text = ""
        for item in data.get("output", []) or []:
            for c in item.get("content", []) or []:
                if c.get("type") == "output_text":
                    text += c.get("text", "")
        text = (text or data.get("output_text") or "").strip()
        usage = data.get("usage", {})
        details = usage.get("output_tokens_details", {}) or {}
        return ChatResult(
            text=text,
            prompt_tokens=usage.get("input_tokens", 0),
            completion_tokens=usage.get("output_tokens", 0),
            reasoning_tokens=details.get("reasoning_tokens", 0),
            raw_finish=data.get("status"),
            ok=bool(text),
            error=None if text else "empty completion",
        )

    async def _chat(self, client, meta: ModelMeta, system, user, max_tokens, temperature):
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": user})

        body: dict = {"model": meta.api_model, "messages": messages}
        if _is_reasoning(meta.api_model):
            # reasoning tokens eat the budget; give plenty of headroom.
            body["max_completion_tokens"] = max(max_tokens, 1024) + 2048
        else:
            body["max_tokens"] = max_tokens
            body["temperature"] = temperature

        resp = await client.post(
            f"{self.base_url}/chat/completions",
            headers={"Authorization": f"Bearer {self.api_key}"},
            json=body,
        )
        resp.raise_for_status()
        data = resp.json()
        choices = data.get("choices") or []
        if not choices:
            return ChatResult(ok=False, error="openai: no choices in response")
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
