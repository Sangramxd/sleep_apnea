import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import sleep_log


class TestLog(unittest.TestCase):
    @patch("sys.argv", ["sleep_log.py", "2026-01-01"])
    def test_watch_only(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(Path, "home", return_value=Path(folder)):
            path = Path(folder) / ".sleep-apnea/nights.csv"
            with patch("builtins.input", side_effect=[""] * 4):
                sleep_log.main()
            self.assertFalse(path.exists())
            with patch("builtins.input", side_effect=["25", "7.5", "0", "", ""] * 2):
                sleep_log.main()
                with self.assertRaises(SystemExit):
                    sleep_log.main()
            with path.open() as file:
                self.assertEqual(list(csv.reader(file)), [
                    sleep_log.FIELDS, ["2026-01-01", "7.5", "0.0", "", "", ""]])
