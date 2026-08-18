import streamlit as st

from utils.constants import (
    ACCENT,
    APP_NAME,
    DARK_BACKGROUND,
    DARK_BORDER,
    DARK_CARD,
    DARK_TEXT,
    LIGHT_BACKGROUND,
    LIGHT_BORDER,
    LIGHT_CARD,
    LIGHT_TEXT,
    PRIMARY,
    PRIMARY_DARK,
)


def get_theme() -> str:
    if "theme" not in st.session_state:
        st.session_state.theme = "light"
    return st.session_state.theme


def toggle_theme():
    st.session_state.theme = "dark" if get_theme() == "light" else "light"


def theme_tokens():
    if get_theme() == "dark":
        return {
            "bg": DARK_BACKGROUND,
            "surface": DARK_CARD,
            "text": DARK_TEXT,
            "border": DARK_BORDER,
            "muted": "#94A3B8",
            "glass": "rgba(15,23,42,0.72)",
        }
    return {
        "bg": LIGHT_BACKGROUND,
        "surface": LIGHT_CARD,
        "text": LIGHT_TEXT,
        "border": LIGHT_BORDER,
        "muted": "#64748B",
        "glass": "rgba(255,255,255,0.72)",
    }


def apply_global_theme():
    tokens = theme_tokens()

    st.set_page_config(
        page_title=APP_NAME,
        page_icon="👁️",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.markdown(
        f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"] {{
    font-family: 'Inter', sans-serif;
}}

.stApp {{
    background: {tokens['bg']};
    color: {tokens['text']};
}}

#MainMenu, footer, header {{ visibility: hidden; }}

[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, rgba(37,99,235,0.06), rgba(139,92,246,0.04));
    border-right: 1px solid {tokens['border']};
}}

[data-testid="stSidebar"] .block-container {{
    padding-top: 1.5rem;
}}

.block-container {{
    padding-top: 1.2rem;
    padding-left: 1.5rem;
    padding-right: 1.5rem;
    max-width: 1400px;
}}

.va-card {{
    background: {tokens['surface']};
    border: 1px solid {tokens['border']};
    border-radius: 20px;
    padding: 24px;
    box-shadow: 0 10px 40px rgba(0,0,0,0.08);
    backdrop-filter: blur(12px);
}}

.va-glass {{
    background: {tokens['glass']};
    border: 1px solid {tokens['border']};
    border-radius: 18px;
    backdrop-filter: blur(16px);
}}

.stButton>button {{
    border-radius: 14px;
    border: 1px solid {tokens['border']};
    background: linear-gradient(135deg, {PRIMARY}, {PRIMARY_DARK});
    color: white;
    font-weight: 600;
    transition: all .25s ease;
}}

.stButton>button:hover {{
    transform: translateY(-2px);
    box-shadow: 0 12px 30px rgba(37,99,235,0.35);
}}

.stButton>button[kind="secondary"] {{
    background: {tokens['surface']};
    color: {tokens['text']};
}}

.stTabs [role="tab"] {{
    border-radius: 12px;
    padding: 10px 18px;
    font-weight: 600;
    background: transparent;
}}

.stTabs [aria-selected="true"] {{
    background: linear-gradient(135deg, {PRIMARY}, {ACCENT});
    color: white !important;
}}

[data-testid="stMetricValue"] {{
    font-size: 2rem;
    font-weight: 800;
}}

[data-testid="stDataFrame"], [data-testid="stAgGrid"] {{
    border-radius: 18px;
    overflow: hidden;
    border: 1px solid {tokens['border']};
}}

.stChatMessage {{
    border-radius: 16px;
    border: 1px solid {tokens['border']};
    background: {tokens['surface']};
}}

hr {{
    margin: 28px 0;
    border-color: {tokens['border']};
}}

.va-sidebar-link {{
    display: block;
    padding: 12px 16px;
    border-radius: 12px;
    color: {tokens['text']};
    text-decoration: none;
    margin-bottom: 6px;
    font-weight: 600;
    transition: .2s;
}}

.va-sidebar-link:hover {{
    background: rgba(37,99,235,0.12);
}}

.va-sidebar-active {{
    background: linear-gradient(135deg, rgba(37,99,235,0.18), rgba(139,92,246,0.18));
    border-left: 4px solid {PRIMARY};
}}
</style>
""",
        unsafe_allow_html=True,
    )


def hide_streamlit_sidebar():
    apply_global_theme()
