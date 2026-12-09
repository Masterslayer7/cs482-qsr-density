"""Builds data_showcase.ipynb. Run: uv run build_notebook.py
Then execute: uv run jupyter nbconvert --to notebook --execute --inplace data_showcase.ipynb
"""

import nbformat as nbf

nb = nbf.v4.new_notebook()
md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell

nb.cells = [
    md("# CS482 Data Source Showcase\n"
       "Initial pull of both candidate data sources directly from their APIs."),

    code("""import json
from pathlib import Path

import pandas as pd
import requests

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

RAW = Path("data/raw")
RAW.mkdir(parents=True, exist_ok=True)

# Census API key is read from .env (never hard-coded)
KEY = next(line.split("=", 1)[1].strip() for line in Path(".env").read_text().splitlines()
           if line.startswith("CENSUS_API_KEY="))"""),

    # ---------------- Source 1 ----------------
    md("## Source 1: Census Data API\n"
       "### County Business Patterns (CBP) 2023: quick-service restaurant counts by ZIP\n"
       "- `722513` = Limited-service restaurants (fast food, sandwich, pizza)\n"
       "- `722515` = Snack and nonalcoholic beverage bars (ice cream, coffee, donuts)"),
    code("""def census_get(url, params):
    resp = requests.get(url, params={**params, "key": KEY}, timeout=120)
    resp.raise_for_status()
    return resp.json()          # list of rows; first row = column names

CBP_URL = "https://api.census.gov/data/2023/cbp"
cbp_raw = {}
for naics in ["722513", "722515"]:
    cbp_raw[naics] = census_get(CBP_URL, {"get": "ESTAB,NAICS2017_LABEL",
                                          "for": "zip code:*", "NAICS2017": naics})
    (RAW / f"cbp_2023_{naics}.json").write_text(json.dumps(cbp_raw[naics]))
    print(f"NAICS {naics}: {len(cbp_raw[naics]) - 1:,} ZIP codes returned")"""),
    code("""# Raw JSON response: first 5 records
for row in cbp_raw["722513"][:6]:
    print(row)"""),
    code("""cbp = {n: pd.DataFrame(rows[1:], columns=rows[0]) for n, rows in cbp_raw.items()}
cbp["722513"].head()"""),
    code("""cbp["722515"].head()"""),

    md("### American Community Survey (ACS) 2023 5-year: demographics by ZIP Code Tabulation Area"),
    code("""ACS_VARS = {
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
acs_raw = census_get("https://api.census.gov/data/2023/acs/acs5",
                     {"get": "NAME," + ",".join(ACS_VARS),
                      "for": "zip code tabulation area:*"})
(RAW / "acs5_2023_zcta.json").write_text(json.dumps(acs_raw))
print(f"{len(acs_raw) - 1:,} ZCTAs returned")"""),
    code("""# Raw JSON response: first 3 records
for row in acs_raw[:4]:
    print(row)"""),
    code("""acs = pd.DataFrame(acs_raw[1:], columns=acs_raw[0]).rename(
    columns={**ACS_VARS, "zip code tabulation area": "zcta"})
acs.head()"""),
    code("""print("Shape:", acs.shape)
print("Types as received:", acs.dtypes.unique())"""),
    code("""# Cast to numeric; note the -666666666 sentinel values the API uses for suppressed estimates
acs_num = acs[list(ACS_VARS.values())].apply(pd.to_numeric)
acs_num.describe().T.round(2)"""),

    md("### Combined Census table: one row per ZIP\n"
       "Preliminary join on ZIP = ZCTA; ZIPs absent from CBP have zero establishments. "
       "A ZIP-to-ZCTA crosswalk replaces this join during cleaning."),
    code("""counts = (pd.concat(cbp.values())
          .assign(ESTAB=lambda d: d["ESTAB"].astype(int))
          .pivot_table(index="zip code", columns="NAICS2017", values="ESTAB", aggfunc="sum")
          .rename(columns={"722513": "limited_service", "722515": "snack_bev_bars"}))

census = acs_num.set_index(acs["zcta"]).join(counts).fillna(
    {"limited_service": 0, "snack_bev_bars": 0})
census["total_qsr"] = census["limited_service"] + census["snack_bev_bars"]

print("Shape:", census.shape)
census.head()"""),
    code("""pd.DataFrame({
    "suppressed (negative sentinel)": (census < 0).sum(),
    "zero": (census == 0).sum(),
}).query("`suppressed (negative sentinel)` > 0 or zero > 0")"""),

    # ---------------- Source 2 ----------------
    md("## Source 2: NYC Restaurant Inspections (Socrata SODA API)\n"
       "Quick-service cuisines only, paged 10,000 records per request with `$limit` / `$offset`."),
    code("""NYC_URL = "https://data.cityofnewyork.us/resource/43nn-pn8j.json"
QSR_CUISINES = ["Coffee/Tea", "Pizza", "Chicken", "Sandwiches", "Donuts", "Hamburgers",
                "Frozen Desserts", "Sandwiches/Salads/Mixed Buffet", "Soups/Salads/Sandwiches",
                "Hotdogs", "Bagels/Pretzels", "Juice, Smoothies, Fruit Salads"]
where = "cuisine_description in (" + ", ".join(f"'{c}'" for c in QSR_CUISINES) + ")"

records, offset, PAGE = [], 0, 10_000
while True:
    resp = requests.get(NYC_URL, params={"$where": where, "$order": ":id",
                                         "$limit": PAGE, "$offset": offset}, timeout=120)
    resp.raise_for_status()
    page = resp.json()
    print(f"offset={offset:>6,}  returned={len(page):>6,}")
    if not page:
        break
    records.extend(page)
    offset += PAGE

(RAW / "nyc_inspections_qsr.json").write_text(json.dumps(records))
print(f"Total: {len(records):,} records")"""),
    code("""# Raw JSON: first record
print(json.dumps(records[0], indent=2))"""),
    code("""nyc = pd.DataFrame(records)
print("Shape:", nyc.shape)
nyc.head()"""),
    code("""nyc.info()"""),
    code("""nyc["cuisine_description"].value_counts().to_frame("inspection rows")"""),
    code("""nyc["grade"].value_counts(dropna=False).to_frame("inspection rows")"""),

    md("## Summary"),
    code("""pd.DataFrame({
    "Dataset": ["Census CBP 722513", "Census CBP 722515", "Census ACS 5-year",
                "Combined Census table", "NYC inspections (QSR)"],
    "Records": [len(cbp["722513"]), len(cbp["722515"]), len(acs), len(census), len(nyc)],
    "Attributes": [cbp["722513"].shape[1], cbp["722515"].shape[1], acs.shape[1],
                   census.shape[1], nyc.shape[1]],
})"""),
]

nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, "data_showcase.ipynb")
print("wrote data_showcase.ipynb")
