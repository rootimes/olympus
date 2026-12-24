"""Exercise the optional Nike metrics CLI with local, synthetic records."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


CLI = Path(__file__).resolve().parents[1] / "nike/skills/actions/measure-delivery/scripts/delivery_metrics.py"
HEADER = "id,started_at,completed_at"
REVIEW = HEADER + ",review_requested_at,first_response_at"
START = "2026-07-01T00:00+08:00"
END = "2026-07-02T00:00+08:00"


class DeliveryMetricsTests(unittest.TestCase):
    def invoke(self, csv, start=START, end=END):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "private.csv"
            path.write_text(csv, encoding="utf-8-sig")
            result = subprocess.run(
                [sys.executable, str(CLI), str(path), "--start", start, "--end", end],
                capture_output=True, text=True,
            )
            self.assertEqual(path.read_text(encoding="utf-8-sig"), csv)
            self.assertNotIn("private", result.stdout + result.stderr)
            return result

    def report(self, csv):
        result = self.invoke(csv)
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["rows"], report["completed"] + report["incomplete"]
                         + sum(report["excluded"].values()))
        wait = report["wait_hours"]
        self.assertEqual(report["completed"], wait["samples"] + sum(wait["excluded"].values()))
        return report

    def test_completed_cohort_and_elapsed_time(self):
        report = self.report(f"""{REVIEW}
private-a,2026-06-30T23:00+08:00,2026-06-30T17:00Z,{START},2026-07-01T00:30+08:00
private-b,2026-07-01T08:00+08:00,2026-07-01T11:00+08:00,,
private-c,2026-07-01T09:00+08:00,,,
""")
        self.assertEqual(report["completed"], 2)
        self.assertEqual(report["carried_in"], 1)
        self.assertEqual(report["incomplete"], 1)
        self.assertEqual(report["cycle_hours"], {"samples": 2, "median": 2.5, "values": [2, 3]})
        self.assertEqual(report["wait_hours"]["median"], 0.5)
        self.assertEqual(report["wait_hours"]["excluded"], {"missing": 1})

    def test_window_boundaries_and_absent_review_columns(self):
        report = self.report(f"""{HEADER}
A,{START},2026-06-30T16:00Z
B,{START},{END}
C,{END},
D,2026-06-28T10:00Z,2026-06-28T11:00Z
""")
        self.assertEqual(report["cycle_hours"]["values"], [0])
        self.assertEqual(report["excluded"], {"outside_window": 3})
        self.assertIsNone(report["wait_hours"]["median"])

    def test_exclusions_and_conflicting_reopen_history_are_order_independent(self):
        rows = [f"A,{START},{START}", f"A,{START},{START}", f"B,{START},", f"B,{START},{START}",
                f",{START},", f"C,,{START}", "D,2026-07-01T10:00,", "E,private-invalid,",
                f"F,{END},{START}"]
        report = self.report("\n".join([HEADER, *rows]))
        self.assertEqual(report, self.report("\n".join([HEADER, *reversed(rows)])))
        self.assertEqual(report["completed"], 1)
        self.assertEqual(report["excluded"], {"duplicate": 1, "conflicting": 2, "missing_id": 1,
                                               "missing_start": 1, "invalid_time": 2, "reversed": 1})

    def test_invalid_reviews_keep_cycle_samples(self):
        done = "2026-07-01T02:00+08:00"
        report = self.report(f"""{REVIEW}
A,{START},{done},{START},private-invalid
B,{START},{done},{done},{START}
C,{START},{done},{START},{END}
""")
        self.assertEqual(report["cycle_hours"]["median"], 2)
        self.assertEqual(report["wait_hours"]["excluded"], {"invalid_time": 1, "invalid_order": 2})

    def test_no_completed_records_and_large_sample(self):
        self.assertIsNone(self.report(HEADER)["cycle_hours"]["median"])
        rows = [f"{i},{START},2026-07-01T0{i}:00+08:00" for i in range(6)]
        report = self.report("\n".join([HEADER, *rows]))
        self.assertEqual(report["cycle_hours"], {"samples": 6, "median": 2.5})

    def test_reject_bad_input_without_echoing_records(self):
        for csv, start in [("private-invalid", START), (HEADER + ",review_requested_at", START),
                           (HEADER + "\nprivate-bad,row", START), (HEADER, END),
                           (HEADER, "2026-07-01T00:00")]:
            with self.subTest(start=start, csv=csv):
                result = self.invoke(csv, start)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(result.stdout)


if __name__ == "__main__":
    unittest.main()
