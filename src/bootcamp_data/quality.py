"""Data quality validation functions.

This module provides "fail fast" validation to catch data issues early.
All functions raise ValueError on failure or return the DataFrame unchanged.
"""

from typing import Sequence

import pandas as pd


class DataQualityError(ValueError):
    """Raised when data fails a quality check."""


def require_columns(df: pd.DataFrame, columns: Sequence[str]) -> pd.DataFrame:
    """Verify that required columns exist in the DataFrame.

    Args:
        df: DataFrame to check
        columns: List of required column names

    Returns:
        The input DataFrame unchanged

    Raises:
        DataQualityError: If any required columns are missing
    """
    missing = set(columns) - set(df.columns)
    if missing:
        raise DataQualityError(f"Missing required columns: {sorted(missing)}")
    return df


def assert_non_empty(df: pd.DataFrame, name: str = "DataFrame") -> pd.DataFrame:
    """Verify that the DataFrame is not empty.

    Args:
        df: DataFrame to check
        name: Name for error message

    Returns:
        The input DataFrame unchanged

    Raises:
        DataQualityError: If DataFrame has zero rows
    """
    if len(df) == 0:
        raise DataQualityError(f"{name} is empty (0 rows)")
    return df


def assert_unique_key(
    df: pd.DataFrame, columns: str | Sequence[str], name: str = "key"
) -> pd.DataFrame:
    """Verify that a column or combination of columns is unique.

    Args:
        df: DataFrame to check
        columns: Column name(s) that should form a unique key
        name: Name for error message

    Returns:
        The input DataFrame unchanged

    Raises:
        DataQualityError: If duplicate keys exist
    """
    if isinstance(columns, str):
        columns = [columns]

    duplicates = df.duplicated(subset=list(columns), keep=False)
    n_dups = duplicates.sum()

    if n_dups > 0:
        dup_values = df.loc[duplicates, list(columns)].drop_duplicates()
        examples = dup_values.head(3).to_dict("records")
        raise DataQualityError(
            f"Duplicate {name} found: {n_dups} rows. Examples: {examples}"
        )
    return df


def check_no_nulls(
    df: pd.DataFrame, columns: Sequence[str], name: str = "DataFrame"
) -> pd.DataFrame:
    """Verify that specified columns have no null values.

    Args:
        df: DataFrame to check
        columns: Columns that should not have nulls
        name: Name for error message

    Returns:
        The input DataFrame unchanged

    Raises:
        DataQualityError: If nulls found in specified columns
    """
    for col in columns:
        null_count = df[col].isna().sum()
        if null_count > 0:
            raise DataQualityError(
                f"{name}.{col} has {null_count} null values ({null_count/len(df)*100:.1f}%)"
            )
    return df


def check_value_range(
    df: pd.DataFrame,
    column: str,
    min_val: float | None = None,
    max_val: float | None = None,
) -> pd.DataFrame:
    """Verify that values in a column fall within expected range.

    Args:
        df: DataFrame to check
        column: Column to check
        min_val: Minimum allowed value (inclusive), or None for no lower bound
        max_val: Maximum allowed value (inclusive), or None for no upper bound

    Returns:
        The input DataFrame unchanged

    Raises:
        DataQualityError: If values are outside range
    """
    col_data = df[column].dropna()

    if min_val is not None:
        below = (col_data < min_val).sum()
        if below > 0:
            raise DataQualityError(
                f"{column} has {below} values below minimum {min_val}"
            )

    if max_val is not None:
        above = (col_data > max_val).sum()
        if above > 0:
            raise DataQualityError(
                f"{column} has {above} values above maximum {max_val}"
            )

    return df


def missingness_report(df: pd.DataFrame) -> pd.DataFrame:
    """Generate a report of missing values per column.

    Args:
        df: DataFrame to analyze

    Returns:
        DataFrame with columns: column, null_count, null_pct, dtype
    """
    stats = []
    for col in df.columns:
        null_count = df[col].isna().sum()
        stats.append(
            {
                "column": col,
                "null_count": null_count,
                "null_pct": round(null_count / len(df) * 100, 2) if len(df) > 0 else 0,
                "dtype": str(df[col].dtype),
            }
        )

    report = pd.DataFrame(stats)
    return report.sort_values("null_pct", ascending=False).reset_index(drop=True)


def validate_join_coverage(
    left: pd.DataFrame,
    right: pd.DataFrame,
    left_on: str,
    right_on: str,
    min_coverage: float = 0.95,
) -> tuple[pd.DataFrame, pd.DataFrame, float]:
    """Check join coverage before merging.

    Args:
        left: Left DataFrame
        right: Right DataFrame
        left_on: Join key column in left DataFrame
        right_on: Join key column in right DataFrame
        min_coverage: Minimum fraction of left keys that should match (default 95%)

    Returns:
        Tuple of (left_df, right_df, coverage_ratio)

    Raises:
        DataQualityError: If coverage is below minimum threshold
    """
    left_keys = set(left[left_on].dropna().unique())
    right_keys = set(right[right_on].dropna().unique())

    matched = left_keys & right_keys
    coverage = len(matched) / len(left_keys) if left_keys else 0

    if coverage < min_coverage:
        raise DataQualityError(
            f"Join coverage too low: {coverage:.1%} < {min_coverage:.1%}. "
            f"Missing keys: {len(left_keys - right_keys)}"
        )

    return left, right, coverage
