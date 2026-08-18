"""Backward-compatible chatbot entry point."""

from __future__ import annotations

from ai.memory.conversation import get_session_memory
from ai.services.assistant import AssistantService


def ask_ai(question: str, role: str = "manager", student_id: int | None = None) -> str:
    service = AssistantService(role=role, student_id=student_id)
    memory = get_session_memory()
    response = service.ask(question, memory)
    memory.add("user", question)
    memory.add("assistant", response)
    return response


def ask_ai_stream(question: str, role: str = "manager", student_id: int | None = None):
    service = AssistantService(role=role, student_id=student_id)
    memory = get_session_memory()
    memory.add("user", question)
    full = ""
    for chunk in service.ask_stream(question, memory):
        full += chunk
        yield chunk
    memory.add("assistant", full)
