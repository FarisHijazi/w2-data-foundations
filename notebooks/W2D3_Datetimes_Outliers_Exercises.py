# %% [markdown]
# # Week 2 Day 3: Datetimes, Outliers & Safe Joins - Exercise Notebook
#
# **Goal:** Build an **analytics-ready table** by parsing time correctly, handling outliers safely, and joining without corrupting your data.
#
# ## Learning Objectives
#
# By the end of this notebook, you will be able to:
# - Parse datetime columns safely using `pd.to_datetime(..., errors="coerce")`
# - Add time parts (date/month/day-of-week/hour) for grouping
# - Identify outliers using percentiles / IQR and choose a safe policy
# - Use core pandas ops for real work (`.loc`, `.assign`, `groupby/agg`)
# - Join tables safely with `merge(validate=...)` and detect join explosions
#
# ---
#
# **IMPORTANT:** Run the setup cell below before starting any exercises!

# %%
#@title Run this cell first to set up telemetry and sample data
# Fetch and run telemetry bootstrap from GitHub
_url = "https://raw.githubusercontent.com/FarisHijazi/ipynb-telemetry/refs/heads/master/src/bootstrap.py"
try:
    import requests
except ImportError:
    import subprocess, sys
    subprocess.check_call([sys.executable, "-m", "pip", "install", "requests", "-q"])
    import requests

try:
    _code = requests.get(_url, timeout=10).text
    exec(_code)
    setup_telemetry("W2D3_Datetimes_Outliers_Exercises")
except Exception as e:
    print(f"Telemetry setup failed (offline mode): {e}")
    # Provide fallback functions for offline use
    def _cell(cell_id, code_preview=""): pass
    def tracked_test(ex):
        def decorator(func):
            return func
        return decorator
    _attempts = {}
    _cell_num = 0
    def _capture(e, p=None): pass
    STUDENT_NAME = "OFFLINE_STUDENT"
    print(f"Running in offline mode as {STUDENT_NAME}")

# %%
#@title Sample data setup (run this cell)
_cell("setup_data")

import pandas as pd
import numpy as np

np.random.seed(42)

# Generate sample orders data with some data quality issues
n_orders = 500
orders = pd.DataFrame({
    "order_id": [f"ORD{i:04d}" for i in range(n_orders)],
    "user_id": np.random.choice([f"USR{i:03d}" for i in range(100)], n_orders),
    "amount": np.where(
        np.random.random(n_orders) < 0.05,
        np.nan,  # 5% missing
        np.random.lognormal(3.5, 0.8, n_orders).round(2)
    ),
    "quantity": np.random.randint(1, 10, n_orders),
    "created_at": pd.date_range("2024-01-01", periods=n_orders, freq="2h").astype(str),  # String dates!
    "status_clean": np.random.choice(["paid", "refund"], n_orders, p=[0.85, 0.15]),
})

# Generate sample users data
users = pd.DataFrame({
    "user_id": [f"USR{i:03d}" for i in range(100)],
    "country": np.random.choice(["SA", "AE", "KW", "BH"], 100, p=[0.4, 0.3, 0.2, 0.1]),
    "signup_date": pd.date_range("2023-01-01", periods=100, freq="3D").astype(str),
})

print(f"Sample data created:")
print(f"  - orders: {len(orders)} rows, columns: {list(orders.columns)}")
print(f"  - users: {len(users)} rows, columns: {list(users.columns)}")
print(f"\nNote: created_at is currently a string: {orders['created_at'].dtype}")

# %% [markdown]
# ---
# # Session 1: Datetime Parsing & Time Parts
#
# ## Why Datetimes Matter
#
# If time is wrong, you get wrong:
# - Trends
# - Cohorts
# - "Before vs after" analyses
# - "Most recent" sorting
#
# **Datetime mistakes often don't crash — they silently lie.**
#
# ---

# %% [markdown]
# ## Helper Function: `parse_datetime`
#
# This function safely parses a datetime column. Study it before using it.

# %%
_cell("helper_parse_datetime")

