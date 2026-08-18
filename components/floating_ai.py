import streamlit as st

from utils.ui import theme_tokens


def floating_ai():
    tokens = theme_tokens()

    st.markdown(
        f"""
<style>
.floating-ai-wrap {{
    position: fixed;
    bottom: 28px;
    right: 28px;
    z-index: 999999;
}}
.floating-ai-wrap div.stButton > button {{
    border-radius: 50% !important;
    width: 64px !important;
    height: 64px !important;
    min-height: 64px !important;
    font-size: 26px !important;
    background: linear-gradient(135deg, #2563EB, #8B5CF6) !important;
    box-shadow: 0 12px 35px rgba(37,99,235,0.45) !important;
    border: none !important;
}}
.floating-ai-wrap div.stButton > button:hover {{
    transform: scale(1.08) !important;
}}
</style>
<div class="floating-ai-wrap">
""",
        unsafe_allow_html=True,
    )

    if st.button("🤖", key="floating_ai_btn", help="Open AI Assistant"):
        st.switch_page("pages/AI_Assistant.py")

    st.markdown("</div>", unsafe_allow_html=True)
