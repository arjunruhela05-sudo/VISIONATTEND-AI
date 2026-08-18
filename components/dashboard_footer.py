import streamlit as st

from components.floating_ai import floating_ai
from logout import logout
from utils.ui import theme_tokens


def dashboard_footer():
    tokens = theme_tokens()

    st.divider()

    col1, col2, col3 = st.columns([6, 1, 1])

    with col1:
        st.markdown(
            f"<span style='color:{tokens['muted']};font-size:13px;'>VisionAttend AI · Enterprise Monitoring</span>",
            unsafe_allow_html=True,
        )

    with col2:
        if st.button("Logout", use_container_width=True, key="footer_logout"):
            logout()

    floating_ai()