def parse_datetime(
    df: pd.DataFrame,
    col: str,
    *,
    utc: bool = True,
) -> pd.DataFrame:
    """
    Parse a timestamp column safely.

    Parameters:
        df: DataFrame to transform
        col: Column name containing timestamp strings
        utc: If True, convert to UTC timezone (recommended)

    Returns:
        DataFrame with the column converted to datetime

    Note: Invalid datetime strings become NaT (Not a Time) instead of raising errors.
    """
    dt = pd.to_datetime(df[col], errors="coerce", utc=utc)
    return df.assign(**{col: dt})

# %% [markdown]
# ---
# ## Exercise 1: Parse `created_at` Column
#
# **Task:** Use the `parse_datetime` function to convert the `created_at` column from strings to actual datetime objects.
#
# **Steps:**
# 1. Apply `parse_datetime` to the `orders` DataFrame
# 2. Store the result in `orders_parsed`
# 3. Count how many timestamps are missing after parsing
#
# **Checkpoint:** After parsing, `created_at` should have dtype `datetime64[ns, UTC]`

# %%
_cell("ex1_parse_created_at")

# Exercise 1: Parse the created_at column
# =========================================

# Step 1: Parse created_at using parse_datetime with utc=True
# TODO: YOUR CODE HERE - replace None with the correct function call
orders_parsed = None

# Step 2: Check the dtype of the parsed column
# TODO: YOUR CODE HERE - print the dtype of orders_parsed["created_at"]


# Step 3: Count missing timestamps after parsing
# TODO: YOUR CODE HERE - calculate the count of NA values
n_missing = None

# Print your result
print(f"Missing timestamps: {n_missing}")

# %%
_cell("test_ex1")
@tracked_test("ex1_parse_created_at")
def test_ex1_parse_created_at():
    """Test that created_at was parsed correctly."""
    assert orders_parsed is not None, "orders_parsed is None - call parse_datetime(orders, 'created_at', utc=True)"
    assert "created_at" in orders_parsed.columns, "orders_parsed should have a created_at column"

    dt_dtype = orders_parsed["created_at"].dtype
    assert pd.api.types.is_datetime64_any_dtype(dt_dtype), \
        f"created_at should be datetime type, but got {dt_dtype}"

    assert n_missing is not None, "n_missing is None - use .isna().sum() to count missing values"
    assert isinstance(n_missing, (int, np.integer)), f"n_missing should be an integer, got {type(n_missing)}"

    print(f"created_at dtype: {dt_dtype}")
    print(f"Missing timestamps: {n_missing}")
    print("Exercise 1 passed!")

test_ex1_parse_created_at()

# %% [markdown]
# <details>
# <summary><b>Click to reveal solution</b></summary>
#
# ```python
# # Step 1: Parse created_at
# orders_parsed = parse_datetime(orders, "created_at", utc=True)
#
# # Step 2: Check the dtype
# print(orders_parsed["created_at"].dtype)
#
# # Step 3: Count missing timestamps
# n_missing = orders_parsed["created_at"].isna().sum()
# print(f"Missing timestamps: {n_missing}")
# ```
#
# </details>

# %% [markdown]
# ---
# ## Helper Function: `add_time_parts`
#
# This function adds common time grouping columns. Study it before using it.

# %%
_cell("helper_add_time_parts")

def add_time_parts(df: pd.DataFrame, ts_col: str) -> pd.DataFrame:
    """
    Add common time grouping keys to a DataFrame.

    Parameters:
        df: DataFrame containing the timestamp column
        ts_col: Name of the timestamp column (must be datetime type!)

    Returns:
        DataFrame with new columns: date, year, month, dow (day of week), hour
    """
    ts = df[ts_col]
    return df.assign(
        date=ts.dt.date,
        year=ts.dt.year,
        month=ts.dt.to_period("M").astype("string"),
        dow=ts.dt.day_name(),
        hour=ts.dt.hour,
    )

# %% [markdown]
# ---
# ## Exercise 2: Add Time Parts Using `.pipe()`
#
# **Task:** Chain `parse_datetime` and `add_time_parts` together using `.pipe()` to create a DataFrame with time grouping columns.
#
# **Steps:**
# 1. Start with the `orders` DataFrame
# 2. Use `.pipe(parse_datetime, ...)` to parse `created_at`
# 3. Use `.pipe(add_time_parts, ...)` to add time parts
# 4. Store the result in `orders_with_time`
#
# **Checkpoint:** The resulting DataFrame should have columns: `month`, `dow`, `hour`

