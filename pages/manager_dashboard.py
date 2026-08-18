import streamlit as st
import pandas as pd

from components.ai_insight_panel import ai_action_buttons
from components.dashboard_layout import create_dashboard, close_dashboard
from components.metric_card import metric_row
from components.tables import show_table
from components.charts import line_chart, bar_chart
from components.dashboard_footer import dashboard_footer

from face_registration import register_face

from student_management import (
    add_student,
    get_students,
    update_face_status,
    get_total_students,
    get_present_today,
    get_absent_today,
)

from ai_analytics import (
    generate_ai_insights,
    get_daily_attendance_trend,
    get_department_stats,
    predict_at_risk_students,
    cluster_students_by_attendance,
    forecast_next_week_attendance,
)

# ------------------------------
# Authentication
# ------------------------------

if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.switch_page("app.py")

# ------------------------------
# Dashboard Layout
# ------------------------------

create_dashboard(
    title="Manager Dashboard",
    subtitle="Manage students, attendance and AI analytics",
    current_page="manager_dashboard",
)

# ------------------------------
# KPI Cards
# ------------------------------

metric_row([
    ("👨‍🎓 Students", get_total_students()),
    ("✅ Present Today", get_present_today()),
    ("❌ Absent Today", get_absent_today())
])

st.divider()

# ------------------------------
# Tabs
# ------------------------------

tab_overview, tab_students, tab_ai = st.tabs(
    [
        "📊 Overview",
        "👨‍🎓 Student Management",
        "🤖 AI Analytics",
    ]
)

# =====================================================
# OVERVIEW TAB
# =====================================================

with tab_overview:

    st.subheader("📈 Attendance Trend")

    trend = get_daily_attendance_trend(days=14)

    if not trend.empty:

        line_chart(
            trend,
            x="date",
            y="attendance_pct",
            title="Attendance Percentage (Last 14 Days)"
        )

    else:

        st.info("No attendance data available.")

    st.divider()

    # ----------------------------------------------

    st.subheader("🏫 Department-wise Attendance")

    dept_stats = get_department_stats()

    if not dept_stats.empty:

        bar_chart(
    dept_stats,
    x="department",
    y="avg_attendance_pct",
    title="Department-wise Attendance",
)

    else:

        st.info("No department statistics available.")

    st.divider()

    # ----------------------------------------------

    st.subheader("🔮 AI Attendance Forecast")

    forecast = forecast_next_week_attendance()

    if forecast["forecast_pct"] is not None:

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "Predicted Attendance",
                f"{forecast['forecast_pct']}%"
            )

        with col2:

            st.metric(
                "Trend",
                forecast["trend_direction"].title()
            )

        with col3:

            st.metric(
                "Confidence",
                f"{forecast['confidence']}%"
            )

    else:

        st.info("Forecast data not available.")

# =====================================================
# STUDENT MANAGEMENT TAB
# =====================================================

with tab_students:

    st.subheader("➕ Add New Student")

    with st.form("add_student_form", clear_on_submit=True):

        col1, col2 = st.columns(2)

        with col1:
            name = st.text_input("Student Name")
            roll = st.text_input("Roll Number")
            department = st.text_input("Department")

        with col2:
            semester = st.text_input("Semester")
            email = st.text_input("Student Email")

        submitted = st.form_submit_button(
            "Add Student",
            use_container_width=True
        )

        if submitted:

            if not name.strip():
                st.error("Student name is required.")

            elif not roll.strip():
                st.error("Roll number is required.")

            elif not email.strip():
                st.error("Email is required.")

            else:

                add_student(
                    name,
                    roll,
                    department,
                    semester,
                    email,
                )

                st.success("✅ Student added successfully.")

                st.rerun()

    st.divider()

    # --------------------------------------------------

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

        show_table(df)

    else:

        st.info("No students found.")

    st.divider()

    # --------------------------------------------------

    st.subheader("📸 Face Registration")

    pending_students = [

        s for s in students

        if s[6] == "No"

    ] if students else []

    if pending_students:

        selected_student = st.selectbox(

            "Select Student",

            pending_students,

            format_func=lambda s: f"{s[1]} ({s[2]})",

        )

        if st.button(

            "📷 Register Face",

            use_container_width=True,

        ):

            register_face(

                selected_student[1],

                selected_student[2],

            )

            update_face_status(

                selected_student[0]

            )

            st.success(

                f"Face registered for {selected_student[1]}"

            )

            st.rerun()

    else:

        st.success(

            "🎉 Every student has already registered their face."

        )

    st.divider()

    # --------------------------------------------------

    st.subheader("📊 Registration Summary")

    total = len(students)

    registered = len(

        [s for s in students if s[6] == "Yes"]

    )

    pending = total - registered

    metric_row([

        ("👥 Total", total),

        ("✅ Registered", registered),

        ("⚠ Pending", pending),

    ])        


# =====================================================
# AI ANALYTICS TAB
# =====================================================

with tab_ai:

    st.subheader("🤖 AI Command Center")
    ai_action_buttons(role="manager")

    st.divider()

    st.subheader("🤖 AI Attendance Insights")

    insights = generate_ai_insights()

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

        st.info("No AI insights available.")

    st.divider()

    # ---------------------------------------------------
    # Students Requiring Attention
    # ---------------------------------------------------

    st.subheader("⚠️ Students Requiring Attention")

    at_risk = predict_at_risk_students()

    if not at_risk.empty:

        show_table(

            at_risk[
                [
                    "name",
                    "roll_no",
                    "department",
                    "attendance_pct",
                    "recent_7day_pct",
                    "risk_score",
                    "risk_level",
                ]
            ]

        )

    else:

        st.success("🎉 No students are currently at risk.")

    st.divider()

    # ---------------------------------------------------
    # Student Clustering
    # ---------------------------------------------------

    st.subheader("🧠 Student Clusters")

    clusters = cluster_students_by_attendance()

    if clusters is not None and not clusters.empty:

        cluster_summary = (

            clusters.groupby("cluster_label")

            .size()

            .reset_index(name="Students")

        )

        st.bar_chart(

            cluster_summary.set_index("cluster_label")

        )

        with st.expander("📄 View Cluster Details"):

            show_table(

                clusters[
                    [
                        "name",
                        "roll_no",
                        "attendance_pct",
                        "recent_7day_pct",
                        "cluster_label",
                    ]
                ]

            )

    else:

        st.info("Cluster analysis is not available.")

# =====================================================
# FOOTER
# =====================================================

dashboard_footer()
close_dashboard()