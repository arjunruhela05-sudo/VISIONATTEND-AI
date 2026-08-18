import streamlit as st

def ai_widget():

    if st.button(
        "🤖 AI Assistant",
        use_container_width=True
    ):
        st.switch_page(
            "pages/AI_Assistant.py"
        )