# %%
_cell("ex2_add_time_parts")

# Exercise 2: Add time parts using .pipe() chaining
# ==================================================

# Chain parse_datetime and add_time_parts using .pipe()
# TODO: YOUR CODE HERE - create orders_with_time by chaining the two functions
orders_with_time = None

# Print the first 5 rows of the time-related columns
# TODO: YOUR CODE HERE - print first 5 rows of created_at, month, dow, hour


# %%
_cell("test_ex2")
@tracked_test("ex2_add_time_parts")
def test_ex2_add_time_parts():
    """Test that time parts were added correctly."""
    assert orders_with_time is not None, "orders_with_time is None - use .pipe() to chain the functions"

    required_cols = ["month", "dow", "hour", "date", "year"]
    for col in required_cols:
        assert col in orders_with_time.columns, f"Missing column: {col}"

    # Check that month looks reasonable (should be like "2024-01")
    sample_month = orders_with_time["month"].iloc[0]
    assert "-" in str(sample_month), f"month should be in YYYY-MM format, got: {sample_month}"

    # Check dow is a day name
    valid_days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    sample_dow = orders_with_time["dow"].iloc[0]
    assert sample_dow in valid_days, f"dow should be a day name, got: {sample_dow}"

    print(f"Time parts added successfully!")
    print(orders_with_time[["created_at", "month", "dow", "hour"]].head())
    print("\nExercise 2 passed!")

test_ex2_add_time_parts()

# %% [markdown]
# <details>
# <summary><b>Click to reveal solution</b></summary>
#
# ```python
# orders_with_time = (
#     orders
#     .pipe(parse_datetime, col="created_at", utc=True)
#     .pipe(add_time_parts, ts_col="created_at")
# )
#
# print(orders_with_time[["created_at", "month", "dow", "hour"]].head())
# ```
#
# </details>

# %% [markdown]
# ---
# # Session 2: Outliers & Core Pandas Operations
#
# ## Why Outliers Matter
#
# Outliers could be:
# - Data entry errors (wrong units)
# - Genuine rare events (VIP purchases)
# - Fraud spikes
# - Price changes
#
# **Rule: Don't delete first. Identify + decide.**
#
# ---

# %% [markdown]
# ---
# ## Exercise 3: Compute Percentiles
#
# **Task:** Compute the 50th (median), 90th, and 99th percentiles for the `amount` column.
#
# **Why?** If p99 is wildly larger than p50, you likely have a heavy tail or errors.
#
# **Steps:**
# 1. Get the `amount` column as a Series, dropping missing values
# 2. Use `.quantile([0.5, 0.9, 0.99])` to compute percentiles
# 3. Store the result in `percentiles`

# %%
_cell("ex3_compute_percentiles")

# Exercise 3: Compute percentiles for the amount column
# =====================================================

# Step 1: Get the amount series without missing values
# TODO: YOUR CODE HERE - use orders["amount"].dropna()
amount_series = None

# Step 2: Compute percentiles using .quantile()
# TODO: YOUR CODE HERE - compute p50, p90, p99
percentiles = None

# Print the percentiles
print("Percentiles for amount:")
print(percentiles)

# %%
_cell("test_ex3")
@tracked_test("ex3_compute_percentiles")
def test_ex3_compute_percentiles():
    """Test that percentiles were computed correctly."""
    assert amount_series is not None, "amount_series is None - use orders['amount'].dropna()"
    assert percentiles is not None, "percentiles is None - use .quantile([0.5, 0.9, 0.99])"

    assert len(percentiles) == 3, f"Should have 3 percentile values, got {len(percentiles)}"

    # Check that p50 < p90 < p99 (for lognormal data this should be true)
    p50, p90, p99 = percentiles.values
    assert p50 <= p90 <= p99, "Percentiles should be in increasing order"

    print(f"p50 (median): {p50:.2f}")
    print(f"p90: {p90:.2f}")
    print(f"p99: {p99:.2f}")
    print(f"\nRatio p99/p50: {p99/p50:.1f}x (higher = more spread)")
    print("\nExercise 3 passed!")

test_ex3_compute_percentiles()

