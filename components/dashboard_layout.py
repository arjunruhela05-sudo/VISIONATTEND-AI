import streamlit as st

from components.page_header import page_header
from components.sidebar import render_sidebar
from utils.ui import apply_global_theme


def create_dashboard(title, subtitle="", current_page=""):
    apply_global_theme()

    with st.sidebar:
        render_sidebar(current_page)

    page_header(title=title, subtitle=subtitle)


def close_dashboard():
    pass
