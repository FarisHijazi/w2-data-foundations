# %% [markdown]
# # Week 2: Exploratory Data Analysis (EDA)
#
# This notebook performs EDA on the analytics table produced by the ETL pipeline.
#
# **Prerequisites:**
# - Run `python scripts/run_etl.py` first to generate the data
#
# **EDA Goals:**
# 1. Understand the dataset structure
# 2. Answer 3-6 quantified questions
# 3. Create visualizations with Plotly
# 4. Compute bootstrap confidence intervals
# 5. Document findings and caveats

# %%
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.io as pio

# Set Plotly to render in notebooks
pio.templates.default = "plotly_white"

# Make src importable
ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from bootcamp_data.config import make_paths
from bootcamp_data.io import read_parquet

# %% [markdown]
# ## 1. Load the Analytics Table
#
# We only read from `data/processed/` - never from raw data in EDA notebooks.

# %%
paths = make_paths(ROOT)
df = read_parquet(paths.processed / "analytics_table.parquet")

print(f"Rows: {len(df):,}")
print(f"Columns: {list(df.columns)}")

# %%
# Quick dataset audit
df.info()

# %%
# Sample data
df.head(10)

# %% [markdown]
# ## 2. Missingness and Data Quality Check

# %%
# Check missingness
missingness = df.isna().sum()
missingness_pct = (missingness / len(df) * 100).round(2)
miss_report = pd.DataFrame({
    "null_count": missingness,
    "null_pct": missingness_pct
})
miss_report[miss_report["null_count"] > 0]

# %% [markdown]
# ## 3. EDA Questions
#
# We define 3-6 specific, measurable questions:
#
# 1. **Q1**: What is the distribution of order amounts?
# 2. **Q2**: How do order counts differ by country?
# 3. **Q3**: What is the trend of orders over time (by day)?
# 4. **Q4**: How does average order amount differ by status?
# 5. **Q5**: What days of the week have the most orders?
# 6. **Q6**: Is the difference in average order amount between SA and AE significant?

# %% [markdown]
# ### Q1: Distribution of Order Amounts

# %%
# Descriptive statistics for amount
amount_stats = df["amount"].describe(percentiles=[0.25, 0.5, 0.75, 0.90, 0.95, 0.99])
print("Order Amount Statistics:")
print(amount_stats)

# %%
# Histogram of order amounts (using winsorized for better visualization)
fig = px.histogram(
    df.dropna(subset=["amount_winsorized"]),
    x="amount_winsorized",
    nbins=30,
    title="Distribution of Order Amounts (Winsorized)",
    labels={"amount_winsorized": "Amount (SAR)"},
)
fig.update_layout(showlegend=False)
fig.show()

# Save figure
fig.write_image(str(paths.root / "reports" / "figures" / "amount_distribution.png"))

# %% [markdown]
# **Finding Q1**: Order amounts range from X to Y SAR, with a median of Z.
# The distribution is [right-skewed/normal/etc.].

# %% [markdown]
# ### Q2: Order Counts by Country

# %%
# Count by country
country_counts = df.groupby("country", dropna=False).agg(
    order_count=("order_id", "count"),
    total_amount=("amount", "sum"),
    avg_amount=("amount", "mean"),
).reset_index()
country_counts["country"] = country_counts["country"].fillna("Unknown")
print(country_counts)

# %%
# Bar chart
fig = px.bar(
    country_counts,
    x="country",
    y="order_count",
    title="Order Count by Country",
    labels={"country": "Country", "order_count": "Number of Orders"},
    text="order_count",
)
fig.update_traces(textposition="outside")
fig.show()

fig.write_image(str(paths.root / "reports" / "figures" / "orders_by_country.png"))

# %% [markdown]
# **Finding Q2**: SA has X orders (Y%), AE has Z orders (W%).

# %% [markdown]
# ### Q3: Orders Over Time

# %%
# Parse date for grouping (if created_at is datetime)
if pd.api.types.is_datetime64_any_dtype(df["created_at"]):
    df["order_date"] = df["created_at"].dt.date
    daily_orders = df.groupby("order_date").agg(
        order_count=("order_id", "count"),
        total_amount=("amount", "sum"),
    ).reset_index()

    fig = px.line(
        daily_orders,
        x="order_date",
        y="order_count",
        title="Daily Order Count",
        labels={"order_date": "Date", "order_count": "Orders"},
        markers=True,
    )
    fig.show()
    fig.write_image(str(paths.root / "reports" / "figures" / "orders_over_time.png"))
else:
    print("Note: created_at has null values, skipping time trend")

# %% [markdown]
# **Finding Q3**: Orders [increased/decreased/stayed flat] from X to Y over the period.

# %% [markdown]
# ### Q4: Average Amount by Status

# %%
# Amount by status
status_stats = df.groupby("status", dropna=False).agg(
    n=("order_id", "count"),
    mean_amount=("amount", "mean"),
    median_amount=("amount", "median"),
    total_amount=("amount", "sum"),
).reset_index()
status_stats["status"] = status_stats["status"].fillna("Unknown")
print(status_stats)

