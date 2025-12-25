"""I/O utilities for reading and writing data files.

This module centralizes all data loading/saving to ensure consistency
across notebooks and scripts.
"""

from pathlib import Path

import pandas as pd

# Standard missing value markers
NA = ["", "NA", "N/A", "null", "None", "nan", "NaN"]


def read_orders_csv(path: Path) -> pd.DataFrame:
    """Read orders CSV with proper dtypes.

    Args:
        path: Path to the orders CSV file

    Returns:
        DataFrame with order_id and user_id as strings
    """
    return pd.read_csv(
        path,
        dtype={"order_id": "string", "user_id": "string"},
        na_values=NA,
        keep_default_na=True,
    )


def read_users_csv(path: Path) -> pd.DataFrame:
    """Read users CSV with proper dtypes.

    Args:
        path: Path to the users CSV file

    Returns:
        DataFrame with user_id as string
    """
    return pd.read_csv(
        path,
        dtype={"user_id": "string"},
        na_values=NA,
        keep_default_na=True,
    )


def write_parquet(df: pd.DataFrame, path: Path) -> None:
    """Write DataFrame to Parquet format.

    Creates parent directories if they don't exist.
    Overwrites existing file (idempotent).

    Args:
        df: DataFrame to write
        path: Output path for Parquet file
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path, index=False)


def read_parquet(path: Path) -> pd.DataFrame:
    """Read Parquet file into DataFrame.

    Args:
        path: Path to Parquet file

    Returns:
        DataFrame with preserved dtypes
    """
    return pd.read_parquet(path)
