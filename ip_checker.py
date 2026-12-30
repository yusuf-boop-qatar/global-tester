
import csv
import requests
from datetime import datetime, timezone
from pathlib import Path

REPORT_DIR = Path("reports")
REPORT_DIR.mkdir(exist_ok=True)

def check_ip():
    print("Checking cloud runner public IP...")

    try:
        response = requests.get(
            "https://ipapi.co/json/",
            timeout=20
        )
        response.raise_for_status()
        data = response.json()

        result = {
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "ip": data.get("ip", ""),
            "country": data.get("country_name", ""),
            "country_code": data.get("country_code", ""),
            "city": data.get("city", ""),
            "region": data.get("region", ""),
            "network": data.get("org", ""),
            "provider": "GitHub Actions"
        }

        filename = REPORT_DIR / "ip_report.csv"

        with open(filename, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(
                file,
                fieldnames=result.keys()
            )
            writer.writeheader()
            writer.writerow(result)

        print("IP verification successful.")
        print(result)
        print(f"Report saved: {filename}")

    except Exception as error:
        print(f"IP verification failed: {error}")
        raise

if __name__ == "__main__":
    check_ip()
