"""Bootcamp Data - Week 2 Data Workflow Package."""

from .config import Paths, make_paths
from .io import read_orders_csv, read_users_csv, write_parquet, read_parquet
from .transforms import enforce_schema
from .quality import (
    DataQualityError,
    require_columns,
    assert_non_empty,
    assert_unique_key,
    check_no_nulls,
    check_value_range,
    missingness_report,
    validate_join_coverage,
)
from .cleaning import (
    normalize_status,
    normalize_country,
    dedupe_orders,
    parse_datetime_safe,
    add_time_parts,
    flag_outliers_iqr,
    flag_outliers_percentile,
    winsorize,
    safe_left_join,
    fill_missing_with_flag,
)
from .etl import run_etl, write_run_metadata, load_analytics_table, ETLStats

__all__ = [
    # config
    "Paths",
    "make_paths",
    # io
    "read_orders_csv",
    "read_users_csv",
    "write_parquet",
    "read_parquet",
    # transforms
    "enforce_schema",
    # quality
    "DataQualityError",
    "require_columns",
    "assert_non_empty",
    "assert_unique_key",
    "check_no_nulls",
    "check_value_range",
    "missingness_report",
    "validate_join_coverage",
    # cleaning
    "normalize_status",
    "normalize_country",
    "dedupe_orders",
    "parse_datetime_safe",
    "add_time_parts",
    "flag_outliers_iqr",
    "flag_outliers_percentile",
    "winsorize",
    "safe_left_join",
    "fill_missing_with_flag",
    # etl
    "run_etl",
    "write_run_metadata",
    "load_analytics_table",
    "ETLStats",
]
