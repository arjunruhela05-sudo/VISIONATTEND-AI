"""OpenAI provider."""

from __future__ import annotations

from typing import Iterable

from ai.providers.base import AIMessage, AIResponse, BaseAIProvider


class OpenAIProvider(BaseAIProvider):
    name = "openai"

    def complete(self, messages, system_prompt=None) -> AIResponse:
        from openai import OpenAI

        client = OpenAI(api_key=self.api_key)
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
        content = result.choices[0].message.content or ""
        return AIResponse(content=content, model=self.model, provider=self.name)

    def stream(self, messages, system_prompt=None):
        from openai import OpenAI

        client = OpenAI(api_key=self.api_key)
        payload = []
        if system_prompt:
            payload.append({"role": "system", "content": system_prompt})
        payload.extend({"role": m.role, "content": m.content} for m in messages)

        stream = client.chat.completions.create(
            model=self.model,
            messages=payload,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            stream=True,
        )
        for chunk in stream:
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta
