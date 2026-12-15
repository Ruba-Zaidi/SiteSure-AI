import pandas as pd
import streamlit as st

from database.db import (
    billing_exists,
    create_table,
    get_billing_records,
    get_projects,
    save_billing,
)
from src.calculations import audit_bill
from src.insights import search_rows
from src.settings import show_error, show_success, show_warning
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
    "receipt_long",
    "Billing Audit",
    "Expected cost = quantity × rate. See the discrepancy live "
    "before you save the audit.",
)

projects = get_projects()

if not projects:
    empty_state(
        "folder",
        "Please create a project first.",
        "Billing audits are saved against a project.",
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
section_title("receipt", "Enter billing details")

left, right = st.columns([3, 2])

with left:
    quantity = st.number_input(
        "Construction Quantity (m³)",
        min_value=0.0,
        value=100.0,
        step=1.0,
    )
    rate = st.number_input(
        "Rate per m³ (₹)",
        min_value=0.0,
        value=2000.0,
        step=100.0,
    )
    billed_amount = st.number_input(
        "Contractor's Billed Amount (₹)",
        min_value=0.0,
        value=220000.0,
        step=1000.0,
    )
    allow_duplicate = st.checkbox(
        "Save even if an identical billing audit already exists"
    )

result = audit_bill(quantity, rate, billed_amount)

with right:
    with st.container(key="info-card-billing-preview"):
        st.markdown("### :material/visibility: Live audit preview")
        st.caption(f"Selected project: {selected_project}")
        if result["status"] != "VALID":
            st.error(result["message"])
        else:
            st.metric(
                "Expected Cost", money(result["expected_cost"])
            )
            st.metric("Billed Amount", money(billed_amount))
            st.metric(
                "Discrepancy",
                money(result["discrepancy"]),
                delta=f"{result['discrepancy_percentage']:+.2f}%",
            )
            st.markdown(status_badge(result["audit_status"]))
            if result["audit_status"] == "Overbilling Detected":
                st.caption(
                    "The contractor billed more than the expected "
                    "cost. Check quantity and rate before paying."
                )
            elif result["audit_status"] == "Underbilling Detected":
                st.caption(
                    "The billed amount is below the expected cost. "
                    "Check whether some work is missing from the bill."
                )
            else:
                st.caption("Billed amount matches the expected cost.")

save_clicked = st.button(
    "Audit and Save Bill",
    icon=":material/receipt_long:",
    type="primary",
    width="stretch",
)

if save_clicked:
    if result["status"] != "VALID":
        show_error(result["message"])
    elif (
        not allow_duplicate
        and billing_exists(
            selected_project_id, quantity, rate, billed_amount
        )
    ):
        show_warning(
            "An identical billing audit already exists for this project. "
            "Tick the duplicate box only if this is a separate bill."
        )
    else:
        try:
            save_billing(
                selected_project_id,
                quantity,
                rate,
                billed_amount,
                result["expected_cost"],
                result["discrepancy"],
                result["audit_status"],
            )
            show_success("Billing audit completed and saved.")
            st.rerun()
        except ValueError as error:
            show_error(str(error))

st.divider()
section_title("folder_open", "Billing history")

billing_records = get_billing_records(selected_project_id)

if not billing_records:
    empty_state(
        "receipt_long",
        "No billing records found for this project.",
        "Audit your first bill using the form above.",
    )
else:
    total_billed = sum(record[4] for record in billing_records)
    total_expected = sum(record[5] for record in billing_records)
    total_discrepancy = sum(record[6] for record in billing_records)
    overbilling = sum(
        1 for record in billing_records if record[6] >= 0.01
    )

    kpi_cards([
        ("Total Audits", len(billing_records)),
        ("Total Billed", money(total_billed)),
        ("Total Expected", money(total_expected)),
        (
            "Net Discrepancy",
            money(total_discrepancy),
            f"{overbilling} overbilling case(s)",
        ),
    ])

    st.write("")
    with st.container(key="chart-card-billing-history"):
        st.markdown("**Discrepancy by billing record (₹)**")
        chart_data = pd.DataFrame({
            "Billing Record": [
                f"#{record[0]}" for record in billing_records
            ],
            "Discrepancy (₹)": [
                record[6] for record in billing_records
            ],
        })
        st.bar_chart(
            chart_data,
            x="Billing Record",
            y="Discrepancy (₹)",
            color="#DC2626",
            width="stretch",
        )

    section_title("list_alt", "All billing records")

    col1, col2 = st.columns([2, 1])
    with col1:
        search = st.text_input(
            "Search history",
            placeholder="Search by ID, amount, status or date",
            key="billing_search",
        )
    with col2:
        status_filter = st.selectbox(
            "Status filter",
            [
                "All",
                "Overbilling Detected",
                "Underbilling Detected",
                "Bill Verified",
            ],
            key="billing_status_filter",
        )

    history_rows = [
        {
            "Billing ID": b[0],
            "Project ID": f"PROJ-{b[1]:03d}",
            "Quantity (m³)": b[2],
            "Rate (₹)": b[3],
            "Billed Amount (₹)": b[4],
            "Expected Cost (₹)": b[5],
            "Discrepancy (₹)": b[6],
            "Difference (%)": (
                b[6] / b[5] * 100 if b[5] else 0
            ),
            "Audit Status": b[7],
            "Created At": b[8],
        }
        for b in billing_records
    ]
    visible_rows = search_rows(history_rows, search)
    if status_filter != "All":
        visible_rows = [
            row for row in visible_rows
            if row["Audit Status"] == status_filter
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
            key="billing_history_table",
            column_config={
                "Rate (₹)": st.column_config.NumberColumn(
                    format="₹%,.0f"
                ),
                "Billed Amount (₹)": st.column_config.NumberColumn(
                    format="₹%,.0f"
                ),
                "Expected Cost (₹)": st.column_config.NumberColumn(
                    format="₹%,.0f"
                ),
                "Discrepancy (₹)": st.column_config.NumberColumn(
                    format="₹%,.0f"
                ),
                "Difference (%)": st.column_config.NumberColumn(
                    format="%.2f%%"
                ),
            },
        )
    else:
        empty_state(
            "search",
            "No billing record matches your search or filter.",
            "Try a different word or choose Status filter: All.",
        )

st.caption("SiteSure AI | Construction Auditing Made Smarter")
