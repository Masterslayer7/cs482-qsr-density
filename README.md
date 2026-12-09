# QSR Density Modeling (CS482 Milestone 3)

Predicts quick-service restaurant (QSR) counts for U.S. ZIP Code Tabulation Areas (ZCTAs) from ACS demographics, then uses model residuals to flag underserved and saturated markets.

## Setup

```bash
uv sync                      # creates .venv from uv.lock
uv run jupyter lab           # or open notebooks/ in VS Code and pick .venv as kernel
```

## Data

- `data/raw/cbp_2023_722513.json`, `cbp_2023_722515.json`: Census CBP 2023 establishment counts by ZIP (committed)
- `data/raw/acs5_2023_zcta.json`: ACS 2023 5-year demographics by ZCTA (committed)
- `data/processed/`: handoff files produced by `01_eda_preprocessing.ipynb` (committed)
- Re-fetch raw data: put `CENSUS_API_KEY=...` in `.env`, then `uv run fetch_sample.py`

## Ownership

| Notebook | Owner | Report sections |
|---|---|---|
| `notebooks/01_eda_preprocessing.ipynb` | Person A | Data knowledge, preprocessing, work distribution |
| `notebooks/02_supervised.ipynb` | Person B | Model experiments, justification, prior-work comparison, conclusion |
| `notebooks/03_clustering.ipynb` | Person A | Unsupervised results |

Only edit your own notebooks; this keeps merges conflict-free.

## Handoff contract (A → B)

- File: `data/processed/zcta_model.csv`, one row per ZCTA
- `zcta`: ID, not a feature
- `state`: group label for `GroupKFold` / held-out states, not a feature
- `split`: `train` / `test`; test = ~20% of states, `GroupShuffleSplit(random_state=42)`
- `qsr_count`: target (722513 + 722515 establishments)
- All remaining columns: model-ready features, transforms and scaling fit on `train` rows only
- Preprocessing decisions (dropped columns, transforms, why): `data/processed/README.md`
- Column names are frozen once the final version is pushed

## Reproducibility

- `random_state=42` everywhere
- Run order: `01` → `02` → `03`
