
import csv
import time
import requests
from pathlib import Path
from datetime import datetime, timezone

URL = "https://proquiz.in/india.html"
DURATION_SECONDS = 15 * 60
CHECK_INTERVAL = 60

REPORT_DIR = Path("reports")
REPORT_DIR.mkdir(exist_ok=True)

REPORT = REPORT_DIR / "monitor_report.csv"

def main():
    start = time.monotonic()
    end = start + DURATION_SECONDS
    results = []

    print("Starting 15-minute website uptime monitoring")

    while time.monotonic() < end:
        timestamp = datetime.now(timezone.utc).isoformat()
        elapsed = round(time.monotonic() - start, 1)

        try:
            response = requests.get(
                URL,
                timeout=30,
                headers={"User-Agent": "ProQuiz-Uptime-Monitor/1.0"}
            )

            status = response.status_code
            latency = round(response.elapsed.total_seconds(), 3)
            result = "SUCCESS" if status == 200 else "HTTP_ERROR"
            error = ""

        except requests.RequestException as exc:
            status = ""
            latency = ""
            result = "FAILED"
            error = str(exc)

        results.append([
            timestamp, elapsed, status, latency, result, error
        ])

        print(timestamp, result, status, latency, error)

        remaining = end - time.monotonic()
        if remaining > 0:
            time.sleep(min(CHECK_INTERVAL, remaining))

    with open(REPORT, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "timestamp_utc",
            "elapsed_seconds",
            "http_status",
            "response_seconds",
            "result",
            "error"
        ])
        writer.writerows(results)

    print("Monitoring completed.")
    print("Checks performed:", len(results))
    print("Report saved:", REPORT)

if __name__ == "__main__":
    main()
