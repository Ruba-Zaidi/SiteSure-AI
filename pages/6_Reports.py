import streamlit as st

from database.db import (
    create_table, get_billing_records, get_measurements, get_projects,
)
from src.reports import billing_dataframe, generate_excel_report, measurement_dataframe
from src.ui import page_header, section_title


create_table()
page_header("assessment", "Reports & Export",
            "Download measurement, billing and Excel audit reports.")
projects = get_projects()
if not projects:
    st.warning("Create a project first.")
    st.stop()

labels = {f"PROJ-{p[0]:03d} - {p[1]}": p for p in projects}
selected = st.selectbox("Select project", list(labels))
project = labels[selected]
measurements = get_measurements(project[0])
billing = get_billing_records(project[0])

section_title("table", "Report preview")
st.dataframe(measurement_dataframe(measurements),
             use_container_width=True, hide_index=True)
st.dataframe(billing_dataframe(billing),
             use_container_width=True, hide_index=True)
st.download_button(
    "Download Excel report",
    data=generate_excel_report(project[0], project[1], measurements, billing),
    file_name=f"{project[1]}-audit-report.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)
