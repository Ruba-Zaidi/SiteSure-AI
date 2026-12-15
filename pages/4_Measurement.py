import streamlit as st

from database.db import (
    create_table,
    get_measurements,
    get_projects,
    measurement_exists,
    save_measurement,
)
from src.anomaly_detection import analyze_measurements
from src.calculations import analyze_measurement
from src.insights import search_rows
from src.settings import show_error, show_success, show_warning
from src.ui import (
    empty_state,
    kpi_cards,
    page_header,
    section_title,
    status_badge,
)


create_table()

page_header(
    "straighten",
    "Measurement Verification",
    "Enter dimensions and see the calculated volume live, then "
    "compare it with the reported volume before saving.",
)

projects = get_projects()

if not projects:
    empty_state(
        "folder",
        "Please create a project first.",
        "Measurements are saved against a project.",
    )
    st.page_link("pages/3_Projects.py", label="Go to Projects", icon=":material/folder:")
    st.stop()

project_options = {
    f"PROJ-{p[0]:03d} - {p[1]}": p[0] for p in projects
}
selected_project = st.selectbox(
    "Choose a construction project",
    list(project_options.keys()),
)
selected_project_id = project_options[selected_project]

st.divider()
section_title(
    "calculate", "Enter measurement details",
    "Formula: length × width × height × number of items.",
)

left, right = st.columns([3, 2])

with left:
    col1, col2 = st.columns(2)
    with col1:
        length = st.number_input(
            "Length (metres)", min_value=0.0, value=5.0, step=0.1
        )
        width = st.number_input(
            "Width (metres)", min_value=0.0, value=4.0, step=0.1
        )
    with col2:
        height = st.number_input(
            "Height (metres)", min_value=0.0, value=3.0, step=0.1
        )
        items = st.number_input(
            "Number of Items", min_value=1, value=2, step=1
        )

    reported_volume = st.number_input(
        "Reported Volume (m³) — optional, leave 0 if not known",
        min_value=0.0,
        value=0.0,
        step=0.1,
    )
    allow_duplicate = st.checkbox(
        "Save even if an identical measurement already exists"
    )

reported = reported_volume if reported_volume > 0 else None
result = analyze_measurement(length, width, height, items, reported)

with right:
    with st.container(key="info-card-measurement-preview"):
        st.markdown("### :material/visibility: Live preview")
        st.caption(f"Selected project: {selected_project}")
        if result["status"] != "VALID":
            st.error(result["message"])
        else:
            st.metric(
                "Calculated Volume",
                f"{result['total_volume']:,.2f} m³",
            )
            if reported is not None:
                st.metric("Reported Volume", f"{reported:,.2f} m³")
                st.metric(
                    "Variance",
                    f"{result['variance']:+,.2f} m³",
                    delta=f"{result['variance_percentage']:+.2f}%",
                )
                if abs(result["variance_percentage"]) < 0.01:
                    st.success("Reported volume matches.", icon=":material/check_circle:")
                elif result["variance"] > 0:
                    st.warning(
                        "Reported volume is higher than calculated."
                    )
                else:
                    st.warning(
                        "Reported volume is lower than calculated."
                    )
            else:
                st.caption(
                    "Add a reported volume to see the variance here."
                )

save_clicked = st.button(
    "Calculate and Save Measurement",
    icon=":material/calculate:",
    type="primary",
    width="stretch",
)

if save_clicked:
    if result["status"] != "VALID":
        show_error(result["message"])
    elif (
        not allow_duplicate
        and measurement_exists(
            selected_project_id, length, width, height, items, reported
        )
    ):
        show_warning(
            "An identical measurement already exists for this project. "
            "Tick the duplicate box only if this is a separate record."
        )
    else:
        try:
            save_measurement(
                selected_project_id,
                length,
                width,
                height,
                result["total_volume"],
                items=items,
                reported_volume=reported,
            )
            show_success("Measurement saved successfully.")
            st.rerun()
        except ValueError as error:
            show_error(str(error))

st.divider()
section_title("folder_open", "Measurement history")

measurements = get_measurements(selected_project_id)

