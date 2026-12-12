import streamlit as st

from src.calculations import analyze_measurement, audit_bill
from src.ui import page_header, section_title


page_header("dashboard", "Dashboard",
            "Quick measurement and billing calculations.")

section_title("straighten", "Measurement calculator")
length = st.number_input("Length (m)", min_value=0.0, value=5.0)
width = st.number_input("Width (m)", min_value=0.0, value=4.0)
height = st.number_input("Height (m)", min_value=0.0, value=3.0)
items = st.number_input("Number of items", min_value=1, value=2, step=1)
result = analyze_measurement(length, width, height, items)
st.metric("Calculated volume", f"{result['total_volume']:.2f} m³")

section_title("receipt_long", "Billing calculator")
quantity = st.number_input("Quantity (m³)", min_value=0.0, value=100.0)
rate = st.number_input("Rate (₹)", min_value=0.0, value=2000.0)
billed = st.number_input("Billed amount (₹)", min_value=0.0, value=220000.0)
audit = audit_bill(quantity, rate, billed)
st.metric("Expected cost", f"₹{audit['expected_cost']:,.2f}")
st.metric("Discrepancy", f"₹{audit['discrepancy']:,.2f}")
st.info(audit["audit_status"])
