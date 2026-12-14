import streamlit as st

from database.db import (
    create_table,
    get_all_billing_records,
    get_dashboard_analytics,
    get_project_performance,
    get_projects,
    get_recent_activity,
)
from src.insights import project_health
from src.ui import empty_state, kpi_cards, money, page_header, section_title, status_badge


create_table()

page_header(
    "apartment",
    "SiteSure AI",
    "Construction Billing & Measurement Auditor — verify site "
    "measurements, compare contractor bills with the expected "
    "cost, and spot records that need a closer look.",
)

projects = get_projects()
performance = get_project_performance()
all_billing = get_all_billing_records()
total_bills, discrepancies, overbilling, underbilling = (
    get_dashboard_analytics()
)
total_billed = sum(record[5] or 0 for record in all_billing)
total_discrepancy = sum(record[7] or 0 for record in all_billing)

kpi_cards([
    ("Projects", len(projects), "Saved construction projects"),
    ("Bills Audited", total_bills, f"Total billed {money(total_billed)}"),
    ("Discrepancies", discrepancies, f"Net {money(total_discrepancy)}"),
    ("Overbilling Cases", overbilling, "Bills above expected cost"),
])

st.write("")
section_title("bolt", "Quick actions", "Jump straight to the main tasks.")

col1, col2, col3, col4, col5 = st.columns(5)
col1.page_link("pages/2_Dashboard.py", label="Dashboard", icon=":material/dashboard:", width="stretch")
col2.page_link("pages/3_Projects.py", label="Projects", icon=":material/folder:", width="stretch")
col3.page_link(
    "pages/4_Measurement.py", label="Measurement", icon=":material/straighten:", width="stretch"
)
col4.page_link("pages/5_Billing.py", label="Billing Audit", icon=":material/receipt_long:", width="stretch")
col5.page_link("pages/6_Reports.py", label="Reports", icon=":material/assessment:", width="stretch")

st.divider()

left, right = st.columns([3, 2])

with left:
    section_title(
        "monitor_heart", "Project health",
        "A simple score from budget use, overbilling and records. "
        "Open the Dashboard for the full audit insights.",
    )
    if performance:
        for row in performance:
            health = project_health(
                budget=row[2],
                billed_amount=row[6],
                expected_cost=row[7],
                billing_records=row[5],
                measurements=row[3],
            )
            score_text = (
                f"{health['score']}/100"
                if health["score"] is not None else "—"
            )
            with st.container(border=True):
                st.markdown(
                    f"**{row[1]}** · {status_badge(health['status'])} "
                    f"· Health score **{score_text}**"
                )
                st.caption(health["reasons"][0])
    else:
        empty_state(
            "folder",
            "No projects yet.",
            "Create your first project from the Projects page.",
        )

with right:
    section_title("history", "Recent activity")
    activity = get_recent_activity(limit=6)
    if activity:
        icons = {"Measurement": "straighten", "Billing audit": "receipt_long"}
        for when, kind, project_name, details in activity:
            with st.container(border=True):
                st.markdown(
                    f":material/{icons.get(kind, 'info')}: **{kind}** · "
                    f"{project_name or 'Unknown Project'}"
                )
                st.caption(f"{details} · {when}")
    else:
        empty_state(
            "history",
            "No activity yet.",
            "Measurements and billing audits will appear here.",
        )

st.divider()
section_title("explore", "What you can do")

features = [
    ("Projects", "Create projects and see budget, billed amount and health for each one."),
    ("Measurements", "Live volume preview, reported-volume variance and anomaly flags."),
    ("Billing Audit", "Live expected-cost preview with overbilling and underbilling status."),
    ("Dashboard", "Audit insights, contractor summary, charts and project health."),
    ("Data Quality", "Duplicate, zero-value and missing-data checks in Reports."),
    ("Reports", "CSV and Excel reports for one project or all projects together."),
]

for start in range(0, len(features), 3):
    columns = st.columns(3)
    for column, (title, description) in zip(
        columns, features[start:start + 3]
    ):
        with column:
            with st.container(border=True):
                st.subheader(title)
                st.write(description)

st.divider()
section_title("format_list_numbered", "Simple workflow")

col1, col2, col3, col4 = st.columns(4)
col1.info("**1. Add a project**\n\nSave the project and budget.")
col2.info("**2. Add measurements**\n\nEnter dimensions and items.")
col3.info("**3. Audit the bill**\n\nCompare billed and expected cost.")
col4.info("**4. Download a report**\n\nExport CSV or Excel records.")

st.caption(
    "SiteSure AI · An anomaly flag means “please check "
    "this record”; it does not prove fraud."
)
