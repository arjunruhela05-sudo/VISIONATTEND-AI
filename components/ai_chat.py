import streamlit as st

from ai.chatbot import ask_ai


def ai_chat(role: str = "manager", student_id: int | None = None):
    if "show_ai" not in st.session_state:
        st.session_state.show_ai = False

    if "messages" not in st.session_state:
        st.session_state.messages = []

    _, _, _, col = st.columns([8, 1, 1, 1])
    with col:
        if st.button("🤖", key="inline_ai_toggle"):
            st.session_state.show_ai = not st.session_state.show_ai

    if st.session_state.show_ai:
        with st.expander("🤖 VisionAttend AI Assistant", expanded=True):
            for message in st.session_state.messages:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])

            prompt = st.chat_input("Ask anything about attendance...")

            if prompt:
                st.session_state.messages.append({"role": "user", "content": prompt})
                with st.chat_message("user"):
                    st.markdown(prompt)

                answer = ask_ai(prompt, role=role, student_id=student_id)
                st.session_state.messages.append({"role": "assistant", "content": answer})
                with st.chat_message("assistant"):
                    st.markdown(answer)
