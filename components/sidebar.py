import streamlit as st

from utils.constants import APP_NAME, PRIMARY
from utils.ui import get_theme, theme_tokens, toggle_theme


NAV_ITEMS = {
    "manager": [
        ("pages/manager_dashboard.py", "📊 Dashboard"),
        ("pages/AI_Assistant.py", "🤖 AI Assistant"),
    ],
    "teacher": [
        ("pages/teacher_dashboard.py", "📸 Dashboard"),
        ("pages/AI_Assistant.py", "🤖 AI Assistant"),
    ],
    "student": [
        ("pages/student_dashboard.py", "📋 Dashboard"),
        ("pages/AI_Assistant.py", "🤖 AI Assistant"),
    ],
}


def render_sidebar(current_page: str = ""):
    tokens = theme_tokens()
    role = st.session_state.get("role", "manager")
    user = st.session_state.get("user")
    name = user[1] if user else "User"

    st.markdown(
        f"""
<div style="margin-bottom:20px;">
<div style="font-size:20px;font-weight:800;color:{PRIMARY};">👁️ {APP_NAME}</div>
<div style="font-size:12px;color:{tokens['muted']};margin-top:4px;">Smart Monitoring</div>
</div>
<div style="padding:12px;border-radius:12px;background:rgba(37,99,235,0.1);margin-bottom:20px;">
<div style="font-weight:700;font-size:14px;">{name.title()}</div>
<div style="font-size:11px;color:{tokens['muted']};text-transform:capitalize;">{role}</div>
</div>
""",
        unsafe_allow_html=True,
    )

    st.markdown("**Navigation**")
    for page, label in NAV_ITEMS.get(role, []):
        if st.button(label, key=f"nav_{page}", use_container_width=True):
            st.switch_page(page)

    st.divider()

    theme_label = "🌙 Dark Mode" if get_theme() == "light" else "☀️ Light Mode"
    if st.button(theme_label, use_container_width=True, key="theme_toggle"):
        toggle_theme()
        st.rerun()

    st.caption("VisionAttend AI v2.0")
