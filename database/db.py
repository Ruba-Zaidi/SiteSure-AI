import math
import os
import sqlite3
from pathlib import Path


# The database normally lives beside this file. Tests and the demo
# script can use a different file through SITESURE_DB_PATH, so they
# never touch the real project database by mistake.
DEFAULT_DB_PATH = Path(__file__).parent / "sitesure.db"


def get_database_path():
    return Path(os.environ.get("SITESURE_DB_PATH", DEFAULT_DB_PATH))


def get_connection():
    db_path = get_database_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(db_path)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def _clean_text(value):
    return str(value or "").strip()


def _is_positive_number(value):
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
        and value > 0
    )


def _validate_project(project_name, location, contractor_name, budget):
    project_name = _clean_text(project_name)
    location = _clean_text(location)
    contractor_name = _clean_text(contractor_name)

    if not project_name:
        raise ValueError("Project name is required.")
    if not location:
        raise ValueError("Project location is required.")
    if not contractor_name:
        raise ValueError("Contractor name is required.")
    if not _is_positive_number(budget):
        raise ValueError("Project budget must be greater than zero.")

    return project_name, location, contractor_name, float(budget)


def _add_column_if_missing(cursor, table, column, definition):
    columns = [
        row[1] for row in cursor.execute(f"PRAGMA table_info({table})")
    ]
    if column not in columns:
        cursor.execute(
            f"ALTER TABLE {table} ADD COLUMN {column} {definition}"
        )


# Create database tables and safely update an older database.
def create_table():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_name TEXT NOT NULL CHECK (TRIM(project_name) <> ''),
            location TEXT NOT NULL CHECK (TRIM(location) <> ''),
            contractor_name TEXT NOT NULL
                CHECK (TRIM(contractor_name) <> ''),
            budget REAL NOT NULL CHECK (budget > 0),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS measurements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            length REAL NOT NULL CHECK (length > 0),
            width REAL NOT NULL CHECK (width > 0),
            height REAL NOT NULL CHECK (height > 0),
            calculated_volume REAL NOT NULL
                CHECK (calculated_volume > 0),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            items INTEGER NOT NULL DEFAULT 1 CHECK (items > 0),
            reported_volume REAL
                CHECK (reported_volume IS NULL OR reported_volume > 0),
            variance REAL,
            FOREIGN KEY (project_id) REFERENCES projects(id)
                ON DELETE CASCADE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS billing_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            quantity REAL NOT NULL CHECK (quantity > 0),
            rate REAL NOT NULL CHECK (rate > 0),
            billed_amount REAL NOT NULL CHECK (billed_amount > 0),
            expected_cost REAL NOT NULL CHECK (expected_cost > 0),
            discrepancy REAL NOT NULL,
            audit_status TEXT NOT NULL CHECK (TRIM(audit_status) <> ''),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (project_id) REFERENCES projects(id)
                ON DELETE CASCADE
        )
    """)

    # Older SiteSure databases did not store items or reported volume.
    # Adding columns keeps every old record instead of deleting data.
    _add_column_if_missing(
        cursor, "measurements", "items",
        "INTEGER NOT NULL DEFAULT 1"
    )
    _add_column_if_missing(
        cursor, "measurements", "reported_volume", "REAL"
    )
    _add_column_if_missing(cursor, "measurements", "variance", "REAL")

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_measurements_project
        ON measurements(project_id)
    """)
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_billing_project
        ON billing_records(project_id)
    """)

    connection.commit()
    connection.close()


def project_exists(project_name, location, contractor_name, exclude_id=None):
    """Check for the same project details, ignoring extra spaces/case."""
    connection = get_connection()
    cursor = connection.cursor()

    query = """
        SELECT id FROM projects
        WHERE LOWER(TRIM(project_name)) = LOWER(?)
          AND LOWER(TRIM(location)) = LOWER(?)
          AND LOWER(TRIM(contractor_name)) = LOWER(?)
    """
    values = [
        _clean_text(project_name),
        _clean_text(location),
        _clean_text(contractor_name),
    ]

    if exclude_id is not None:
        query += " AND id <> ?"
        values.append(exclude_id)

    found = cursor.execute(query, values).fetchone() is not None
    connection.close()
    return found


# Save a new project
def save_project(project_name, location, contractor_name, budget):
    create_table()
    values = _validate_project(
        project_name, location, contractor_name, budget
    )

    if project_exists(values[0], values[1], values[2]):
        raise ValueError(
            "A project with the same name, location and contractor "
            "already exists."
        )

    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("""
        INSERT INTO projects
        (project_name, location, contractor_name, budget)
        VALUES (?, ?, ?, ?)
    """, values)
    project_id = cursor.lastrowid
    connection.commit()
    connection.close()
    return project_id


# Update an existing project
def update_project(project_id, project_name, location, contractor_name, budget):
    create_table()
    values = _validate_project(
        project_name, location, contractor_name, budget
    )

    if project_exists(values[0], values[1], values[2], exclude_id=project_id):
        raise ValueError(
            "Another project already has the same name, location "
            "and contractor."
        )

    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("""
        UPDATE projects
        SET project_name = ?, location = ?,
            contractor_name = ?, budget = ?
        WHERE id = ?
    """, (*values, project_id))

    if cursor.rowcount == 0:
        connection.close()
        raise ValueError("The selected project no longer exists.")

    connection.commit()
    connection.close()


def get_projects():
    create_table()
    connection = get_connection()
    cursor = connection.cursor()
    projects = cursor.execute(
        "SELECT * FROM projects ORDER BY id DESC"
    ).fetchall()
    connection.close()
    return projects


def get_project_record_counts(project_id):
    """Used before deletion so the user knows what will be removed."""
    create_table()
    connection = get_connection()
    cursor = connection.cursor()
    measurements = cursor.execute(
        "SELECT COUNT(*) FROM measurements WHERE project_id = ?",
        (project_id,),
    ).fetchone()[0]
    billing = cursor.execute(
        "SELECT COUNT(*) FROM billing_records WHERE project_id = ?",
        (project_id,),
    ).fetchone()[0]
    connection.close()
    return measurements, billing


# Delete a project and its records together, leaving no orphans.
def delete_project(project_id):
    create_table()
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "DELETE FROM measurements WHERE project_id = ?",
            (project_id,),
        )
        cursor.execute(
            "DELETE FROM billing_records WHERE project_id = ?",
            (project_id,),
        )
        cursor.execute(
            "DELETE FROM projects WHERE id = ?",
            (project_id,),
        )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def measurement_exists(project_id, length, width, height, items,
                       reported_volume=None):
    create_table()
    connection = get_connection()
    cursor = connection.cursor()
    found = cursor.execute("""
        SELECT id FROM measurements
        WHERE project_id = ? AND length = ? AND width = ?
          AND height = ? AND items = ?
          AND reported_volume IS ?
    """, (
        project_id, length, width, height, items, reported_volume
    )).fetchone() is not None
    connection.close()
    return found


# Save a measurement record
def save_measurement(project_id, length, width, height, calculated_volume,
                     items=1, reported_volume=None):
    create_table()

    if project_id is None:
        raise ValueError("Please select a project first.")

    for label, value in [
        ("Length", length),
        ("Width", width),
        ("Height", height),
        ("Calculated volume", calculated_volume),
    ]:
        if not _is_positive_number(value):
            raise ValueError(f"{label} must be greater than zero.")

    if not _is_positive_number(items) or int(items) != items:
        raise ValueError("Number of items must be a whole number above zero.")

    if reported_volume is not None and not _is_positive_number(reported_volume):
        raise ValueError("Reported volume must be greater than zero.")

    # Recalculate here as a final accuracy check.
    correct_volume = length * width * height * int(items)
    if not math.isclose(calculated_volume, correct_volume, rel_tol=1e-9):
        raise ValueError("Calculated volume does not match the dimensions.")

    variance = (
        reported_volume - correct_volume
        if reported_volume is not None
        else None
    )

    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("""
        INSERT INTO measurements
        (project_id, length, width, height, calculated_volume,
         items, reported_volume, variance)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        project_id, length, width, height, correct_volume,
        int(items), reported_volume, variance,
    ))
    measurement_id = cursor.lastrowid
    connection.commit()
    connection.close()
    return measurement_id


