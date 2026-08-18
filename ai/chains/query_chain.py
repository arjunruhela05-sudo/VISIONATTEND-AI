"""Natural language to SQL query chain."""

from __future__ import annotations

import re

import pandas as pd

from ai.config.settings import get_settings
from ai.prompts.templates import DATABASE_SCHEMA, SQL_GENERATION_PROMPT
from ai.providers.base import AIMessage
from ai.providers.factory import get_provider
from ai.tools.database import dataframe_to_markdown, execute_safe_sql, is_safe_sql


def _builtin_query(question: str) -> pd.DataFrame | None:
    q = question.lower()

    if "below" in q and "%" in q:
        match = re.search(r"(\d+)\s*%", q)
        threshold = float(match.group(1)) if match else 75.0
        sql = f"""
        WITH session_days AS (
            SELECT COUNT(DISTINCT date) AS total_days FROM attendance
        ),
        student_stats AS (
            SELECT
                s.name,
                s.roll_no,
                s.department,
                COUNT(a.id) AS present_days,
                (SELECT total_days FROM session_days) AS total_days
            FROM students s
            LEFT JOIN attendance a
                ON a.student_id = s.id
                AND a.status IN ('Present', 'Late')
            GROUP BY s.id, s.name, s.roll_no, s.department
        )
        SELECT
            name,
            roll_no,
            department,
            present_days,
            total_days,
            ROUND(
                CASE WHEN total_days > 0
                THEN (present_days * 100.0 / total_days)
                ELSE 0 END, 1
            ) AS attendance_pct
        FROM student_stats
        WHERE total_days > 0
          AND (present_days * 100.0 / total_days) < {threshold}
        ORDER BY attendance_pct ASC
        """
        return execute_safe_sql(sql)

    if "consecutive" in q and ("absent" in q or "miss" in q):
        sql = """
        WITH dates AS (
            SELECT DISTINCT date FROM attendance ORDER BY date
        ),
        sessions AS (
            SELECT COUNT(*) AS n FROM dates
        ),
        student_presence AS (
            SELECT
                s.id,
                s.name,
                s.roll_no,
                a.date
            FROM students s
            LEFT JOIN attendance a
                ON a.student_id = s.id
                AND a.status IN ('Present', 'Late')
        ),
        streaks AS (
            SELECT
                s.id,
                s.name,
                s.roll_no,
                d.date,
                CASE WHEN sp.date IS NULL THEN 1 ELSE 0 END AS absent_flag
            FROM students s
            CROSS JOIN dates d
            LEFT JOIN student_presence sp
                ON sp.id = s.id AND sp.date = d.date
        )
        SELECT name, roll_no, COUNT(*) AS consecutive_absent_days
        FROM (
            SELECT name, roll_no, date, absent_flag,
                   SUM(CASE WHEN absent_flag = 0 THEN 1 ELSE 0 END)
                   OVER (PARTITION BY id ORDER BY date) AS grp
            FROM streaks
        )
        WHERE absent_flag = 1
        GROUP BY name, roll_no, grp
        HAVING consecutive_absent_days >= 3
        ORDER BY consecutive_absent_days DESC
        """
        return execute_safe_sql(sql)

    if "today" in q and ("attendance" in q or "present" in q):
        from datetime import datetime

        today = datetime.now().strftime("%d-%m-%Y")
        sql = """
        SELECT s.name, s.roll_no, a.status, a.time, a.marked_by
        FROM attendance a
        JOIN students s ON s.id = a.student_id
        WHERE a.date = ?
        ORDER BY a.time
        """
        from ai.tools.database import execute_query

        return execute_query(sql, (today,))

    if "total students" in q or "how many students" in q:
        return execute_safe_sql("SELECT COUNT(*) AS total_students FROM students")

    if "show students" in q or "list students" in q:
        return execute_safe_sql(
            "SELECT name, roll_no, department, semester, face_registered FROM students"
        )

    if "at risk" in q or "at-risk" in q:
        from ai_analytics import predict_at_risk_students

        df = predict_at_risk_students()
        return df if not df.empty else None

    return None


def generate_sql(question: str) -> str:
    settings = get_settings()
    prompt = SQL_GENERATION_PROMPT.format(schema=DATABASE_SCHEMA, question=question)

    try:
        provider = get_provider(settings)
        response = provider.complete([AIMessage(role="user", content=prompt)])
        sql = response.content.strip()
        sql = sql.replace("```sql", "").replace("```", "").strip()
        return sql.split(";")[0].strip()
    except Exception:
        return ""


def run_query_chain(question: str) -> tuple[pd.DataFrame | None, str]:
    df = _builtin_query(question)
    source = "builtin"

    if df is None:
        sql = generate_sql(question)
        if sql and is_safe_sql(sql):
            df = execute_safe_sql(sql)
            source = "llm_sql"

    if df is None:
        return None, source

    return df, source


def summarize_query_results(question: str, df: pd.DataFrame) -> str:
    table_md = dataframe_to_markdown(df)
    context = f"User question: {question}\n\nQuery results:\n{table_md}"

    try:
        provider = get_provider()
        response = provider.complete(
            [AIMessage(role="user", content=context)],
            system_prompt=(
                "Summarize the attendance query results clearly in markdown. "
                "Include the table and a brief analysis. Never invent data."
            ),
        )
        return response.content
    except Exception:
        return f"### Query Results\n\n{table_md}"
