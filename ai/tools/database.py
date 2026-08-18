"""Database query tools for AI agents."""

from __future__ import annotations

import sqlite3
from datetime import datetime

import pandas as pd

from ai.config.settings import get_settings

FORBIDDEN_SQL = (
    "INSERT",
    "UPDATE",
    "DELETE",
    "DROP",
    "ALTER",
    "CREATE",
    "REPLACE",
    "TRUNCATE",
    "ATTACH",
    "DETACH",
    "PRAGMA",
)


def is_safe_sql(sql: str) -> bool:
    normalized = " ".join((sql or "").strip().upper().split())
    if not normalized.startswith("SELECT"):
        return False
    for keyword in FORBIDDEN_SQL:
        if keyword in normalized:
            return False
    return True


def execute_query(query: str, params: tuple | None = None) -> pd.DataFrame:
    settings = get_settings()
    conn = sqlite3.connect(settings.db_path)
    try:
        if params:
            return pd.read_sql_query(query, conn, params=params)
        return pd.read_sql_query(query, conn)
    except Exception:
        return pd.DataFrame()
    finally:
        conn.close()


def execute_safe_sql(sql: str) -> pd.DataFrame | None:
    if not is_safe_sql(sql):
        return None
    return execute_query(sql)


def get_schema_context() -> str:
    return """
Table: students (id, name, roll_no, department, semester, email, face_registered)
Table: attendance (id, student_id, date, time, status, marked_by)
Table: users (id, name, email, password, role)
"""


def dataframe_to_markdown(df: pd.DataFrame, max_rows: int = 25) -> str:
    if df.empty:
        return "_No matching records found._"
    preview = df.head(max_rows)
    try:
        return preview.to_markdown(index=False)
    except Exception:
        return preview.to_string(index=False)