# %%
fig = px.bar(
    status_stats,
    x="status",
    y="mean_amount",
    title="Average Order Amount by Status",
    labels={"status": "Order Status", "mean_amount": "Mean Amount (SAR)"},
    text=status_stats["mean_amount"].round(2),
)
fig.update_traces(textposition="outside")
fig.show()

fig.write_image(str(paths.root / "reports" / "figures" / "amount_by_status.png"))

# %% [markdown]
# **Finding Q4**: Paid orders average X SAR, refunds average Y SAR.

# %% [markdown]
# ### Q5: Orders by Day of Week

# %%
# Day of week names
dow_names = {0: "Mon", 1: "Tue", 2: "Wed", 3: "Thu", 4: "Fri", 5: "Sat", 6: "Sun"}
dow_orders = df.groupby("day_of_week", dropna=False).agg(
    order_count=("order_id", "count"),
).reset_index()
dow_orders["day_name"] = dow_orders["day_of_week"].map(dow_names)
dow_orders = dow_orders.sort_values("day_of_week")
print(dow_orders)

# %%
fig = px.bar(
    dow_orders.dropna(subset=["day_name"]),
    x="day_name",
    y="order_count",
    title="Orders by Day of Week",
    labels={"day_name": "Day", "order_count": "Orders"},
)
fig.show()

fig.write_image(str(paths.root / "reports" / "figures" / "orders_by_dow.png"))

# %% [markdown]
# **Finding Q5**: [Weekdays/Weekends] have more orders. Peak day is [X].

# %% [markdown]
# ### Q6: Bootstrap Confidence Interval - SA vs AE Average Amount

# %%
def bootstrap_mean_diff(group1: pd.Series, group2: pd.Series, n_bootstrap: int = 1000) -> dict:
    """Compute bootstrap CI for difference in means."""
    rng = np.random.default_rng(42)
    diffs = []

    for _ in range(n_bootstrap):
        sample1 = group1.sample(n=len(group1), replace=True, random_state=rng.integers(1e9))
        sample2 = group2.sample(n=len(group2), replace=True, random_state=rng.integers(1e9))
        diffs.append(sample1.mean() - sample2.mean())

    diffs = np.array(diffs)
    return {
        "observed_diff": group1.mean() - group2.mean(),
        "ci_lower": np.percentile(diffs, 2.5),
        "ci_upper": np.percentile(diffs, 97.5),
        "n_group1": len(group1),
        "n_group2": len(group2),
    }


# %%
# Compare SA vs AE
sa_amounts = df[df["country"] == "SA"]["amount"].dropna()
ae_amounts = df[df["country"] == "AE"]["amount"].dropna()

if len(sa_amounts) > 0 and len(ae_amounts) > 0:
    bootstrap_result = bootstrap_mean_diff(sa_amounts, ae_amounts)
    print("Bootstrap Results (SA - AE):")
    print(f"  Observed difference: {bootstrap_result['observed_diff']:.2f} SAR")
    print(f"  95% CI: [{bootstrap_result['ci_lower']:.2f}, {bootstrap_result['ci_upper']:.2f}]")
    print(f"  SA sample size: {bootstrap_result['n_group1']}")
    print(f"  AE sample size: {bootstrap_result['n_group2']}")

    # Interpretation
    if bootstrap_result["ci_lower"] > 0:
        print("  Interpretation: SA orders are significantly higher than AE")
    elif bootstrap_result["ci_upper"] < 0:
        print("  Interpretation: AE orders are significantly higher than SA")
    else:
        print("  Interpretation: No significant difference between SA and AE")
else:
    print("Insufficient data for bootstrap comparison")

# %% [markdown]
# **Finding Q6**: The 95% bootstrap CI for (SA - AE) mean amount is [X, Y].
# This [includes/excludes] zero, suggesting [no significant / significant] difference.

# %% [markdown]
# ## 4. Summary of Findings
#
# | Question | Finding | Sample Size | Caveat |
# |----------|---------|-------------|--------|
# | Q1: Amount distribution | Median = X SAR, right-skewed | N | Outliers winsorized |
# | Q2: Country split | SA=X%, AE=Y% | N | 1 unknown user |
# | Q3: Time trend | [Trend description] | N | [Time range] |
# | Q4: Amount by status | Paid avg X, Refund avg Y | N | [Caveat] |
# | Q5: Day of week | Peak on [day] | N | [Caveat] |
# | Q6: SA vs AE | Diff = X SAR, CI [a,b] | N | Bootstrap n=1000 |

# %% [markdown]
# ## 5. Caveats and Limitations
#
# 1. **Missing data**: X% of created_at values are null (invalid dates)
# 2. **Outliers**: Amount values winsorized at 1st/99th percentile
# 3. **Unknown users**: 1 order has user_id not in users table
# 4. **Sample size**: Only N orders in this sample dataset
# 5. **Time window**: Data covers [date range]

# %% [markdown]
# ## 6. Next Questions for Downstream Teams
#
# 1. Why are some dates invalid? Data entry issue or system bug?
# 2. Should user 9999 be added to the users table?
# 3. Is the SA vs AE difference operationally significant?
# 4. What drove the [peak/trough] on [date]?

# %%
print("EDA complete! Figures saved to reports/figures/")
