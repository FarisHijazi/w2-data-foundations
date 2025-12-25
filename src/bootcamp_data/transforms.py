"""Data transformation functions.

This module contains pure functions that transform DataFrames.
No I/O should happen here - only data manipulation.
"""

import pandas as pd


def enforce_schema(df: pd.DataFrame) -> pd.DataFrame:
    """Enforce correct dtypes on orders DataFrame.

    Converts:
    - order_id, user_id -> string (preserves leading zeros)
    - amount -> Float64 (nullable, coerces invalid values to NA)
    - quantity -> Int64 (nullable, coerces invalid values to NA)

    Args:
        df: Raw orders DataFrame

    Returns:
        DataFrame with enforced dtypes
    """
    return df.assign(
        order_id=df["order_id"].astype("string"),
        user_id=df["user_id"].astype("string"),
        amount=pd.to_numeric(df["amount"], errors="coerce").astype("Float64"),
        quantity=pd.to_numeric(df["quantity"], errors="coerce").astype("Int64"),
    )
