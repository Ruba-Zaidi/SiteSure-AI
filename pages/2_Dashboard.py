import pandas as pd
import streamlit as st

from database.db import (
    create_table,
    get_all_billing_records,
    get_all_measurements,
    get_dashboard_analytics,
    get_project_performance,
    get_projects,
    get_recent_activity,
)
from src.anomaly_detection import analyze_measurements
from src.insights import (
    audit_insights,
    budget_used_percent,
    contractor_summary,
    project_health,
)
from src.ui import (
    empty_state,
    kpi_cards,
    money,
    page_header,
    section_title,
    status_badge,
)


create_table()

page_header(
    "dashboard",
    "Dashboard",
    "Audit insights, project health, contractor summary and risk — "
    "all from your saved records.",
)

projects = get_projects()
performance = get_project_performance()
all_measurements = get_all_measurements()
all_billing = get_all_billing_records()
total_bills, discrepancies, overbilling, underbilling = (
    get_dashboard_analytics()
)
total_billed = sum(record[5] or 0 for record in all_billing)
total_expected = sum(record[6] or 0 for record in all_billing)

kpi_cards([
    ("Total Projects", len(projects)),
    ("Measurements", len(all_measurements)),
    ("Bills Audited", total_bills, f"Billed {money(total_billed)}"),
    (
        "Discrepancies",
        discrepancies,
        f"Net {money(total_billed - total_expected)}",
    ),
])

if not projects:
    st.write("")
    empty_state(
        "folder",
        "No projects yet.",
        "Open the Projects page to create your first project.",
    )
    st.page_link("pages/3_Projects.py", label="Go to Projects", icon=":material/folder:")
    st.stop()

# Analyse measurements project by project, like the Measurement page.
grouped = {}
for record in all_measurements:
    measurement = {
        "id": record[0],
        "project_id": record[1],
        "project_name": record[2] or "Unknown Project",
        "length": record[3],
        "width": record[4],
        "height": record[5],
        "calculated_volume": record[6],
        "created_at": record[7],
        "items": record[8],
        "reported_volume": record[9],
        "variance": record[10],
    }
    grouped.setdefault(record[1], []).append(measurement)

analyzed = []
flagged_by_project = {}
for project_id, records in grouped.items():
    results = analyze_measurements(records)
    analyzed.extend(results)
    flagged_by_project[project_id] = sum(
        m["review_required"] for m in results
    )

flagged = [m for m in analyzed if m["review_required"]]
methods = sorted({m["anomaly_method"] for m in analyzed})
insights = audit_insights(
    performance,
    all_billing,
    flagged_count=len(flagged),
    anomaly_method=", ".join(methods),
)

st.write("")
section_title(
    "lightbulb", "Audit insights",
    "The most important things SiteSure found in your records.",
)

largest = insights["largest_discrepancy"]
budget_risk = insights["budget_risk"]

kpi_cards([
    (
        "Overbilling rate",
        f"{insights['overbilling_rate']:.0f}%",
        f"{insights['overbilling_cases']} of {total_bills} bills",
    ),
    (
        "Largest discrepancy",
        money(abs(largest["amount"])) if largest else "—",
        (
            f"{largest['project']} · {largest['status']}"
            if largest else "No billing records yet"
        ),
    ),
    (
        "Highest budget use",
        (
            f"{budget_risk['budget_used']:.1f}%"
            if budget_risk else "—"
        ),
        budget_risk["project"] if budget_risk else "No projects yet",
    ),
    (
        "Flagged measurements",
        len(flagged),
        insights["anomaly_method"] or "No measurements yet",
    ),
])

if budget_risk and budget_risk["budget_used"] >= 85:
    st.warning(
        f"Budget alert: **{budget_risk['project']}** has used "
        f"{budget_risk['budget_used']:.1f}% of its budget "
        f"({money(budget_risk['billed_amount'])} of "
        f"{money(budget_risk['budget'])})."
    )

