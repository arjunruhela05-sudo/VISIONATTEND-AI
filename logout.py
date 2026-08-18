import streamlit as st


def logout():

    st.session_state.logged_in = False

    st.session_state.clear()

    st.switch_page(
        "app.py"
    )