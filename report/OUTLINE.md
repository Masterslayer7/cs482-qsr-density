# Report Outline (Draft)

Milestone 3 report: structure, owners, and where every number and figure comes from.

## Organization

**Where to write**
- One shared Google Doc for the final report (both edit at once, comments, export to PDF)
- This file stays the plan; update it if a section moves or changes owner

**Ownership**
- Yug: Data, Preprocessing, Clustering, data limitations
- Nate: Supervised Experiments, Model Justification, Prior Work, Conclusion
- Shared: Introduction, Interpretation, Limitations (each writes their part)
- Each person writes only their own sections; final pass by whoever finishes first (consistent tense, numbering, figure captions)

**Rules**
- Every number comes from a notebook output; no retyping from memory
- Every figure comes from `figures/`; caption = what it shows + the takeaway in one sentence
- Figures and tables numbered in order of appearance (Figure 1, Table 1, ...)
- Present tense for what the data shows, past tense for what we did
- Define each abbreviation on first use (see `GLOSSARY.md`)
- Target length: ~10 pages + appendix

## Requirement Coverage

| Required in report | Section | Grading weight |
|---|---|---|
| Project name, members, work distribution | Title Page, Work Distribution | Report quality 20% |
| Knowledge about the data | Data | Data preparation 20% |
| Preprocessing steps and results | Preprocessing | Data preparation 20% |
| Model experiments and metrics | Clustering, Supervised Experiments | Model development 40% |
| Justification for model choices | Model Justification | Model development 40% |
| Interpretation of findings | Interpretation | Report quality 20% |
| Comparison with previous work, unique contributions | Prior Work and Contributions | Report quality 20% |
| Link to executable notebook | Title Page, Reproducibility | Required |
| Link to video | Title Page, Reproducibility | Required |

## Sections

### Title Page
- **Owner:** Yug
- Project name: *QSR Density Modeling: Predicting Quick-Service Restaurant Counts from ZIP-Level Demographics*
- Members: Yug Patel, Nate [last name]
- Course, date
- Links: GitHub repo (notebooks), video (set public or add the instructor before submitting)

### Work Distribution
- **Owner:** Yug
- Table: member | notebooks | report sections | video parts
  - Yug: `01_eda_preprocessing.ipynb`, `03_clustering.ipynb`; Data, Preprocessing, Clustering
  - Nate: `02_supervised_1.ipynb`; Supervised Experiments, Model Justification, Prior Work, Conclusion

### Introduction
- **Owner:** Yug drafts, Nate edits
- Problem: where are quick-service restaurant markets underserved or saturated?
- Objective: predict QSR counts per ZCTA from demographics; residuals flag markets
- Approach in one paragraph: national ZCTA data, state-held-out evaluation, supervised + clustering
- Contributions (3 bullets): national ZCTA coverage; held-out-state evaluation with baselines; residual-based market flags

### Data
- **Owner:** Yug
- **Sources:** CBP 2023 (target), ACS 2023 5-year (features), Census ZCTA-to-county file (state, land area)
  - Source: `01` Load Raw Data and Fix Types; `GLOSSARY.md`
- **Unit and scope:** one row per ZCTA; 50 states + DC; 33,050 rows after filters
- **Variable types:** table of each variable, type, kind (count, median, mean, share, identifier)
  - Source: `01` Variable Types table
- **Target distribution:** 59.9% zeros, mean 10.3, variance 394.7, skew 2.89
  - Figure: `target_distribution.png`
- **Data problems** (one short paragraph each)
  - Censoring: CBP hides counts of 1–2, so 0 means "fewer than 3" (`01` Target Construction)
  - Missing values: 7.7% of incomes missing, concentrated in tiny ZCTAs (missing at random given population) (`missing_by_population.png`)
  - High correlation: 38 of 78 raw-count pairs with |ρ| ≥ 0.7 (`correlation_before_after.png`, left panel)
  - Skew: 9 of 11 features with skew > 1 (`feature_distributions_raw.png`)
  - Outliers: zero-population airports and office buildings; household sizes up to 13.7 (group housing)
  - ZIP vs. ZCTA: matched by code; boundaries can differ

### Preprocessing
- **Owner:** Yug
- One paragraph per step, each with *what*, *why*, *result* (numbers from the `01` findings cells)
  - Row filters: Puerto Rico and zero-population ZCTAs; 33,772 → 33,050; 0.06% of QSRs lost
  - Feature engineering: counts → 6 rates + density; strong pairs 38 → 0 (`correlation_before_after.png`)
  - Train/test split: 11 of 51 states held out (28.5% of rows); train vs. test comparison table
  - Transforms: log / square root / cap; skew before vs. after table (`feature_distributions_transformed.png`)
  - Imputation: `IterativeImputer` vs. median check table (error 19% lower); `acs_missing` flag (`imputed_vs_observed.png`)
  - Scaling: `StandardScaler` on training rows; test shift in transit share (NY, NJ)
