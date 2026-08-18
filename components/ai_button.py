import streamlit as st

def ai_button():
    st.markdown("<br><br>", unsafe_allow_html=True)

    left, middle, right = st.columns([8,1,1])

    with right:
        if st.button("🤖", use_container_width=True):
            st.switch_page("pages/AI_Assistant.py")