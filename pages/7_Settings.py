import streamlit as st

from src.settings import DEFAULT_SETTINGS, load_settings, save_settings
from src.ui import page_header, section_title


page_header(
    "settings",
    "Settings",
    "Choose a theme and layout, see a live preview, then save. "
    "Text stays readable in both Light and Dark mode.",
)

current = load_settings()

# Accent colours dark enough for white button text.
colors = {
    "Teal": "#0F766E",
    "Blue": "#2563EB",
    "Purple": "#7C3AED",
    "Green": "#047857",
    "Orange": "#C2410C",
    "Red": "#DC2626",
}

current_color_name = next(
    (name for name, value in colors.items()
     if value == current["accent_color"]),
    "Teal",
)

controls, preview = st.columns([3, 2])

with controls:
    section_title("palette", "Appearance")

    theme = st.radio(
        "Application theme",
        ["Light", "Dark"],
        horizontal=True,
        index=["Light", "Dark"].index(current["theme"]),
    )

    col1, col2 = st.columns(2)
    with col1:
        layout = st.selectbox(
            "Application layout",
            ["Wide", "Centered"],
            index=["Wide", "Centered"].index(current["layout"]),
        )
        font_size = st.selectbox(
            "Interface text size",
            ["Small", "Medium", "Large"],
            index=["Small", "Medium", "Large"].index(
                current["font_size"]
            ),
        )
    with col2:
        accent_name = st.selectbox(
            "Accent colour",
            list(colors.keys()),
            index=list(colors.keys()).index(current_color_name),
        )
        st.caption(
            f"Selected colour: {accent_name} ({colors[accent_name]})"
        )

    st.divider()
    section_title("explore", "Navigation")

    col1, col2 = st.columns(2)
    with col1:
        sidebar = st.radio(
            "Sidebar behaviour",
            ["Expanded", "Collapsed"],
            horizontal=True,
            index=["Expanded", "Collapsed"].index(current["sidebar"]),
        )
    with col2:
        landing_page = st.selectbox(
            "Default landing page",
            ["Home", "Dashboard", "Projects"],
            index=["Home", "Dashboard", "Projects"].index(
                current["landing_page"]
            ),
        )

    st.caption(
        "Layout, sidebar and landing page are applied when the app "
        "reruns after saving. Restart Streamlit if your browser "
        "keeps the old sidebar state."
    )

    st.divider()
    section_title(
        "notifications", "Notifications",
        "These switches control success, warning and error "
        "messages shown after saving records.",
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        success_notifications = st.toggle(
            "Success messages",
            value=current["success_notifications"],
        )
    with col2:
        warning_notifications = st.toggle(
            "Warning messages",
            value=current["warning_notifications"],
        )
    with col3:
        error_notifications = st.toggle(
            "Error messages",
            value=current["error_notifications"],
        )

with preview:
    section_title(
        "visibility", "Live preview",
        "This preview updates as you change the controls. "
        "Click Save preferences to apply it to the whole app.",
    )
    preview_key = (
        "preview-dark" if theme == "Dark" else "preview-light"
    )
    with st.container(key=preview_key):
        st.markdown("## SiteSure AI")
        st.write(
            "Construction Billing & Measurement Auditor — "
            f"{theme} theme, {accent_name} accent, "
            f"{font_size.lower()} text."
        )
        st.metric("Bills Audited", 5)
        st.caption("Caption text stays readable in this theme.")
        st.success("Bill Verified", icon=":material/check_circle:")
        st.warning("Underbilling Detected", icon=":material/warning:")
        st.error("Overbilling Detected", icon=":material/error:")
        st.button(
            "Primary button preview",
            type="primary",
            disabled=True,
            width="stretch",
        )
        st.text_input(
            "Example input",
            placeholder="Placeholder text is readable too",
            disabled=True,
        )

st.divider()

col1, col2 = st.columns(2)

with col1:
    if st.button(
        "Save preferences", icon=":material/save:", type="primary", width="stretch"
    ):
        updated = {
            "theme": theme,
            "layout": layout,
            "font_size": font_size,
            "accent_color": colors[accent_name],
            "sidebar": sidebar,
            "landing_page": landing_page,
            "success_notifications": success_notifications,
            "warning_notifications": warning_notifications,
            "error_notifications": error_notifications,
        }

        try:
            save_settings(updated)
            st.success("Preferences saved. Applying them now.")
            st.rerun()
        except OSError as error:
            st.error(f"Unable to save preferences: {error}")

with col2:
    if st.button("Reset to defaults", icon=":material/restart_alt:", width="stretch"):
        try:
            save_settings(DEFAULT_SETTINGS)
            st.success("Default preferences restored.")
            st.rerun()
        except OSError as error:
            st.error(f"Unable to restore defaults: {error}")

st.divider()
section_title("info", "Application information")

col1, col2, col3 = st.columns(3)
with col1:
    st.caption("Application Name")
    st.write("**SiteSure AI**")
with col2:
    st.caption("Application Type")
    st.write("**Construction Auditor**")
with col3:
    st.caption("Current Theme")
    st.write(f"**{current['theme']}**")

st.info(
    "Changing preferences does not modify or delete project, "
    "measurement or billing records."
)

st.caption("SiteSure AI | Construction Auditing Made Smarter")
