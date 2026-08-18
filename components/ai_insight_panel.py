import streamlit as st

from utils.ui import theme_tokens


def ai_insight_panel(title: str, content: str, icon: str = "🤖"):
    tokens = theme_tokens()
    st.markdown(
        f"""
<div class="va-glass" style="padding:20px;margin-bottom:16px;">
<div style="display:flex;align-items:center;gap:10px;margin-bottom:12px;">
<span style="font-size:24px;">{icon}</span>
<span style="font-size:18px;font-weight:700;color:{tokens['text']};">{title}</span>
</div>
<div style="color:{tokens['muted']};line-height:1.6;font-size:14px;">
{content[:500]}{'...' if len(content) > 500 else ''}
</div>
</div>
""",
        unsafe_allow_html=True,
    )


def ai_action_buttons(role: str = "manager", student_id: int | None = None):
    from ai.services.insights import InsightService

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("📊 Daily AI Summary", use_container_width=True, key="ai_daily"):
            with st.spinner("Generating..."):
                st.session_state.ai_panel_content = InsightService.daily_summary()
                st.session_state.ai_panel_title = "Daily Attendance Summary"

    with col2:
        if st.button("⚠️ Risk Analysis", use_container_width=True, key="ai_risk"):
            with st.spinner("Analyzing..."):
                st.session_state.ai_panel_content = InsightService.risk_analysis()
                st.session_state.ai_panel_title = "At-Risk Analysis"

    with col3:
        if st.button("📄 Generate Report", use_container_width=True, key="ai_report"):
            with st.spinner("Generating report..."):
                st.session_state.ai_panel_content = InsightService.full_report()
                st.session_state.ai_panel_title = "Attendance Report"

    if role == "student" and student_id:
        if st.button("🎯 My AI Coach", use_container_width=True, key="ai_coach"):
            with st.spinner("Analyzing your attendance..."):
                st.session_state.ai_panel_content = InsightService.student_coaching(student_id)
                st.session_state.ai_panel_title = "Personal Attendance Coach"

    if st.session_state.get("ai_panel_content"):
        st.markdown("---")
        st.subheader(st.session_state.get("ai_panel_title", "AI Insight"))
        st.markdown(st.session_state.ai_panel_content)
