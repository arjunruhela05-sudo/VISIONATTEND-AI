import streamlit as st

from utils.ui import theme_tokens


def metric_row(metrics):
    tokens = theme_tokens()

    cols = st.columns(len(metrics))

    for col, metric in zip(cols, metrics):
        if isinstance(metric, tuple):
            title = metric[0]
            value = metric[1]
            icon = "📊"
            delta = ""
            color = "#2563EB"
        else:
            title = metric.get("title", "")
            value = metric.get("value", "")
            icon = metric.get("icon", "📊")
            delta = metric.get("delta", "")
            color = metric.get("color", "#2563EB")

        with col:
            st.markdown(
                f"""
<div style="
background:{tokens['surface']};
border-radius:18px;
padding:22px;
border:1px solid {tokens['border']};
border-left:6px solid {color};
box-shadow:0 8px 24px rgba(0,0,0,.08);
height:170px;
display:flex;
flex-direction:column;
justify-content:space-between;
transition:.3s;
">
<div style="font-size:30px;">{icon}</div>
<div style="font-size:17px;font-weight:600;color:{tokens['muted']};">{title}</div>
<div style="font-size:34px;font-weight:700;color:{tokens['text']};">{value}</div>
<div style="font-size:14px;font-weight:600;color:{color};">{delta}</div>
</div>
""",
                unsafe_allow_html=True,
            )