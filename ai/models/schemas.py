"""Structured AI response models."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class InsightCard:
    title: str
    message: str
    severity: str = "info"


@dataclass
class QueryResult:
    question: str
    sql: str = ""
    row_count: int = 0
    summary: str = ""
    source: str = "builtin"


@dataclass
class AssistantResponse:
    content: str
    provider: str = ""
    model: str = ""
    tools_used: list[str] = field(default_factory=list)
