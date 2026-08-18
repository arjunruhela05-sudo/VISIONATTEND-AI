"""Analytics tools wrapping ai_analytics for AI agents."""

from __future__ import annotations

import json

import pandas as pd


def get_attendance_overview() -> dict:
    from ai_analytics import (
        forecast_next_week_attendance,
        generate_ai_insights,
        get_daily_attendance_trend,
        get_department_stats,
        get_student_attendance_stats,
        predict_at_risk_students,
    )

    stats = get_student_attendance_stats()
    at_risk = predict_at_risk_students()
    forecast = forecast_next_week_attendance()
    trend = get_daily_attendance_trend(days=7)
    dept = get_department_stats()
    insights = generate_ai_insights()

    return {
        "total_students": len(stats),
        "avg_attendance": round(stats["attendance_pct"].mean(), 1) if not stats.empty else 0,
        "at_risk_count": len(at_risk),
        "forecast": forecast,
        "insights": insights,
        "trend_days": len(trend),
        "departments": dept.to_dict("records") if not dept.empty else [],
        "at_risk_students": at_risk.head(10).to_dict("records") if not at_risk.empty else [],
    }


def get_student_context(student_id: int) -> dict:
    from ai_analytics import get_student_attendance_stats, get_student_personal_insights

    stats = get_student_attendance_stats()
    row = stats[stats["student_id"] == student_id]
    if row.empty:
        return {}
    student = row.iloc[0].to_dict()
    student["insights"] = get_student_personal_insights(student_id)
    return student


def overview_to_text(data: dict) -> str:
    return json.dumps(data, indent=2, default=str)
