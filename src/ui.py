"""
Small shared UI helpers for SiteSure AI (SiteSure AI).

Why this file exists:
Streamlit's own header, inputs, dropdowns, tables and charts
can follow the computer's light/dark setting, so in Light Mode
some text can be hard to see. Here the whole theme is defined
in one place:

* .streamlit/config.toml gives Streamlit a fixed light base theme,
  so its built-in widgets always start from readable colours.
* apply_theme() below then paints the chosen Light or Dark theme
  over every part of the page: header, sidebar, cards, inputs,
  buttons, tabs, alerts, tables and charts.

The pages themselves still use normal Streamlit components
(metrics, columns, tabs, forms, charts). This file only holds
the colours, a few repeated building blocks, and a few repeated
building blocks used by the pages.
"""

import streamlit as st


# One palette per theme. "surface" is the card colour and
# "sidebar" is always a deep navy so the menu is easy to spot.
THEMES = {
    "Light": {
        "background": "#F4F7FA",
        "surface": "#FFFFFF",
        "sidebar": "#102A43",
        "sidebar_text": "#F4F8FC",
        "sidebar_muted": "#B9CCDE",
        "text": "#1F2D3D",
        "muted": "#4E6379",
        "border": "#C4D3E0",
        "input_background": "#FFFFFF",
        "hero_start": "#102A43",
        "hero_end": "#0F766E",
        "chart_card": "#FFFFFF",
    },
    "Dark": {
        "background": "#0E1622",
        "surface": "#1A2739",
        "sidebar": "#0A1B2E",
        "sidebar_text": "#F2F7FC",
        "sidebar_muted": "#A9BFD4",
        "text": "#F1F5F9",
        "muted": "#B7C7D8",
        "border": "#38506B",
        "input_background": "#13202F",
        "hero_start": "#0A1B2E",
        "hero_end": "#115E59",
        "chart_card": "#F7FAFC",
    },
}

FONT_SIZES = {"Small": "14px", "Medium": "16px", "Large": "18px"}


