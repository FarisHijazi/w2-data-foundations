#!/usr/bin/env python
"""Unified ETL Pipeline: Run all steps (Days 1-3) in sequence.

This is the main entry point for the complete ETL pipeline.
It combines all daily steps into a single reproducible workflow:
1. Day 1: Load raw data, enforce schema
2. Day 2: Quality checks, cleaning, deduplication
3. Day 3: Datetime parsing, outlier handling, joins

Usage:
    python scripts/run_etl.py

Outputs:
    - data/processed/orders.parquet (schema-enforced)
    - data/processed/users.parquet (typed)
    - data/processed/orders_clean.parquet (cleaned, deduped)
    - data/processed/analytics_table.parquet (analysis-ready)
    - data/processed/_run_meta.json (run metadata)
"""

import logging
import sys
from pathlib import Path

# Make `src/` importable when running as a script
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from bootcamp_data.config import make_paths
from bootcamp_data.etl import run_etl, write_run_metadata

log = logging.getLogger(__name__)


def main() -> None:
    """Main entry point for the complete ETL pipeline."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s %(name)s: %(message)s",
    )

    # Initialize paths
    paths = make_paths(ROOT)
    log.info("Project root: %s", paths.root)

    # Run the complete ETL pipeline
    stats = run_etl(paths)

    # Write run metadata
    write_run_metadata(paths, stats)

    # Print summary
    log.info("")
    log.info("=" * 60)
    log.info("ETL SUMMARY")
    log.info("=" * 60)
    log.info("Raw orders:          %d", stats.raw_orders)
    log.info("Raw users:           %d", stats.raw_users)
    log.info("Orders after clean:  %d", stats.orders_after_clean)
    log.info("Duplicates removed:  %d", stats.orders_duplicates_removed)
    log.info("Datetime nulls:      %d", stats.orders_datetime_nulls)
    log.info("Amount outliers:     %d", stats.orders_amount_outliers)
    log.info("Analytics rows:      %d", stats.analytics_rows)
    log.info("Users matched:       %d", stats.users_matched)
    log.info("Users unmatched:     %d", stats.users_unmatched)
    log.info("=" * 60)


if __name__ == "__main__":
    main()
