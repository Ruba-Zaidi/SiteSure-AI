import streamlit as st

from database.db import (
    create_table,
    delete_project,
    get_project_performance,
    get_project_record_counts,
    get_projects,
    save_project,
    update_project,
)
from src.insights import budget_used_percent, project_health
from src.settings import show_error, show_success, show_warning
from src.ui import (
    empty_state,
    kpi_cards,
    money,
    money_short,
    page_header,
    section_title,
    status_badge,
)


create_table()

page_header(
    "folder",
    "Project Management",
    "Create projects, check budget use and health, then edit or "
    "delete records safely.",
)

projects = get_projects()
performance = {
    row[0]: row for row in get_project_performance()
}

total_budget = sum(p[4] or 0 for p in projects)
total_billed = sum(row[6] for row in performance.values())

kpi_cards([
    ("Total Projects", len(projects)),
    ("Total Budget", money_short(total_budget)),
    ("Total Billed", money(total_billed)),
    (
        "Overall Budget Used",
        f"{budget_used_percent(total_billed, total_budget):.1f}%",
    ),
])

st.write("")

saved_tab, create_tab, edit_tab, delete_tab = st.tabs([
    ":material/list_alt: Saved Projects",
    ":material/add_circle: Create Project",
    ":material/edit: Edit Project",
    ":material/delete: Delete Project",
])

with saved_tab:
    section_title("list_alt", "Saved projects")

    if not projects:
        empty_state(
            "folder",
            "No projects have been created yet.",
            "Use the Create Project tab to add your first project.",
        )
    else:
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            search = st.text_input(
                "Search project, location or contractor",
                placeholder="Example: Metro, Delhi or ABC",
            )
        with col2:
            health_filter = st.selectbox(
                "Health filter",
                ["All", "Healthy", "Watch", "At Risk", "No data yet"],
            )
        with col3:
            sort_by = st.selectbox(
                "Sort by",
                [
                    "Newest first",
                    "Project name",
                    "Budget (high to low)",
                    "Budget used (high to low)",
                ],
            )

        cards = []
        for project in projects:
            row = performance.get(project[0])
            billed = row[6] if row else 0
            health = project_health(
                budget=project[4],
                billed_amount=billed,
                expected_cost=row[7] if row else 0,
                billing_records=row[5] if row else 0,
                measurements=row[3] if row else 0,
            )
            cards.append({
                "project": project,
                "row": row,
                "billed": billed,
                "health": health,
                "budget_used": budget_used_percent(billed, project[4]),
            })

        if search.strip():
            word = search.strip().lower()
            cards = [
                card for card in cards
                if word in str(card["project"][1]).lower()
                or word in str(card["project"][2]).lower()
                or word in str(card["project"][3]).lower()
            ]

        if health_filter != "All":
            cards = [
                card for card in cards
                if card["health"]["status"] == health_filter
            ]

        if sort_by == "Project name":
            cards.sort(key=lambda card: str(card["project"][1]).lower())
        elif sort_by == "Budget (high to low)":
            cards.sort(
                key=lambda card: card["project"][4] or 0, reverse=True
            )
        elif sort_by == "Budget used (high to low)":
            cards.sort(
                key=lambda card: card["budget_used"], reverse=True
            )

        st.caption(f"Showing {len(cards)} of {len(projects)} project(s).")

        if not cards:
            empty_state(
                "search",
                "No project matches your search or filter.",
                "Try a different word or choose Health filter: All.",
            )

        for start in range(0, len(cards), 2):
            columns = st.columns(2)
            for column, card in zip(columns, cards[start:start + 2]):
                project = card["project"]
                row = card["row"]
                health = card["health"]
                with column:
                    with st.container(
                        key=f"info-card-project-{project[0]}"
                    ):
                        st.markdown(
                            f"### {project[1]} "
                            f"{status_badge(health['status'])}"
                        )
                        st.caption(
                            f"PROJ-{project[0]:03d} · {project[2]} "
                            f"· {project[3]}"
                        )
                        col_a, col_b, col_c = st.columns(3)
                        col_a.metric("Budget", money_short(project[4]))
                        col_b.metric("Billed", money_short(card["billed"]))
                        col_c.metric(
                            "Health",
                            (
                                f"{health['score']}/100"
                                if health["score"] is not None else "—"
                            ),
                        )
                        st.caption(
                            f"Budget used: {card['budget_used']:.1f}% · "
                            f"{row[3] if row else 0} measurements · "
                            f"{row[5] if row else 0} billing audits"
                        )
                        st.progress(
                            min(card["budget_used"] / 100, 1.0)
                        )
                        st.caption(health["reasons"][0])

