import json
from pathlib import Path

import streamlit as st


SETTINGS_DIR = Path(__file__).parent.parent / "config"
SETTINGS_FILE = SETTINGS_DIR / "settings.json"

DEFAULT_SETTINGS = {
    "theme": "Light",
    "layout": "Wide",
    "font_size": "Medium",
    "accent_color": "#0F766E",
    "sidebar": "Expanded",
    "landing_page": "Home",
    "success_notifications": True,
    "warning_notifications": True,
    "error_notifications": True,
}

# These lists are also used to repair an old or edited settings file.
ALLOWED_VALUES = {
    "theme": ["Light", "Dark"],
    "layout": ["Wide", "Centered"],
    "font_size": ["Small", "Medium", "Large"],
    "sidebar": ["Expanded", "Collapsed"],
    "landing_page": ["Home", "Dashboard", "Projects"],
}


def load_settings():
    """Load saved preferences, using defaults for missing values."""
    settings = DEFAULT_SETTINGS.copy()

    try:
        if SETTINGS_FILE.exists():
            with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
                saved = json.load(file)

            if isinstance(saved, dict):
                for key in DEFAULT_SETTINGS:
                    if key in saved:
                        settings[key] = saved[key]
    except (OSError, json.JSONDecodeError):
        pass

    for key, allowed in ALLOWED_VALUES.items():
        if settings[key] not in allowed:
            settings[key] = DEFAULT_SETTINGS[key]

    accent = str(settings["accent_color"])
    if len(accent) != 7 or not accent.startswith("#"):
        settings["accent_color"] = DEFAULT_SETTINGS["accent_color"]

    for key in [
        "success_notifications",
        "warning_notifications",
        "error_notifications",
    ]:
        settings[key] = bool(settings[key])

    return settings


def save_settings(settings):
    SETTINGS_DIR.mkdir(parents=True, exist_ok=True)

    with open(SETTINGS_FILE, "w", encoding="utf-8") as file:
        json.dump(settings, file, indent=4)
        file.write("\n")


def show_success(message):
    if load_settings()["success_notifications"]:
        st.success(message)


def show_warning(message):
    if load_settings()["warning_notifications"]:
        st.warning(message)


def show_error(message):
    if load_settings()["error_notifications"]:
        st.error(message)
