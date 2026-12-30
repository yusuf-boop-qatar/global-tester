
import csv
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone

HISTORY = Path("reports/ip_history.csv")
SUMMARY = Path("reports/ip_summary.csv")

def main():
    if not HISTORY.exists():
        raise FileNotFoundError("ip_history.csv not found")

    with open(HISTORY, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    if not rows:
        print("No IP history records found.")
        return

    unique_ips = {r["ip"] for r in rows}
    countries = Counter(r.get("country", "") for r in rows)
    cities = Counter(r.get("city", "") for r in rows)

    timestamps = [
        r["timestamp_utc"] for r in rows
        if r.get("timestamp_utc")
    ]

    summary = [
        ("Total unique IPs", len(unique_ips)),
        ("Total history records", len(rows)),
        ("Country counts", dict(countries)),
        ("City counts", dict(cities)),
        ("First detected", min(timestamps) if timestamps else ""),
        ("Latest detected", max(timestamps) if timestamps else ""),
        ("Report generated", datetime.now(timezone.utc).isoformat())
    ]

    with open(SUMMARY, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Metric", "Value"])
        writer.writerows(summary)

    print("Unique IPs:", len(unique_ips))
    print("History records:", len(rows))
    print("Summary saved:", SUMMARY)

if __name__ == "__main__":
    main()
