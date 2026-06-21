"""Google Gemini adapter (generateContent). Active only when GEMINI_API_KEY is set."""
from __future__ import annotations

from ..schemas import ChatResult, ModelMeta
from .base import Provider


class GeminiProvider(Provider):
    name = "gemini"

    async def _request(self, client, meta: ModelMeta, system, user, max_tokens, temperature):
        body: dict = {
            "contents": [{"role": "user", "parts": [{"text": user}]}],
            "generationConfig": {
                "maxOutputTokens": max(max_tokens, 1024) + 1024,
                "temperature": temperature,
            },
        }
        if system:
            body["systemInstruction"] = {"parts": [{"text": system}]}

        resp = await client.post(
            f"{self.base_url}/models/{meta.api_model}:generateContent",
            params={"key": self.api_key},
            json=body,
        )
        resp.raise_for_status()
        data = resp.json()
        cand = (data.get("candidates") or [{}])[0]
        parts = (cand.get("content") or {}).get("parts") or []
        text = "".join(p.get("text", "") for p in parts).strip()
        usage = data.get("usageMetadata", {})
        return ChatResult(
            text=text,
            prompt_tokens=usage.get("promptTokenCount", 0),
            completion_tokens=usage.get("candidatesTokenCount", 0),
            reasoning_tokens=usage.get("thoughtsTokenCount", 0),
            raw_finish=cand.get("finishReason"),
            ok=bool(text),
            error=None if text else "empty completion",
        )
