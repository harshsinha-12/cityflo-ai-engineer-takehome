from pathlib import Path
import unittest

from cityflo_late_ops.analysis import LateOpsAnalyzer


ROOT = Path(__file__).resolve().parents[1]


class LateOpsAnalyzerTest(unittest.TestCase):
    def setUp(self) -> None:
        self.analyzer = LateOpsAnalyzer(ROOT / "data")

    def test_route_12_is_late_pattern(self) -> None:
        result = self.analyzer.summarize_route_lateness(route_id="route 12")
        route = result["routes"][0]
        self.assertEqual(route["route_id"], "R-12")
        self.assertEqual(route["clean_trip_count"], 8)
        self.assertEqual(route["late_trip_count"], 6)
        self.assertTrue(route["pattern"])
        self.assertEqual(route["median_arrival_delay_minutes"], 13.5)

    def test_quarantines_bad_trip_rows(self) -> None:
        report = self.analyzer.get_data_quality_report()
        self.assertEqual(report["trip_rows"], 140)
        self.assertEqual(report["quarantined_trip_rows"], 4)
        self.assertIn("timestamp_parse", report["issue_counts"])
        self.assertIn("non_positive_actual_duration", report["issue_counts"])

    def test_low_sample_route_not_rank_eligible_pattern(self) -> None:
        result = self.analyzer.summarize_route_lateness(route_id="R-21")
        route = result["routes"][0]
        self.assertEqual(route["clean_trip_count"], 1)
        self.assertFalse(route["rank_eligible"])
        self.assertFalse(route["pattern"])


if __name__ == "__main__":
    unittest.main()