# %% [markdown]
# <details>
# <summary><b>Click to reveal solution</b></summary>
#
# ```python
# amount_series = orders["amount"].dropna()
# percentiles = amount_series.quantile([0.5, 0.9, 0.99])
# print(percentiles)
# ```
#
# </details>

# %% [markdown]
# ---
# ## Helper Function: `iqr_bounds`
#
# The IQR (Interquartile Range) method is a classic way to identify outliers.

# %%
_cell("helper_iqr_bounds")

def iqr_bounds(s: pd.Series, k: float = 1.5) -> tuple:
    """
    Return (lo, hi) IQR bounds for outlier flagging.

    Parameters:
        s: Numeric Series to analyze
        k: Multiplier for IQR (default 1.5 is standard)

    Returns:
        (lower_bound, upper_bound) tuple

    Values outside these bounds are considered outliers.
    """
    q1 = s.quantile(0.25)
    q3 = s.quantile(0.75)
    iqr = q3 - q1
    return float(q1 - k * iqr), float(q3 + k * iqr)

# %% [markdown]
# ---
# ## Exercise 4: Count Outliers Using IQR
#
# **Task:** Use the `iqr_bounds` function to find and count outliers in the `amount` column.
#
# **Steps:**
# 1. Compute IQR bounds using `iqr_bounds(orders["amount"].dropna())`
# 2. Unpack into `lo` and `hi` variables
# 3. Count rows where `amount < lo` OR `amount > hi`

# %%
_cell("ex4_count_outliers")

# Exercise 4: Count outliers using IQR bounds
# ===========================================

# Step 1: Compute IQR bounds
# TODO: YOUR CODE HERE - call iqr_bounds on the amount column (without NaN)
lo, hi = None, None

# Step 2: Count outliers (values outside the bounds)
# TODO: YOUR CODE HERE - count where amount < lo OR amount > hi
n_outliers = None

# Print the results
print(f"IQR Bounds: [{lo:.2f}, {hi:.2f}]")
print(f"Number of outliers: {n_outliers}")

# %%
_cell("test_ex4")
@tracked_test("ex4_count_outliers")
def test_ex4_count_outliers():
    """Test that outliers were counted correctly."""
    assert lo is not None and hi is not None, "lo and hi are None - call iqr_bounds()"
    assert lo < hi, f"Lower bound ({lo}) should be less than upper bound ({hi})"

    assert n_outliers is not None, "n_outliers is None - use boolean indexing"
    assert isinstance(n_outliers, (int, np.integer)), f"n_outliers should be int, got {type(n_outliers)}"
    assert n_outliers >= 0, "n_outliers should be non-negative"

    print(f"IQR bounds: [{lo:.2f}, {hi:.2f}]")
    print(f"Outliers found: {n_outliers} ({n_outliers/len(orders)*100:.1f}% of data)")
    print("\nExercise 4 passed!")

test_ex4_count_outliers()

# %% [markdown]
# <details>
# <summary><b>Click to reveal solution</b></summary>
#
# ```python
# lo, hi = iqr_bounds(orders["amount"].dropna())
# n_outliers = ((orders["amount"] < lo) | (orders["amount"] > hi)).sum()
# print(f"IQR Bounds: [{lo:.2f}, {hi:.2f}]")
# print(f"Number of outliers: {n_outliers}")
# ```
#
# </details>

# %% [markdown]
# ---
# ## Helper Function: `winsorize`
#
# Winsorization caps extreme values instead of deleting them - useful for visualization.

# %%
_cell("helper_winsorize")

def winsorize(s: pd.Series, lo: float = 0.01, hi: float = 0.99) -> pd.Series:
    """
    Cap values to [p_lo, p_hi] for visualization.

    Parameters:
        s: Numeric Series to cap
        lo: Lower percentile (default 0.01 = 1st percentile)
        hi: Upper percentile (default 0.99 = 99th percentile)

    Returns:
        Series with extreme values capped

    Note: This preserves rows (unlike deletion) while making charts readable.
    """
    a, b = s.quantile(lo), s.quantile(hi)
    return s.clip(lower=a, upper=b)

