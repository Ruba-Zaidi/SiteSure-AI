import unittest

from src.calculations import analyze_measurement, audit_bill


class TestCalculations(unittest.TestCase):
    def test_measurement_volume_and_variance(self):
        result = analyze_measurement(5, 4, 3, 2, reported_volume=132)

        self.assertEqual(result["status"], "VALID")
        self.assertEqual(result["total_volume"], 120)
        self.assertEqual(result["variance"], 12)
        self.assertAlmostEqual(result["variance_percentage"], 10)

    def test_invalid_measurement_is_blocked(self):
        result = analyze_measurement(0, 4, 3, 2)
        self.assertEqual(result["status"], "INVALID")

    def test_overbilling(self):
        result = audit_bill(100, 2000, 220000)

        self.assertEqual(result["expected_cost"], 200000)
        self.assertEqual(result["discrepancy"], 20000)
        self.assertEqual(result["audit_status"], "Overbilling Detected")

    def test_invalid_billing_is_blocked(self):
        result = audit_bill(100, 0, 220000)
        self.assertEqual(result["status"], "INVALID")


if __name__ == "__main__":
    unittest.main()
