"""Google Gemini provider."""

from __future__ import annotations

from typing import Iterable

from ai.providers.base import AIMessage, AIResponse, BaseAIProvider


class GeminiProvider(BaseAIProvider):
    name = "gemini"

    def complete(
        self,
        messages: Iterable[AIMessage],
        system_prompt: str | None = None,
    ) -> AIResponse:
        import google.generativeai as genai

        genai.configure(api_key=self.api_key)
        model = genai.GenerativeModel(
            model_name=self.model,
            system_instruction=system_prompt or "",
        )

        history = []
        last_user = ""
        for msg in messages:
            if msg.role == "user":
                last_user = msg.content
            elif msg.role == "assistant":
                history.append({"role": "model", "parts": [msg.content]})

        chat = model.start_chat(history=history)
        result = chat.send_message(
            last_user,
            generation_config={
                "temperature": self.temperature,
                "max_output_tokens": self.max_tokens,
            },
        )
        text = result.text or ""
        return AIResponse(content=text, model=self.model, provider=self.name)

    def stream(self, messages, system_prompt=None):
        import google.generativeai as genai

        genai.configure(api_key=self.api_key)
        model = genai.GenerativeModel(
            model_name=self.model,
            system_instruction=system_prompt or "",
        )

        history = []
        last_user = ""
        for msg in messages:
            if msg.role == "user":
                last_user = msg.content
            elif msg.role == "assistant":
                history.append({"role": "model", "parts": [msg.content]})

        chat = model.start_chat(history=history)
        response = chat.send_message(
            last_user,
            generation_config={
                "temperature": self.temperature,
                "max_output_tokens": self.max_tokens,
            },
            stream=True,
        )
        for chunk in response:
            if chunk.text:
                yield chunk.text
