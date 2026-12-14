import streamlit as st

from database.db import create_table, get_billing_records, get_projects, save_billing
from src.calculations import audit_bill
from src.ui import page_header, section_title


create_table()
page_header("receipt_long", "Billing Audit",
            "Compare contractor bills with expected cost.")
projects = get_projects()
if not projects:
    st.warning("Create a project first.")
    st.stop()

labels = {f"PROJ-{p[0]:03d} - {p[1]}": p[0] for p in projects}
selected = st.selectbox("Select project", list(labels))
project_id = labels[selected]

section_title("add_circle", "Audit a bill")
quantity = st.number_input("Quantity (m³)", min_value=0.0, value=100.0)
rate = st.number_input("Rate (₹)", min_value=0.0, value=2000.0)
billed = st.number_input("Billed amount (₹)", min_value=0.0, value=220000.0)
audit = audit_bill(quantity, rate, billed)
st.metric("Expected cost", f"₹{audit['expected_cost']:,.2f}")
st.metric("Discrepancy", f"₹{audit['discrepancy']:,.2f}")
st.info(audit["audit_status"])
if st.button("Save billing record"):
    try:
        save_billing(project_id, quantity, rate, billed,
                     audit["expected_cost"], audit["discrepancy"],
                     audit["audit_status"])
        st.success("Billing record saved successfully.")
        st.rerun()
    except ValueError as error:
        st.error(str(error))

section_title("history", "Billing history")
rows = get_billing_records(project_id)
if rows:
    st.dataframe(rows, use_container_width=True, hide_index=True)
else:
    st.info("No billing records saved for this project yet.")
