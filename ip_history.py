
import csv
from pathlib import Path
from datetime import datetime, timezone

REPORT_DIR = Path("reports")
IP_REPORT = REPORT_DIR / "ip_report.csv"
HISTORY_REPORT = REPORT_DIR / "ip_history.csv"

REPORT_DIR.mkdir(exist_ok=True)

def update_history():
    if not IP_REPORT.exists():
        raise FileNotFoundError("ip_report.csv not found. Run ip_checker.py first.")

    with open(IP_REPORT, newline="", encoding="utf-8") as file:
        current = next(csv.DictReader(file), None)

    if not current or not current.get("ip"):
        raise ValueError("No verified public IP found.")

    fields = [
        "timestamp_utc",
        "ip",
        "country",
        "country_code",
        "city",
        "network",
        "lookup_service"
    ]

    history = []

    if HISTORY_REPORT.exists():
        with open(HISTORY_REPORT, newline="", encoding="utf-8") as file:
            history = list(csv.DictReader(file))

    existing_ips = {row["ip"] for row in history}

    ip = current["ip"]
    duplicate = ip in existing_ips

    if not duplicate:
        history.append({
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "ip": ip,
            "country": current.get("country", ""),
            "country_code": current.get("country_code", ""),
            "city": current.get("city", ""),
            "network": current.get("network", ""),
            "lookup_service": current.get("lookup_service", "")
        })

    with open(HISTORY_REPORT, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(history)

    unique_ips = len({
        row["ip"] for row in history
    })

    print("Current IP:", ip)
    print("Duplicate:", duplicate)
    print("Unique IPs in this history file:", unique_ips)
    print("History saved:", HISTORY_REPORT)

if __name__ == "__main__":
    update_history()
