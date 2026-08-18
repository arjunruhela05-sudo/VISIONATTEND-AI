import streamlit as st

from utils.ui import theme_tokens


def empty_state(title: str, message: str, icon: str = "📭"):
    tokens = theme_tokens()
    st.markdown(
        f"""
<div class="va-glass" style="padding:40px;text-align:center;">
<div style="font-size:48px;margin-bottom:12px;">{icon}</div>
<div style="font-size:20px;font-weight:700;color:{tokens['text']};">{title}</div>
<div style="font-size:14px;color:{tokens['muted']};margin-top:8px;">{message}</div>
</div>
""",
        unsafe_allow_html=True,
    )


def loading_skeleton(lines: int = 3):
    tokens = theme_tokens()
    blocks = "".join(
        f'<div style="height:14px;width:{70 - i * 10}%;background:{tokens["border"]};border-radius:8px;margin:10px 0;opacity:{0.9 - i * 0.15};"></div>'
        for i in range(lines)
    )
    st.markdown(
        f'<div class="va-card" style="padding:20px;">{blocks}</div>',
        unsafe_allow_html=True,
    )