performance_rows = []
for row in performance:
    health = project_health(
        budget=row[2],
        billed_amount=row[6],
        expected_cost=row[7],
        billing_records=row[5],
        measurements=row[3],
        flagged=flagged_by_project.get(row[0], 0),
    )
    performance_rows.append({
        "Project ID": f"PROJ-{row[0]:03d}",
        "Project": row[1],
        "Health": health["status"],
        "Score": health["score"],
        "Budget (₹)": row[2],
        "Measurements": row[3],
        "Measured Volume (m³)": row[4],
        "Billing Records": row[5],
        "Billed Amount (₹)": row[6],
        "Expected Cost (₹)": row[7],
        "Net Discrepancy (₹)": row[8],
        "Budget Used (%)": budget_used_percent(row[6], row[2]),
    })
performance_df = pd.DataFrame(performance_rows)

st.write("")
overview_tab, risk_tab, billing_tab, projects_tab, contractor_tab = st.tabs([
    ":material/home: Overview",
    ":material/search: Measurement Risk",
    ":material/receipt_long: Billing",
    ":material/monitor_heart: Project Health",
    ":material/engineering: Contractors",
])

with overview_tab:
    section_title("monitor_heart", "Project health summary")
    for row in performance_rows:
        with st.container(border=True):
            col1, col2, col3 = st.columns([3, 2, 2])
            col1.markdown(
                f"**{row['Project']}** · {status_badge(row['Health'])}"
            )
            col1.caption(
                f"{row['Measurements']} measurements · "
                f"{row['Billing Records']} billing audits"
            )
            col2.metric(
                "Health score",
                f"{row['Score']}/100" if row["Score"] is not None else "—",
            )
            col3.metric(
                "Budget used", f"{row['Budget Used (%)']:.1f}%"
            )
            st.progress(min(row["Budget Used (%)"] / 100, 1.0))

    section_title("history", "Recent activity")
    activity = get_recent_activity(limit=6)
    if activity:
        icons = {"Measurement": "straighten", "Billing audit": "receipt_long"}
        for when, kind, project_name, details in activity:
            st.markdown(
                f":material/{icons.get(kind, 'info')}: **{kind}** · "
                f"{project_name or 'Unknown Project'} — {details} "
                f"· {when}"
            )
    else:
        st.info("No measurement or billing activity yet.")

with risk_tab:
    section_title(
        "search", "Measurement anomaly check",
        "Projects with at least 12 measurements use Scikit-learn "
        "Isolation Forest. Smaller projects use a statistical IQR "
        "check, and the table says which method was used.",
    )

    if analyzed:
        normal = sum(m["risk_level"] == "NORMAL" for m in analyzed)
        review = sum(m["risk_level"] == "REVIEW" for m in analyzed)
        high = sum(m["risk_level"] == "HIGH" for m in analyzed)

        kpi_cards([
            ("Normal", normal),
            ("Needs Review", review),
            ("High Risk", high),
        ])

        st.write("")
        with st.container(key="chart-card-risk"):
            st.markdown("**Measurements by risk level**")
            risk_chart = pd.DataFrame({
                "Risk Level": ["Normal", "Needs Review", "High Risk"],
                "Measurements": [normal, review, high],
            })
            st.bar_chart(
                risk_chart,
                x="Risk Level",
                y="Measurements",
                color="#0F766E",
                width="stretch",
            )

        section_title("warning", "Measurements needing attention")
        if flagged:
            st.dataframe(
                [
                    {
                        "Project": m["project_name"],
                        "Measurement ID": m["id"],
                        "Risk": m["risk_level"],
                        "Volume (m³)": m["calculated_volume"],
                        "Method": m["anomaly_method"],
                        "Reason": "; ".join(m["anomaly_reasons"]),
                    }
                    for m in flagged
                ],
                width="stretch",
                hide_index=True,
                height="content",
            )
        else:
            st.success("No measurement anomalies were detected.")
    else:
        empty_state(
            "straighten",
            "No measurements are available for anomaly checking yet.",
            "Add measurements from the Measurement Verification page.",
        )