with create_tab:
    section_title(
        "", "Create a new project",
        "Duplicate project name + location + contractor is blocked.",
    )

    with st.form("project_form"):
        col1, col2 = st.columns(2)

        with col1:
            project_name = st.text_input(
                "Project Name", placeholder="Example: Metro City"
            )
            contractor_name = st.text_input(
                "Contractor Name", placeholder="Example: ABC Construction"
            )

        with col2:
            location = st.text_input(
                "Project Location", placeholder="Example: Delhi"
            )
            budget = st.number_input(
                "Project Budget (₹)",
                min_value=0.0,
                value=0.0,
                step=10000.0,
            )

        submitted = st.form_submit_button(
            "Save Project", icon=":material/save:", type="primary", width="stretch"
        )

    if submitted:
        try:
            save_project(
                project_name, location, contractor_name, budget
            )
            show_success("Project saved successfully.")
            st.rerun()
        except ValueError as error:
            show_error(str(error))

with edit_tab:
    section_title("edit", "Edit a project")

    if projects:
        options = {
            f"PROJ-{p[0]:03d} - {p[1]}": p for p in projects
        }
        selected_label = st.selectbox(
            "Select a project to edit",
            list(options.keys()),
            key="edit_project_selection",
        )
        selected = options[selected_label]

        with st.form("edit_project_form"):
            st.caption(f"Editing PROJ-{selected[0]:03d}")
            col1, col2 = st.columns(2)

            with col1:
                edit_name = st.text_input(
                    "Project Name", value=str(selected[1] or "")
                )
                edit_contractor = st.text_input(
                    "Contractor Name", value=str(selected[3] or "")
                )

            with col2:
                edit_location = st.text_input(
                    "Project Location", value=str(selected[2] or "")
                )
                edit_budget = st.number_input(
                    "Project Budget (₹)",
                    min_value=0.0,
                    value=float(selected[4] or 0),
                    step=10000.0,
                )

            update_submitted = st.form_submit_button(
                "Update Project", icon=":material/save:", type="primary", width="stretch"
            )

        if update_submitted:
            try:
                update_project(
                    selected[0],
                    edit_name,
                    edit_location,
                    edit_contractor,
                    edit_budget,
                )
                show_success("Project updated successfully.")
                st.rerun()
            except ValueError as error:
                show_error(str(error))
    else:
        empty_state(
            "folder",
            "Create a project before editing one.",
            "Use the Create Project tab first.",
        )

with delete_tab:
    section_title("delete", "Delete a project")

    if projects:
        options = {
            f"PROJ-{p[0]:03d} - {p[1]}": p[0] for p in projects
        }
        selected_label = st.selectbox(
            "Select a project to delete",
            list(options.keys()),
            key="delete_project_selection",
        )
        project_id = options[selected_label]
        measurement_count, billing_count = get_project_record_counts(
            project_id
        )

        st.warning(
            f"This will also delete {measurement_count} measurement "
            f"record(s) and {billing_count} billing record(s) for "
            "this project. This cannot be undone."
        )

        confirm_delete = st.checkbox(
            "I understand and want to delete this project and its records."
        )

        if st.button("Delete Selected Project", icon=":material/delete:", type="primary"):
            if confirm_delete:
                delete_project(project_id)
                show_success("Project and its records were deleted.")
                st.rerun()
            else:
                show_warning("Please tick the confirmation box first.")
    else:
        empty_state(
            "folder",
            "There are no projects available to delete.",
            "Create a project first from the Create Project tab.",
        )

st.caption("SiteSure AI | Construction Auditing Made Smarter")