if not measurements:
    empty_state(
        "straighten",
        "No measurement records found for this project.",
        "Save your first measurement using the form above.",
    )
else:
    records = [
        {
            "Measurement ID": m[0],
            "Project ID": f"PROJ-{m[1]:03d}",
            "Length (m)": m[2],
            "Width (m)": m[3],
            "Height (m)": m[4],
            "Items": m[7],
            "Volume (m³)": m[5],
            "Reported (m³)": m[8],
            "Variance (m³)": m[9],
            "Created At": m[6],
            "length": m[2],
            "width": m[3],
            "height": m[4],
            "items": m[7],
            "calculated_volume": m[5],
            "reported_volume": m[8],
        }
        for m in measurements
    ]
    results = analyze_measurements(records)

    normal = sum(m["risk_level"] == "NORMAL" for m in results)
    review = sum(m["risk_level"] == "REVIEW" for m in results)
    high = sum(m["risk_level"] == "HIGH" for m in results)
    methods = sorted({m["anomaly_method"] for m in results})
    total_volume = sum(m["Volume (m³)"] or 0 for m in results)

    kpi_cards([
        ("Total Records", len(results), f"Volume {total_volume:,.1f} m³"),
        ("Normal", normal),
        ("Needs Review", review),
        ("High Risk", high),
    ])

    st.write("")
    with st.expander("How does the anomaly check work?", icon=":material/search:"):
        st.write(
            "SiteSure first checks for missing, zero or invalid "
            "values. Projects with at least 12 varied measurements "
            "use Scikit-learn Isolation Forest. Smaller projects "
            "use a statistical IQR check. A flag means the record "
            "looks unusual compared with this project's other "
            "records and should be verified manually — it does "
            "not prove fraud."
        )
        st.caption("Method used here: " + ", ".join(methods))

    flagged = [m for m in results if m["review_required"]]
    if flagged:
        section_title("warning", "Records needing a check")
        for measurement in flagged:
            with st.expander(
                f"Measurement #{measurement['Measurement ID']} — "
                f"{measurement['risk_level']}"
            ):
                st.markdown(status_badge(measurement["risk_level"]))
                for reason in measurement["anomaly_reasons"]:
                    st.warning(reason)
                st.caption(
                    "Please verify this record manually. "
                    "A flag is not proof of fraud."
                )
    else:
        st.success("No measurement anomalies detected.", icon=":material/check_circle:")

    section_title("list_alt", "All measurement records")

    col1, col2 = st.columns([2, 1])
    with col1:
        search = st.text_input(
            "Search history",
            placeholder="Search by ID, volume, risk or date",
            key="measurement_search",
        )
    with col2:
        risk_filter = st.selectbox(
            "Risk filter",
            ["All", "NORMAL", "REVIEW", "HIGH"],
            key="measurement_risk_filter",
        )

    history_rows = [
        {
            "Measurement ID": m["Measurement ID"],
            "Project ID": m["Project ID"],
            "Length (m)": m["Length (m)"],
            "Width (m)": m["Width (m)"],
            "Height (m)": m["Height (m)"],
            "Items": m["Items"],
            "Volume (m³)": m["Volume (m³)"],
            "Reported (m³)": m["Reported (m³)"],
            "Variance (m³)": m["Variance (m³)"],
            "Risk": m["risk_level"],
            "Method": m["anomaly_method"],
            "Created At": m["Created At"],
        }
        for m in results
    ]
    visible_rows = search_rows(history_rows, search)
    if risk_filter != "All":
        visible_rows = [
            row for row in visible_rows if row["Risk"] == risk_filter
        ]

    st.caption(
        f"Showing {len(visible_rows)} of {len(history_rows)} record(s)."
    )
    if visible_rows:
        st.dataframe(
            visible_rows,
            width="stretch",
            hide_index=True,
            height="content",
        )
    else:
        empty_state(
            "search",
            "No measurement matches your search or filter.",
            "Try a different word or choose Risk filter: All.",
        )

st.caption("SiteSure AI | Construction Auditing Made Smarter")