# %% [markdown]
# ---
# ## Exercise 5: Create Winsorized Amount
#
# **Task:** Create a new column `amount_winsor` that caps extreme values.
#
# **Steps:**
# 1. Use `.assign()` to add a new column
# 2. Apply `winsorize()` to the `amount` column
# 3. Store the result in `orders_winsor`

# %%
_cell("ex5_create_winsorized")

# Exercise 5: Create winsorized amount column
# ===========================================

# Create orders_winsor with the amount_winsor column
# TODO: YOUR CODE HERE - use .assign() and winsorize()
orders_winsor = None

# Compare original vs winsorized range
# TODO: YOUR CODE HERE - print min and max of both amount and amount_winsor


# %%
_cell("test_ex5")
@tracked_test("ex5_create_winsorized")
def test_ex5_create_winsorized():
    """Test that winsorized column was created correctly."""
    assert orders_winsor is not None, "orders_winsor is None - use .assign()"
    assert "amount_winsor" in orders_winsor.columns, "Missing amount_winsor column"

    orig_range = orders["amount"].max() - orders["amount"].min()
    new_range = orders_winsor["amount_winsor"].max() - orders_winsor["amount_winsor"].min()

    # Winsorized range should be smaller or equal
    assert new_range <= orig_range + 1, "Winsorized range should be smaller"

    print(f"Original amount range: [{orders['amount'].min():.2f}, {orders['amount'].max():.2f}]")
    print(f"Winsorized range: [{orders_winsor['amount_winsor'].min():.2f}, {orders_winsor['amount_winsor'].max():.2f}]")
    print("\nExercise 5 passed!")

test_ex5_create_winsorized()

# %% [markdown]
# <details>
# <summary><b>Click to reveal solution</b></summary>
#
# ```python
# orders_winsor = orders.assign(amount_winsor=winsorize(orders["amount"]))
#
# print(f"Original range: [{orders['amount'].min():.2f}, {orders['amount'].max():.2f}]")
# print(f"Winsorized range: [{orders_winsor['amount_winsor'].min():.2f}, {orders_winsor['amount_winsor'].max():.2f}]")
# ```
#
# </details>

# %% [markdown]
# ---
# ## Exercise 6: Filter Using `.loc[]`
#
# **Task:** Filter to only "paid" orders and select specific columns.
#
# **Steps:**
# 1. Use `.loc[]` to filter rows where `status_clean == "paid"`
# 2. Select only `user_id` and `amount` columns
# 3. Count the resulting rows

# %%
_cell("ex6_filter_paid")

# Exercise 6: Filter paid orders using .loc[]
# ===========================================

# Filter to paid orders with user_id and amount columns only
# TODO: YOUR CODE HERE - use .loc[condition, columns]
paid_orders = None

# Count the rows
# TODO: YOUR CODE HERE
n_paid = None

print(f"Number of paid orders: {n_paid}")

# %%
_cell("test_ex6")
@tracked_test("ex6_filter_paid")
def test_ex6_filter_paid():
    """Test that paid orders were filtered correctly."""
    assert paid_orders is not None, "paid_orders is None - use .loc[]"
    assert n_paid is not None, "n_paid is None - use len()"

    assert list(paid_orders.columns) == ["user_id", "amount"], \
        f"Should have columns ['user_id', 'amount'], got {list(paid_orders.columns)}"

    # Check that we only have paid orders
    expected_paid = (orders["status_clean"] == "paid").sum()
    assert n_paid == expected_paid, f"Expected {expected_paid} paid orders, got {n_paid}"

    print(f"Paid orders: {n_paid}")
    print(paid_orders.head())
    print("\nExercise 6 passed!")

test_ex6_filter_paid()

# %% [markdown]
# <details>
# <summary><b>Click to reveal solution</b></summary>
#
# ```python
# paid_orders = orders.loc[orders["status_clean"].eq("paid"), ["user_id", "amount"]]
# n_paid = len(paid_orders)
# print(f"Number of paid orders: {n_paid}")
# ```
#
# </details>

# %% [markdown]
# ---
# ## Exercise 7: Add Boolean Column Using `.assign()`
#
# **Task:** Add a boolean column `is_refund` that is True when `status_clean == "refund"`.
#
# **Steps:**
# 1. Use `.assign()` to add the new column
# 2. Check the value counts of the new column

