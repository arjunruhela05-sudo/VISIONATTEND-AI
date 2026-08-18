import streamlit as st

from utils.constants import APP_NAME, PRIMARY
from utils.ui import apply_global_theme, get_theme, theme_tokens, toggle_theme

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

apply_global_theme()
tokens = theme_tokens()

st.markdown(
    f"""
<div style="min-height:88vh;display:flex;align-items:center;justify-content:center;">
<div class="va-card" style="max-width:480px;width:100%;padding:40px;">
<div style="text-align:center;margin-bottom:28px;">
<div style="font-size:48px;margin-bottom:8px;">👁️</div>
<div style="font-size:28px;font-weight:800;background:linear-gradient(135deg,{PRIMARY},#8B5CF6);-webkit-background-clip:text;-webkit-text-fill-color:transparent;">
{APP_NAME}
</div>
<div style="color:{tokens['muted']};margin-top:8px;font-size:15px;">
AI Smart Monitoring Platform
</div>
</div>
""",
    unsafe_allow_html=True,
)

from auth import login
from database import create_database

create_database()

email = st.text_input("Email", placeholder="you@institution.edu")
password = st.text_input("Password", type="password", placeholder="••••••••")
role = st.selectbox("Login As", ["student", "teacher", "manager"])

if st.button("Sign In", use_container_width=True, type="primary"):
    user = login(email, password, role)
    if user:
        st.session_state.logged_in = True
        st.session_state.role = role
        st.session_state.user = user
        st.success("Login successful")
        pages = {
            "student": "pages/student_dashboard.py",
            "teacher": "pages/teacher_dashboard.py",
            "manager": "pages/manager_dashboard.py",
        }
        st.switch_page(pages[role])
    else:
        st.error("Invalid credentials")

theme_label = "🌙 Dark Mode" if get_theme() == "light" else "☀️ Light Mode"
if st.button(theme_label, use_container_width=True):
    toggle_theme()
    st.rerun()

st.markdown(
    f"""
<div style="margin-top:20px;padding:16px;border-radius:14px;background:rgba(37,99,235,0.08);font-size:13px;color:{tokens['muted']};">
<b>Demo:</b> student@gmail.com · teacher@gmail.com · manager@gmail.com<br>
Password: <code>1234</code>
</div>
</div></div>
""",
    unsafe_allow_html=True,
)
