"""
Demo data for SiteSure AI.

Streamlit Community Cloud storage is temporary, so a freshly
deployed app would start with an empty database. When the app
is running on Streamlit Cloud (or SITESURE_SEED_DEMO=1 is set)
and there are no projects yet, this module loads the same demo
projects used by scripts/create_demo_data.py. It never runs
when projects already exist, so real/local data is not touched.
"""

import os
from pathlib import Path

from database.db import (
    create_table,
    get_projects,
    save_billing,
    save_measurement,
    save_project,
)
from src.calculations import audit_bill, calculate_volume


def _add_measurement(project_id, length, width, height, items,
                     reported=None):
    volume = calculate_volume(length, width, height, items)
    save_measurement(
        project_id, length, width, height, volume,
        items=items, reported_volume=reported,
    )


def _add_bill(project_id, quantity, rate, billed_amount):
    result = audit_bill(quantity, rate, billed_amount)
    save_billing(
        project_id, quantity, rate, billed_amount,
        result["expected_cost"], result["discrepancy"],
        result["audit_status"],
    )


def seed_demo_data():
    """Load demo projects. Returns False if data already exists."""
    create_table()
    if get_projects():
        return False

    smart_city = save_project(
        "Smart City Building", "Lucknow", "ABC Construction", 5000000
    )
    hybrid_city = save_project(
        "Hybrid City", "Pratapgarh", "XYZ Construction", 4500000
    )
    metro_city = save_project(
        "Metro City", "Delhi", "Birla Constructions", 500000000
    )

    # Fourteen records let the Dashboard demonstrate Isolation Forest.
    smart_measurements = [
        (5.0, 4.0, 3.0, 2, 121.0), (5.2, 4.1, 3.0, 2, 128.0),
        (4.8, 3.9, 3.1, 2, 116.0), (5.1, 4.0, 2.9, 2, 118.5),
        (5.0, 4.2, 3.0, 2, 126.0), (4.9, 4.0, 3.2, 2, 125.5),
        (5.3, 4.0, 3.0, 2, 127.0), (5.0, 3.8, 3.0, 2, 114.0),
        (4.7, 4.1, 3.0, 2, 115.6), (5.1, 4.1, 3.1, 2, 129.6),
        (5.0, 4.0, 3.0, 1, 60.0), (5.2, 4.2, 3.0, 1, 65.5),
        (4.8, 4.0, 3.0, 1, 57.6),
        (9.5, 7.0, 5.0, 4, 1400.0),  # Deliberate unusual record
    ]
    for values in smart_measurements:
        _add_measurement(smart_city, *values)

    hybrid_measurements = [
        (6.0, 4.5, 3.2, 1, 86.4), (6.2, 4.4, 3.1, 1, 84.6),
        (5.8, 4.6, 3.0, 2, 160.0), (6.1, 4.5, 3.3, 1, 90.6),
        (5.9, 4.3, 3.2, 2, 162.4), (6.0, 4.5, 3.2, 1, 88.0),
    ]
    for values in hybrid_measurements:
        _add_measurement(hybrid_city, *values)

    _add_measurement(metro_city, 8.0, 6.0, 4.0, 2, 384.0)
    _add_measurement(metro_city, 8.2, 6.1, 4.0, 2, 400.2)

    _add_bill(smart_city, 100, 2000, 220000)   # Overbilling
    _add_bill(smart_city, 80, 2100, 168000)    # Verified
    _add_bill(smart_city, 60, 1900, 108000)    # Underbilling
    _add_bill(hybrid_city, 120, 1800, 226800)  # Overbilling
    _add_bill(hybrid_city, 90, 1750, 157500)   # Verified
    # Metro City intentionally has no billing records.
    return True


def seed_demo_data_if_needed():
    """
    Seed only on Streamlit Cloud or when explicitly requested,
    and only into an empty database.
    """
    on_cloud = Path("/mount/src").exists()
    requested = os.environ.get("SITESURE_SEED_DEMO") == "1"
    if not (on_cloud or requested):
        return False
    return seed_demo_data()
