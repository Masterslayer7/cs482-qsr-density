"""Pull sample data for the CS482 data source proposal.

Census (needs CENSUS_API_KEY in .env or the environment):
  - CBP 2023: QSR establishment counts by ZIP for NAICS 722513 and 722515
  - ACS 2023 5-year: demographics by ZCTA
NYC Restaurant Inspections (Socrata SODA API, no key):
  - All inspection rows for quick-service cuisines, paged with $limit/$offset

Raw responses are saved to data/raw/. Run:  uv run fetch_sample.py
"""

import json
import os
from pathlib import Path

import pandas as pd
import requests

YEAR = 2023
CBP_URL = f"https://api.census.gov/data/{YEAR}/cbp"
ACS_URL = f"https://api.census.gov/data/{YEAR}/acs/acs5"
NYC_URL = "https://data.cityofnewyork.us/resource/43nn-pn8j.json"
NYC_PAGE = 10_000
QSR_CUISINES = [
    "Coffee/Tea", "Pizza", "Chicken", "Sandwiches", "Donuts", "Hamburgers",
    "Frozen Desserts", "Sandwiches/Salads/Mixed Buffet", "Soups/Salads/Sandwiches",
    "Hotdogs", "Bagels/Pretzels", "Juice, Smoothies, Fruit Salads",
]

QSR_CODES = {"722513": "limited_service", "722515": "snack_bev_bars"}

ACS_VARS = {
    "B01003_001E": "population",
    "B19013_001E": "median_hh_income",
    "B01002_001E": "median_age",
    "B25010_001E": "avg_household_size",
    "B17001_001E": "poverty_universe",
    "B17001_002E": "below_poverty",
    "B15003_001E": "pop_25_plus",
    "B15003_022E": "bachelors",
    "B08301_001E": "workers",
    "B08301_010E": "commute_transit",
    "B08301_019E": "commute_walked",
    "B25003_001E": "occupied_units",
    "B25003_003E": "renter_occupied",
}

RAW = Path(__file__).parent / "data" / "raw"
N = 5


def load_key():
    env = Path(__file__).parent / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            if line.startswith("CENSUS_API_KEY="):
                return line.split("=", 1)[1].strip()
    return os.environ.get("CENSUS_API_KEY")


def census_get(url, params, key):
    resp = requests.get(url, params={**params, "key": key}, timeout=120)
    resp.raise_for_status()
    if not resp.headers.get("content-type", "").startswith("application/json"):
        raise RuntimeError(f"Non-JSON response (bad key?): {resp.text[:200]}")
    rows = resp.json()  # first row = header
    return rows


def show_raw(title, rows):
    print(f"\n=== {title}: raw JSON, first {N} records ===")
    for row in rows[: N + 1]:
        print(json.dumps(row))
    print(f"... {len(rows) - 1:,} records x {len(rows[0])} columns")


def fetch_cbp(key):
    frames = []
    for code, name in QSR_CODES.items():
        rows = census_get(CBP_URL, {
            "get": "ESTAB,NAICS2017_LABEL",
            "for": "zip code:*",
            "NAICS2017": code,
        }, key)
        (RAW / f"cbp_{YEAR}_{code}.json").write_text(json.dumps(rows))
        show_raw(f"CBP {YEAR} NAICS {code} ({name})", rows)
        frames.append(pd.DataFrame(rows[1:], columns=rows[0]))
    return pd.concat(frames, ignore_index=True)


def fetch_acs(key):
    rows = census_get(ACS_URL, {
        "get": "NAME," + ",".join(ACS_VARS),
        "for": "zip code tabulation area:*",
    }, key)
    (RAW / f"acs5_{YEAR}_zcta.json").write_text(json.dumps(rows))
    show_raw(f"ACS {YEAR} 5-year by ZCTA", rows)
    return pd.DataFrame(rows[1:], columns=rows[0]).rename(columns=ACS_VARS)


def fetch_nyc():
    cuisines = ", ".join(f"'{c}'" for c in QSR_CUISINES)
    where = f"cuisine_description in ({cuisines})"
    records, offset = [], 0
    print(f"\n=== NYC inspections: paging {NYC_PAGE:,} records per request ===")
    while True:
        resp = requests.get(NYC_URL, params={
            "$where": where,
            "$order": ":id",
            "$limit": NYC_PAGE,
            "$offset": offset,
        }, timeout=120)
        resp.raise_for_status()
        page = resp.json()
        print(f"offset={offset:>7,}  returned={len(page):>6,}")
        if not page:
            break
        records.extend(page)
        offset += NYC_PAGE
    (RAW / "nyc_inspections_qsr.json").write_text(json.dumps(records))
    print(f"\n=== NYC inspections: raw JSON, first {N} records ===")
    for rec in records[:N]:
        print(json.dumps(rec))
    df = pd.DataFrame(records)
    print(f"... {len(df):,} records x {df.shape[1]} columns")
    return df


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    pd.set_option("display.width", 200, "display.max_columns", 20)

    fetch_nyc()

    key = load_key()
    if not key:
        print("\nNo CENSUS_API_KEY found; skipping Census. Put it in .env as CENSUS_API_KEY=...")
        return

    cbp = fetch_cbp(key)
    acs = fetch_acs(key)

    print("\n=== CBP parsed ===")
    print(cbp.head(N))
    print(cbp.dtypes)
    print("\n=== ACS parsed ===")
    print(acs.head(N))
    print(f"\nACS shape: {acs.shape}, CBP shape: {cbp.shape}")


if __name__ == "__main__":
    main()
