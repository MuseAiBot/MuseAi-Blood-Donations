"""Tests for planner.py. Standard library only, anonymized dates."""

import os
import subprocess
import sys
import unittest
from datetime import date

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
)

from planner import check, next_eligible, project_schedule  # noqa: E402

PAST = [date(2026, 12, 19), date(2026, 12, 22), date(2026, 12, 26)]
PAY = [80, 100, 85, 100, 85, 100, 100, 150]


class TestCheck(unittest.TestCase):
    def test_dec28_blocked(self):
        result = check(PAST, date(2026, 12, 28))
        self.assertFalse(result["allowed"])
        self.assertEqual(
            result["donations_in_window"],
            [date(2026, 12, 22), date(2026, 12, 26)],
        )
        self.assertEqual(result["count_in_window"], 2)
        self.assertIn("blocked", result["reason"])

    def test_dec29_allowed(self):
        result = check(PAST, date(2026, 12, 29))
        self.assertTrue(result["allowed"])
        self.assertEqual(result["donations_in_window"], [date(2026, 12, 26)])
        self.assertEqual(result["count_in_window"], 1)
        self.assertEqual(result["next_eligible"], date(2026, 12, 29))

    def test_window_bounds_dec28(self):
        result = check(PAST, date(2026, 12, 28))
        self.assertEqual(result["window_start"], date(2026, 12, 22))
        self.assertEqual(result["window_end"], date(2026, 12, 28))

    def test_window_bounds_dec29(self):
        result = check(PAST, date(2026, 12, 29))
        self.assertEqual(result["window_start"], date(2026, 12, 23))
        self.assertEqual(result["window_end"], date(2026, 12, 29))

    def test_min_gap_next_day_blocked(self):
        result = check([date(2026, 12, 26)], date(2026, 12, 27))
        self.assertFalse(result["allowed"])
        self.assertIn("calendar days apart", result["reason"])

    def test_min_gap_plus_two_allowed_if_count_ok(self):
        result = check([date(2026, 12, 26)], date(2026, 12, 28))
        self.assertTrue(result["allowed"])

    def test_same_day_blocked(self):
        result = check([date(2026, 12, 26)], date(2026, 12, 26))
        self.assertFalse(result["allowed"])

    def test_empty_past_allowed(self):
        result = check([], date(2026, 12, 28))
        self.assertTrue(result["allowed"])
        self.assertEqual(result["count_in_window"], 0)
        self.assertEqual(result["donations_in_window"], [])

    def test_third_in_window_blocked(self):
        past = [date(2027, 1, 2), date(2027, 1, 5)]
        result = check(past, date(2027, 1, 7))
        self.assertFalse(result["allowed"])
        self.assertEqual(result["count_in_window"], 2)
        # Jan 2 slides out of the Jan 3-9 window, so Jan 9 is next.
        self.assertEqual(result["next_eligible"], date(2027, 1, 9))

    def test_fixed_block_trap(self):
        # In fixed blocks Dec 19-25 / Dec 26-Jan 1, Dec 28 would look
        # like only the 2nd donation of its block (after Dec 26) and
        # appear allowed. The rolling window Dec 22-28 holds
        # Dec 22 + Dec 26, so Dec 28 is still blocked.
        fixed_block = [d for d in PAST if date(2026, 12, 26) <= d <= date(2027, 1, 1)]
        self.assertEqual(fixed_block, [date(2026, 12, 26)])
        result = check(PAST, date(2026, 12, 28))
        self.assertFalse(result["allowed"])
        self.assertEqual(result["window_start"], date(2026, 12, 22))

    def test_app_eligible_date_wins(self):
        result = check(
            PAST, date(2026, 12, 29), app_eligible_date=date(2026, 12, 30)
        )
        self.assertFalse(result["allowed"])
        self.assertEqual(result["next_eligible"], date(2026, 12, 30))
        self.assertIn("wins over", result["reason"])

    def test_string_dates_accepted(self):
        result = check(
            ["2026-12-19", "2026-12-22", "2026-12-26"], "2026-12-28"
        )
        self.assertFalse(result["allowed"])


class TestNextEligible(unittest.TestCase):
    def test_next_from_dec28_is_dec29(self):
        self.assertEqual(next_eligible(PAST, date(2026, 12, 28)), date(2026, 12, 29))

    def test_next_from_allowed_date_is_itself(self):
        self.assertEqual(next_eligible(PAST, date(2026, 12, 29)), date(2026, 12, 29))

    def test_next_empty_past(self):
        self.assertEqual(next_eligible([], date(2026, 12, 28)), date(2026, 12, 28))


class TestProjectSchedule(unittest.TestCase):
    def setUp(self):
        self.schedule = project_schedule(date(2026, 12, 19), PAY)

    def test_project_dates(self):
        self.assertEqual(
            [d["date"] for d in self.schedule["draws"]],
            [
                date(2026, 12, 19),
                date(2026, 12, 22),
                date(2026, 12, 26),
                date(2026, 12, 29),
                date(2027, 1, 2),
                date(2027, 1, 5),
                date(2027, 1, 9),
                date(2027, 1, 12),
            ],
        )

    def test_pair_totals_and_grand_total(self):
        self.assertEqual(self.schedule["pair_totals"], [180, 185, 185, 250])
        self.assertEqual(self.schedule["grand_total"], 800)

    def test_every_projected_draw_passes_check(self):
        self.assertTrue(self.schedule["all_allowed"])
        projected = []
        for draw in self.schedule["draws"]:
            self.assertTrue(check(projected, draw["date"])["allowed"])
            projected.append(draw["date"])

    def test_pair_grouping(self):
        self.assertEqual(len(self.schedule["pairs"]), 4)
        self.assertEqual(
            self.schedule["pairs"][0]["dates"],
            [date(2026, 12, 19), date(2026, 12, 22)],
        )
        self.assertEqual(
            self.schedule["pairs"][3]["dates"],
            [date(2027, 1, 9), date(2027, 1, 12)],
        )


class TestCli(unittest.TestCase):
    def run_cli(self, *args):
        planner = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "..", "planner.py"
        )
        return subprocess.run(
            [sys.executable, planner, *args],
            capture_output=True,
            text=True,
            check=True,
        ).stdout

    def test_cli_check_dec28_blocked(self):
        out = self.run_cli(
            "check",
            "--past", "2026-12-19,2026-12-22,2026-12-26",
            "--candidate", "2026-12-28",
        )
        self.assertIn("BLOCKED", out)
        self.assertIn("2026-12-22 to 2026-12-28", out)
        self.assertIn("Next eligible date: 2026-12-29", out)

    def test_cli_next(self):
        out = self.run_cli(
            "next",
            "--past", "2026-12-19,2026-12-22,2026-12-26",
            "--from", "2026-12-28",
        )
        self.assertEqual(out.strip(), "2026-12-29")

    def test_cli_project(self):
        out = self.run_cli(
            "project",
            "--start", "2026-12-19",
            "--pay", "80,100,85,100,85,100,100,150",
        )
        self.assertIn("2027-01-12", out)
        self.assertIn("[180, 185, 185, 250]", out)
        self.assertIn("Grand total: $800", out)

    def test_cli_example(self):
        out = self.run_cli("example")
        self.assertIn("BLOCKED", out)
        self.assertIn("ALLOWED", out)
        self.assertIn("180 / 185 / 185 / 250", out)


if __name__ == "__main__":
    unittest.main()
