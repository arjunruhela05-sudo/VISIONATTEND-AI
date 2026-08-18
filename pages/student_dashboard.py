import streamlit as st
import pandas as pd
import sqlite3

from components.ai_insight_panel import ai_action_buttons
from components.dashboard_layout import create_dashboard, close_dashboard
from components.metric_card import metric_row
from components.tables import show_table
from components.charts import line_chart, bar_chart
from components.dashboard_footer import dashboard_footer

from ai_analytics import (
    get_student_personal_insights,
    get_daily_attendance_trend,
)

# --------------------------------------------------
# Authentication
# --------------------------------------------------

if "logged_in" not in st.session_state:
    st.stop()

if not st.session_state.logged_in:
    st.switch_page("app.py")

# --------------------------------------------------
# Dashboard Layout
# --------------------------------------------------

create_dashboard(
    title="Student Dashboard",
    subtitle="Track your attendance and AI insights",
    current_page="student_dashboard",
)

# --------------------------------------------------
# Load Student Data
# --------------------------------------------------

present = 0
absent = 0
attendance_percentage = 0
attendance_data = []

student_id = None
student_name = ""

with sqlite3.connect("attendance.db") as conn:

    cursor = conn.cursor()

    user = st.session_state.user

    student_email = user[2]

    cursor.execute(

        """
        SELECT id,name,roll_no
        FROM students
        WHERE email=?
        """,

        (student_email,)

    )

    student = cursor.fetchone()

    if student:

        student_id = student[0]
        student_name = student[1]

        cursor.execute(

            """
            SELECT
                date,
                time,
                status,
                marked_by

            FROM attendance

            WHERE student_id=?

            ORDER BY date DESC,time DESC
            """,

            (student_id,)

        )

        attendance_data = cursor.fetchall()

        present = len(attendance_data)

        cursor.execute(

            "SELECT COUNT(DISTINCT date) FROM attendance"

        )

        total_days = cursor.fetchone()[0] or 0

        absent = max(total_days - present, 0)

        if total_days > 0:

            attendance_percentage = round(

                (present / total_days) * 100,

                2,

            )

    else:

        st.warning(
            "Student record not found. Please contact the manager."
        )

# --------------------------------------------------
# KPI Cards
# --------------------------------------------------

metric_row([

    ("📊 Attendance", f"{attendance_percentage}%"),

    ("✅ Present", present),

    ("❌ Absent", absent),

])

st.divider()

# --------------------------------------------------
# Tabs
# --------------------------------------------------

tab_history, tab_ai = st.tabs(

    [

        "📋 My Attendance",

        "🤖 AI Insights",

    ]

)


# =====================================================
# MY ATTENDANCE TAB
# =====================================================

with tab_history:

    st.subheader("📋 Attendance History")

    if attendance_data:

        attendance_df = pd.DataFrame(

            attendance_data,

            columns=[
                "Date",
                "Time",
                "Status",
                "Marked By",
            ],

        )

        st.write(
            f"**Total Attendance Records:** {len(attendance_df)}"
        )

        show_table(attendance_df)

    else:

        st.info("No attendance records found.")

    st.divider()

    # --------------------------------------------------

    st.subheader("📊 Attendance Status")

    if attendance_data:

        status_counts = (

            attendance_df["Status"]

            .value_counts()

            .rename_axis("Status")

            .reset_index(name="Count")

        )

        st.bar_chart(
    status_counts,
    x="Status",
    y="Count",
    title="Attendance Status"
)

    else:

        st.info("No attendance data available for visualization.")

    st.divider()

    # --------------------------------------------------

    st.subheader("📈 Attendance Summary")

    total_days = present + absent

    metric_row([

        ("📅 Total Days", total_days),

        ("✅ Present", present),

        ("❌ Absent", absent),

    ])

    st.divider()

    # --------------------------------------------------

    st.subheader("🎯 Attendance Performance")

    if attendance_percentage >= 90:

        st.success(
            "Excellent attendance! Keep up the great work. 🎉"
        )

    elif attendance_percentage >= 75:

        st.info(
            "Good attendance. Try to maintain or improve it."
        )

    elif attendance_percentage >= 60:

        st.warning(
            "Your attendance is getting low. Attend classes regularly."
        )

    else:

        st.error(
            "Critical attendance level! Please improve immediately."
        )

# =====================================================
# AI INSIGHTS TAB
# =====================================================

with tab_ai:

    st.subheader("🤖 AI Personal Coach")
    if student_id:
        ai_action_buttons(role="student", student_id=student_id)

    st.divider()

    st.subheader("🤖 Personalized AI Insights")

    if student_id:

        insights = get_student_personal_insights(student_id)

        if insights:

            for insight in insights:

                if insight["type"] == "success":

                    st.success(
                        f"**{insight['title']}**\n\n{insight['message']}"
                    )

                elif insight["type"] == "warning":

                    st.warning(
                        f"**{insight['title']}**\n\n{insight['message']}"
                    )

                elif insight["type"] == "error":

                    st.error(
                        f"**{insight['title']}**\n\n{insight['message']}"
                    )

                else:

                    st.info(
                        f"**{insight['title']}**\n\n{insight['message']}"
                    )

        else:

            st.info("No AI insights are available yet.")

        st.divider()

        # --------------------------------------------------

        st.subheader("📈 Class Attendance Trend")

        st.caption(
            "Overall class attendance over the last 14 days."
        )

        trend = get_daily_attendance_trend(days=14)

        if not trend.empty:

            line_chart(
                trend,
                x="date",
                y="attendance_pct",
                title="Class Attendance Trend"
            )

        else:

            st.info(
                "Not enough attendance data available."
            )

        st.divider()

        # --------------------------------------------------

        st.subheader("📋 Your Attendance Summary")

        total_days = present + absent

        attendance_rate = attendance_percentage

        if attendance_rate >= 90:

            performance = "Excellent 🌟"

        elif attendance_rate >= 75:

            performance = "Good 👍"

        elif attendance_rate >= 60:

            performance = "Needs Improvement ⚠"

        else:

            performance = "Critical 🚨"

        metric_row([

            ("📅 Total Days", total_days),

            ("📊 Attendance", f"{attendance_rate}%"),

            ("🏆 Performance", performance),

        ])

    else:

        st.warning(
            "Student profile not found. Please contact the administrator."
        )

# =====================================================
# FOOTER
# =====================================================

dashboard_footer()
close_dashboard()