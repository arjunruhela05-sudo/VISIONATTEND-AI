import streamlit as st
from datetime import datetime

from utils.constants import PRIMARY
from utils.ui import theme_tokens


def page_header(title, subtitle=""):
    tokens = theme_tokens()
    today = datetime.now().strftime("%A, %d %B %Y")

    st.markdown(
        f"""
<div class="va-card" style="margin-bottom:20px;">
<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;">
<div>
<div style="font-size:32px;font-weight:800;color:{tokens['text']};">
<span style="background:linear-gradient(135deg,{PRIMARY},#8B5CF6);-webkit-background-clip:text;-webkit-text-fill-color:transparent;">{title}</span>
</div>
<div style="font-size:16px;color:{tokens['muted']};margin-top:6px;">{subtitle}</div>
</div>
<div style="text-align:right;">
<div style="font-size:14px;color:{tokens['muted']};">{today}</div>
<div style="font-size:12px;color:{tokens['muted']};margin-top:4px;">VisionAttend AI · Enterprise</div>
</div>
</div>
</div>
""",
        unsafe_allow_html=True,
    )
