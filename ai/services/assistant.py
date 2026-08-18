"""Core AI assistant service with tool routing."""

from __future__ import annotations

from typing import Generator

from ai.chains.insight_chain import (
    generate_daily_summary,
    generate_report,
    generate_risk_analysis,
    generate_student_coaching,
)
from ai.chains.query_chain import run_query_chain, summarize_query_results
from ai.config.settings import get_settings
from ai.memory.conversation import ConversationMemory
from ai.prompts.templates import FACULTY_ASSISTANT_PROMPT, SYSTEM_PROMPT
from ai.providers.base import AIMessage
from ai.providers.factory import get_provider
from ai.tools.analytics import get_attendance_overview, overview_to_text
from ai.utils.sanitize import sanitize_user_input


class AssistantService:
    def __init__(self, role: str = "manager", student_id: int | None = None):
        self.role = role
        self.student_id = student_id
        self.settings = get_settings()

    def _detect_tool(self, question: str) -> str | None:
        q = question.lower()
        if any(k in q for k in ("below", "consecutive", "show students", "list students", "how many", "today attendance", "at risk", "at-risk", "who has been absent", "attendance below")):
            return "query"
        if "summary" in q and ("today" in q or "daily" in q or "attendance summary" in q):
            return "daily_summary"
        if "report" in q and "generate" in q:
            return "report"
        if "intervention" in q or "recommend" in q or "suggest students" in q:
            return "risk"
        if "predict" in q and "attendance" in q:
            return "forecast"
        if self.role == "student" and ("my attendance" in q or "how am i" in q or "my performance" in q):
            return "student_coaching"
        return None

    def _forecast_response(self) -> str:
        from ai_analytics import forecast_next_week_attendance

        forecast = forecast_next_week_attendance()
        if forecast.get("forecast_pct") is None:
            return "Not enough attendance data to generate a forecast yet."
        return (
            f"### Attendance Forecast\n\n"
            f"- **Predicted attendance:** {forecast['forecast_pct']}%\n"
            f"- **Trend:** {forecast['trend_direction']}\n"
            f"- **Confidence:** {forecast['confidence']}%\n"
        )

    def _build_context(self) -> str:
        overview = get_attendance_overview()
        ctx = f"User role: {self.role}\n\nOverview:\n{overview_to_text(overview)}"
        if self.student_id:
            from ai.tools.analytics import get_student_context

            student = get_student_context(self.student_id)
            ctx += f"\n\nStudent context:\n{overview_to_text(student)}"
        return ctx

    def ask(self, question: str, memory: ConversationMemory | None = None) -> str:
        question = sanitize_user_input(question)
        tool = self._detect_tool(question)

        if tool == "query":
            df, _ = run_query_chain(question)
            if df is not None and not df.empty:
                return summarize_query_results(question, df)
            if df is not None and df.empty:
                return "No matching records found for your query."

        if tool == "daily_summary":
            return generate_daily_summary()

        if tool == "report":
            return generate_report()

        if tool == "risk":
            return generate_risk_analysis()

        if tool == "forecast":
            return self._forecast_response()

        if tool == "student_coaching" and self.student_id:
            return generate_student_coaching(self.student_id)

        return self._general_response(question, memory)

    def ask_stream(
        self,
        question: str,
        memory: ConversationMemory | None = None,
    ) -> Generator[str, None, None]:
        response = self.ask(question, memory)
        chunk_size = 12
        for i in range(0, len(response), chunk_size):
            yield response[i : i + chunk_size]

    def _general_response(
        self,
        question: str,
        memory: ConversationMemory | None = None,
    ) -> str:
        ok, err = self.settings.validate()
        if not ok:
            return (
                f"⚠️ **AI Configuration Required**\n\n{err}\n\n"
                "Set `AI_PROVIDER=gemini` and `GOOGLE_API_KEY=your_key` in `.env`."
            )

        try:
            provider = get_provider()
            messages: list[AIMessage] = []
            if memory and memory.messages:
                messages = memory.to_ai_messages()
            messages.append(AIMessage(role="user", content=question))

            if len(messages) == 1:
                prompt = FACULTY_ASSISTANT_PROMPT.format(
                    context=self._build_context(),
                    question=question,
                )
                messages = [AIMessage(role="user", content=prompt)]

            response = provider.complete(messages, system_prompt=SYSTEM_PROMPT)
            return response.content
        except Exception as exc:
            return f"AI service error: {exc}"
