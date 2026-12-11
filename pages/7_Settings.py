import streamlit as st

from src.ui import page_header


page_header("settings", "Settings", "Application preferences")
st.info("Theme and display preferences are saved from this page.")
