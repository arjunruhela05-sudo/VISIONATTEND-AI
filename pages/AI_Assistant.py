import sqlite3

import streamlit as st

from ai.chatbot import ask_ai_stream
from ai.config.settings import get_settings
from ai.memory.conversation import get_session_memory
from components.dashboard_layout import create_dashboard, close_dashboard
from components.dashboard_footer import dashboard_footer
from utils.ui import theme_tokens


def _get_student_id() -> int | None:
    role = st.session_state.get("role")
    if role != "student":
        return None
    user = st.session_state.get("user")
    if not user:
        return None
    with sqlite3.connect("attendance.db") as conn:
        row = conn.execute(
            "SELECT id FROM students WHERE email=?",
            (user[2],),
        ).fetchone()
        return row[0] if row else None


if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.switch_page("app.py")

if "messages" not in st.session_state:
    st.session_state.messages = []

role = st.session_state.get("role", "manager")
student_id = _get_student_id()
settings = get_settings()
memory = get_session_memory()

create_dashboard(
    title="AI Assistant",
    subtitle="Ask anything about attendance, students, trends, and reports",
    current_page="AI_Assistant",
)

tokens = theme_tokens()
ok, config_msg = settings.validate()

st.markdown(
    f"""
<div class="va-glass" style="padding:16px;margin-bottom:16px;">
<div style="font-weight:700;margin-bottom:6px;">⚡ AI Engine</div>
<div style="font-size:13px;color:{tokens['muted']};">
Provider: <b>{settings.provider}</b> · Model: <b>{settings.resolved_model()}</b>
{' · ✅ Connected' if ok else f' · ⚠️ {config_msg}'}
</div>
</div>
""",
    unsafe_allow_html=True,
)

suggestions = [
    "Show students with attendance below 75%",
    "Who has been absent for three consecutive classes?",
    "Generate today's attendance summary",
    "Predict next week's attendance",
    "Suggest students who need intervention",
]

st.markdown("**Quick prompts:**")
s_cols = st.columns(len(suggestions))
for col, suggestion in zip(s_cols, suggestions):
    with col:
        if st.button(suggestion, use_container_width=True, key=f"sug_{suggestion[:12]}"):
            st.session_state.pending_prompt = suggestion

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Ask anything about attendance, students, or analytics...")

if st.session_state.get("pending_prompt"):
    prompt = st.session_state.pending_prompt
    st.session_state.pending_prompt = None

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        if ok:
            response = st.write_stream(
                lambda: ask_ai_stream(prompt, role=role, student_id=student_id)
            )
        else:
            from ai.services.assistant import AssistantService

            service = AssistantService(role=role, student_id=student_id)
            response = service.ask(prompt, memory)

        st.session_state.messages.append({"role": "assistant", "content": response})

col1, col2 = st.columns([2, 1])
with col2:
    if st.button("Clear Chat", use_container_width=True):
        st.session_state.messages = []
        memory.clear()
        st.rerun()

dashboard_footer()
close_dashboard()