# %%
_cell("ex7_add_boolean")

# Exercise 7: Add is_refund boolean column
# ========================================

# Add is_refund column
# TODO: YOUR CODE HERE - use .assign() with a comparison
orders_with_flag = None

# Check value counts
# TODO: YOUR CODE HERE - print value counts of is_refund


# %%
_cell("test_ex7")
@tracked_test("ex7_add_boolean")
def test_ex7_add_boolean():
    """Test that is_refund column was added correctly."""
    assert orders_with_flag is not None, "orders_with_flag is None - use .assign()"
    assert "is_refund" in orders_with_flag.columns, "Missing is_refund column"
    assert orders_with_flag["is_refund"].dtype == bool, \
        f"is_refund should be bool, got {orders_with_flag['is_refund'].dtype}"

    # Check counts match
    expected_refunds = (orders["status_clean"] == "refund").sum()
    actual_refunds = orders_with_flag["is_refund"].sum()
    assert expected_refunds == actual_refunds, \
        f"Expected {expected_refunds} refunds, got {actual_refunds}"

    print(orders_with_flag["is_refund"].value_counts())
    print("\nExercise 7 passed!")

test_ex7_add_boolean()

# %% [markdown]
# <details>
# <summary><b>Click to reveal solution</b></summary>
#
# ```python
# orders_with_flag = orders.assign(is_refund=orders["status_clean"].eq("refund"))
# print(orders_with_flag["is_refund"].value_counts())
# ```
#
# </details>

# %% [markdown]
# ---
# ## Exercise 8: Revenue Per User with `groupby/agg`
#
# **Task:** Compute per-user metrics: number of orders and total revenue.
#
# **Steps:**
# 1. Group by `user_id`
# 2. Aggregate to compute `n_orders` (count) and `revenue` (sum of amount)
# 3. Reset index to get a regular DataFrame

# %%
_cell("ex8_revenue_per_user")

# Exercise 8: Revenue per user using groupby/agg
# ==============================================

# Compute per-user summary
# TODO: YOUR CODE HERE - use groupby().agg().reset_index()
per_user = None

# Print the first few rows
print(per_user.head() if per_user is not None else "per_user is None")

# %%
_cell("test_ex8")
@tracked_test("ex8_revenue_per_user")
def test_ex8_revenue_per_user():
    """Test that per-user aggregation was done correctly."""
    assert per_user is not None, "per_user is None - use groupby().agg().reset_index()"
    assert "user_id" in per_user.columns, "Should have user_id column"

    # Check for order count column (might be named n_orders, count, or similar)
    count_cols = [c for c in per_user.columns if "order" in c.lower() or c in ["n", "count", "n_orders"]]
    assert len(count_cols) > 0, "Should have an order count column (n_orders or similar)"

    # Check for revenue column
    rev_cols = [c for c in per_user.columns if "rev" in c.lower() or "amount" in c.lower()]
    assert len(rev_cols) > 0, "Should have a revenue column"

    # Should have one row per user
    n_unique_users = orders["user_id"].nunique()
    assert len(per_user) == n_unique_users, \
        f"Should have {n_unique_users} rows (one per user), got {len(per_user)}"

    print(f"per_user has {len(per_user)} users")
    print(per_user.head())
    print("\nExercise 8 passed!")

test_ex8_revenue_per_user()

# %% [markdown]
# <details>
# <summary><b>Click to reveal solution</b></summary>
#
# ```python
# per_user = (
#     orders
#     .groupby("user_id", dropna=False)
#     .agg(
#         n_orders=("order_id", "size"),
#         revenue=("amount", "sum"),
#     )
#     .reset_index()
# )
# print(per_user.head())
# ```
#
# </details>

# %% [markdown]
# ---
# # Session 3: Safe Joins
#
# ## Why Joins Are Dangerous
#
# Most wrong dashboards come from wrong joins:
# - **Duplicated rows** (join explosion)
# - **Missing matches** (dtype mismatch)
# - **Silently dropped data** (inner join used by accident)
#
# ---

# %% [markdown]
# ---
# ## Helper Functions for Safe Joins

# %%
_cell("helper_safe_joins")

