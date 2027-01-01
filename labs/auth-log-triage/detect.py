"""Detect repeated authentication failures using synthetic/authorized CSV logs."""
import argparse
import csv
import json
from collections import defaultdict, deque
from datetime import datetime, timedelta

REQUIRED = {"timestamp", "source_ip", "username", "outcome"}


def detect(rows, threshold=5, window_minutes=5):
    """Return one alert on each threshold crossing per source/user."""
    if threshold < 2 or window_minutes <= 0:
        raise ValueError("Threshold must be >= 2 and window must be positive")
    events = []
    for row in rows:
        if not REQUIRED.issubset(row):
            raise ValueError("Missing required authentication event columns")
        if row["outcome"].lower() != "failure":
            continue
        timestamp = datetime.fromisoformat(row["timestamp"].replace("Z", "+00:00"))
        if timestamp.tzinfo is None:
            raise ValueError("Use timezone-aware timestamps")
        events.append((timestamp, row["source_ip"], row["username"]))

    windows = defaultdict(deque)
    alerts = []
    interval = timedelta(minutes=window_minutes)
    for timestamp, ip, user in sorted(events):
        failures = windows[(ip, user)]
        while failures and timestamp - failures[0] > interval:
            failures.popleft()
        failures.append(timestamp)
        if len(failures) == threshold:
            alerts.append({
                "rule": "Repeated authentication failures",
                "source_ip": ip,
                "username": user,
                "first_failure": failures[0].isoformat(),
                "alert_time": timestamp.isoformat(),
                "failure_count": len(failures),
                "window_minutes": window_minutes,
                "severity": "medium",
                "mitre_context": "T1110 (possible brute force; investigate)",
            })
    return alerts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path")
    parser.add_argument("--threshold", type=int, default=5)
    parser.add_argument("--window-minutes", type=float, default=5)
    args = parser.parse_args()
    try:
        with open(args.csv_path, newline="", encoding="utf-8") as source:
            reader = csv.DictReader(source)
            if not REQUIRED.issubset(reader.fieldnames or []):
                raise ValueError("CSV header must contain timestamp, source_ip, username, outcome")
            alerts = detect(reader, args.threshold, args.window_minutes)
    except (OSError, ValueError, TypeError) as error:
        parser.error(str(error))
    print(json.dumps(alerts, indent=2))


if __name__ == "__main__":
    main()
