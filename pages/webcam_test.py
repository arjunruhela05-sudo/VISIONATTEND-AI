import streamlit as st
from streamlit_webrtc import webrtc_streamer

st.set_page_config(page_title="Webcam Test")

st.title("📷 Webcam Test")

st.write("If your webcam appears below, the integration is working.")

webrtc_streamer(
    key="camera-test"
)