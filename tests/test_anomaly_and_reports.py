import io
import unittest

from openpyxl import load_workbook

from src.anomaly_detection import analyze_measurements
from src.reports import generate_excel_report


def measurement(length=5, width=4, height=3, items=2):
    return {
        "length": length,
        "width": width,
        "height": height,
        "items": items,
        "calculated_volume": length * width * height * items,
        "reported_volume": length * width * height * items,
    }


class TestAnomalyDetection(unittest.TestCase):
    def test_small_dataset_uses_statistical_fallback(self):
        records = [measurement() for _ in range(4)]
        results = analyze_measurements(records)

        self.assertIn("Basic validation", results[0]["anomaly_method"])
        self.assertEqual(results[0]["risk_level"], "NORMAL")

    def test_large_dataset_uses_isolation_forest(self):
        records = [
            measurement(5 + (index % 3) * 0.1, 4, 3, 2)
            for index in range(13)
        ]
        records.append(measurement(12, 9, 7, 4))

        results = analyze_measurements(records)

        self.assertEqual(
            results[0]["anomaly_method"],
            "Machine learning (Isolation Forest)",
        )
        self.assertIsNotNone(results[0]["anomaly_score"])

    def test_invalid_measurement_is_high_risk(self):
        results = analyze_measurements([measurement(length=0)])
        self.assertEqual(results[0]["risk_level"], "HIGH")


class TestReports(unittest.TestCase):
    def test_excel_report_has_three_sheets_and_totals(self):
        measurements = [
            (1, 1, 5, 4, 3, 120, "2026-12-17 10:00:00", 2, 121, 1)
        ]
        billing = [
            (1, 1, 100, 2000, 220000, 200000, 20000,
             "Overbilling Detected", "2026-12-17 10:05:00")
        ]

        excel = generate_excel_report(
            1, "Metro City", measurements, billing
        )
        workbook = load_workbook(io.BytesIO(excel), data_only=True)

        self.assertEqual(
            workbook.sheetnames,
            ["Project Summary", "Measurements", "Billing Audit"],
        )
        summary_values = [
            row[1].value
            for row in workbook["Project Summary"].iter_rows(min_row=5)
        ]
        self.assertIn(220000, summary_values)
        self.assertIn(20000, summary_values)

    def test_empty_excel_report_still_works(self):
        excel = generate_excel_report(2, "Empty Project", [], [])
        workbook = load_workbook(io.BytesIO(excel), data_only=True)

        self.assertEqual(len(workbook.sheetnames), 3)
        self.assertEqual(
            workbook["Measurements"].cell(row=4, column=1).value,
            "Measurement ID",
        )


if __name__ == "__main__":
    unittest.main()
