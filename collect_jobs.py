import csv
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import requests

API_URL = "https://itpro.lk/api/v1/jobs"
DATA_PATH = Path("data/itpro_jobs.csv")
RAW_DIR = Path("data/raw")

HEADERS = {
    "User-Agent": "Sri-Lanka-Job-Market-Research/1.0",
    "Accept": "application/json",
    "Referer": "https://itpro.lk/"
}


def extract_jobs(payload):
    jobs = payload
    if isinstance(payload, dict):
        jobs = payload.get("data", payload.get("jobs"))
        if isinstance(jobs, dict):
            jobs = jobs.get("data", jobs.get("jobs"))

    if not isinstance(jobs, list) or not all(isinstance(job, dict) for job in jobs):
        raise ValueError("Unexpected ITPro API response: expected a list of job objects.")
    return jobs


def csv_value(value):
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)
    return value


RAW_DIR.mkdir(parents=True, exist_ok=True)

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
jobs = extract_jobs(response.json())
collected_date = datetime.now(ZoneInfo("Asia/Colombo")).date().isoformat()

with DATA_PATH.open(newline="", encoding="utf-8") as csvfile:
    reader = csv.DictReader(csvfile)
    master_columns = reader.fieldnames
    if not master_columns or "id" not in master_columns:
        raise ValueError("The master dataset must have a header containing the existing 'id' column.")
    existing_rows = list(reader)

seen_ids = {row["id"].strip() for row in existing_rows if row.get("id", "").strip()}
new_rows = []
for job in jobs:
    job_id = str(job.get("id", "")).strip()
    if not job_id:
        raise ValueError("ITPro API returned a job without an id; refusing to update the master dataset.")
    if job_id in seen_ids:
        continue

    seen_ids.add(job_id)
    new_rows.append({
        column: collected_date if column == "collected_date" else csv_value(job.get(column))
        for column in master_columns
    })

raw_columns = list(dict.fromkeys(
    key for job in jobs for key in job if key != "collected_date"
))
if not raw_columns:
    raw_columns = [column for column in master_columns if column != "collected_date"]
raw_columns.append("collected_date")
raw_path = RAW_DIR / f"{collected_date}.csv"
with raw_path.open("w", newline="", encoding="utf-8") as csvfile:
    writer = csv.DictWriter(csvfile, fieldnames=raw_columns, extrasaction="ignore")
    writer.writeheader()
    for job in jobs:
        row = {key: csv_value(value) for key, value in job.items()}
        row["collected_date"] = collected_date
        writer.writerow(row)

if new_rows:
    with DATA_PATH.open("w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=master_columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(existing_rows)
        writer.writerows(new_rows)

print(f"Saved {len(jobs)} raw jobs to {raw_path}; added {len(new_rows)} new jobs to {DATA_PATH}.")
