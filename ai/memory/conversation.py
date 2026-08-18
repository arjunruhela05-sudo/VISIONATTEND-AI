"""Conversation memory management."""

from __future__ import annotations

from dataclasses import dataclass, field

from ai.providers.base import AIMessage


@dataclass
class ConversationMemory:
    max_messages: int = 20
    messages: list[dict[str, str]] = field(default_factory=list)

    def add(self, role: str, content: str) -> None:
        self.messages.append({"role": role, "content": content})
        if len(self.messages) > self.max_messages:
            self.messages = self.messages[-self.max_messages :]

    def to_ai_messages(self) -> list[AIMessage]:
        return [AIMessage(role=m["role"], content=m["content"]) for m in self.messages]

    def clear(self) -> None:
        self.messages.clear()

    def get_history(self) -> list[dict[str, str]]:
        return list(self.messages)


def get_session_memory(session_key: str = "ai_memory") -> ConversationMemory:
    import streamlit as st

    if session_key not in st.session_state:
        st.session_state[session_key] = ConversationMemory()
    return st.session_state[session_key]
