"""ETL pipeline orchestration module.

This module provides a unified ETL pipeline that combines all daily
steps into a single reproducible workflow:

1. Day 1: Load raw data, enforce schema
2. Day 2: Quality checks, cleaning, deduplication
3. Day 3: Datetime parsing, outlier handling, joins
"""

import json
import logging
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from .cleaning import (
    add_time_parts,
    dedupe_orders,
    flag_outliers_percentile,
    normalize_status,
    parse_datetime_safe,
    safe_left_join,
    winsorize,
)
from .config import Paths
from .io import read_orders_csv, read_parquet, read_users_csv, write_parquet
from .quality import (
    assert_non_empty,
    assert_unique_key,
    missingness_report,
    require_columns,
)
from .transforms import enforce_schema

log = logging.getLogger(__name__)


@dataclass
class ETLStats:
    """Statistics collected during ETL run."""

    raw_orders: int = 0
    raw_users: int = 0
    orders_after_schema: int = 0
    orders_after_clean: int = 0
    orders_duplicates_removed: int = 0
    orders_datetime_nulls: int = 0
    orders_amount_outliers: int = 0
    analytics_rows: int = 0
    users_matched: int = 0
    users_unmatched: int = 0


def run_day1_load(paths: Paths) -> tuple[pd.DataFrame, pd.DataFrame, ETLStats]:
    """Day 1: Load raw data and enforce schema.

    Args:
        paths: Project paths configuration

    Returns:
        Tuple of (orders_df, users_df, stats)
    """
    stats = ETLStats()

    # Load raw data
    log.info("Loading raw data...")
    orders = read_orders_csv(paths.raw / "orders.csv")
    users = read_users_csv(paths.raw / "users.csv")

    stats.raw_orders = len(orders)
    stats.raw_users = len(users)
    log.info("Loaded rows: orders=%d users=%d", stats.raw_orders, stats.raw_users)

    # Validate raw data
    orders = (
        orders.pipe(require_columns, ["order_id", "user_id", "amount", "created_at"])
        .pipe(assert_non_empty, "orders")
    )
    users = (
        users.pipe(require_columns, ["user_id", "country"])
        .pipe(assert_non_empty, "users")
    )

    # Enforce schema
    log.info("Enforcing schema on orders...")
    orders = enforce_schema(orders)
    stats.orders_after_schema = len(orders)

    return orders, users, stats


def run_day2_clean(
    orders: pd.DataFrame, stats: ETLStats
) -> tuple[pd.DataFrame, ETLStats]:
    """Day 2: Quality checks, cleaning, deduplication.

    Args:
        orders: Schema-enforced orders DataFrame
        stats: ETL statistics to update

    Returns:
        Tuple of (cleaned_orders, updated_stats)
    """
    log.info("Running Day 2: Data cleaning...")

    # Missingness report
    miss_report = missingness_report(orders)
    log.info("Missingness report:\n%s", miss_report.to_string())

    # Normalize status values
    orders = normalize_status(orders, "status")
    log.info("Status values normalized: %s", orders["status"].value_counts().to_dict())

    # Deduplicate orders
    orders_before = len(orders)
    orders = dedupe_orders(orders, key_column="order_id", sort_by="created_at")
    stats.orders_duplicates_removed = orders_before - len(orders)
    log.info("Removed %d duplicate orders", stats.orders_duplicates_removed)

    # Validate unique keys after dedup
    orders = assert_unique_key(orders, "order_id", "order_id")

    stats.orders_after_clean = len(orders)
    log.info("Orders after cleaning: %d rows", stats.orders_after_clean)

    return orders, stats


