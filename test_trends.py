import io
import unittest
from contextlib import redirect_stdout
from datetime import date

from trends import FIELDS, load, report, summarize


class Trends(unittest.TestCase):
    def test_coverage_and_median_difference(self):
        values = [2]*12 + [None]*11 + [3]*4 + [None]*3
        self.assertTrue(summarize(values).endswith("+1.00"))
        values[-4] = None
        self.assertTrue(summarize(values).endswith("—"))
        self.assertTrue(summarize([0]*30).endswith("+0.00"))

    def test_calendar_gaps(self):
        nights = {date(2026, 1, d): [7, 0, None, 60] for d in (1, 2, 31)}
        out = io.StringIO()
        with redirect_stdout(out):
            report(nights, date(2026, 1, 31))
        self.assertIn("▄" + "·"*28 + "▄   2/30", out.getvalue())
        self.assertIn("·"*30 + "   0/30", out.getvalue())

    def test_invalid_log(self):
        header = ",".join(FIELDS) + "\n"
        row = "2026-01-01,7,0,14,60,\n"
        for data in [row*2, row.replace("14", "nan")]:
            with self.assertRaises(ValueError):
                load(io.StringIO(header + data))