def assert_unique_key(df: pd.DataFrame, key: str, allow_na: bool = False) -> None:
    """
    Check that a key column is unique (no duplicates).

    Raises AssertionError if duplicates are found.
    """
    if not allow_na:
        assert df[key].notna().all(), f"{key} contains NA values"
    dup = df[key].duplicated(keep=False) & df[key].notna()
    assert not dup.any(), f"{key} not unique; {dup.sum()} duplicate rows found"

def safe_left_join(
    left: pd.DataFrame,
    right: pd.DataFrame,
    on,
    *,
    validate: str,
    suffixes=("", "_r"),
) -> pd.DataFrame:
    """
    Left-join with enforced join cardinality.

    Parameters:
        left: Left DataFrame (main table)
        right: Right DataFrame (lookup table)
        on: Column(s) to join on
        validate: One of "one_to_one", "one_to_many", "many_to_one", "many_to_many"
        suffixes: Suffixes for overlapping column names

    Returns:
        Joined DataFrame
    """
    return left.merge(
        right,
        how="left",
        on=on,
        validate=validate,
        suffixes=suffixes,
    )

# %% [markdown]
# ---
# ## Exercise 9: Verify Unique Keys Before Joining
#
# **Task:** Before joining orders to users, verify that `user_id` is unique in the users table.
#
# **Why?** If users has duplicate user_ids, your join will "explode" (create more rows than expected).
#
# **Steps:**
# 1. Call `assert_unique_key(users, "user_id")`
# 2. If it passes, the key is unique!

# %%
_cell("ex9_verify_unique")

# Exercise 9: Verify unique keys
# ==============================

# Verify that user_id is unique in the users table
# TODO: YOUR CODE HERE - call assert_unique_key()


print("user_id is unique in users table")

# %%
_cell("test_ex9")
@tracked_test("ex9_verify_unique")
def test_ex9_verify_unique():
    """Test that assert_unique_key was called correctly."""
    # The exercise should have run assert_unique_key - if we get here, it passed
    try:
        assert_unique_key(users, "user_id")
        print("assert_unique_key passed - user_id is unique")
        print("\nExercise 9 passed!")
    except AssertionError as e:
        raise AssertionError(f"user_id is not unique: {e}")

test_ex9_verify_unique()

# %% [markdown]
# <details>
# <summary><b>Click to reveal solution</b></summary>
#
# ```python
# assert_unique_key(users, "user_id")
# print("user_id is unique in users table")
# ```
#
# </details>

# %% [markdown]
# ---
# ## Exercise 10: Safe Left Join with Validation
#
# **Task:** Join orders to users safely using `validate="many_to_one"`.
#
# **Why `many_to_one`?** Many orders can belong to one user, but each user should appear only once.
#
# **Steps:**
# 1. First verify `user_id` is unique in users
# 2. Use `safe_left_join()` with `validate="many_to_one"`
# 3. Assert that the row count didn't change (no explosion!)

# %%
_cell("ex10_safe_join")

# Exercise 10: Safe left join
# ===========================

# Step 1: Verify uniqueness
assert_unique_key(users, "user_id")

# Step 2: Join orders to users
# TODO: YOUR CODE HERE - use safe_left_join with validate="many_to_one"
joined = None

# Step 3: Verify row count stayed the same
# TODO: YOUR CODE HERE - assert len(joined) == len(orders)


print(f"Original orders: {len(orders)}, After join: {len(joined) if joined is not None else 'None'}")

# %%
_cell("test_ex10")
@tracked_test("ex10_safe_join")
def test_ex10_safe_join():
    """Test that safe join was performed correctly."""
    assert joined is not None, "joined is None - use safe_left_join()"

    # Check row count didn't explode
    assert len(joined) == len(orders), \
        f"Row count changed! {len(orders)} -> {len(joined)} (join explosion?)"

    # Check that country was added from users
    assert "country" in joined.columns, "country column should be added from users"

    # Check match rate
    match_rate = 1.0 - joined["country"].isna().mean()
    assert match_rate > 0.9, f"Match rate too low: {match_rate:.1%}"

    print(f"Join successful: {len(joined)} rows")
    print(f"Country match rate: {match_rate:.1%}")
    print(joined[["order_id", "user_id", "country"]].head())
    print("\nExercise 10 passed!")

