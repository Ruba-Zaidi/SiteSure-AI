import io
import unittest

import pandas as pd

from src.insights import (
    audit_insights,
    budget_used_percent,
    contractor_summary,
    data_quality,
    find_duplicates,
    project_health,
    recent_activity,
    search_rows,
)
from src.reports import (
    all_projects_dataframe,
    generate_all_projects_excel,
)


# Performance row shape from get_project_performance():
# id, name, budget, measurements, volume, bills,
# billed, expected, discrepancy
PERFORMANCE = [
    (1, "Smart City Building", 5000000, 14, 2000.0, 3,
     498000, 486000, 12000),
    (2, "Metro City", 500000000, 2, 784.2, 0, 0, 0, 0),
]

PROJECTS = [
    (1, "Smart City Building", "Lucknow", "ABC Construction",
     5000000, "2026-12-11"),
    (2, "Metro City", "Delhi", "Birla Constructions",
     500000000, "2026-12-11"),
]

# All-billing row shape from get_all_billing_records():
# id, project_id, project_name, quantity, rate, billed,
# expected, discrepancy, status, created_at
BILLING = [
    (1, 1, "Smart City Building", 100, 2000, 220000, 200000,
     20000, "Overbilling Detected", "2026-12-12"),
    (2, 1, "Smart City Building", 80, 2100, 168000, 168000,
     0, "Bill Verified", "2026-12-13"),
]


class TestInsights(unittest.TestCase):
    def test_budget_used_percent(self):
        self.assertEqual(budget_used_percent(250000, 5000000), 5.0)
        self.assertEqual(budget_used_percent(100, 0), 0.0)

    def test_healthy_project_scores_high(self):
        health = project_health(
            budget=5000000, billed_amount=168000,
            expected_cost=168000, billing_records=1, measurements=5,
        )
        self.assertEqual(health["status"], "Healthy")
        self.assertGreaterEqual(health["score"], 80)

    def test_overbilled_over_budget_project_is_at_risk(self):
        health = project_health(
            budget=200000, billed_amount=220000,
            expected_cost=200000, billing_records=1, measurements=5,
            flagged=2,
        )
        self.assertEqual(health["status"], "At Risk")
        self.assertLess(health["score"], 55)
        self.assertTrue(health["reasons"])

    def test_project_without_data(self):
        health = project_health(100000, 0, 0, 0, 0)
        self.assertEqual(health["status"], "No data yet")
        self.assertIsNone(health["score"])

    def test_audit_insights(self):
        insights = audit_insights(
            PERFORMANCE, BILLING, flagged_count=1,
            anomaly_method="Machine learning (Isolation Forest)",
        )
        self.assertEqual(insights["overbilling_cases"], 1)
        self.assertEqual(insights["overbilling_rate"], 50.0)
        self.assertEqual(
            insights["largest_discrepancy"]["amount"], 20000
        )
        self.assertEqual(
            insights["budget_risk"]["project"], "Smart City Building"
        )
        self.assertEqual(insights["flagged_measurements"], 1)

    def test_contractor_summary(self):
        summary = contractor_summary(PROJECTS, BILLING)
        abc = next(
            row for row in summary
            if row["contractor"] == "ABC Construction"
        )
        self.assertEqual(abc["projects"], 1)
        self.assertEqual(abc["bills"], 2)
        self.assertEqual(abc["discrepancy"], 20000)
        self.assertEqual(abc["overbilling_cases"], 1)

    def test_find_duplicates(self):
        rows = [(1, 5, 4), (2, 5, 4), (3, 6, 4), (4, 5, 4)]
        self.assertEqual(find_duplicates(rows, [1, 2]), 2)

    def test_data_quality_checks(self):
        measurements = [
            # id, project, L, W, H, volume, created, items,
            # reported, variance
            (1, 1, 5, 4, 3, 120, "2026-12-12", 2, 120, 0),
            (2, 1, 5, 4, 3, 120, "2026-12-12", 2, None, None),
            (3, 1, 0, 4, 3, 0, "2026-12-12", 1, None, None),
        ]
        billing = [
            # id, project, quantity, rate, billed, expected,
            # discrepancy, status, created
            (1, 1, 100, 2000, 220000, 200000, 20000,
             "Overbilling Detected", "2026-12-12"),
            (2, 1, 100, 2000, 220000, 200000, 20000,
             "Overbilling Detected", "2026-12-12"),
        ]
        quality = data_quality(measurements, billing, flagged_count=1)
        self.assertEqual(quality["duplicate_measurements"], 1)
        self.assertEqual(quality["duplicate_billing"], 1)
        self.assertEqual(quality["invalid_measurements"], 1)
        self.assertEqual(quality["missing_reported_volume"], 2)
        self.assertEqual(quality["overbilling_cases"], 2)
        self.assertTrue(quality["issues"])

    def test_recent_activity_is_newest_first(self):
        measurements = [
            (1, 1, "Smart City Building", 5, 4, 3, 120,
             "2026-12-14 10:00:00", 2, 120, 0),
        ]
        activity = recent_activity(measurements, BILLING, limit=2)
        self.assertEqual(len(activity), 2)
        self.assertIn("Measurement", activity[0]["type"])

    def test_search_rows(self):
        rows = [
            {"Project": "Metro City", "Risk": "NORMAL"},
            {"Project": "Hybrid City", "Risk": "HIGH"},
        ]
        self.assertEqual(len(search_rows(rows, "metro")), 1)
        self.assertEqual(len(search_rows(rows, "")), 2)
        self.assertEqual(len(search_rows(rows, "high")), 1)

    def test_all_projects_export(self):
        frame = all_projects_dataframe(PROJECTS, PERFORMANCE)
        self.assertEqual(len(frame), 2)
        self.assertIn("Budget Used (%)", frame.columns)

        excel = generate_all_projects_excel(PROJECTS, PERFORMANCE)
        sheets = pd.read_excel(io.BytesIO(excel), sheet_name=None)
        self.assertIn("All Projects Summary", sheets)
        self.assertEqual(len(sheets["All Projects Summary"]), 2)


if __name__ == "__main__":
    unittest.main()
