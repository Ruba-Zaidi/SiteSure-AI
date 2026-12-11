import streamlit as st

from src.ui import page_header


page_header("folder", "Project Management", "Create and manage construction projects")
st.info("Project records will be connected to SQLite in the next steps.")
