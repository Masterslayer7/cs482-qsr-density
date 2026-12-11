# Glossary

Every abbreviation, code and column name used in this project.

## Project and data sources

- **QSR**: Quick-Service Restaurant (fast food, coffee, snack, ice cream); the thing we count
- **Census**: U.S. Census Bureau; source of all data files
- **CBP**: County Business Patterns; annual Census count of business establishments by industry and area. Gives our target
- **ACS**: American Community Survey; yearly Census survey of demographics. Gives our features
- **ACS 5-year**: estimates pooled over 5 years of survey responses (2019–2023 here); needed for small areas like ZCTAs
- **API**: Application Programming Interface; how `fetch_sample.py` downloads the Census data

## Geography

- **ZIP**: ZIP code; a USPS mail delivery route, not a fixed area. Used by CBP
- **ZCTA**: ZIP Code Tabulation Area; the Census's area-based approximation of a ZIP code. Used by ACS. One ZCTA = one row in our model
- **ZCTA5**: 5-digit ZCTA (all ZCTAs are 5 digits)
- **FIPS**: Federal Information Processing Standards codes; numeric IDs for states and counties
  - State FIPS: 2 digits (`34` = New Jersey); `01`–`56` = 50 states + DC; `72` = Puerto Rico (dropped)
  - County FIPS: 5 digits = state (2) + county (3), e.g. `34013` = Essex County, NJ
- **GEOID**: Geographic Identifier; the Census ID of an area (a FIPS code for counties, the 5 digits for a ZCTA)
- **DC**: District of Columbia

## Industry codes

- **NAICS**: North American Industry Classification System; standard codes for business types
- **NAICS2017**: the 2017 version of the codes, used by CBP 2023
- **722513**: Limited-service restaurants (fast food, sandwich, pizza; order at the counter, pay before eating)
- **722515**: Snack and nonalcoholic beverage bars (coffee shops, donuts, ice cream, juice bars)
- `qsr_count` = 722513 count + 722515 count

## CBP columns

- **ESTAB**: number of establishments (physical business locations) in that ZIP and industry
- **NAICS2017_LABEL**: text name of the NAICS code
- **zip code**: the ZIP the establishments are in
- Smallest published `ESTAB` is 3; counts fall smoothly from 3 upward (no pile-up), so ZIP + code pairs with 1–2 establishments are not published
- A ZIP missing from CBP therefore has **fewer than 3** establishments of that code (0, 1 or 2), not necessarily 0

## ACS variable codes

- Code format: `B01003_001E` = table `B01003`, line `001`, `E` = estimate (an `M` suffix would be the margin of error)
- **MOE**: Margin of Error; ACS is a sample survey, so each estimate has uncertainty. We only pulled estimates

| Code | Our name | Meaning |
|---|---|---|
| `B01003_001E` | `population` | Total population |
| `B19013_001E` | `median_hh_income` | Median household income, past 12 months, 2023 dollars |
| `B01002_001E` | `median_age` | Median age |
| `B25010_001E` | `avg_household_size` | Average people per occupied housing unit |
| `B17001_001E` | `poverty_universe` | People whose poverty status could be determined (denominator for poverty rate) |
| `B17001_002E` | `below_poverty` | People with income below the poverty line, past 12 months |
| `B15003_001E` | `pop_25_plus` | People aged 25+ (denominator for education rate) |
| `B15003_022E` | `bachelors` | People 25+ whose highest degree is a bachelor's (excludes master's and above) |
| `B08301_001E` | `workers` | Workers aged 16+ (denominator for commute rates) |
| `B08301_010E` | `commute_transit` | Workers who commute by public transit (excluding taxi) |
| `B08301_019E` | `commute_walked` | Workers who walk to work |
| `B25003_001E` | `occupied_units` | Occupied housing units (denominator for renter rate) |
| `B25003_003E` | `renter_occupied` | Renter-occupied housing units |

## Engineered features

| Feature | Formula | Undefined (NaN) when |
|---|---|---|
| `poverty_rate` | `below_poverty / poverty_universe` | no one with poverty status determined |
| `bachelors_share` | `bachelors / pop_25_plus` | no residents 25+ |
| `transit_share` | `commute_transit / workers` | no workers |
| `walk_share` | `commute_walked / workers` | no workers |
| `renter_share` | `renter_occupied / occupied_units` | no occupied homes |
| `worker_share` | `workers / population` | never (population > 0 after filters) |
| `pop_density` | `population / land_sqmi` (people per sq mi) | never |
| `acs_missing` | 1 if any ACS feature is missing or undefined, else 0 | never |

