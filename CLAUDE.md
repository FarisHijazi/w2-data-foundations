# CLAUDE.md - Week 2 Data Foundations

## Project Overview

This is the Week 2 Data Foundations project for the AI Professionals Bootcamp. It implements a complete ETL pipeline with EDA capabilities.

## Quick Commands

```bash
# Install dependencies
uv sync

# Run complete ETL pipeline
uv run python scripts/run_etl.py

# Run individual day scripts
uv run python scripts/run_day1_load.py
uv run python scripts/run_day2_clean.py
uv run python scripts/run_day3_build_analytics.py

# Run EDA and generate figures
uv run python notebooks/eda.py

# Convert eda.py to notebook format
uv run jupytext --to notebook notebooks/eda.py -o notebooks/eda.ipynb
```

## Architecture

```
src/bootcamp_data/
├── config.py      # Paths dataclass - centralized path management
├── io.py          # Read/write functions (CSV, Parquet)
├── transforms.py  # Schema enforcement (pure functions)
├── quality.py     # Data validation (fail-fast checks)
├── cleaning.py    # Cleaning transforms (pure functions)
└── etl.py         # Pipeline orchestration
```

### Design Principles

1. **Separation of Concerns**
   - I/O isolated in `io.py`
   - Pure transforms in `transforms.py` and `cleaning.py`
   - Orchestration in `etl.py`

2. **Fail-Fast Validation**
   - Use `require_columns()`, `assert_non_empty()`, `assert_unique_key()`
   - Validate before expensive operations

3. **Idempotent Outputs**
   - Parquet files overwrite (not append)
   - Safe to rerun pipeline

4. **Offline-First**
   - No external API calls during ETL
   - All data from `data/raw/`

## Data Flow

```
data/raw/orders.csv, users.csv
        ↓ run_day1_load.py
data/processed/orders.parquet, users.parquet
        ↓ run_day2_clean.py
data/processed/orders_clean.parquet
        ↓ run_day3_build_analytics.py
data/processed/analytics_table.parquet
        ↓ notebooks/eda.py
reports/figures/*.png, reports/summary.md
```

## Key Functions

### Quality Checks (`quality.py`)
- `require_columns(df, cols)` - verify required columns exist
- `assert_non_empty(df, name)` - verify DataFrame not empty
- `assert_unique_key(df, cols)` - verify key uniqueness
- `missingness_report(df)` - generate null value report

### Cleaning (`cleaning.py`)
- `normalize_status(df)` - normalize status to lowercase
- `dedupe_orders(df)` - remove duplicates keeping most recent
- `parse_datetime_safe(df, col)` - parse dates with error handling
- `add_time_parts(df, col)` - extract year, month, day_of_week, hour
- `flag_outliers_percentile(df, col)` - flag outliers using percentiles
- `winsorize(df, col)` - cap extreme values
- `safe_left_join(left, right)` - join with validation

### ETL (`etl.py`)
- `run_etl(paths)` - complete pipeline
- `write_run_metadata(paths, stats)` - save run info to JSON

## Sample Data Issues

The `data/raw/orders.csv` contains intentional quality issues:
- Invalid amount: "not_a_number" → converted to NA
- Invalid date: "not_a_date" → converted to NaT
- Duplicate order_id: A0002 → kept most recent
- Unknown user: 9999 → country is null after join
- Mixed case status: Paid, PAID, paid → normalized to lowercase
- High-value outlier: 1050.00 → flagged as outlier

## Testing

```bash
# Verify imports work
uv run python -c "from bootcamp_data import run_etl"

# Verify pipeline runs
uv run python scripts/run_etl.py

# Check outputs
cat data/processed/_run_meta.json
```

## Dependencies

- pandas >= 2.0.0
- pyarrow >= 14.0.0
- plotly >= 5.0.0
- kaleido >= 0.2.1
- numpy >= 1.24.0
- jupytext >= 1.15.0
