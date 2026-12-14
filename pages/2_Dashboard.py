import streamlit as st

from database.db import (
    create_table, get_all_measurements, get_dashboard_analytics,
    get_project_performance, get_projects,
)
from src.ui import kpi_cards, money, page_header, section_title


create_table()
page_header("dashboard", "Dashboard",
            "Project, measurement and billing analytics.")
total_bills, discrepancies, overbilling, underbilling = (
    get_dashboard_analytics()
)
kpi_cards([
    ("Total Projects", len(get_projects())),
    ("Measurements", len(get_all_measurements())),
    ("Bills Audited", total_bills),
    ("Discrepancy Cases", discrepancies),
])
section_title("assessment", "Project performance")
rows = get_project_performance()
if rows:
    st.dataframe(rows, use_container_width=True, hide_index=True)
else:
    st.info("Create a project to see performance analytics.")
