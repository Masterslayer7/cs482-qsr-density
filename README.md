# QSR Density Modeling (CS482 Milestone 3)

Predicts quick-service restaurant (QSR) counts for U.S. ZIP Code Tabulation Areas (ZCTAs) from ACS demographics, then uses model residuals to flag underserved and saturated markets.

Abbreviations, codes and column names: [GLOSSARY.md](GLOSSARY.md)

Report plan (sections, owners, figure sources): [report/OUTLINE.md](report/OUTLINE.md)

## Submission Notebook

[QSR_Density_Modeling.ipynb](QSR_Density_Modeling.ipynb) is the single notebook submitted with the report. It combines the three working notebooks in run order (preprocessing → clustering → supervised modeling) and reproduces every result with **Run All** from the repository root (about 10 to 15 minutes).

The notebooks in `notebooks/` are the working copies it was built from; if one changes, rebuild the merged notebook so the two stay in sync.

## Setup

```bash
uv sync                      # creates .venv from uv.lock
uv run jupyter lab           # or open notebooks/ in VS Code and pick .venv as kernel
```

## Data

- `data/raw/cbp_2023_722513.json`, `cbp_2023_722515.json`: Census CBP 2023 establishment counts by ZIP (committed)
- `data/raw/acs5_2023_zcta.json`: ACS 2023 5-year demographics by ZCTA (committed)
- `data/raw/tab20_zcta520_county20_natl.txt`: Census 2020 ZCTA-to-county relationship file (committed)
  - Source: https://www2.census.gov/geo/docs/maps-data/data/rel2020/zcta520/tab20_zcta520_county20_natl.txt
  - Pipe-delimited, UTF-8 with BOM (`encoding="utf-8-sig"`); drop rows with blank `GEOID_ZCTA5_20`
  - State = first 2 digits of `GEOID_COUNTY_20`; 137 ZCTAs span 2+ states → take the county part with largest `AREALAND_PART`
  - Land area (m²) = `AREALAND_ZCTA5_20` → population density
- `data/processed/`: handoff files produced by `01_eda_preprocessing.ipynb` (committed)
- `data/processed/zcta_clusters.csv`: `zcta`, `cluster` (0–4), `cluster_name` from `03_clustering.ipynb`
  - k-means fit on training rows only, so safe to join by `zcta` as an optional feature (one-hot) or to summarize residuals by cluster
  - Clusters: Affluent suburbs, Dense urban neighborhoods, Small working towns, Tiny aging rural areas, Lower-income towns
- Re-fetch raw data: put `CENSUS_API_KEY=...` in `.env`, then `uv run fetch_sample.py`

## Ownership

| Notebook | Owner | Report sections |
|---|---|---|
| `notebooks/01_eda_preprocessing.ipynb` | Person A | Data knowledge, preprocessing, work distribution |
| `notebooks/02_supervised_1.ipynb` | Person B | Model experiments, justification, prior-work comparison, conclusion |
| `notebooks/03_clustering.ipynb` | Person A | Unsupervised results |

Only edit your own notebooks; this keeps merges conflict-free.

## Handoff contract (A → B)

- Scope: 50 states + DC (state FIPS ≤ 56); Puerto Rico dropped
- File: `data/processed/zcta_model.csv`, one row per ZCTA
- `zcta`: ID, not a feature
- `state`: group label for `GroupKFold` / held-out states, not a feature
- `split`: `train` / `test`; test = 11 of 51 states, `GroupShuffleSplit(test_size=0.2, random_state=42)`
  - Test states: AR, ID, IL, KY, MS, NJ, NM, NY, SC, TX, VA (9,404 rows, 28.5%)
  - Train: 40 states, 23,646 rows
- `qsr_count`: target (722513 + 722515 establishments)
  - 0 = fewer than 3 of each code (CBP does not publish smaller counts); ~60% of rows
  - Heavily right-skewed (skew ≈ 2.9); consider `log1p` or a Poisson loss
- All remaining columns: model-ready features, transforms and scaling fit on `train` rows only
  - Missing ACS values filled with `IterativeImputer` (fit on `train` rows)
  - `acs_missing` (0/1): an ACS feature was missing or undefined (zero denominator) before filling; a normal feature
- Preprocessing decisions (dropped columns, transforms, why): `data/processed/README.md`
- Column names are frozen once the final version is pushed

## Reproducibility

- `random_state=42` everywhere
- Run order: `01` → `03` → `02` (`02` joins the cluster labels written by `03`)
