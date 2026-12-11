import streamlit as st

from src.ui import page_header


page_header("receipt_long", "Billing Audit", "Compare billed amounts with expected cost")
st.info("Billing records will be added in the next steps.")
