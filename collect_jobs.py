import requests

API_URL = "https://itpro.lk/api/v1/jobs"

HEADERS = {
    "User-Agent": "Sri-Lanka-Job-Market-Research/1.0",
    "Accept": "application/json",
    "Referer": "https://itpro.lk/"
}

response = requests.get(
    API_URL,
    headers=HEADERS,
    timeout=30
)

print("API Status:", response.status_code)

if response.status_code == 403:
    print("ITPro has denied this request.")
    print("Response:", response.text[:1000])
    raise SystemExit(1)

response.raise_for_status()

data = response.json()