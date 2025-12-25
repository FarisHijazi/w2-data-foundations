# Week 2: Data Foundations & Exploratory Analysis

Offline-first ETL pipeline + EDA mini analytics project for the AI Professionals Bootcamp.

## Project Overview

This project demonstrates a complete data workflow covering:
- **Day 1**: Data loading and schema enforcement
- **Day 2**: Quality checks, cleaning, and deduplication
- **Day 3**: Datetime parsing, outlier handling, and safe joins
- **Day 4**: Exploratory Data Analysis with Plotly
- **Day 5**: Pipeline consolidation and handoff documentation

## Project Structure

```
W2_Data/
├── data/
│   ├── raw/              # Immutable input data (never edit)
│   ├── cache/            # API responses (safe to delete)
│   ├── processed/        # Clean Parquet outputs (safe to recreate)
│   └── external/         # Reference data drops
├── notebooks/
│   ├── eda.ipynb         # Exploratory Data Analysis notebook
│   └── eda.py            # EDA as Python script (jupytext)
├── reports/
│   ├── figures/          # Exported PNG visualizations
│   └── summary.md        # Analysis findings and caveats
├── scripts/
│   ├── run_day1_load.py  # Day 1: Load + schema enforcement
│   ├── run_day2_clean.py # Day 2: Quality + cleaning
│   ├── run_day3_build_analytics.py  # Day 3: Transforms + joins
│   └── run_etl.py        # Complete ETL pipeline (Days 1-3)
├── src/bootcamp_data/    # Reusable Python package
│   ├── __init__.py
│   ├── config.py         # Paths dataclass
│   ├── io.py             # Read/write functions
│   ├── transforms.py     # Schema enforcement
│   ├── quality.py        # Data validation functions
│   ├── cleaning.py       # Cleaning transformations
│   └── etl.py            # Pipeline orchestration
├── pyproject.toml        # Project dependencies
└── README.md             # This file
```

---

## Quick Start

### 1. Install uv (if not installed)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. Sync dependencies

```bash
cd W2_Data
uv sync
```

### 3. Run the complete ETL pipeline

```bash
uv run python scripts/run_etl.py
```

### 4. Run EDA analysis

```bash
uv run python notebooks/eda.py
```

### 5. Verify outputs

```bash
ls -la data/processed/
ls -la reports/figures/
```

---

## Expected Requirements & Passing Criteria

### ETL Pipeline Requirements

- [ ] `uv sync` installs all dependencies successfully
- [ ] `python scripts/run_etl.py` runs cleanly without errors
- [ ] Pipeline completes all three stages (Day 1, Day 2, Day 3)
- [ ] Logging output shows row counts and processing steps

### Processed Data Requirements

- [ ] `data/processed/orders.parquet` exists (schema-enforced orders)
- [ ] `data/processed/users.parquet` exists (typed users table)
- [ ] `data/processed/orders_clean.parquet` exists (cleaned, deduplicated)
- [ ] `data/processed/analytics_table.parquet` exists (analysis-ready)
- [ ] `data/processed/_run_meta.json` exists with run metadata

### Analytics Table Schema

The `analytics_table.parquet` must contain:
- [ ] `order_id` (string) - unique order identifier
- [ ] `user_id` (string) - user reference
- [ ] `amount` (Float64) - order value in SAR
- [ ] `quantity` (Int64) - number of items
- [ ] `created_at` (datetime64[ns, UTC]) - parsed timestamp
- [ ] `status` (string) - normalized order status (lowercase)
- [ ] `year`, `month`, `day_of_week`, `hour` (Int64) - time components
- [ ] `amount_outlier` (boolean) - outlier flag
- [ ] `amount_winsorized` (Float64) - capped amount
- [ ] `country` (string) - user's country from join
- [ ] `signup_date` (string) - user's signup date from join

### Data Quality Checks Verified

- [ ] Duplicate order_id entries removed (1 duplicate in sample data)
- [ ] Status values normalized to lowercase
- [ ] Invalid dates converted to NaT (1 "not_a_date" entry)
- [ ] Invalid amounts converted to NA (1 "not_a_number" entry)
- [ ] Outliers flagged using 1st/99th percentile method
- [ ] Join validation ensures no row explosion

### EDA Notebook Requirements

- [ ] `notebooks/eda.ipynb` exists and is executable
- [ ] Notebook reads ONLY from `data/processed/` (never raw)
- [ ] Contains 3-6 quantified EDA questions
- [ ] Each question has clear metric + group + filter definition
- [ ] Plotly visualizations with proper axis labels and titles
- [ ] Bootstrap confidence interval computed for at least one comparison

### Report Requirements

- [ ] `reports/figures/` contains exported PNG charts:
  - [ ] `amount_distribution.png`
  - [ ] `orders_by_country.png`
  - [ ] `orders_over_time.png`
  - [ ] `amount_by_status.png`
  - [ ] `orders_by_dow.png`
