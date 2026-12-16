"""
Create safe demo data in database/demo_sitesure.db.

Run from the project folder:
    python scripts/create_demo_data.py

This script never uses the real sitesure.db file. If demo projects
already exist, it stops instead of adding duplicates.
"""

import os
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).parent.parent
DEMO_DB = PROJECT_ROOT / "database" / "demo_sitesure.db"

os.environ["SITESURE_DB_PATH"] = str(DEMO_DB)
sys.path.insert(0, str(PROJECT_ROOT))

from src.demo_data import seed_demo_data  # noqa: E402


def main():
    if not seed_demo_data():
        print("Demo data already exists. Nothing was changed.")
        print(f"Demo database: {DEMO_DB}")
        return

    print("Demo data created successfully.")
    print(f"Demo database: {DEMO_DB}")
    print("Run the demo with:")
    print("  Windows PowerShell:")
    print('    $env:SITESURE_DB_PATH = "database\\demo_sitesure.db"')
    print("    streamlit run app.py --server.port 8502")
    print("  macOS/Linux:")
    print(
        "    SITESURE_DB_PATH=database/demo_sitesure.db "
        "streamlit run app.py --server.port 8502"
    )


if __name__ == "__main__":
    main()
