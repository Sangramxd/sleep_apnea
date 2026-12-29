"""Describe one person's last 30 calendar nights without uploading data."""
import argparse
import csv
from datetime import date, timedelta
from math import isfinite
from pathlib import Path
from statistics import median

from sleep_log import FIELDS

LABELS = ["Sleep (hours)", "Disturbances/hour", "Breaths/min", "Heart rate (bpm)"]


def load(source):
    reader = csv.DictReader(source)
    if reader.fieldnames != FIELDS:
        raise ValueError("Expected the sleep_log.py CSV header.")
    nights = {}
    for row in reader:
        day = date.fromisoformat(row["wake_date"])
        if day in nights:
            raise ValueError(f"Duplicate wake date {day}")
        values = []
        for field in FIELDS[1:5]:
            raw = row[field]
            if raw == "":
                values.append(None)
                continue
            if raw is None:
                raise ValueError(f"Incomplete row for {day}")
            value = float(raw)
            if not isfinite(value) or value < 0 or (field == "sleep_hours" and value > 24):
                raise ValueError(f"Invalid {field} for {day}")
            values.append(value)
        nights[day] = values
    return nights


def summarize(values):
    def present(items):
        return [x for x in items if x is not None]

    valid = present(values)
    recent = present(values[-7:])
    earlier = present(values[:-7])
    scale = "▁▂▃▄▅▆▇█"
    low = min(valid, default=0)
    span = max(valid, default=0) - low
    chart = "".join("·" if x is None else scale[round((x-low)/span*7) if span else 3]
                    for x in values)
    typical = f"{median(valid):.2f}" if valid else "—"
    change = "—"
    if len(recent) >= 4 and len(earlier) >= 12:
        change = f"{median(recent)-median(earlier):+.2f}"
    return f"{chart}  {len(valid):2}/30  {typical:>7}  {change:>7}"


def report(nights, end):
    start = end - timedelta(days=29)
    rows = [nights.get(start + timedelta(days=i), [None]*4) for i in range(30)]
    print(f"Wake dates {start} to {end}  |  Personal trends")
    print(f"{'Measure':20}{'Oldest → newest':30}  Valid   Median   Change")
    for label, values in zip(LABELS, zip(*rows)):
        print(f"{label:20}{summarize(values)}")
    print("Each row has its own scale. · missing   — unavailable")
    print("Change = last 7 nights’ median minus prior 23 nights’ median.")
    print("Descriptive only. No apnea diagnosis or risk estimate.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--end", type=date.fromisoformat, default=date.today(),
                        help="Last wake date, YYYY-MM-DD (default today)")
    args = parser.parse_args()
    try:
        with (Path.home() / ".sleep-apnea" / "nights.csv").open(encoding="utf-8", newline="") as source:
            report(load(source), args.end)
    except FileNotFoundError:
        parser.error("No sleep log yet. Run python3 sleep_log.py YYYY-MM-DD first.")
    except ValueError as error:
        parser.error(str(error))