def get_measurements(project_id):
    create_table()
    connection = get_connection()
    cursor = connection.cursor()
    measurements = cursor.execute("""
        SELECT id, project_id, length, width, height,
               calculated_volume, created_at, items,
               reported_volume, variance
        FROM measurements
        WHERE project_id = ?
        ORDER BY id DESC
    """, (project_id,)).fetchall()
    connection.close()
    return measurements


def billing_exists(project_id, quantity, rate, billed_amount):
    create_table()
    connection = get_connection()
    cursor = connection.cursor()
    found = cursor.execute("""
        SELECT id FROM billing_records
        WHERE project_id = ? AND quantity = ? AND rate = ?
          AND billed_amount = ?
    """, (project_id, quantity, rate, billed_amount)).fetchone() is not None
    connection.close()
    return found


# Save a billing audit record
def save_billing(project_id, quantity, rate, billed_amount,
                 expected_cost, discrepancy, audit_status):
    create_table()

    if project_id is None:
        raise ValueError("Please select a project first.")

    for label, value in [
        ("Quantity", quantity),
        ("Rate", rate),
        ("Billed amount", billed_amount),
        ("Expected cost", expected_cost),
    ]:
        if not _is_positive_number(value):
            raise ValueError(f"{label} must be greater than zero.")

    if not isinstance(discrepancy, (int, float)) or not math.isfinite(discrepancy):
        raise ValueError("Discrepancy must be a valid number.")

    # Recalculate here so a wrong total cannot be saved by mistake.
    correct_expected = quantity * rate
    correct_discrepancy = billed_amount - correct_expected
    if not math.isclose(expected_cost, correct_expected, rel_tol=1e-9):
        raise ValueError("Expected cost does not match quantity × rate.")
    if not math.isclose(discrepancy, correct_discrepancy, rel_tol=1e-9):
        raise ValueError("Discrepancy does not match billed − expected.")

    audit_status = _clean_text(audit_status)
    if not audit_status:
        raise ValueError("Audit status is required.")

    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("""
        INSERT INTO billing_records
        (project_id, quantity, rate, billed_amount,
         expected_cost, discrepancy, audit_status)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        project_id, quantity, rate, billed_amount,
        correct_expected, correct_discrepancy, audit_status,
    ))
    billing_id = cursor.lastrowid
    connection.commit()
    connection.close()
    return billing_id


def get_billing_records(project_id):
    create_table()
    connection = get_connection()
    cursor = connection.cursor()
    billing_records = cursor.execute("""
        SELECT * FROM billing_records
        WHERE project_id = ?
        ORDER BY id DESC
    """, (project_id,)).fetchall()
    connection.close()
    return billing_records


def get_dashboard_analytics():
    create_table()
    connection = get_connection()
    cursor = connection.cursor()

    total_bills = cursor.execute(
        "SELECT COUNT(*) FROM billing_records"
    ).fetchone()[0]
    total_discrepancies = cursor.execute("""
        SELECT COUNT(*) FROM billing_records
        WHERE ABS(discrepancy) >= 0.01
    """).fetchone()[0]
    overbilling_count = cursor.execute("""
        SELECT COUNT(*) FROM billing_records
        WHERE discrepancy >= 0.01
    """).fetchone()[0]
    underbilling_count = cursor.execute("""
        SELECT COUNT(*) FROM billing_records
        WHERE discrepancy <= -0.01
    """).fetchone()[0]

    connection.close()
    return (
        total_bills,
        total_discrepancies,
        overbilling_count,
        underbilling_count,
    )


def get_all_measurements():
    create_table()
    connection = get_connection()
    cursor = connection.cursor()
    measurements = cursor.execute("""
        SELECT
            m.id, m.project_id, p.project_name,
            m.length, m.width, m.height,
            m.calculated_volume, m.created_at,
            m.items, m.reported_volume, m.variance
        FROM measurements m
        LEFT JOIN projects p ON m.project_id = p.id
        ORDER BY m.created_at DESC, m.id DESC
    """).fetchall()
    connection.close()
    return measurements


def get_all_billing_records():
    create_table()
    connection = get_connection()
    cursor = connection.cursor()
    billing_records = cursor.execute("""
        SELECT
            b.id, b.project_id, p.project_name,
            b.quantity, b.rate, b.billed_amount,
            b.expected_cost, b.discrepancy,
            b.audit_status, b.created_at
        FROM billing_records b
        LEFT JOIN projects p ON b.project_id = p.id
        ORDER BY b.created_at DESC, b.id DESC
    """).fetchall()
    connection.close()
    return billing_records


def get_project_performance():
    """
    Project totals with measurements and billing added separately.

    The old query joined both child tables at once. That can repeat
    rows and multiply SUM totals when a project has several records
    in both tables. Subqueries avoid that problem.
    """
    create_table()
    connection = get_connection()
    cursor = connection.cursor()
    project_performance = cursor.execute("""
        SELECT
            p.id,
            p.project_name,
            p.budget,
            COALESCE(m.total_measurements, 0),
            COALESCE(m.total_measured_volume, 0),
            COALESCE(b.total_billing_records, 0),
            COALESCE(b.total_billed_amount, 0),
            COALESCE(b.total_expected_cost, 0),
            COALESCE(b.total_discrepancy, 0)
        FROM projects p
        LEFT JOIN (
            SELECT project_id,
                   COUNT(*) AS total_measurements,
                   SUM(calculated_volume) AS total_measured_volume
            FROM measurements
            GROUP BY project_id
        ) m ON m.project_id = p.id
        LEFT JOIN (
            SELECT project_id,
                   COUNT(*) AS total_billing_records,
                   SUM(billed_amount) AS total_billed_amount,
                   SUM(expected_cost) AS total_expected_cost,
                   SUM(discrepancy) AS total_discrepancy
            FROM billing_records
            GROUP BY project_id
        ) b ON b.project_id = p.id
        ORDER BY p.id DESC
    """).fetchall()
    connection.close()
    return project_performance


def get_recent_activity(limit=8):
    """Latest measurements and billing audits in one list."""
    create_table()
    connection = get_connection()
    cursor = connection.cursor()
    rows = cursor.execute("""
        SELECT m.created_at AS created_at, 'Measurement', p.project_name,
               'Volume ' || ROUND(m.calculated_volume, 2) || ' m³'
        FROM measurements m
        LEFT JOIN projects p ON m.project_id = p.id
        UNION ALL
        SELECT b.created_at AS created_at, 'Billing audit', p.project_name,
               'Billed ₹' || ROUND(b.billed_amount, 0)
               || ' · ' || b.audit_status
        FROM billing_records b
        LEFT JOIN projects p ON b.project_id = p.id
        ORDER BY 1 DESC
        LIMIT ?
    """, (limit,)).fetchall()
    connection.close()
    return rows
