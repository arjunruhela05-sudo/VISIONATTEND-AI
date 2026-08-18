"""Insight and report services."""

from __future__ import annotations

from ai.chains.insight_chain import (
    generate_daily_summary,
    generate_parent_summary,
    generate_report,
    generate_risk_analysis,
    generate_student_coaching,
)


class InsightService:
    @staticmethod
    def daily_summary() -> str:
        return generate_daily_summary()

    @staticmethod
    def risk_analysis() -> str:
        return generate_risk_analysis()

    @staticmethod
    def student_coaching(student_id: int) -> str:
        return generate_student_coaching(student_id)

    @staticmethod
    def parent_summary(student_id: int) -> str:
        return generate_parent_summary(student_id)

    @staticmethod
    def full_report() -> str:
        return generate_report()