- Rates are fractions from 0 to 1, not percentages
- Transformed names in the model table:
  - `log_<name>` = `log1p(<name>)`: `log_population`, `log_pop_density`, `log_median_hh_income`
  - `sqrt_<name>` = square root: `sqrt_poverty_rate`, `sqrt_bachelors_share`, `sqrt_transit_share`, `sqrt_walk_share`, `sqrt_renter_share`
  - `avg_household_size` keeps its name but is capped to [1.44, 4.22] (training 1st / 99th percentiles)
- **Skew**: asymmetry of a distribution; 0 = symmetric, > 1 = long right tail
- **Capping (winsorizing)**: moving values beyond a bound to the bound itself
- **Spearman ρ (rho)**: rank correlation from −1 to 1; robust to skew and outliers, used for the correlation heatmaps

## ACS missing-value codes

- **-666666666**: estimate could not be computed (too few survey responses in that area). Treat as missing (NaN)
- Appears in: `median_hh_income` (3,154), `median_age` (964), `avg_household_size` (1,176)
- **NaN**: Not a Number; pandas' marker for a missing value

## Relationship file columns (`tab20_zcta520_county20_natl.txt`)

- **tab20**: 2020 tabulation (relationship) file
- **zcta520 / `_20` suffix**: 2020 ZCTA5 boundaries
- **OID**: Object ID; internal Census database ID, not useful
- **NAMELSAD**: Name + Legal/Statistical Area Description, e.g. "Essex County"
- **AREALAND / AREAWATER**: land / water area in square meters (m²); ÷ 2,589,988 = square miles
- **AREALAND_PART**: land area of the overlap between one ZCTA and one county
- **MTFCC**: MAF/TIGER Feature Class Code; Census code for the type of area (not needed)
- **MAF/TIGER**: Master Address File / Topologically Integrated Geographic Encoding and Referencing; the Census geography database
- **CLASSFP**: FIPS class code; legal type of area (not needed)
- **FUNCSTAT**: functional status; whether the area is an active government unit (not needed)

## Preprocessing terms

- **EDA**: Exploratory Data Analysis; distributions, missing values, correlations before modeling
- **log1p**: log(1 + x); compresses right-skewed values and works on 0
- **Imputation**: filling missing values (we use `IterativeImputer`, which predicts each gap from the other features, fit on training rows)
- **Scaling / StandardScaler**: rescale each feature to mean 0, standard deviation 1
- **Leakage**: test data influencing training (e.g. scaling fit on all rows); avoided by fitting on train only
- **Seed / `random_state=42`**: fixed randomness so results are reproducible

## Modeling and evaluation terms

- **CV**: Cross-Validation; train/evaluate on several splits and average the scores
- **GroupKFold**: CV where whole groups (states) are held out together
- **GroupShuffleSplit**: one random train/test split by group; used for our state-level test set
- **Baseline**: trivial model (always predict the training mean) that every real model must beat
- **MAE**: Mean Absolute Error; average size of the error, in restaurants
- **MSE**: Mean Squared Error; average squared error
- **RMSE**: Root Mean Squared Error; √MSE, in restaurants; punishes large errors more than MAE
- **R²**: coefficient of determination; share of variance explained (1 = perfect, 0 = same as the mean baseline, below 0 = worse)
- **Residual**: actual − predicted; positive = more QSRs than expected (saturated), negative = fewer (underserved)
- **ElasticNet**: linear regression with L1 + L2 penalties
- **L1 / L2**: penalty on the absolute / squared size of coefficients; L1 can zero out features, L2 shrinks them
- **XGBoost**: eXtreme Gradient Boosting; ensemble of decision trees, each fitting the previous trees' errors
- **SVM / SVR**: Support Vector Machine / Support Vector Regression
- **MLP**: Multi-Layer Perceptron; a basic feed-forward neural network
- **SHAP**: SHapley Additive exPlanations; how much each feature pushed a single prediction up or down
- **k-means**: clustering into k groups by distance to group centers
- **DBSCAN**: Density-Based Spatial Clustering of Applications with Noise; clusters dense regions, labels outliers as noise
- **Silhouette score**: cluster quality from −1 to 1; higher = tighter, better-separated clusters
- **Elbow method**: plot within-cluster error vs. k; pick k where the improvement levels off
