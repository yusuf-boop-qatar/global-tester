
import csv
import os
from datetime import datetime, timezone
from pathlib import Path
from playwright.sync_api import sync_playwright

TARGET_URL = "https://proquiz.in/india.html"
REPORT_DIR = Path("reports")

REPORT_DIR.mkdir(exist_ok=True)

timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
report_file = REPORT_DIR / f"website_test_{timestamp}.csv"

results = []
requests_log = []

def record_request(request):
    if any(domain in request.url.lower() for domain in [
        "bauval.org",
        "doubleclick.net",
        "googlesyndication.com",
        "googleadservices.com"
    ]):
        requests_log.append({
            "url": request.url,
            "resource_type": request.resource_type
        })

def record_response(response):
    if any(domain in response.url.lower() for domain in [
        "bauval.org",
        "doubleclick.net",
        "googlesyndication.com",
        "googleadservices.com"
    ]):
        requests_log.append({
            "url": response.url,
            "resource_type": response.request.resource_type,
            "status": response.status
        })

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)

    context = browser.new_context(
        viewport={"width": 1365, "height": 768}
    )

    page = context.new_page()
    page.on("request", record_request)
    page.on("response", record_response)

    start_time = datetime.now(timezone.utc)

    try:
        response = page.goto(
            TARGET_URL,
            wait_until="domcontentloaded",
            timeout=60000
        )

        page.wait_for_timeout(15000)

        page_status = response.status if response else "No response"

        title = page.title()
        final_url = page.url

        ad_frames = page.locator(
            "iframe"
        ).count()

        page_result = "SUCCESS" if (
            isinstance(page_status, int) and page_status < 400
        ) else "FAILED"

    except Exception as error:
        page_status = "ERROR"
        title = ""
        final_url = ""
        ad_frames = 0
        page_result = "ERROR"
        requests_log.append({
            "url": "",
            "resource_type": "",
            "status": str(error)
        })

    elapsed = (
        datetime.now(timezone.utc) - start_time
    ).total_seconds()

    results.append({
        "timestamp_utc": start_time.isoformat(),
        "target_url": TARGET_URL,
        "final_url": final_url,
        "page_title": title,
        "page_status": page_status,
        "page_result": page_result,
        "iframe_count": ad_frames,
        "elapsed_seconds": round(elapsed, 2),
        "browser": "Chromium",
        "runner_location": os.getenv("GITHUB_ACTIONS", "local")
    })

    browser.close()

with open(report_file, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=results[0].keys()
    )
    writer.writeheader()
    writer.writerows(results)

request_file = REPORT_DIR / f"requests_{timestamp}.csv"

with open(request_file, "w", newline="", encoding="utf-8") as file:
    fields = ["url", "resource_type", "status"]
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(requests_log)

print("Website test completed.")
print(f"Page result: {page_result}")
print(f"Page status: {page_status}")
print(f"Ad-related requests: {len(requests_log)}")
print(f"Report saved: {report_file}")