- Final table: 11 features + flag, 33,050 rows
- **Appendix A:** full preprocessing log (21 rows) from `data/processed/README.md`

### Clustering
- **Owner:** Yug
- **Method:** k-means on 11 features, fit on training rows; target and flag excluded (and why)
- **Choosing k:** elbow + silhouette table; k = 5 and why (`clustering_k_selection.png`)
- **Profiles:** five named clusters with medians (`cluster_profiles.png`)
- **QSRs by cluster:** table + Kruskal–Wallis (ε² = 0.54) (`qsr_by_cluster.png`)
- **Robustness:** Ward agglomerative, adjusted Rand index 0.34; which clusters hold up
- **2-D view:** PCA axes = size/urban form and economic hardship (`cluster_pca.png`)
- Source: `03` Clustering Findings

### Supervised Experiments
- **Owner:** Nate
- **Evaluation protocol:** GroupKFold(5) by state on training rows; test states scored once; metrics on the count scale; mean baseline beside every metric
- **Models:** baseline, ElasticNet, Poisson regression, random forest, XGBoost (Poisson vs. log target), MLP; optional two-part model
- **Results table:** CV mean ± std and test RMSE / MAE / R² per model (`results/supervised_metrics.csv`)
- **Plots:** predicted vs. actual, residuals (`figures/supervised_*`)
- Source: `02` Requirements Checklist

### Model Justification
- **Owner:** Nate
- Why each model family (linear baseline, count model for over-dispersed target, trees for nonlinearity, neural network)
- Hyperparameter search: ranges, method, best values
- Why Poisson loss or log target (variance ≈ 38× mean; 60% zeros)
- Why state-grouped CV (neighboring ZCTAs share markets)

### Interpretation
- **Owners:** Nate (models), Yug (data and clusters)
- Nate: feature importance / SHAP; which demographics drive counts
- Nate: residual ranking: top underserved and saturated test ZCTAs (caveat: 0 = fewer than 3)
- Yug: feature–target correlations (`feature_target_correlation.png`): size and urban form dominate
- Yug: residuals summarized by cluster, if Nate joins `zcta_clusters.csv`
- Joint closing paragraph: what the models and clusters agree on

### Prior Work and Contributions
- **Owner:** Nate
- Table from `02` Prior Work: Powell et al. (2007), TDLPoof, ankur715/Starbucks, pranav-dahiya/Yelp
- Our results next to theirs, with the differences in task and scale
- Contributions vs. prior work (from Milestone 2, Section 7)

### Limitations
- **Owners:** Yug (data), Nate (models)
- Data: CBP censoring below 3; ZIP vs. ZCTA mismatch; one year only; noisy rates in tiny ZCTAs; imputed values for 7.9% of rows
- Models: residuals show deviation from demographics, not unmet demand; held-out states differ in mix (more Southern states)

### Conclusion and Next Steps
- **Owner:** Nate
- 3–4 sentences: what worked, best model, main drivers
- Lessons learned (one each)
- Next steps: 2018 → 2023 backtest of flagged ZCTAs; separate models per NAICS code; neighbor-ZCTA features

### Reproducibility
- **Owner:** Yug
- Repo link; `uv sync`; run order `01` → `02` → `03`; seed 42
- Links: notebooks, video

### References
- **Owner:** both add as they cite
- Data sources (Census CBP, ACS, relationship file), prior work, libraries (scikit-learn, XGBoost, SHAP)

## Figure Plan

| Figure | Section | Status |
|---|---|---|
| `target_distribution.png` | Data | Done |
| `missing_by_population.png` | Data | Done |
| `feature_distributions_raw.png` | Data | Done |
| `correlation_before_after.png` | Data / Preprocessing | Done |
| `feature_distributions_transformed.png` | Preprocessing | Done |
| `imputed_vs_observed.png` | Preprocessing | Done |
| `feature_target_correlation.png` | Interpretation | Done |
| `top_features_vs_target.png` | Data or Interpretation | Done |
| `clustering_k_selection.png` | Clustering | Done |
| `cluster_profiles.png` | Clustering | Done |
| `qsr_by_cluster.png` | Clustering | Done |
| `cluster_pca.png` | Clustering | Done |
| `supervised_*` (results, residuals, SHAP) | Supervised / Interpretation | Nate |

## Video Alignment (≤ 30 min, aim ~20)

| Part | Speaker | Matches report section |
|---|---|---|
| Introduction, objective, dataset | Yug | Introduction, Data |
| Preprocessing | Yug | Preprocessing |
| Clustering | Yug | Clustering |
| Modeling, tuning, results | Nate | Supervised Experiments, Model Justification |
| Interpretation, prior work | Nate | Interpretation, Prior Work |
| Conclusion, lessons, own contributions | Both | Conclusion |
