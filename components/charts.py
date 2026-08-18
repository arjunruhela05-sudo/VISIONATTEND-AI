import plotly.express as px
import streamlit as st

from utils.ui import get_theme, theme_tokens


def _chart_layout(title: str, height: int = 400):
    tokens = theme_tokens()
    template = "plotly_dark" if get_theme() == "dark" else "plotly_white"
    return dict(
        title=title,
        template=template,
        height=height,
        hovermode="x unified",
        margin=dict(l=10, r=10, t=60, b=10),
        paper_bgcolor=tokens["surface"],
        plot_bgcolor=tokens["surface"],
        font=dict(family="Inter", size=14, color=tokens["text"]),
        title_font=dict(size=22),
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor=tokens["border"]),
    )

def line_chart(df, x, y, title):

    if df.empty:
        st.info("No data available.")
        return

    fig = px.line(df, x=x, y=y, markers=True)
    fig.update_traces(
        line=dict(width=4, color="#2563EB"),
        marker=dict(size=9, color="#2563EB"),
        hovertemplate="<b>%{x}</b><br>%{y:.2f}<extra></extra>",
    )
    fig.update_layout(**_chart_layout(title))
    st.plotly_chart(fig, use_container_width=True)


def bar_chart(df, x, y, title):

    if df.empty:
        st.info("No data available.")
        return

    fig = px.bar(df, x=x, y=y, text=y)
    fig.update_traces(
        marker_color="#2563EB",
        hovertemplate="<b>%{x}</b><br>%{y}<extra></extra>",
    )
    fig.update_layout(**_chart_layout(title))
    st.plotly_chart(fig, use_container_width=True)


def pie_chart(df, names, values, title):

    if df.empty:
        st.info("No data available.")
        return

    fig = px.pie(df, names=names, values=values, hole=0.55)
    layout = _chart_layout(title, height=450)
    fig.update_layout(**layout)
    st.plotly_chart(fig, use_container_width=True)