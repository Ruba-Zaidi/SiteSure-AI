import streamlit as st
from database.db import create_table, save_project, get_projects
from src.calculations import calculate_volume, calculate_bill, calculate_discrepancy
create_table()
# Page configuration
st.set_page_config(
    page_title="SiteSure AI",
    page_icon="🏗️",
    layout="wide"
)

# Main heading
st.title("🏗️ SiteSure AI")
st.subheader("AI-Powered Construction Billing & Measurement Auditor")

st.write(
    "A smart platform to verify construction measurements, "
    "audit billing calculations, and identify discrepancies."
)
# Saved Projects
st.subheader("Saved Projects")

projects = get_projects()

if projects:

    st.dataframe(
        [
            {
                "Project ID": p[0],
                "Project Name": p[1],
                "Location": p[2],
                "Contractor": p[3],
                "Budget (₹)": p[4],
                "Created At": p[5]
            }
            for p in projects
        ],
        use_container_width=True
    )

else:
    st.info("No saved projects yet.")
st.divider()

# Dashboard metrics
st.header("Project Dashboard")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Projects", "0")

with col2:
    st.metric("Bills Audited", "0")

with col3:
    st.metric("Discrepancies Found", "0")

st.divider()

# Project information
st.header("Project Information")

st.info(
    "Welcome to SiteSure AI! "
    "Start by entering your construction project details."
)

project_name = st.text_input("Enter Project Name")

contractor_name = st.text_input("Enter Contractor Name")

location = st.text_input("Enter Project Location")

budget = st.number_input(
    "Enter Project Budget (₹)",
    min_value=0.0,
    value=0.0
)

if st.button("Save Project Details"):

    if project_name and contractor_name and location and budget > 0:

        save_project(
            project_name,
            location,
            contractor_name,
            budget
        )

        st.success("Project saved successfully!")

    else:
        st.warning("Please fill in all project details.")
st.divider()
# Measurement Verification

st.header("📏 Measurement Verification")

st.write("Calculate construction quantities automatically.")

col1, col2 = st.columns(2)

with col1:
    length = st.number_input("Length (metres)", min_value=0.0, value=5.0)

    width = st.number_input("Width (metres)", min_value=0.0, value=4.0)

with col2:
    height = st.number_input("Height (metres)", min_value=0.0, value=3.0)

    items = st.number_input("Number of Items", min_value=1, value=2)

if st.button("Calculate Measurement"):

    total_volume = calculate_volume(length, width, height, items)

    st.success("Measurement Calculated Successfully!")

    st.metric("Total Construction Volume", f"{total_volume:.2f} m³")
# Billing Audit

st.header("💰 Billing Audit")

st.write("Check construction costs and identify billing discrepancies.")

quantity = st.number_input(
    "Construction Quantity (m³)",
    min_value=0.0,
    value=100.0
)

rate = st.number_input(
    "Rate per m³ (₹)",
    min_value=0.0,
    value=2000.0
)

billed_amount = st.number_input(
    "Contractor's Billed Amount (₹)",
    min_value=0.0,
    value=220000.0
)

if st.button("Audit Bill"):

    expected_cost = calculate_bill(quantity, rate)

    difference = calculate_discrepancy(billed_amount, expected_cost)

    st.subheader("Billing Audit Results")

    st.metric("Expected Cost", f"₹{expected_cost:,.2f}")

    st.metric("Billed Amount", f"₹{billed_amount:,.2f}")

    st.metric("Discrepancy", f"₹{difference:,.2f}")

    if difference > 0:
        st.error("Overbilling Detected!")

    elif difference < 0:
        st.warning("Underbilling Detected!")

    else:
        st.success("Bill Verified! No Discrepancy Found.")
# Future modules
st.header("Audit Modules")

col1, col2 = st.columns(2)

with col1:
    st.subheader("📏 Measurement Verification")
    st.write("Verify construction measurements and quantities.")

with col2:
    st.subheader("💰 Billing Audit")
    st.write("Check billing calculations and identify errors.")

st.divider()

st.caption("SiteSure AI | Construction Auditing Made Smarter")