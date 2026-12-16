import streamlit as st

from database.db import create_table
from src.demo_data import seed_demo_data_if_needed
from src.settings import load_settings
from src.ui import apply_theme


settings = load_settings()

# Create tables, and load demo data only on Streamlit Cloud
# (or when SITESURE_SEED_DEMO=1) into an empty database.
create_table()
seed_demo_data_if_needed()

st.set_page_config(
    page_title="SiteSure AI",
    page_icon="assets/logo.png",
    layout=settings["layout"].lower(),
    initial_sidebar_state=settings["sidebar"].lower(),
)

# Readable Light/Dark colours everywhere,
# including Streamlit's own header, sidebar and widgets.
# The colour rules live in src/ui.py so this file stays short.
apply_theme(settings)

# Logo in the sidebar/header and a clear app name in the menu.
st.logo("assets/logo.png", size="large")
st.sidebar.markdown("## SiteSure AI")
st.sidebar.caption(
    "Construction Billing & Measurement Auditor"
)

home = st.Page(
    "pages/1_Home.py",
    title="Home",
    icon=":material/home:",
    default=settings["landing_page"] == "Home",
)
dashboard = st.Page(
    "pages/2_Dashboard.py",
    title="Dashboard",
    icon=":material/dashboard:",
    default=settings["landing_page"] == "Dashboard",
)
projects = st.Page(
    "pages/3_Projects.py",
    title="Projects",
    icon=":material/folder:",
    default=settings["landing_page"] == "Projects",
)
measurement = st.Page(
    "pages/4_Measurement.py",
    title="Measurement Verification",
    icon=":material/straighten:",
)
billing = st.Page(
    "pages/5_Billing.py",
    title="Billing Audit",
    icon=":material/receipt_long:",
)
reports = st.Page(
    "pages/6_Reports.py",
    title="Reports & Export",
    icon=":material/assessment:",
)
settings_page = st.Page(
    "pages/7_Settings.py",
    title="Settings",
    icon=":material/settings:",
)

navigation = st.navigation([
    home,
    dashboard,
    projects,
    measurement,
    billing,
    reports,
    settings_page,
])

st.sidebar.divider()
st.sidebar.caption(
    "Tip: an anomaly flag means “please check this record”. "
    "It does not prove fraud."
)

navigation.run()