- [ ] `reports/summary.md` contains:
  - [ ] Key findings (quantified)
  - [ ] Data definitions (metrics, calculations)
  - [ ] Caveats (missingness %, join coverage, outlier handling)
  - [ ] Next questions for downstream teams

### Documentation Requirements

- [ ] README explains how to reproduce the analysis
- [ ] README lists all passing criteria
- [ ] `_run_meta.json` contains timestamp and row counts
- [ ] Code is well-documented with docstrings

### Code Quality Requirements

- [ ] All modules in `src/bootcamp_data/` are importable
- [ ] Functions use type hints
- [ ] No hardcoded paths (use `config.py` Paths)
- [ ] Pure functions in `transforms.py` and `cleaning.py` (no I/O)
- [ ] I/O isolated in `io.py`

---

## Verification Commands

Run these commands to verify your implementation passes all criteria:

```bash
# 1. Clean slate - remove processed outputs
rm -rf data/processed/*.parquet data/processed/*.json

# 2. Run ETL pipeline
uv run python scripts/run_etl.py

# 3. Verify outputs exist
ls data/processed/

# Expected output:
# _run_meta.json
# analytics_table.parquet
# orders.parquet
# orders_clean.parquet
# users.parquet

# 4. Check run metadata
cat data/processed/_run_meta.json

# 5. Verify analytics table schema
uv run python -c "
import pandas as pd
df = pd.read_parquet('data/processed/analytics_table.parquet')
print('Rows:', len(df))
print('Columns:', list(df.columns))
print()
print(df.dtypes)
"

# 6. Run EDA and generate figures
uv run python notebooks/eda.py

# 7. Verify figures exported
ls reports/figures/

# Expected output:
# amount_by_status.png
# amount_distribution.png
# orders_by_country.png
# orders_by_dow.png
# orders_over_time.png
```

---

## Key Concepts

### Offline-First Workflow

Your pipeline works without internet:
- Raw data is version-controlled or cached
- Processed outputs are reproducible
- No external API calls during ETL

### Idempotent Outputs

Running the pipeline multiple times produces the same result:
- Parquet files overwritten (not appended)
- Run metadata includes timestamp
- Safe to rerun after failures

### Schema Enforcement

Don't trust pandas dtype inference:
- IDs are strings (preserve leading zeros)
- Use `pd.to_numeric(..., errors="coerce")` for numerics
- Use nullable dtypes (`Int64`, `Float64`, `string`)

### Fail-Fast Validation

Catch data issues early:
- `require_columns()` - check required columns exist
- `assert_non_empty()` - check DataFrame not empty
- `assert_unique_key()` - check key uniqueness
- `validate="many_to_one"` - prevent join explosions

---

## Sample Data Quality Issues

The sample `data/raw/orders.csv` contains intentional quality issues:

| Issue | Row | Field | Value |
|-------|-----|-------|-------|
| Invalid amount | A0003 | amount | "not_a_number" |
| Invalid date | A0005 | created_at | "not_a_date" |
| Missing quantity | A0004 | quantity | empty |
| Missing amount | A0040 | amount | empty |
| Duplicate order | A0002 | order_id | appears twice |
| Unknown user | A0013 | user_id | "9999" not in users |
| Inconsistent status | Various | status | Mixed case (Paid, PAID, paid) |
| High-value outlier | A0035 | amount | 1050.00 (25x median) |

These issues are handled by the pipeline:
- Invalid values → NA
- Duplicates → keep most recent
- Status → normalized to lowercase
- Outliers → flagged and winsorized

---

## Module Reference

| Module | Purpose |
|--------|---------|
| `config.py` | Centralized `Paths` dataclass |
| `io.py` | CSV/Parquet read/write with dtypes |
| `transforms.py` | Schema enforcement |
| `quality.py` | Validation functions (fail-fast) |
| `cleaning.py` | Cleaning transforms (pure functions) |
| `etl.py` | Pipeline orchestration |

---

## Learning Objectives

By completing this project, you can:

1. **Scaffold** a reproducible data project with standard layout
2. **Load** CSV with explicit dtypes and handle missing values
3. **Validate** data quality with fail-fast checks
4. **Clean** data: normalize, dedupe, handle missingness
5. **Transform** datetimes safely with UTC handling
6. **Flag** outliers using percentile/IQR methods
7. **Join** tables safely with merge validation
8. **Analyze** data with measurable EDA questions
9. **Visualize** with Plotly and export to PNG
10. **Document** findings with caveats and next steps

---

## Dependencies

Core:
- pandas >= 2.0.0
- pyarrow >= 14.0.0
- plotly >= 5.0.0
- kaleido >= 0.2.1 (PNG export)
- numpy >= 1.24.0

Development:
- jupytext >= 1.15.0
- nbformat >= 5.9.0
- pytest >= 7.0.0
- ruff >= 0.1.0
