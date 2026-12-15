import streamlit as st

from database.db import (
    create_table,
    get_billing_records,
    get_measurements,
    get_project_performance,
    get_projects,
)
from src.insights import data_quality
from src.reports import (
    all_projects_dataframe,
    billing_dataframe,
    generate_all_projects_excel,
    generate_excel_report,
    measurement_dataframe,
    report_summary,
)
from src.ui import (
    empty_state,
    kpi_cards,
    money,
    page_header,
    section_title,
)


create_table()

page_header(
    "assessment",
    "Reports & Export",
    "Report centre: check data quality first, preview records, "
    "then download CSV or Excel for one project or all projects.",
)

projects = get_projects()

if not projects:
    empty_state(
        "folder",
        "No projects found.",
        "Create a project first, then come back for reports.",
    )
    st.page_link("pages/3_Projects.py", label="Go to Projects", icon=":material/folder:")
    st.stop()

project_options = {
    f"PROJ-{p[0]:03d} - {p[1]}": p[0] for p in projects
}
selected_project = st.selectbox(
    "Choose a project",
    list(project_options.keys()),
)
project_id = project_options[selected_project]
project_name = next(p[1] for p in projects if p[0] == project_id)

measurements = get_measurements(project_id)
billing_records = get_billing_records(project_id)
measurement_df = measurement_dataframe(measurements)
billing_df = billing_dataframe(billing_records)
summary = report_summary(
    project_id, project_name, measurement_df, billing_df
)

flagged_count = 0
if not measurement_df.empty:
    flagged_count = int(
        (measurement_df["Risk Level"] != "NORMAL").sum()
    )
quality = data_quality(
    measurements, billing_records, flagged_count=flagged_count
)

st.divider()
section_title("dashboard", f"Project report: {project_name}")

kpi_cards([
    ("Measurements", summary["Total Measurements"]),
    ("Billing Audits", summary["Total Billing Audits"]),
    ("Overbilling Cases", summary["Overbilling Cases"]),
    ("Flagged Measurements", flagged_count),
])

st.write("")
kpi_cards([
    ("Total Billed", money(summary["Total Billed Amount"])),
    ("Expected Cost", money(summary["Total Expected Cost"])),
    ("Total Discrepancy", money(summary["Total Discrepancy"])),
])

st.write("")
status = summary["Overall Audit Status"]
if status == "OVERBILLING DETECTED":
    st.error(f"Overall status: {status}")
elif status == "VERIFIED":
    st.success(f"Overall status: {status}")
elif status == "NO BILLING RECORDS":
    st.info("No billing records have been added for this project yet.")
else:
    st.warning(f"Overall status: {status}")

st.caption(f"Anomaly method: {summary['Anomaly Method']}")

st.divider()
section_title(
    "fact_check", "Data-quality check",
    "Duplicates, zero values, missing reported volumes and "
    "overbilling are checked before you export.",
)

kpi_cards([
    ("Duplicate Measurements", quality["duplicate_measurements"]),
    ("Duplicate Billing", quality["duplicate_billing"]),
    ("0⃣ Invalid / Zero Records",
     quality["invalid_measurements"] + quality["zero_billing"]),
    ("Missing Reported Volume", quality["missing_reported_volume"]),
])

st.write("")
for issue in quality["issues"]:
    if issue.startswith("No data-quality"):
        st.success(f"{issue}")
    else:
        st.warning(f"{issue}")

st.divider()

measurement_tab, billing_tab, excel_tab, all_tab = st.tabs([
    ":material/straighten: Measurement Report",
    ":material/receipt_long: Billing Report",
    ":material/table_view: Project Excel",
    ":material/public: All Projects",
])

with measurement_tab:
    if measurement_df.empty:
        empty_state(
            "straighten",
            "No measurement records found for this project.",
            "The CSV download will contain only the column headings.",
        )
    else:
        st.dataframe(
            measurement_df,
            width="stretch",
            hide_index=True,
            height="content",
        )

    st.download_button(
        "Download Measurement CSV",
        icon=":material/download:",
        data=measurement_df.to_csv(index=False).encode("utf-8"),
        file_name=f"measurement_report_project_{project_id}.csv",
        mime="text/csv",
        width="stretch",
    )

with billing_tab:
    if billing_df.empty:
        empty_state(
            "receipt_long",
            "No billing records found for this project.",
            "The CSV download will contain only the column headings.",
        )
    else:
        st.dataframe(
            billing_df,
            width="stretch",
            hide_index=True,
            height="content",
        )

    st.download_button(
        "Download Billing CSV",
        icon=":material/download:",
        data=billing_df.to_csv(index=False).encode("utf-8"),
        file_name=f"billing_report_project_{project_id}.csv",
        mime="text/csv",
        width="stretch",
    )

with excel_tab:
    st.write(
        "The Excel file contains three sheets: Project Summary, "
        "Measurements and Billing Audit. Empty projects still get "
        "a valid report with headings and zero totals."
    )

    excel_data = generate_excel_report(
        project_id, project_name, measurements, billing_records
    )

    st.download_button(
        label="Download Complete Project Report (Excel)",
        icon=":material/download:",
        data=excel_data,
        file_name=f"SiteSure_Project_Report_{project_id}.xlsx",
        mime=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        ),
        type="primary",
        width="stretch",
    )

with all_tab:
    section_title(
        "public", "All-projects summary",
        "One row per project with budget, billed amount, "
        "discrepancy and budget used.",
    )
    performance = get_project_performance()
    all_df = all_projects_dataframe(projects, performance)

    st.dataframe(
        all_df,
        width="stretch",
        hide_index=True,
        height="content",
        column_config={
            "Budget (₹)": st.column_config.NumberColumn(
                format="₹%,.0f"
            ),
            "Billed Amount (₹)": st.column_config.NumberColumn(
                format="₹%,.0f"
            ),
            "Expected Cost (₹)": st.column_config.NumberColumn(
                format="₹%,.0f"
            ),
            "Net Discrepancy (₹)": st.column_config.NumberColumn(
                format="₹%,.0f"
            ),
            "Budget Used (%)": st.column_config.ProgressColumn(
                format="%.1f%%", min_value=0, max_value=100
            ),
        },
    )

    col1, col2 = st.columns(2)
    with col1:
        st.download_button(
            "Download All-Projects CSV",
            icon=":material/download:",
            data=all_df.to_csv(index=False).encode("utf-8"),
            file_name="SiteSure_All_Projects_Summary.csv",
            mime="text/csv",
            width="stretch",
        )
    with col2:
        st.download_button(
            "Download All-Projects Excel",
            icon=":material/download:",
            data=generate_all_projects_excel(projects, performance),
            file_name="SiteSure_All_Projects_Summary.xlsx",
            mime=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            ),
            type="primary",
            width="stretch",
        )

st.caption("SiteSure AI | Construction Auditing Made Smarter")