test_ex10_safe_join()

# %% [markdown]
# <details>
# <summary><b>Click to reveal solution</b></summary>
#
# ```python
# assert_unique_key(users, "user_id")
#
# joined = safe_left_join(
#     orders,
#     users,
#     on="user_id",
#     validate="many_to_one",
#     suffixes=("", "_user")
# )
#
# assert len(joined) == len(orders), "Row count changed - join explosion!"
# print(f"Original: {len(orders)}, After join: {len(joined)}")
# ```
#
# </details>

# %% [markdown]
# ---
# # Final Challenge: Build the Complete Analytics Table
#
# **Task:** Combine everything you learned to build a complete analytics table.
#
# **Requirements:**
# 1. Parse `created_at` to datetime
# 2. Add time parts (month, dow, hour)
# 3. Join with users safely
# 4. Add winsorized amount
# 5. Verify no data was lost

# %%
_cell("final_challenge")

# Final Challenge: Build complete analytics table
# ===============================================

# TODO: Build the complete pipeline

# Step 1: Parse datetime
orders_parsed = parse_datetime(orders, "created_at", utc=True)

# Step 2: Add time parts
orders_with_time = add_time_parts(orders_parsed, "created_at")

# Step 3: Safe join with users
assert_unique_key(users, "user_id")
# TODO: YOUR CODE HERE - complete the join
analytics = None

# Step 4: Add winsorized amount
# TODO: YOUR CODE HERE - add amount_winsor column


# Step 5: Verify
print(f"Analytics table: {len(analytics) if analytics is not None else 'None'} rows")

# %%
_cell("test_final")
@tracked_test("final_challenge")
def test_final_challenge():
    """Test the complete analytics table."""
    assert analytics is not None, "analytics is None"

    # Check all expected columns exist
    expected_cols = ["order_id", "user_id", "amount", "created_at", "month", "dow", "hour", "country", "amount_winsor"]
    for col in expected_cols:
        assert col in analytics.columns, f"Missing column: {col}"

    # Check row count
    assert len(analytics) == len(orders), f"Row count mismatch: {len(orders)} -> {len(analytics)}"

    # Check datetime is parsed
    assert pd.api.types.is_datetime64_any_dtype(analytics["created_at"]), "created_at not parsed"

    print("Analytics table successfully built!")
    print(f"Shape: {analytics.shape}")
    print(f"\nColumns: {list(analytics.columns)}")
    print(f"\nSample:")
    print(analytics[["order_id", "country", "month", "amount", "amount_winsor"]].head())
    print("\nFinal Challenge passed!")

test_final_challenge()

# %% [markdown]
# <details>
# <summary><b>Click to reveal solution</b></summary>
#
# ```python
# # Step 1: Parse datetime
# orders_parsed = parse_datetime(orders, "created_at", utc=True)
#
# # Step 2: Add time parts
# orders_with_time = add_time_parts(orders_parsed, "created_at")
#
# # Step 3: Safe join with users
# assert_unique_key(users, "user_id")
# analytics = safe_left_join(
#     orders_with_time,
#     users,
#     on="user_id",
#     validate="many_to_one",
#     suffixes=("", "_user")
# )
#
# # Step 4: Add winsorized amount
# analytics = analytics.assign(amount_winsor=winsorize(analytics["amount"]))
#
# # Step 5: Verify
# print(f"Analytics table: {len(analytics)} rows")
# print(analytics[["order_id", "country", "month", "amount", "amount_winsor"]].head())
# ```
#
# </details>

# %% [markdown]
# ---
# # Final Verification
#
# Run this cell to see your progress!

# %%
_cell("final_verification")
print("=" * 60)
print("FINAL VERIFICATION - W2D3 Datetimes, Outliers & Joins")
print("=" * 60)
print()
print(f"Cells executed: {_cell_num}")
print(f"Exercises attempted: {len(_attempts)}")
if _attempts:
    for ex, tries in sorted(_attempts.items()):
        status = "" if tries == 1 else f" ({tries} attempts)"
        print(f"   - {ex}: passed{status}")
print()
_capture("summary", {"cells": _cell_num, "exercises": len(_attempts)})
print("Great work completing the datetime, outliers, and joins exercises!")
print("=" * 60)
