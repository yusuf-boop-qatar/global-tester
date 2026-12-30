
import csv
import requests
from datetime import datetime, timezone
from pathlib import Path

REPORT_DIR = Path("reports")
REPORT_DIR.mkdir(exist_ok=True)

def check_ip():
    print("Checking cloud runner public IP...")

    session = requests.Session()
    session.headers.update({
        "User-Agent": "GlobalWebsiteTester/1.0"
    })

    result = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "ip": "",
        "country": "",
        "country_code": "",
        "city": "",
        "region": "",
        "network": "",
        "provider": "GitHub Actions",
        "lookup_service": "Unknown"
    }

    # First obtain the public IP independently.
    try:
        response = session.get(
            "https://api.ipify.org?format=json",
            timeout=20
        )
        response.raise_for_status()
        result["ip"] = response.json().get("ip", "")
    except requests.RequestException as error:
        print(f"Public IP lookup failed: {error}")

    # Try alternative country lookup services.
    services = [
        ("ipwho.is", "https://ipwho.is/"),
        ("ip-api.com", "http://ip-api.com/json/"),
        ("ipinfo.io", "https://ipinfo.io/json")
    ]

    for service_name, url in services:
        try:
            response = session.get(url, timeout=20)

            if response.status_code != 200:
                print(f"{service_name}: HTTP {response.status_code}")
                continue

            data = response.json()

            if service_name == "ipwho.is":
                if not data.get("success", False):
                    continue

                result["ip"] = data.get("ip") or result["ip"]
                result["country"] = data.get("country", "")
                result["country_code"] = data.get("country_code", "")
                result["city"] = data.get("city", "")
                result["region"] = data.get("region", "")
                result["network"] = data.get("connection", {}).get("isp", "")

            elif service_name == "ip-api.com":
                if data.get("status") != "success":
                    continue

                result["ip"] = data.get("query") or result["ip"]
                result["country"] = data.get("country", "")
                result["country_code"] = data.get("countryCode", "")
                result["city"] = data.get("city", "")
                result["region"] = data.get("regionName", "")
                result["network"] = data.get("isp", "")

            elif service_name == "ipinfo.io":
                result["ip"] = data.get("ip") or result["ip"]
                result["country_code"] = data.get("country", "")
                result["country"] = result["country_code"]
                result["city"] = data.get("city", "")
                result["region"] = data.get("region", "")
                result["network"] = data.get("org", "")

            result["lookup_service"] = service_name

            if result["ip"]:
                break

        except (requests.RequestException, ValueError) as error:
            print(f"{service_name} lookup failed: {error}")

    filename = REPORT_DIR / "ip_report.csv"

    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=result.keys()
        )
        writer.writeheader()
        writer.writerow(result)

    if result["ip"]:
        print("Public IP found:", result["ip"])
        print("Country:", result["country"] or "Unavailable")
        print("City:", result["city"] or "Unavailable")
        print("Lookup service:", result["lookup_service"])
        print("Report saved:", filename)
    else:
        raise RuntimeError("Could not verify the public IP.")

if __name__ == "__main__":
    check_ip()
