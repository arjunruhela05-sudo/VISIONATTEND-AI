"""Provider factory — swap providers via AI_PROVIDER env var."""

from __future__ import annotations

from ai.config.settings import AISettings, get_settings
from ai.providers.anthropic import AnthropicProvider
from ai.providers.base import BaseAIProvider
from ai.providers.gemini import GeminiProvider
from ai.providers.groq import GroqProvider
from ai.providers.openai_provider import OpenAIProvider
from ai.providers.openrouter import OpenRouterProvider

_PROVIDER_MAP = {
    "gemini": GeminiProvider,
    "openai": OpenAIProvider,
    "anthropic": AnthropicProvider,
    "groq": GroqProvider,
    "openrouter": OpenRouterProvider,
}


def get_provider(settings: AISettings | None = None) -> BaseAIProvider:
    cfg = settings or get_settings()
    cls = _PROVIDER_MAP.get(cfg.provider)
    if cls is None:
        raise ValueError(f"Unsupported AI provider: {cfg.provider}")

    api_key = cfg.api_key_for()
    if not api_key:
        raise ValueError(
            f"Missing API key for provider '{cfg.provider}'. "
            "Configure the appropriate key in .env"
        )

    return cls(
        api_key=api_key,
        model=cfg.resolved_model(),
        temperature=cfg.temperature,
        max_tokens=cfg.max_tokens,
    )
