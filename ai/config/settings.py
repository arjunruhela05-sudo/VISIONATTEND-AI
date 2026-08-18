"""Central AI configuration loaded from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()

SUPPORTED_PROVIDERS = ("gemini", "openai", "anthropic", "groq", "openrouter")

DEFAULT_MODELS: dict[str, str] = {
    "gemini": "gemini-2.0-flash",
    "openai": "gpt-4o-mini",
    "anthropic": "claude-3-5-haiku-20241022",
    "groq": "llama-3.3-70b-versatile",
    "openrouter": "google/gemini-2.0-flash-001",
}


@dataclass(frozen=True)
class AISettings:
    provider: str = field(default_factory=lambda: os.getenv("AI_PROVIDER", "gemini").lower())
    model: str = field(default_factory=lambda: os.getenv("AI_MODEL", ""))
    temperature: float = field(
        default_factory=lambda: float(os.getenv("AI_TEMPERATURE", "0.3"))
    )
    max_tokens: int = field(default_factory=lambda: int(os.getenv("AI_MAX_TOKENS", "2048")))
    google_api_key: str = field(default_factory=lambda: os.getenv("GOOGLE_API_KEY", ""))
    openai_api_key: str = field(default_factory=lambda: os.getenv("OPENAI_API_KEY", ""))
    anthropic_api_key: str = field(default_factory=lambda: os.getenv("ANTHROPIC_API_KEY", ""))
    groq_api_key: str = field(default_factory=lambda: os.getenv("GROQ_API_KEY", ""))
    openrouter_api_key: str = field(default_factory=lambda: os.getenv("OPENROUTER_API_KEY", ""))
    db_path: str = field(default_factory=lambda: os.getenv("DB_PATH", "attendance.db"))

    def resolved_model(self) -> str:
        if self.model:
            return self.model
        return DEFAULT_MODELS.get(self.provider, DEFAULT_MODELS["gemini"])

    def api_key_for(self, provider: str | None = None) -> str:
        p = (provider or self.provider).lower()
        mapping = {
            "gemini": self.google_api_key,
            "openai": self.openai_api_key,
            "anthropic": self.anthropic_api_key,
            "groq": self.groq_api_key,
            "openrouter": self.openrouter_api_key,
        }
        return mapping.get(p, "")

    def validate(self) -> tuple[bool, str]:
        if self.provider not in SUPPORTED_PROVIDERS:
            return False, f"Unsupported AI_PROVIDER '{self.provider}'."
        key = self.api_key_for()
        if not key:
            return False, (
                f"No API key configured for provider '{self.provider}'. "
                "Set the corresponding key in your .env file."
            )
        return True, ""


def get_settings() -> AISettings:
    return AISettings()
