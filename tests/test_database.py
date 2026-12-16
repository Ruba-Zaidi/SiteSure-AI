import os
import sqlite3
import tempfile
import unittest
from pathlib import Path


class TestDatabase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test_sitesure.db"
        os.environ["SITESURE_DB_PATH"] = str(self.db_path)

        # Import after setting the test database path.
        from database import db
        self.db = db
        self.db.create_table()

    def tearDown(self):
        os.environ.pop("SITESURE_DB_PATH", None)
        self.temp_dir.cleanup()

    def test_project_text_is_trimmed_and_duplicates_blocked(self):
        project_id = self.db.save_project(
            "  Metro City  ", "\tDelhi", " Birla Constructions ", 100000
        )
        project = self.db.get_projects()[0]

        self.assertEqual(project[0], project_id)
        self.assertEqual(project[1], "Metro City")
        self.assertEqual(project[2], "Delhi")

        with self.assertRaises(ValueError):
            self.db.save_project(
                "metro city", "delhi", "birla constructions", 100000
            )

    def test_delete_project_removes_child_records(self):
        project_id = self.db.save_project(
            "Test Project", "Lucknow", "ABC Construction", 100000
        )
        self.db.save_measurement(
            project_id, 5, 4, 3, 120, items=2, reported_volume=121
        )
        self.db.save_billing(
            project_id, 100, 2000, 220000, 200000, 20000,
            "Overbilling Detected",
        )

        self.db.delete_project(project_id)

        self.assertEqual(self.db.get_projects(), [])
        self.assertEqual(self.db.get_measurements(project_id), [])
        self.assertEqual(self.db.get_billing_records(project_id), [])

    def test_project_performance_does_not_multiply_totals(self):
        project_id = self.db.save_project(
            "Totals Project", "Lucknow", "ABC Construction", 1000000
        )

        for _ in range(3):
            self.db.save_measurement(project_id, 5, 4, 3, 60, items=1)
        for _ in range(2):
            self.db.save_billing(
                project_id, 10, 100, 1100, 1000, 100,
                "Overbilling Detected",
            )

        performance = self.db.get_project_performance()[0]

        self.assertEqual(performance[3], 3)      # measurements
        self.assertEqual(performance[4], 180)    # total volume
        self.assertEqual(performance[5], 2)      # billing records
        self.assertEqual(performance[6], 2200)   # total billed
        self.assertEqual(performance[7], 2000)   # total expected

    def test_old_database_is_migrated_without_deleting_records(self):
        old_db = Path(self.temp_dir.name) / "old_sitesure.db"
        connection = sqlite3.connect(old_db)
        connection.executescript("""
            CREATE TABLE projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_name TEXT, location TEXT,
                contractor_name TEXT, budget REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE measurements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER, length REAL, width REAL,
                height REAL, calculated_volume REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (project_id) REFERENCES projects(id)
            );
            CREATE TABLE billing_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER, quantity REAL, rate REAL,
                billed_amount REAL, expected_cost REAL,
                discrepancy REAL, audit_status TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (project_id) REFERENCES projects(id)
            );
            INSERT INTO projects VALUES
                (1, 'Old Project', 'Lucknow', 'ABC', 100000,
                 '2026-12-12 10:00:00');
            INSERT INTO measurements VALUES
                (1, 1, 5, 4, 3, 120, '2026-12-12 10:05:00');
        """)
        connection.commit()
        connection.close()

        os.environ["SITESURE_DB_PATH"] = str(old_db)
        self.db.create_table()

        measurements = self.db.get_measurements(1)
        self.assertEqual(len(measurements), 1)
        self.assertEqual(measurements[0][5], 120)
        self.assertEqual(measurements[0][7], 1)  # default items


if __name__ == "__main__":
    unittest.main()
