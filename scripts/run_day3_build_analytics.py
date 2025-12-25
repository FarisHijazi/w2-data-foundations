#!/usr/bin/env python
"""Day 3 ETL Script: Datetime parsing, outliers, and safe joins.

This script demonstrates advanced data transformations:
1. Parse datetime columns safely
2. Extract time components (year, month, day_of_week, hour)
3. Flag and handle outliers
4. Join orders with users safely

Usage:
    python scripts/run_day3_build_analytics.py

Requires:
    - data/processed/orders_clean.parquet (from Day 2)
    - data/processed/users.parquet (from Day 1)
"""

import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path

# Make `src/` importable when running as a script
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from bootcamp_data.cleaning import (
    add_time_parts,
    flag_outliers_percentile,
    parse_datetime_safe,
    safe_left_join,
    winsorize,
)
from bootcamp_data.config import make_paths
from bootcamp_data.io import read_parquet, write_parquet
from bootcamp_data.quality import assert_unique_key

log = logging.getLogger(__name__)


def main() -> None:
    """Main ETL entry point for Day 3."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s %(name)s: %(message)s",
    )

    # Initialize paths
    p = make_paths(ROOT)
    log.info("Project root: %s", p.root)

    # Load Day 2 output
    log.info("Loading cleaned orders from Day 2...")
    orders = read_parquet(p.processed / "orders_clean.parquet")
    log.info("Loaded %d orders", len(orders))

    # Load users
    log.info("Loading users...")
    users = read_parquet(p.processed / "users.parquet")
    log.info("Loaded %d users", len(users))

    # Parse datetime
    log.info("Parsing datetime column...")
    orders = parse_datetime_safe(orders, "created_at", utc=True)
    datetime_nulls = orders["created_at"].isna().sum()
    log.info("Datetime nulls after parsing: %d", datetime_nulls)

    # Add time components
    log.info("Extracting time components...")
    orders = add_time_parts(orders, "created_at", prefix="")
    log.info("Added columns: year, month, day_of_week, hour")

    # Flag outliers
    log.info("Flagging amount outliers (1st-99th percentile)...")
    orders = flag_outliers_percentile(orders, "amount", lower_pct=0.01, upper_pct=0.99)
    outlier_count = orders["amount_outlier"].sum()
    log.info("Outliers flagged: %d", outlier_count)

    # Winsorize for robust aggregations
    log.info("Winsorizing amount values...")
    orders = winsorize(orders, "amount", lower_pct=0.01, upper_pct=0.99)

    # Validate users before join
    users = assert_unique_key(users, "user_id", "user_id")

    # Join orders with users
    log.info("Joining orders with users...")
    analytics = safe_left_join(
        orders, users,
        left_on="user_id", right_on="user_id",
        validate="many_to_one"
    )

    # Check join coverage
    matched = analytics["country"].notna().sum()
    unmatched = analytics["country"].isna().sum()
    log.info("Join results: matched=%d unmatched=%d", matched, unmatched)

    # Write analytics table
    out_path = p.processed / "analytics_table.parquet"
    write_parquet(analytics, out_path)
    log.info("Wrote: %s", out_path)
    log.info("Final columns: %s", list(analytics.columns))

    # Write run metadata
    meta = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "step": "day3_analytics",
        "inputs": {
            "orders_clean": str(p.processed / "orders_clean.parquet"),
            "users": str(p.processed / "users.parquet"),
        },
        "output": str(out_path),
        "stats": {
            "rows": len(analytics),
            "datetime_nulls": int(datetime_nulls),
            "amount_outliers": int(outlier_count),
            "users_matched": int(matched),
            "users_unmatched": int(unmatched),
        },
    }
    meta_path = p.processed / "_run_meta_day3.json"
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    log.info("Run metadata: %s", meta_path)

    log.info("Day 3 analytics complete!")


if __name__ == "__main__":
    main()
