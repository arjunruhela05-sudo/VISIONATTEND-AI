"""OpenRouter provider (OpenAI-compatible API)."""

from __future__ import annotations

from ai.providers.openai_provider import OpenAIProvider


class OpenRouterProvider(OpenAIProvider):
    name = "openrouter"

    def complete(self, messages, system_prompt=None):
        from openai import OpenAI

        client = OpenAI(
            api_key=self.api_key,
            base_url="https://openrouter.ai/api/v1",
        )
        payload = []
        if system_prompt:
            payload.append({"role": "system", "content": system_prompt})
        payload.extend({"role": m.role, "content": m.content} for m in messages)

        result = client.chat.completions.create(
            model=self.model,
            messages=payload,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
        )
        from ai.providers.base import AIResponse

        content = result.choices[0].message.content or ""
        return AIResponse(content=content, model=self.model, provider=self.name)
