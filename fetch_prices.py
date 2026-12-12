import os
import sys
import time
from datetime import date, timedelta

import requests

AREAS = ["NO1", "NO2", "NO3", "NO4", "NO5"]
DAYS_BACK = 14


def get_json_with_retry(url, attempts=3, wait=10):
    for attempt in range(1, attempts + 1):
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            return response, response.json()
        except (requests.RequestException, ValueError) as error:
            if attempt == attempts:
                raise
            print(f"Attempt {attempt} failed: {error}. Retrying in {wait} s")
            time.sleep(wait)
            wait *= 2


def fetch_day(day):
    os.makedirs("data/raw/prices", exist_ok=True)
    for area in AREAS:
        path = f"data/raw/prices/prices_{day}_{area}.json"
        if os.path.exists(path):
            print(f"Already have {path}")
            continue
        url = f"https://www.hvakosterstrommen.no/api/v1/prices/{day[:4]}/{day[5:]}_{area}.json"
        response, rows = get_json_with_retry(url)
        if len(rows) not in (23, 24, 25):
            raise ValueError(f"{area} {day}: unexpected row count {len(rows)}")
        with open(path, "w", encoding="utf-8") as f:
            f.write(response.text)
        print(f"saved {area} {day}: {len(rows)} rows")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        fetch_day(sys.argv[1])
    else:
        for back in range(DAYS_BACK, -1, -1):
            fetch_day(str(date.today() - timedelta(days=back)))
