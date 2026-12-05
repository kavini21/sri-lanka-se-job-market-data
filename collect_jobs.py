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
    print("ITPro has denied this request; skipping collection and retaining the existing dataset.")
    raise SystemExit(0)

response.raise_for_status()

data = response.json()