def run_day3_analytics(
    orders: pd.DataFrame, users: pd.DataFrame, stats: ETLStats
) -> tuple[pd.DataFrame, ETLStats]:
    """Day 3: Datetime parsing, outlier handling, joins.

    Args:
        orders: Cleaned orders DataFrame
        users: Users DataFrame
        stats: ETL statistics to update

    Returns:
        Tuple of (analytics_table, updated_stats)
    """
    log.info("Running Day 3: Building analytics table...")

    # Parse datetime safely
    orders = parse_datetime_safe(orders, "created_at", utc=True)
    stats.orders_datetime_nulls = orders["created_at"].isna().sum()
    log.info("Datetime nulls after parsing: %d", stats.orders_datetime_nulls)

    # Add time components
    orders = add_time_parts(orders, "created_at", prefix="")

    # Flag outliers in amount
    orders = flag_outliers_percentile(orders, "amount", lower_pct=0.01, upper_pct=0.99)
    stats.orders_amount_outliers = orders["amount_outlier"].sum()
    log.info("Amount outliers flagged: %d", stats.orders_amount_outliers)

    # Winsorize amount for robust aggregations
    orders = winsorize(orders, "amount", lower_pct=0.01, upper_pct=0.99)

    # Validate users for join
    users = assert_unique_key(users, "user_id", "user_id")

    # Safe join with users
    log.info("Joining orders with users...")
    analytics = safe_left_join(
        orders, users,
        left_on="user_id", right_on="user_id",
        validate="many_to_one"
    )

    # Track join coverage
    stats.analytics_rows = len(analytics)
    stats.users_matched = analytics["country"].notna().sum()
    stats.users_unmatched = analytics["country"].isna().sum()
    log.info(
        "Join results: matched=%d unmatched=%d",
        stats.users_matched, stats.users_unmatched
    )

    return analytics, stats


def run_etl(paths: Paths) -> ETLStats:
    """Run the complete ETL pipeline (Days 1-3).

    This is the main entry point that orchestrates all ETL steps.

    Args:
        paths: Project paths configuration

    Returns:
        ETL statistics from the run
    """
    log.info("=" * 60)
    log.info("Starting ETL pipeline")
    log.info("=" * 60)

    # Day 1: Load
    orders, users, stats = run_day1_load(paths)

    # Write Day 1 outputs
    write_parquet(orders, paths.processed / "orders.parquet")
    write_parquet(users, paths.processed / "users.parquet")
    log.info("Wrote Day 1 outputs")

    # Day 2: Clean
    orders_clean, stats = run_day2_clean(orders, stats)

    # Write Day 2 outputs
    write_parquet(orders_clean, paths.processed / "orders_clean.parquet")
    log.info("Wrote Day 2 outputs")

    # Day 3: Analytics
    analytics, stats = run_day3_analytics(orders_clean, users, stats)

    # Write Day 3 outputs
    write_parquet(analytics, paths.processed / "analytics_table.parquet")
    log.info("Wrote Day 3 outputs")

    log.info("=" * 60)
    log.info("ETL pipeline complete!")
    log.info("=" * 60)

    return stats


def write_run_metadata(paths: Paths, stats: ETLStats) -> Path:
    """Write run metadata JSON for reproducibility.

    Args:
        paths: Project paths configuration
        stats: ETL statistics from the run

    Returns:
        Path to the metadata file
    """
    # Convert stats to dict with native Python types for JSON serialization
    stats_dict = {k: int(v) for k, v in asdict(stats).items()}

    meta = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "stats": stats_dict,
        "outputs": {
            "orders": str(paths.processed / "orders.parquet"),
            "orders_clean": str(paths.processed / "orders_clean.parquet"),
            "analytics_table": str(paths.processed / "analytics_table.parquet"),
            "users": str(paths.processed / "users.parquet"),
        },
    }

    meta_path = paths.processed / "_run_meta.json"
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    log.info("Run metadata written: %s", meta_path)

    return meta_path


def load_analytics_table(paths: Paths) -> pd.DataFrame:
    """Load the analytics table for EDA.

    Convenience function for notebooks to load the final analytics table.

    Args:
        paths: Project paths configuration

    Returns:
        Analytics table DataFrame
    """
    return read_parquet(paths.processed / "analytics_table.parquet")