def apply_theme(settings):
    """Paint the saved Light/Dark theme over the whole app."""
    colours = THEMES.get(settings["theme"], THEMES["Light"])
    accent = settings["accent_color"]
    font_size = FONT_SIZES.get(settings["font_size"], "16px")

    st.markdown(
        f"""
        <style>
        /* ---------- Page and header ---------- */
        .stApp {{
            background-color: {colours["background"]};
            color: {colours["text"]};
            font-size: {font_size};
        }}
        [data-testid="stHeader"] {{
            background-color: {colours["background"]} !important;
            color: {colours["text"]} !important;
        }}
        [data-testid="stToolbar"],
        [data-testid="stToolbar"] button,
        [data-testid="stToolbar"] a,
        [data-testid="stDecoration"] {{
            color: {colours["text"]} !important;
        }}
        [data-testid="stMainBlockContainer"] {{
            padding-top: 2.2rem;
        }}

        /* ---------- Normal text ---------- */
        .stApp h1, .stApp h2, .stApp h3, .stApp h4,
        .stApp p, .stApp li, .stApp label,
        .stApp [data-testid="stMarkdownContainer"] {{
            color: {colours["text"]};
        }}
        .stApp a {{ color: {accent}; }}
        .stApp [data-testid="stCaptionContainer"],
        .stApp [data-testid="stCaptionContainer"] p {{
            color: {colours["muted"]} !important;
            opacity: 1 !important;
        }}
        .stApp hr {{ border-color: {colours["border"]} !important; }}

        /* ---------- Sidebar: deep navy in both themes ---------- */
        [data-testid="stSidebar"] {{
            background-color: {colours["sidebar"]} !important;
        }}
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] span,
        [data-testid="stSidebar"] a {{
            color: {colours["sidebar_text"]} !important;
        }}
        [data-testid="stSidebar"] [data-testid="stCaptionContainer"],
        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {{
            color: {colours["sidebar_muted"]} !important;
        }}
        [data-testid="stSidebarNav"] a {{
            border-radius: 0.55rem;
            margin: 0.12rem 0.35rem;
        }}
        [data-testid="stSidebarNav"] a:hover {{
            background-color: rgba(255, 255, 255, 0.12) !important;
        }}
        [data-testid="stSidebarNav"] a[aria-current="page"] {{
            background-color: {accent} !important;
        }}
        [data-testid="stSidebarNav"] a[aria-current="page"] span {{
            color: #FFFFFF !important;
            font-weight: 700;
        }}
        [data-testid="stSidebarCollapseButton"] button,
        [data-testid="stExpandSidebarButton"] {{
            color: {colours["text"]} !important;
        }}

        /* ---------- Page hero header (every page) ---------- */
        [class*="st-key-page-hero"] {{
            background: linear-gradient(
                120deg, {colours["hero_start"]}, {colours["hero_end"]}
            );
            border-radius: 1rem;
            padding: 1.4rem 1.6rem 1.15rem 1.6rem;
            margin-bottom: 1.2rem;
            box-shadow: 0 8px 22px rgba(16, 42, 67, 0.22);
        }}
        [class*="st-key-page-hero"] h1,
        [class*="st-key-page-hero"] h2,
        [class*="st-key-page-hero"] p,
        [class*="st-key-page-hero"] span {{
            color: #FFFFFF !important;
        }}
        [class*="st-key-page-hero"] [data-testid="stCaptionContainer"],
        [class*="st-key-page-hero"] [data-testid="stCaptionContainer"] p {{
            color: #D9E9F2 !important;
        }}

        /* ---------- KPI and content cards ---------- */
        [class*="st-key-kpi-card"],
        [class*="st-key-info-card"] {{
            background-color: {colours["surface"]};
            border: 1px solid {colours["border"]};
            border-top: 4px solid {accent};
            border-radius: 0.85rem;
            padding: 0.85rem 1rem 0.55rem 1rem;
            box-shadow: 0 3px 10px rgba(16, 42, 67, 0.08);
            height: 100%;
        }}
        [data-testid="stMetricLabel"],
        [data-testid="stMetricLabel"] p {{
            color: {colours["muted"]} !important;
            font-weight: 600;
        }}
        [data-testid="stMetricValue"] {{
            color: {colours["text"]} !important;
        }}
        [data-testid="stMetricDelta"] {{ opacity: 1 !important; }}
        [data-testid="stVerticalBlockBorderWrapper"] {{
            border-color: {colours["border"]} !important;
            border-radius: 0.85rem;
        }}

        /* Charts and tables are drawn with the light base theme,
           so they sit on a light card in both themes. That keeps
           axis labels and cell text readable in Dark Mode too. */
        [class*="st-key-chart-card"] {{
            background-color: {colours["chart_card"]};
            border: 1px solid {colours["border"]};
            border-radius: 0.85rem;
            padding: 0.7rem 0.9rem 0.3rem 0.9rem;
        }}
        [class*="st-key-chart-card"] h1,
        [class*="st-key-chart-card"] h2,
        [class*="st-key-chart-card"] h3,
        [class*="st-key-chart-card"] p,
        [class*="st-key-chart-card"] label,
        [class*="st-key-chart-card"] span {{
            color: #1F2D3D !important;
        }}
        [data-testid="stDataFrame"] {{
            border: 1px solid {colours["border"]};
            border-radius: 0.6rem;
        }}

        /* ---------- Inputs, selects and dropdowns ---------- */
        .stApp input, .stApp textarea {{
            background-color: {colours["input_background"]} !important;
            color: {colours["text"]} !important;
            border-color: {colours["border"]} !important;
        }}
        .stApp input::placeholder, .stApp textarea::placeholder {{
            color: {colours["muted"]} !important;
            opacity: 1 !important;
        }}
        .stApp [data-baseweb="select"] > div {{
            background-color: {colours["input_background"]} !important;
            border-color: {colours["border"]} !important;
            color: {colours["text"]} !important;
        }}
        .stApp [data-baseweb="select"] span,
        .stApp [data-baseweb="select"] svg {{
            color: {colours["text"]} !important;
            fill: {colours["text"]} !important;
        }}
        [data-baseweb="popover"] [role="listbox"],
        [data-baseweb="menu"] {{
            background-color: {colours["surface"]} !important;
        }}
        [data-baseweb="popover"] [role="option"],
        [data-baseweb="menu"] li {{
            background-color: {colours["surface"]} !important;
            color: {colours["text"]} !important;
        }}
        [data-baseweb="popover"] [role="option"]:hover,
        [data-baseweb="menu"] li:hover {{
            background-color: {colours["background"]} !important;
        }}
        .stApp input[type="radio"],
        .stApp input[type="checkbox"] {{
            accent-color: {accent};
        }}
        .stApp button:disabled,
        .stApp input:disabled {{
            color: {colours["muted"]} !important;
            opacity: 0.75 !important;
        }}

        /* ---------- Buttons, tabs, expanders, alerts ---------- */
        .stButton > button,
        .stDownloadButton > button,
        .stFormSubmitButton > button,
        [data-testid="stPageLink"] a {{
            background-color: {colours["surface"]} !important;
            color: {colours["text"]} !important;
            border: 1.5px solid {accent} !important;
            border-radius: 0.6rem;
            font-weight: 600;
        }}
        .stApp button[kind^="primary"],
        .stApp [data-testid="stBaseButton-primary"] {{
            background-color: {accent} !important;
            border-color: {accent} !important;
            color: #FFFFFF !important;
        }}
        .stApp button[kind^="primary"] p,
        .stApp [data-testid="stBaseButton-primary"] p {{
            color: #FFFFFF !important;
        }}
        .stApp [role="tab"] {{
            color: {colours["muted"]} !important;
            font-weight: 600;
        }}
        .stApp [role="tab"][aria-selected="true"] {{
            color: {accent} !important;
            border-bottom: 3px solid {accent} !important;
        }}
        [data-testid="stExpander"] {{
            background-color: {colours["surface"]};
            border: 1px solid {colours["border"]} !important;
            border-radius: 0.7rem;
        }}
        [data-testid="stExpander"] summary,
        [data-testid="stExpander"] summary p,
        [data-testid="stExpander"] summary svg {{
            color: {colours["text"]} !important;
            fill: {colours["text"]} !important;
        }}
        [data-testid="stAlert"] {{
            border-radius: 0.7rem;
            border: 1px solid {colours["border"]};
        }}
        [data-testid="stAlert"] p,
        [data-testid="stAlert"] span {{
            color: #1F2D3D !important;
        }}
        [data-testid="stProgress"] > div > div {{
            background-color: {colours["border"]} !important;
        }}
        [data-testid="stProgress"] > div > div > div {{
            background-color: {accent} !important;
        }}

        /* ---------- Settings live preview ---------- */
        [class*="st-key-preview-light"] {{
            background-color: #F4F7FA;
            border: 1px solid #C4D3E0;
            border-radius: 0.85rem;
            padding: 1rem 1.1rem;
        }}
        [class*="st-key-preview-light"] h1,
        [class*="st-key-preview-light"] h2,
        [class*="st-key-preview-light"] h3,
        [class*="st-key-preview-light"] p,
        [class*="st-key-preview-light"] label,
        [class*="st-key-preview-light"] span {{
            color: #1F2D3D !important;
        }}
        [class*="st-key-preview-dark"] {{
            background-color: #0E1622;
            border: 1px solid #38506B;
            border-radius: 0.85rem;
            padding: 1rem 1.1rem;
        }}
        [class*="st-key-preview-dark"] h1,
        [class*="st-key-preview-dark"] h2,
        [class*="st-key-preview-dark"] h3,
        [class*="st-key-preview-dark"] p,
        [class*="st-key-preview-dark"] label,
        [class*="st-key-preview-dark"] span {{
            color: #F1F5F9 !important;
        }}
        /* Final overrides: alerts always keep dark text on
           their light coloured background, in both themes. */
        .stApp [data-testid="stAlert"],
        .stApp [data-testid="stAlert"] p,
        .stApp [data-testid="stAlert"] span,
        .stApp [data-testid="stAlert"] div {{
            color: #1F2D3D !important;
        }}
        .stApp input:disabled, .stApp textarea:disabled {{
            background-color: {colours["input_background"]} !important;
            color: {colours["muted"]} !important;
            -webkit-text-fill-color: {colours["muted"]} !important;
        }}
        .stApp input:disabled::placeholder {{
            color: {colours["muted"]} !important;
            opacity: 1 !important;
        }}

        /* The scroll-fix helper is a 1x1 invisible iframe.
           It must NOT be display:none: some Chrome builds defer
           loading hidden iframes, so the script never runs and
           scrolling sticks again. Keep it technically visible
           but tiny, transparent and click-through instead. */
        [data-testid="stElementContainer"]:has(
            iframe[title="st.iframe"],
            iframe[title="streamlit_components.v1.html"]
        ) {{
            position: fixed !important;
            left: 0 !important;
            bottom: 0 !important;
            width: 1px !important;
            height: 1px !important;
            margin: 0 !important;
            padding: 0 !important;
            opacity: 0.01 !important;
            pointer-events: none !important;
            z-index: -1 !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )




def page_header(icon, title, subtitle):
    """Coloured banner at the top of every page.

    ``icon`` is a Material Symbols name such as "straighten".
    """
    with st.container(key="page-hero"):
        st.title(f":material/{icon}: {title}")
        st.caption(subtitle)


def kpi_cards(cards):
    """
    Row of KPI cards. Each card is (label, value) or
    (label, value, small_note).
    """
    # Key includes the labels so two KPI rows on one page
    # never create duplicate element keys.
    row_name = "-".join(
        "".join(ch for ch in card[0].lower() if ch.isalnum())
        for card in cards
    )
    columns = st.columns(len(cards))
    for index, (column, card) in enumerate(zip(columns, cards)):
        label, value = card[0], card[1]
        note = card[2] if len(card) > 2 else None
        with column:
            with st.container(key=f"kpi-card-{row_name}-{index}"):
                st.metric(label, value)
                if note:
                    st.caption(note)


def section_title(icon, title, caption=None):
    st.subheader(f":material/{icon}: {title}")
    if caption:
        st.caption(caption)


def status_badge(status):
    """Coloured markdown badge text for a status word."""
    colours = {
        "Healthy": "green",
        "NORMAL": "green",
        "Verified": "green",
        "Bill Verified": "green",
        "Watch": "orange",
        "REVIEW": "orange",
        "Underbilling Detected": "orange",
        "At Risk": "red",
        "HIGH": "red",
        "Overbilling Detected": "red",
        "No billing yet": "blue",
        "No data yet": "blue",
    }
    icons = {
        "green": "check_circle", "orange": "warning",
        "red": "error", "blue": "info",
    }
    colour = colours.get(status, "blue")
    return f":{colour}[:material/{icons[colour]}: **{status}**]"


def money(amount):
    return f"₹{float(amount or 0):,.0f}"


def empty_state(icon, message, action=None):
    with st.container(border=True):
        st.markdown(f"### :material/{icon}:")
        st.write(message)
        if action:
            st.caption(action)


def money_short(amount):
    """Short Indian-format money for cards: ₹50.0 L, ₹50 Cr."""
    amount = float(amount or 0)
    if abs(amount) >= 10000000:
        return f"₹{amount / 10000000:,.1f} Cr"
    if abs(amount) >= 100000:
        return f"₹{amount / 100000:,.1f} L"
    return money(amount)
