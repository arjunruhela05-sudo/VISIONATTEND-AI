"""Anthropic Claude provider."""

from __future__ import annotations

from typing import Iterable

from ai.providers.base import AIMessage, AIResponse, BaseAIProvider


class AnthropicProvider(BaseAIProvider):
    name = "anthropic"

    def complete(self, messages, system_prompt=None) -> AIResponse:
        from anthropic import Anthropic

        client = Anthropic(api_key=self.api_key)
        result = client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            temperature=self.temperature,
            system=system_prompt or "",
            messages=[{"role": m.role, "content": m.content} for m in messages],
        )
        text = "".join(block.text for block in result.content if hasattr(block, "text"))
        return AIResponse(content=text, model=self.model, provider=self.name)

    def stream(self, messages, system_prompt=None):
        from anthropic import Anthropic

        client = Anthropic(api_key=self.api_key)
        with client.messages.stream(
            model=self.model,
            max_tokens=self.max_tokens,
            temperature=self.temperature,
            system=system_prompt or "",
            messages=[{"role": m.role, "content": m.content} for m in messages],
        ) as stream:
            for text in stream.text_stream:
                yield text