with billing_tab:
    section_title("receipt_long", "Billed amount compared with expected cost")

    if all_billing:
        kpi_cards([
            ("Total Billed", money(total_billed)),
            ("Total Expected", money(total_expected)),
            ("Net Discrepancy", money(total_billed - total_expected)),
        ])

        st.write("")
        with st.container(key="chart-card-billing"):
            st.markdown("**Billed vs expected cost by project (₹)**")
            chart_data = (
                performance_df[
                    ["Project", "Billed Amount (₹)", "Expected Cost (₹)"]
                ]
                .set_index("Project")
                .rename(columns={
                    "Billed Amount (₹)": "Billed",
                    "Expected Cost (₹)": "Expected",
                })
            )
            # stack=False keeps billed and expected as separate bars.
            st.bar_chart(
                chart_data,
                width="stretch",
                stack=False,
                color=["#DC2626", "#0F766E"],
            )

        st.caption(
            "Net discrepancy can hide opposite errors because "
            "overbilling and underbilling cancel each other. "
            "The project table keeps each project separate."
        )
        st.dataframe(
            performance_df[[
                "Project", "Billing Records", "Billed Amount (₹)",
                "Expected Cost (₹)", "Net Discrepancy (₹)",
            ]],
            width="stretch",
            hide_index=True,
            height="content",
            column_config={
                "Billed Amount (₹)": st.column_config.NumberColumn(
                    format="₹%,.0f"
                ),
                "Expected Cost (₹)": st.column_config.NumberColumn(
                    format="₹%,.0f"
                ),
                "Net Discrepancy (₹)": st.column_config.NumberColumn(
                    format="₹%,.0f"
                ),
            },
        )
    else:
        empty_state(
            "receipt_long",
            "No billing records are available yet.",
            "Audit your first bill from the Billing Audit page.",
        )

with projects_tab:
    section_title("straighten", "Measurement volume by project")
    with st.container(key="chart-card-volume"):
        st.markdown("**Total measured volume (m³)**")
        volume_chart = (
            performance_df[["Project", "Measured Volume (m³)"]]
            .set_index("Project")
            .rename(columns={"Measured Volume (m³)": "Volume (m³)"})
        )
        st.bar_chart(volume_chart, width="stretch", color="#2563EB")

    section_title(
        "payments", "Budget used by each project",
        "This percentage chart stays readable even when project "
        "budgets are very different.",
    )
    with st.container(key="chart-card-budget"):
        st.markdown("**Budget used (%)**")
        budget_chart = (
            performance_df[["Project", "Budget Used (%)"]]
            .set_index("Project")
        )
        st.bar_chart(budget_chart, width="stretch", color="#EA580C")

    section_title("monitor_heart", "Project health and performance")
    st.dataframe(
        performance_df,
        width="stretch",
        hide_index=True,
        height="content",
        column_config={
            "Budget (₹)": st.column_config.NumberColumn(format="₹%,.0f"),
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

with contractor_tab:
    section_title(
        "engineering", "Contractor summary",
        "Billing totals grouped by contractor, highest discrepancy first.",
    )
    contractors = contractor_summary(projects, all_billing)
    if contractors:
        st.dataframe(
            [
                {
                    "Contractor": row["contractor"],
                    "Projects": row["projects"],
                    "Bills": row["bills"],
                    "Billed (₹)": row["billed_amount"],
                    "Expected (₹)": row["expected_cost"],
                    "Discrepancy (₹)": row["discrepancy"],
                    "Overbilling Cases": row["overbilling_cases"],
                }
                for row in contractors
            ],
            width="stretch",
            hide_index=True,
            height="content",
            column_config={
                "Billed (₹)": st.column_config.NumberColumn(
                    format="₹%,.0f"
                ),
                "Expected (₹)": st.column_config.NumberColumn(
                    format="₹%,.0f"
                ),
                "Discrepancy (₹)": st.column_config.NumberColumn(
                    format="₹%,.0f"
                ),
            },
        )
        worst = contractors[0]
        if worst["discrepancy"] >= 0.01:
            st.warning(
                f"**{worst['contractor']}** has the highest net "
                f"discrepancy: {money(worst['discrepancy'])} across "
                f"{worst['bills']} bill(s)."
            )
    else:
        st.info("No contractor data yet.")

st.caption("SiteSure AI | Construction Auditing Made Smarter")
