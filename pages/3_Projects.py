import streamlit as st

from database.db import create_table, get_projects, save_project
from src.ui import page_header, section_title


create_table()
page_header("folder", "Project Management",
            "Create projects and connect them with measurement and billing audits.")

section_title("add_circle", "Create project")
with st.form("create_project"):
    name = st.text_input("Project name")
    location = st.text_input("Location")
    contractor = st.text_input("Contractor name")
    budget = st.number_input("Budget (₹)", min_value=0.0, value=0.0)
    submitted = st.form_submit_button("Save project")

if submitted:
    try:
        save_project(name, location, contractor, budget)
        st.success("Project saved successfully.")
        st.rerun()
    except ValueError as error:
        st.error(str(error))

section_title("list_alt", "Saved projects")
projects = get_projects()
if projects:
    st.dataframe(projects, use_container_width=True, hide_index=True)
else:
    st.info("No projects have been created yet.")
