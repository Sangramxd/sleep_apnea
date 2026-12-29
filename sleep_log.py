"""Local manual log for values displayed in Apple Health."""
import argparse
import csv
import datetime
import math
from pathlib import Path

FIELDS = ["wake_date", "sleep_hours", "breathing_disturbances_per_hour",
          "respiratory_rate_per_min", "heart_rate_bpm", "oximeter_spo2_pct"]


def reading(label, maximum=None):
    while True:
        value = input(label + " (Enter to skip): ").strip()
        if not value:
            return ""
        try:
            number = float(value)
            if math.isfinite(number) and number >= 0 and (maximum is None or number <= maximum):
                return str(number)
        except ValueError:
            pass
        print("Enter a nonnegative number" + (f" up to {maximum}" if maximum else "") + ".")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wake_date", type=datetime.date.fromisoformat, help="YYYY-MM-DD")
    date = parser.parse_args().wake_date.isoformat()
    path = Path.home() / ".sleep-apnea" / "nights.csv"
    path.parent.mkdir(mode=0o700, exist_ok=True)
    print("Apple Health ·", date)
    print("External oximeter (SpO₂) · reserved for later, left blank")
    values = [reading("Time asleep in decimal hours", 24),
              reading("Breathing disturbances per hour"),
              reading("Sleeping respiratory rate (breaths/min)"),
              reading("Sleeping heart rate (beats/min)")]
    if not any(values):
        print("No readings entered. Nothing saved.")
        return
    with path.open("a+", newline="", encoding="utf-8") as file:
        file.seek(0)
        rows = csv.reader(file)
        header = next(rows, None)
        if header is not None and header != FIELDS:
            raise SystemExit("Unexpected log format. Nothing saved.")
        if any(row and row[0] == date for row in rows):
            raise SystemExit("Wake date already logged. Nothing saved.")
        writer = csv.writer(file)
        if header is None:
            writer.writerow(FIELDS)
        writer.writerow([date, *values, ""])
    print("Saved locally to", path)


if __name__ == "__main__":
    main()
