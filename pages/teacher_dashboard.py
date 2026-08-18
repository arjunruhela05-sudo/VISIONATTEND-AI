import streamlit as st
import pandas as pd

from components.ai_insight_panel import ai_action_buttons
from components.dashboard_layout import create_dashboard, close_dashboard
from components.metric_card import metric_row
from components.tables import show_table
from components.charts import line_chart, bar_chart
from components.dashboard_footer import dashboard_footer
from student_management import (
    get_students,
    get_total_students,
    get_present_today,
    get_absent_today,
    get_attendance,
)

from ai_analytics import (
    get_daily_attendance_trend,
    predict_at_risk_students,
    get_student_attendance_stats,
)

from streamlit_attendance import run_attendance

# -------------------------------------------------
# Authentication
# -------------------------------------------------

if "logged_in" not in st.session_state:
    st.error("Please login first.")
    st.stop()

if not st.session_state.logged_in:
    st.switch_page("app.py")

# -------------------------------------------------
# Dashboard Layout
# -------------------------------------------------

create_dashboard(
    title="Teacher Dashboard",
    subtitle="Manage attendance and monitor students",
    current_page="teacher_dashboard",
)

# -------------------------------------------------
# KPI Cards
# -------------------------------------------------

metric_row([
    ("👨‍🎓 Students", get_total_students()),
    ("✅ Present Today", get_present_today()),
    ("❌ Absent Today", get_absent_today())
])

st.divider()

# -------------------------------------------------
# Tabs
# -------------------------------------------------

tab_attendance, tab_history, tab_analytics = st.tabs(
    [
        "📸 Live Attendance",
        "📜 History",
        "🤖 AI Analytics",
    ]
)

# =====================================================
# LIVE ATTENDANCE TAB
# =====================================================

with tab_attendance:

    st.subheader("👨‍🎓 Registered Students")

    students = get_students()

    if students:

        df = pd.DataFrame(

            students,

            columns=[
                "ID",
                "Name",
                "Roll No",
                "Department",
                "Semester",
                "Email",
                "Face Registered",
            ],
        )

        pending = df[df["Face Registered"] == "No"]

        if not pending.empty:

            st.warning(
                f"{len(pending)} student(s) still need face registration."
            )

        show_table(df)

    else:

        st.info("No students have been added yet.")

    st.divider()

    st.subheader("🎥 Attendance Control")

    st.info(
        "Click the button below to launch the AI face recognition attendance system."
    )

    if st.button(
        "▶ Start AI Attendance",
        type="primary",
        use_container_width=True,
    ):
        st.session_state.start_attendance = True

    if st.session_state.get("start_attendance"):
        teacher_name = st.session_state.user[1]
        run_attendance(teacher_name)

# =====================================================
# HISTORY TAB
# =====================================================

with tab_history:

    st.subheader("📜 Attendance History")

    attendance = get_attendance()

    search = st.text_input(
        "🔍 Search by Roll Number or Student Name"
    )

    if attendance:

        attendance_df = pd.DataFrame(

            attendance,

            columns=[
                "Roll No",
                "Student Name",
                "Date",
                "Time",
                "Status",
                "Marked By",
            ],
        )

        if search:

            attendance_df = attendance_df[

                attendance_df["Roll No"]
                .astype(str)
                .str.contains(search, case=False)

                |

                attendance_df["Student Name"]
                .astype(str)
                .str.contains(search, case=False)

            ]

        st.write(
            f"**Total Records:** {len(attendance_df)}"
        )

        show_table(attendance_df)

        st.download_button(

            label="⬇ Download Attendance CSV",

            data=attendance_df.to_csv(index=False),

            file_name="attendance_report.csv",

            mime="text/csv",

            use_container_width=True,

        )

    else:

        st.info("No attendance records found.")

    st.divider()

    # --------------------------------------------

    st.subheader("📊 Attendance Statistics")

    total_records = len(attendance) if attendance else 0

    present_count = 0

    absent_count = 0

    if attendance:

        attendance_stats = pd.DataFrame(

            attendance,

            columns=[
                "Roll No",
                "Student Name",
                "Date",
                "Time",
                "Status",
                "Marked By",
            ],
        )

        present_count = len(

            attendance_stats[
                attendance_stats["Status"] == "Present"
            ]

        )

        absent_count = len(

            attendance_stats[
                attendance_stats["Status"] == "Absent"
            ]

        )

    metric_row([

        ("📄 Records", total_records),

        ("✅ Present", present_count),

        ("❌ Absent", absent_count),

    ])       

# =====================================================
# AI ANALYTICS TAB
# =====================================================

with tab_analytics:

    st.subheader("🤖 AI Faculty Assistant")
    ai_action_buttons(role="teacher")

    st.divider()

    st.subheader("📈 Daily Attendance Trend")

    trend = get_daily_attendance_trend(days=14)

    if not trend.empty:

        line_chart(
            trend,
            x="date",
            y="attendance_pct",
            title="Attendance Percentage (Last 14 Days)"
        )

    else:

        st.info("No attendance trend data available.")

    st.divider()

    # --------------------------------------------------

    st.subheader("👨‍🎓 Student Attendance Summary")

    stats = get_student_attendance_stats()

    if not stats.empty:

        show_table(

            stats[
                [
                    "name",
                    "roll_no",
                    "attendance_pct",
                    "recent_7day_pct",
                    "late_days",
                ]
            ].sort_values(
                by="attendance_pct",
                ascending=True,
            )

        )

    else:

        st.info("No attendance statistics available.")

    st.divider()

    # --------------------------------------------------

    st.subheader("⚠ Students Requiring Attention")

    at_risk = predict_at_risk_students()

    if not at_risk.empty:

        show_table(

            at_risk[
                [
                    "name",
                    "roll_no",
                    "attendance_pct",
                    "risk_level",
                ]
            ]

        )

        st.warning(
            f"{len(at_risk)} student(s) currently require attention."
        )

    else:

        st.success(
            "🎉 Great! No students are currently at risk."
        )

    st.divider()

    # --------------------------------------------------

    st.subheader("📋 Analytics Summary")

    total_students = get_total_students()

    present_today = get_present_today()

    absent_today = get_absent_today()

    attendance_rate = 0

    if total_students > 0:

        attendance_rate = round(
            (present_today / total_students) * 100,
            2,
        )

    metric_row([

        ("👨‍🎓 Students", total_students),

        ("📊 Attendance %", f"{attendance_rate}%"),

        ("⚠ At Risk", len(at_risk) if not at_risk.empty else 0),

    ])

# =====================================================
# FOOTER
# =====================================================

dashboard_footer()
close_dashboard()