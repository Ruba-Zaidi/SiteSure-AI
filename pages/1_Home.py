import streamlit as st

from database.db import create_table, get_projects
from src.ui import kpi_cards, page_header


create_table()
page_header("home", "SiteSure AI",
            "Construction Billing & Measurement Auditor")
projects = get_projects()
kpi_cards([("Total Projects", len(projects))])
st.info("Create a project, then add its measurements and billing records.")
