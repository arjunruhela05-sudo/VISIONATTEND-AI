"""Abstract AI provider interface."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Generator, Iterable


@dataclass
class AIMessage:
    role: str
    content: str


@dataclass
class AIResponse:
    content: str
    model: str = ""
    provider: str = ""
    usage: dict[str, Any] = field(default_factory=dict)


class BaseAIProvider(ABC):
    name: str = "base"

    def __init__(self, api_key: str, model: str, temperature: float = 0.3, max_tokens: int = 2048):
        self.api_key = api_key
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens

    @abstractmethod
    def complete(
        self,
        messages: Iterable[AIMessage],
        system_prompt: str | None = None,
    ) -> AIResponse:
        raise NotImplementedError

    def stream(
        self,
        messages: Iterable[AIMessage],
        system_prompt: str | None = None,
    ) -> Generator[str, None, None]:
        response = self.complete(messages, system_prompt)
        yield response.content
