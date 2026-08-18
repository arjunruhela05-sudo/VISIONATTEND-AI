"""
AI-powered attendance analytics for VisionAttend AI.

Uses statistical trend analysis and scikit-learn clustering to identify
at-risk students, forecast attendance, and generate actionable insights.
"""

from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

try:
    from sklearn.cluster import KMeans

    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False


DB_PATH = "attendance.db"
ATTENDANCE_THRESHOLD = 75.0
LATE_CUTOFF_HOUR = 9
LATE_CUTOFF_MINUTE = 30


def _connect():
    return sqlite3.connect(DB_PATH)


def _parse_date(date_str: str) -> datetime | None:
    for fmt in ("%d-%m-%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    return None


def get_attendance_dataframe() -> pd.DataFrame:
    conn = _connect()
    df = pd.read_sql_query(
        """
        SELECT
            s.id AS student_id,
            s.name,
            s.roll_no,
            s.department,
            s.semester,
            a.date,
            a.time,
            a.status,
            a.marked_by
        FROM attendance a
        JOIN students s ON s.id = a.student_id
        ORDER BY a.date, a.time
        """,
        conn,
    )
    conn.close()

    if df.empty:
        return df

    df["parsed_date"] = df["date"].apply(_parse_date)
    df = df.dropna(subset=["parsed_date"])
    return df


def get_daily_attendance_trend(days: int = 14) -> pd.DataFrame:
    conn = _connect()
    rows = conn.execute(
        """
        SELECT date, COUNT(DISTINCT student_id) AS present_count
        FROM attendance
        GROUP BY date
        ORDER BY date
        """
    ).fetchall()
    total_students = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
    conn.close()

    if not rows:
        return pd.DataFrame(columns=["date", "present_count", "attendance_pct"])

    records = []
    for date_str, present in rows:
        parsed = _parse_date(date_str)
        if parsed is None:
            continue
        pct = round((present / total_students) * 100, 1) if total_students else 0
        records.append(
            {"date": parsed, "present_count": present, "attendance_pct": pct}
        )

    trend = pd.DataFrame(records).sort_values("date")
    cutoff = datetime.now() - timedelta(days=days)
    return trend[trend["date"] >= cutoff].reset_index(drop=True)


def get_department_stats() -> pd.DataFrame:
    conn = _connect()
    df = pd.read_sql_query(
        """
        SELECT
            s.department,
            COUNT(DISTINCT s.id) AS total_students,
            COUNT(a.id) AS total_present_records
        FROM students s
        LEFT JOIN attendance a ON a.student_id = s.id
        GROUP BY s.department
        """,
        conn,
    )
    conn.close()

    if df.empty:
        return df

    session_days = get_total_session_days()
    if session_days > 0:
        df["avg_attendance_pct"] = (
            (df["total_present_records"] / (df["total_students"] * session_days)) * 100
        ).round(1)
    else:
        df["avg_attendance_pct"] = 0.0

    return df.sort_values("avg_attendance_pct")


def get_total_session_days() -> int:
    conn = _connect()
    count = conn.execute("SELECT COUNT(DISTINCT date) FROM attendance").fetchone()[0]
    conn.close()
    return count or 0


def get_student_attendance_stats() -> pd.DataFrame:
    conn = _connect()
    students = pd.read_sql_query(
        "SELECT id, name, roll_no, department, semester FROM students",
        conn,
    )
    attendance = pd.read_sql_query(
        """
        SELECT student_id, date, status
        FROM attendance
        """,
        conn,
    )
    conn.close()

    if students.empty:
        return pd.DataFrame()

    total_days = get_total_session_days()
    stats = []

    for _, student in students.iterrows():
        sid = student["id"]
        records = attendance[attendance["student_id"] == sid]
        present = len(records[records["status"].isin(["Present", "Late"])])
        late = len(records[records["status"] == "Late"])
        pct = round((present / total_days) * 100, 1) if total_days else 0.0

        recent_pct = _recent_attendance_rate(sid, days=7)

        stats.append(
            {
                "student_id": sid,
                "name": student["name"],
                "roll_no": student["roll_no"],
                "department": student["department"],
                "semester": student["semester"],
                "present_days": present,
                "late_days": late,
                "attendance_pct": pct,
                "recent_7day_pct": recent_pct,
            }
        )

    return pd.DataFrame(stats)


def _recent_attendance_rate(student_id: int, days: int = 7) -> float:
    df = get_attendance_dataframe()
    if df.empty:
        return 0.0

    cutoff = datetime.now() - timedelta(days=days)
    recent_dates = df[df["parsed_date"] >= cutoff]["parsed_date"].dt.date.unique()
    if len(recent_dates) == 0:
        return 0.0

    student_days = df[
        (df["student_id"] == student_id)
        & (df["parsed_date"] >= cutoff)
        & (df["status"].isin(["Present", "Late"]))
    ]["parsed_date"].dt.date.nunique()

    return round((student_days / len(recent_dates)) * 100, 1)


def predict_at_risk_students(threshold: float = ATTENDANCE_THRESHOLD) -> pd.DataFrame:
    stats = get_student_attendance_stats()
    if stats.empty:
        return stats

    at_risk = stats[
        (stats["attendance_pct"] < threshold)
        | (stats["recent_7day_pct"] < threshold - 10)
    ].copy()

    if at_risk.empty:
        return at_risk

    at_risk["risk_score"] = (
        (100 - at_risk["attendance_pct"]) * 0.6
        + (100 - at_risk["recent_7day_pct"]) * 0.4
    ).round(1)

    at_risk["risk_level"] = at_risk["risk_score"].apply(_risk_label)
    return at_risk.sort_values("risk_score", ascending=False)


def _risk_label(score: float) -> str:
    if score >= 50:
        return "High"
    if score >= 30:
        return "Medium"
    return "Low"


def cluster_students_by_attendance(n_clusters: int = 3) -> pd.DataFrame | None:
    stats = get_student_attendance_stats()
    if stats.empty or len(stats) < n_clusters:
        return None

    features = stats[["attendance_pct", "recent_7day_pct", "late_days"]].values

    if SKLEARN_AVAILABLE:
        model = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        stats = stats.copy()
        stats["cluster"] = model.fit_predict(features)
        cluster_labels = {0: "Consistent", 1: "Irregular", 2: "At-Risk"}
        stats["cluster_label"] = stats["cluster"].map(
            lambda c: cluster_labels.get(c, f"Group {c + 1}")
        )
        return stats

    stats = stats.copy()
    stats["cluster_label"] = stats["attendance_pct"].apply(
        lambda p: "Consistent" if p >= 85 else ("Irregular" if p >= 60 else "At-Risk")
    )
    return stats


def forecast_next_week_attendance() -> dict:
    trend = get_daily_attendance_trend(days=30)
    if len(trend) < 3:
        return {
            "forecast_pct": None,
            "trend_direction": "insufficient_data",
            "confidence": 0,
        }

    values = trend["attendance_pct"].values
    x = np.arange(len(values))
    slope, intercept = np.polyfit(x, values, 1)
    next_value = float(np.clip(slope * len(values) + intercept, 0, 100))

    if slope > 0.5:
        direction = "improving"
    elif slope < -0.5:
        direction = "declining"
    else:
        direction = "stable"

    variance = float(np.std(values))
    confidence = max(0, min(100, round(100 - variance * 2)))

    return {
        "forecast_pct": round(next_value, 1),
        "trend_direction": direction,
        "confidence": confidence,
        "slope": round(float(slope), 2),
    }


def generate_ai_insights() -> list[dict]:
    insights = []
    stats = get_student_attendance_stats()
    at_risk = predict_at_risk_students()
    forecast = forecast_next_week_attendance()
    dept_stats = get_department_stats()
    trend = get_daily_attendance_trend(days=7)

    total = len(stats)
    if total == 0:
        return [
            {
                "type": "info",
                "title": "No Data Yet",
                "message": "Add students and mark attendance to enable AI analytics.",
            }
        ]

    avg_pct = round(stats["attendance_pct"].mean(), 1)
    insights.append(
        {
            "type": "success" if avg_pct >= 75 else ("warning" if avg_pct >= 50 else "error"),
            "title": "Overall Attendance Health",
            "message": (
                f"Average attendance across {total} students is {avg_pct}%. "
                f"{'Performance is on track.' if avg_pct >= 75 else 'Intervention may be needed.'}"
            ),
        }
    )

    if not at_risk.empty:
        high_risk = at_risk[at_risk["risk_level"] == "High"]
        names = ", ".join(high_risk["name"].head(3).tolist())
        insights.append(
            {
                "type": "error" if len(high_risk) > 0 else "warning",
                "title": "At-Risk Students Detected",
                "message": (
                    f"{len(at_risk)} student(s) flagged by AI risk model. "
                    f"{'High priority: ' + names if names else 'Monitor weekly trends.'}"
                ),
            }
        )

    if forecast["forecast_pct"] is not None:
        insights.append(
            {
                "type": "info",
                "title": "7-Day Attendance Forecast",
                "message": (
                    f"Predicted attendance: {forecast['forecast_pct']}% "
                    f"({forecast['trend_direction']}, confidence {forecast['confidence']}%)."
                ),
            }
        )

    if not dept_stats.empty:
        worst = dept_stats.iloc[0]
        best = dept_stats.iloc[-1]
        if worst["department"] != best["department"]:
            insights.append(
                {
                    "type": "warning",
                    "title": "Department Analysis",
                    "message": (
                        f"Lowest: {worst['department']} ({worst['avg_attendance_pct']}%). "
                        f"Highest: {best['department']} ({best['avg_attendance_pct']}%)."
                    ),
                }
            )

    if len(trend) >= 2:
        change = trend["attendance_pct"].iloc[-1] - trend["attendance_pct"].iloc[0]
        insights.append(
            {
                "type": "success" if change >= 0 else "warning",
                "title": "Weekly Trend",
                "message": (
                    f"Attendance {'increased' if change >= 0 else 'decreased'} by "
                    f"{abs(round(change, 1))}% over the last {len(trend)} recorded days."
                ),
            }
        )

    return insights


def get_student_personal_insights(student_id: int) -> list[dict]:
    stats = get_student_attendance_stats()
    row = stats[stats["student_id"] == student_id]
    if row.empty:
        return [
            {
                "type": "info",
                "title": "Profile Not Found",
                "message": "Contact your manager to link your student record.",
            }
        ]

    student = row.iloc[0]
    insights = []
    pct = student["attendance_pct"]
    recent = student["recent_7day_pct"]

    if pct >= 75:
        insights.append(
            {
                "type": "success",
                "title": "Great Consistency",
                "message": f"Your attendance is {pct}%. Keep up the excellent work!",
            }
        )
    elif pct >= 50:
        insights.append(
            {
                "type": "warning",
                "title": "Room for Improvement",
                "message": (
                    f"Your attendance is {pct}%. Aim for 75%+ before exams. "
                    f"Recent 7-day rate: {recent}%."
                ),
            }
        )
    else:
        insights.append(
            {
                "type": "error",
                "title": "Critical — Action Required",
                "message": (
                    f"Attendance at {pct}% is below minimum requirements. "
                    "Attend regularly to avoid academic penalties."
                ),
            }
        )

    if recent < pct - 10:
        insights.append(
            {
                "type": "warning",
                "title": "Declining Trend Detected",
                "message": (
                    f"Your recent 7-day attendance ({recent}%) is lower than your overall "
                    f"({pct}%). Try to rebuild consistency this week."
                ),
            }
        )
    elif recent > pct + 5:
        insights.append(
            {
                "type": "success",
                "title": "Positive Momentum",
                "message": "Your recent attendance is improving. Keep the streak going!",
            }
        )

    if student["late_days"] > 0:
        insights.append(
            {
                "type": "info",
                "title": "Punctuality Tip",
                "message": (
                    f"You have {int(student['late_days'])} late mark(s). "
                    "Arriving on time improves your attendance profile."
                ),
            }
        )

    return insights


def is_late_arrival(now: datetime | None = None) -> bool:
    now = now or datetime.now()
    cutoff = now.replace(
        hour=LATE_CUTOFF_HOUR,
        minute=LATE_CUTOFF_MINUTE,
        second=0,
        microsecond=0,
    )
    return now > cutoff
