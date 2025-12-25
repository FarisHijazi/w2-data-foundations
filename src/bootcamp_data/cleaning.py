"""Data cleaning and transformation functions.

This module contains pure functions for cleaning data:
- Text normalization
- Deduplication
- Datetime parsing
- Outlier handling
"""

import pandas as pd


def normalize_status(df: pd.DataFrame, column: str = "status") -> pd.DataFrame:
    """Normalize status column values to consistent casing.

    Converts values to lowercase and strips whitespace.
    Maps common variations to standard values.

    Args:
        df: DataFrame with status column
        column: Name of the status column

    Returns:
        DataFrame with normalized status values
    """
    # Standard mapping for common variations
    status_map = {
        "paid": "paid",
        "refund": "refund",
        "refunded": "refund",
        "pending": "pending",
        "cancelled": "cancelled",
        "canceled": "cancelled",
    }

    def _normalize(val: str | None) -> str | None:
        if pd.isna(val):
            return None
        cleaned = str(val).strip().lower()
        return status_map.get(cleaned, cleaned)

    return df.assign(**{column: df[column].apply(_normalize).astype("string")})


def normalize_country(df: pd.DataFrame, column: str = "country") -> pd.DataFrame:
    """Normalize country codes to uppercase.

    Args:
        df: DataFrame with country column
        column: Name of the country column

    Returns:
        DataFrame with uppercase country codes
    """

    def _normalize(val: str | None) -> str | None:
        if pd.isna(val):
            return None
        return str(val).strip().upper()

    return df.assign(**{column: df[column].apply(_normalize).astype("string")})


def dedupe_orders(
    df: pd.DataFrame,
    key_column: str = "order_id",
    sort_by: str | None = "created_at",
    keep: str = "last",
) -> pd.DataFrame:
    """Remove duplicate orders, keeping specified occurrence.

    Business rule: If same order_id appears multiple times, keep the
    most recent entry (by created_at) as it has the latest status.

    Args:
        df: Orders DataFrame
        key_column: Column to check for duplicates
        sort_by: Column to sort by before deduping (None to skip)
        keep: Which duplicate to keep ('first', 'last', False)

    Returns:
        Deduplicated DataFrame
    """
    if sort_by and sort_by in df.columns:
        df = df.sort_values(sort_by, ascending=True)

    return df.drop_duplicates(subset=[key_column], keep=keep).reset_index(drop=True)


def parse_datetime_safe(
    df: pd.DataFrame,
    column: str,
    output_column: str | None = None,
    utc: bool = True,
) -> pd.DataFrame:
    """Safely parse datetime column with error coercion.

    Invalid dates are converted to NaT (Not a Time).

    Args:
        df: DataFrame with datetime column
        column: Name of the datetime column
        output_column: Name for output (defaults to same as input)
        utc: If True, convert to UTC timezone

    Returns:
        DataFrame with parsed datetime column
    """
    output_column = output_column or column

    parsed = pd.to_datetime(df[column], errors="coerce", utc=utc)

    return df.assign(**{output_column: parsed})


def add_time_parts(
    df: pd.DataFrame,
    datetime_column: str = "created_at",
    prefix: str = "",
) -> pd.DataFrame:
    """Extract time components from datetime column.

    Adds columns for: year, month, day_of_week (0=Mon), hour

    Args:
        df: DataFrame with datetime column
        datetime_column: Name of the datetime column
        prefix: Prefix for new column names (e.g., "order_")

    Returns:
        DataFrame with additional time component columns
    """
    dt = df[datetime_column]

    return df.assign(
        **{
            f"{prefix}year": dt.dt.year.astype("Int64"),
            f"{prefix}month": dt.dt.month.astype("Int64"),
            f"{prefix}day_of_week": dt.dt.dayofweek.astype("Int64"),  # 0=Monday
            f"{prefix}hour": dt.dt.hour.astype("Int64"),
        }
    )


