"""AI insight generation chain."""

from __future__ import annotations

from ai.prompts.templates import (
    ATTENDANCE_SUMMARY_PROMPT,
    PARENT_SUMMARY_PROMPT,
    REPORT_PROMPT,
    RISK_ANALYSIS_PROMPT,
    STUDENT_ANALYSIS_PROMPT,
)
from ai.providers.base import AIMessage
from ai.providers.factory import get_provider
from ai.tools.analytics import get_attendance_overview, get_student_context, overview_to_text


def _run_prompt(template: str, data: str, fallback: str) -> str:
    try:
        provider = get_provider()
        response = provider.complete(
            [AIMessage(role="user", content=template.format(data=data))],
        )
        return response.content
    except Exception:
        return fallback


def generate_daily_summary() -> str:
    overview = get_attendance_overview()
    fallback = "\n".join(
        f"- **{i['title']}**: {i['message']}" for i in overview.get("insights", [])
    ) or "No attendance data available yet."
    return _run_prompt(ATTENDANCE_SUMMARY_PROMPT, overview_to_text(overview), fallback)


def generate_risk_analysis() -> str:
    overview = get_attendance_overview()
    at_risk = overview.get("at_risk_students", [])
    if not at_risk:
        return "No at-risk students detected. Attendance is healthy."
    return _run_prompt(RISK_ANALYSIS_PROMPT, overview_to_text(at_risk), overview_to_text(at_risk))


def generate_student_coaching(student_id: int) -> str:
    context = get_student_context(student_id)
    if not context:
        return "Student profile not found."
    fallback = "\n".join(
        f"- **{i['title']}**: {i['message']}" for i in context.get("insights", [])
    )
    return _run_prompt(STUDENT_ANALYSIS_PROMPT, overview_to_text(context), fallback)


def generate_parent_summary(student_id: int) -> str:
    context = get_student_context(student_id)
    if not context:
        return "Student profile not found."
    return _run_prompt(PARENT_SUMMARY_PROMPT, overview_to_text(context), overview_to_text(context))


def generate_report() -> str:
    overview = get_attendance_overview()
    return _run_prompt(REPORT_PROMPT, overview_to_text(overview), overview_to_text(overview))
