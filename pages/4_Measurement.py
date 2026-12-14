import streamlit as st

from database.db import create_table, get_measurements, get_projects, save_measurement
from src.calculations import analyze_measurement
from src.ui import page_header, section_title


create_table()
page_header("straighten", "Measurement Verification",
            "Save site measurements for a project.")
projects = get_projects()
if not projects:
    st.warning("Create a project first.")
    st.stop()

labels = {f"PROJ-{p[0]:03d} - {p[1]}": p[0] for p in projects}
selected = st.selectbox("Select project", list(labels))
project_id = labels[selected]

section_title("add_circle", "Add measurement")
length = st.number_input("Length (m)", min_value=0.0, value=5.0)
width = st.number_input("Width (m)", min_value=0.0, value=4.0)
height = st.number_input("Height (m)", min_value=0.0, value=3.0)
items = st.number_input("Number of items", min_value=1, value=1, step=1)
reported = st.number_input("Reported volume (m³, optional)", min_value=0.0, value=0.0)
result = analyze_measurement(length, width, height, items, reported or None)
st.metric("Calculated volume", f"{result['total_volume']:.2f} m³")
if result["variance"] is not None:
    st.metric("Variance", f"{result['variance']:.2f} m³")
if st.button("Save measurement"):
    try:
        save_measurement(project_id, length, width, height,
                         result["total_volume"], items=items, reported_volume=reported or None,
                         variance=result["variance"])
        st.success("Measurement saved successfully.")
        st.rerun()
    except ValueError as error:
        st.error(str(error))

section_title("history", "Measurement history")
rows = get_measurements(project_id)
if rows:
    st.dataframe(rows, use_container_width=True, hide_index=True)
else:
    st.info("No measurements saved for this project yet.")