def flag_outliers_iqr(
    df: pd.DataFrame,
    column: str,
    multiplier: float = 1.5,
    flag_column: str | None = None,
) -> pd.DataFrame:
    """Flag outliers using IQR method.

    Outliers are values beyond Q1 - multiplier*IQR or Q3 + multiplier*IQR.

    Args:
        df: DataFrame with numeric column
        column: Column to check for outliers
        multiplier: IQR multiplier (default 1.5 for moderate outliers)
        flag_column: Name for flag column (defaults to "{column}_outlier")

    Returns:
        DataFrame with boolean outlier flag column
    """
    flag_column = flag_column or f"{column}_outlier"

    q1 = df[column].quantile(0.25)
    q3 = df[column].quantile(0.75)
    iqr = q3 - q1

    lower = q1 - multiplier * iqr
    upper = q3 + multiplier * iqr

    is_outlier = (df[column] < lower) | (df[column] > upper)

    return df.assign(**{flag_column: is_outlier})


def flag_outliers_percentile(
    df: pd.DataFrame,
    column: str,
    lower_pct: float = 0.01,
    upper_pct: float = 0.99,
    flag_column: str | None = None,
) -> pd.DataFrame:
    """Flag outliers using percentile method.

    Values below lower_pct or above upper_pct are flagged as outliers.

    Args:
        df: DataFrame with numeric column
        column: Column to check for outliers
        lower_pct: Lower percentile threshold (default 1%)
        upper_pct: Upper percentile threshold (default 99%)
        flag_column: Name for flag column (defaults to "{column}_outlier")

    Returns:
        DataFrame with boolean outlier flag column
    """
    flag_column = flag_column or f"{column}_outlier"

    lower = df[column].quantile(lower_pct)
    upper = df[column].quantile(upper_pct)

    is_outlier = (df[column] < lower) | (df[column] > upper)

    return df.assign(**{flag_column: is_outlier})


def winsorize(
    df: pd.DataFrame,
    column: str,
    lower_pct: float = 0.01,
    upper_pct: float = 0.99,
    output_column: str | None = None,
) -> pd.DataFrame:
    """Winsorize values by capping at percentile thresholds.

    Values below lower_pct are set to the lower threshold.
    Values above upper_pct are set to the upper threshold.

    Args:
        df: DataFrame with numeric column
        column: Column to winsorize
        lower_pct: Lower percentile threshold
        upper_pct: Upper percentile threshold
        output_column: Name for output (defaults to "{column}_winsorized")

    Returns:
        DataFrame with winsorized column
    """
    output_column = output_column or f"{column}_winsorized"

    lower = df[column].quantile(lower_pct)
    upper = df[column].quantile(upper_pct)

    winsorized = df[column].clip(lower=lower, upper=upper)

    return df.assign(**{output_column: winsorized})


def safe_left_join(
    left: pd.DataFrame,
    right: pd.DataFrame,
    left_on: str,
    right_on: str,
    validate: str = "many_to_one",
    suffixes: tuple[str, str] = ("", "_right"),
) -> pd.DataFrame:
    """Perform a safe left join with validation.

    Args:
        left: Left DataFrame (all rows kept)
        right: Right DataFrame (lookup table)
        left_on: Join key column in left
        right_on: Join key column in right
        validate: Merge validation ("one_to_one", "many_to_one", etc.)
        suffixes: Suffixes for overlapping columns

    Returns:
        Merged DataFrame

    Raises:
        pd.errors.MergeError: If validation fails
    """
    return pd.merge(
        left,
        right,
        left_on=left_on,
        right_on=right_on,
        how="left",
        validate=validate,
        suffixes=suffixes,
    )


def fill_missing_with_flag(
    df: pd.DataFrame,
    column: str,
    fill_value: str = "UNKNOWN",
    flag_column: str | None = None,
) -> pd.DataFrame:
    """Fill missing values and add a flag column indicating imputation.

    Args:
        df: DataFrame with column containing nulls
        column: Column to fill
        fill_value: Value to use for filling
        flag_column: Name for imputation flag (defaults to "{column}_imputed")

    Returns:
        DataFrame with filled values and imputation flag
    """
    flag_column = flag_column or f"{column}_imputed"

    was_null = df[column].isna()
    filled = df[column].fillna(fill_value)

    return df.assign(**{column: filled, flag_column: was_null})
