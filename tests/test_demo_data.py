"""Demo seeding must fill an empty DB and never overwrite data."""

import os
import tempfile
import unittest
from pathlib import Path


class DemoDataTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.db"
        self.old_path = os.environ.get("SITESURE_DB_PATH")
        os.environ["SITESURE_DB_PATH"] = str(self.db_path)

    def tearDown(self):
        if self.old_path is None:
            os.environ.pop("SITESURE_DB_PATH", None)
        else:
            os.environ["SITESURE_DB_PATH"] = self.old_path
        self.temp_dir.cleanup()

    def test_seed_fills_empty_database_once(self):
        from database.db import get_projects
        from src.demo_data import seed_demo_data

        self.assertTrue(seed_demo_data())
        self.assertEqual(len(get_projects()), 3)
        # Second run must not duplicate or overwrite anything.
        self.assertFalse(seed_demo_data())
        self.assertEqual(len(get_projects()), 3)


if __name__ == "__main__":
    unittest.main()
