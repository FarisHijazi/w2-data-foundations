# %% [markdown]
# # Week 2 Days 4-5: EDA, Charts & Pipeline Handoff
#
# **Skills you'll learn:**
#
# 1. Quick data audit
# 2. Groupby basics
# 3. Making charts with Plotly
# 4. Saving your work
#
# ---
#
# **Run the setup cell first!**

# %%
#@title Setup (run this first)
_url = "https://raw.githubusercontent.com/FarisHijazi/ipynb-telemetry/refs/heads/master/src/bootstrap.py"
try:
    import requests
    _code = requests.get(_url, timeout=10).text
    exec(_code)
    setup_telemetry("W2D4_D5_EDA_Pipeline")
except:
    def _cell(cell_id, code_preview=""): pass
    def tracked_test(ex):
        def decorator(func): return func
        return decorator
    _attempts = {}
    _cell_num = 0
    def _capture(e, p=None): pass

from pathlib import Path
import pandas as pd
import numpy as np
import json

try:
    import plotly.express as px
except ImportError:
    import subprocess, sys
    subprocess.check_call([sys.executable, "-m", "pip", "install", "plotly", "-q"])
    import plotly.express as px

try:
    import kaleido
    HAS_KALEIDO = True
except ImportError:
    HAS_KALEIDO = False

np.random.seed(42)

# Sample data
n = 1000
df = pd.DataFrame({
    "order_id": [f"ORD{i:04d}" for i in range(n)],
    "user_id": np.random.choice([f"USR{i:03d}" for i in range(200)], n),
    "amount": np.where(np.random.random(n) < 0.05, np.nan, np.random.lognormal(3.5, 0.8, n).round(2)),
    "country": np.random.choice(["SA", "AE", "KW", "BH"], n, p=[0.4, 0.3, 0.2, 0.1]),
    "status": np.random.choice(["paid", "refund"], n, p=[0.85, 0.15]),
    "created_at": pd.date_range("2024-01-01", periods=n, freq="2h"),
})
df["month"] = df["created_at"].dt.to_period("M").astype(str)

FIGS = Path("reports/figures")
FIGS.mkdir(parents=True, exist_ok=True)

print(f"Data loaded: {len(df)} orders")
print(f"\nFirst 3 rows:")
print(df.head(3))

# %% [markdown]
# ---
# # Part 1: Data Audit
#
# Before any analysis, always check your data first!

# %% [markdown]
# ## Exercise 1a: Count the rows
#
# How many rows are in `df`?

# %%
_cell("ex1a")

# TODO: YOUR CODE HERE
n_rows = None

print(f"Number of rows: {n_rows}")

# %%
_cell("test_ex1a")
@tracked_test("ex1a")
def test_ex1a():
    assert n_rows == 1000, f"Expected 1000, got {n_rows}"
    print("Correct!")
test_ex1a()

# %% [markdown]
# <details>
# <summary><b>Solution</b></summary>
#
# ```python
# n_rows = len(df)
# ```
# </details>

# %% [markdown]
# ## Exercise 1b: Count the columns
#
# How many columns are in `df`?

# %%
_cell("ex1b")

# TODO: YOUR CODE HERE
n_cols = None

print(f"Number of columns: {n_cols}")

# %%
_cell("test_ex1b")
@tracked_test("ex1b")
def test_ex1b():
    assert n_cols == 8, f"Expected 8, got {n_cols}"
    print("Correct!")
test_ex1b()

# %% [markdown]
# <details>
# <summary><b>Solution</b></summary>
#
# ```python
# n_cols = len(df.columns)
# ```
# </details>

# %% [markdown]
# ## Exercise 1c: Count missing values
#
# How many missing values are in the `amount` column?

# %%
_cell("ex1c")

# TODO: YOUR CODE HERE
n_missing = None

print(f"Missing values in amount: {n_missing}")

# %%
_cell("test_ex1c")
@tracked_test("ex1c")
def test_ex1c():
    expected = df["amount"].isna().sum()
    assert n_missing == expected, f"Expected {expected}, got {n_missing}"
    print("Correct!")
test_ex1c()

# %% [markdown]
# <details>
# <summary><b>Solution</b></summary>
#
# ```python
# n_missing = df["amount"].isna().sum()
# ```
# </details>

# %% [markdown]
# ---
# # Part 2: Groupby Basics
#
# Groupby lets you answer questions like "how many orders per country?"

# %% [markdown]
# ## Exercise 2a: Count orders per country
#
# Use `df.groupby("country").size()` to count orders per country.

# %%
_cell("ex2a")

# TODO: YOUR CODE HERE
orders_per_country = None

print(orders_per_country)

# %%
_cell("test_ex2a")
@tracked_test("ex2a")
def test_ex2a():
    assert orders_per_country is not None, "orders_per_country is None"
    assert len(orders_per_country) == 4, "Should have 4 countries"
    print("Correct!")
    print(orders_per_country)
test_ex2a()

# %% [markdown]
# <details>
# <summary><b>Solution</b></summary>
#
# ```python
# orders_per_country = df.groupby("country").size()
# ```
# </details>

# %% [markdown]
# ## Exercise 2b: Sum amount per country
#
# Use `df.groupby("country")["amount"].sum()` to get total revenue per country.

# %%
_cell("ex2b")

# TODO: YOUR CODE HERE
revenue_per_country = None

print(revenue_per_country)

# %%
_cell("test_ex2b")
@tracked_test("ex2b")
def test_ex2b():
    assert revenue_per_country is not None, "revenue_per_country is None"
    assert len(revenue_per_country) == 4, "Should have 4 countries"
    print("Correct!")
    print(revenue_per_country)
test_ex2b()

# %% [markdown]
# <details>
# <summary><b>Solution</b></summary>
#
# ```python
# revenue_per_country = df.groupby("country")["amount"].sum()
# ```
# </details>

# %% [markdown]
# ## Exercise 2c: Count refunds per country
#
# First, filter to only refund orders, then count per country.
#
# Step 1: `df[df["status"] == "refund"]` gives you only refund orders
# Step 2: Then use `.groupby("country").size()`

# %%
_cell("ex2c")

# TODO: YOUR CODE HERE
refunds_per_country = None

print(refunds_per_country)

# %%
_cell("test_ex2c")
@tracked_test("ex2c")
def test_ex2c():
    assert refunds_per_country is not None, "refunds_per_country is None"
    print("Correct!")
    print(refunds_per_country)
test_ex2c()

# %% [markdown]
# <details>
# <summary><b>Solution</b></summary>
#
# ```python
# refunds_per_country = df[df["status"] == "refund"].groupby("country").size()
# ```
# </details>

# %% [markdown]
# ## Exercise 2d: Calculate refund rate
#
# Refund rate = refunds / total orders
#
# You already have:
# - `orders_per_country` (total orders)
# - `refunds_per_country` (refund count)
#
# Just divide them!

# %%
_cell("ex2d")

# TODO: YOUR CODE HERE
refund_rate = None

print(refund_rate)

# %%
_cell("test_ex2d")
@tracked_test("ex2d")
def test_ex2d():
    assert refund_rate is not None, "refund_rate is None"
    assert (refund_rate < 1).all(), "Rates should be less than 1"
    assert (refund_rate > 0).all(), "Rates should be greater than 0"
    print("Correct!")
    print(refund_rate)
test_ex2d()

# %% [markdown]
# <details>
# <summary><b>Solution</b></summary>
#
# ```python
# refund_rate = refunds_per_country / orders_per_country
# ```
# </details>

# %% [markdown]
# ---
# # Part 3: Making Charts
#
# We'll use Plotly Express (`px`) to make charts.

# %% [markdown]
# ## Exercise 3a: Bar chart of orders per country
#
# Use `px.bar()` to create a bar chart.
#
# First, convert the Series to a DataFrame:
# ```python
# data = orders_per_country.reset_index()
# data.columns = ["country", "orders"]
# ```
#
# Then create the chart:
# ```python
# fig = px.bar(data, x="country", y="orders")
# fig.show()
# ```

# %%
_cell("ex3a")

# Step 1: Convert to DataFrame
data = orders_per_country.reset_index()
data.columns = ["country", "orders"]

# TODO: Create bar chart
fig_bar = None

# Show it
if fig_bar:
    fig_bar.show()

# %%
_cell("test_ex3a")
@tracked_test("ex3a")
def test_ex3a():
    assert fig_bar is not None, "fig_bar is None"
    print("Correct!")
test_ex3a()

# %% [markdown]
# <details>
# <summary><b>Solution</b></summary>
#
# ```python
# fig_bar = px.bar(data, x="country", y="orders")
# fig_bar.show()
# ```
# </details>

# %% [markdown]
# ## Exercise 3b: Add a title
#
# Add a title to your bar chart using `title="Your Title Here"` parameter.

# %%
_cell("ex3b")

# TODO: Create bar chart with title
fig_bar_titled = None

if fig_bar_titled:
    fig_bar_titled.show()

# %%
_cell("test_ex3b")
@tracked_test("ex3b")
def test_ex3b():
    assert fig_bar_titled is not None, "fig_bar_titled is None"
    print("Correct!")
test_ex3b()

# %% [markdown]
# <details>
# <summary><b>Solution</b></summary>
#
# ```python
# fig_bar_titled = px.bar(data, x="country", y="orders", title="Orders per Country")
# fig_bar_titled.show()
# ```
# </details>

# %% [markdown]
# ## Exercise 3c: Line chart of revenue over time
#
# First, calculate monthly revenue:
# ```python
# monthly = df.groupby("month")["amount"].sum().reset_index()
# monthly.columns = ["month", "revenue"]
# ```
#
# Then use `px.line()` instead of `px.bar()`.

# %%
_cell("ex3c")

# Step 1: Calculate monthly revenue
monthly = df.groupby("month")["amount"].sum().reset_index()
monthly.columns = ["month", "revenue"]

# TODO: Create line chart
fig_line = None

if fig_line:
    fig_line.show()

# %%
_cell("test_ex3c")
@tracked_test("ex3c")
def test_ex3c():
    assert fig_line is not None, "fig_line is None"
    print("Correct!")
test_ex3c()

# %% [markdown]
# <details>
# <summary><b>Solution</b></summary>
#
# ```python
# fig_line = px.line(monthly, x="month", y="revenue", title="Revenue Over Time")
# fig_line.show()
# ```
# </details>

# %% [markdown]
# ## Exercise 3d: Histogram of amounts
#
# Use `px.histogram()` to see the distribution of order amounts.
#
# ```python
# fig = px.histogram(df, x="amount")
# ```

# %%
_cell("ex3d")

# TODO: Create histogram
fig_hist = None

if fig_hist:
    fig_hist.show()

# %%
_cell("test_ex3d")
@tracked_test("ex3d")
def test_ex3d():
    assert fig_hist is not None, "fig_hist is None"
    print("Correct!")
test_ex3d()

# %% [markdown]
# <details>
# <summary><b>Solution</b></summary>
#
# ```python
# fig_hist = px.histogram(df, x="amount", title="Order Amount Distribution")
# fig_hist.show()
# ```
# </details>

# %% [markdown]
# ---
# # Part 4: Saving Your Work
#
# Always save your charts and results so others can use them!

# %% [markdown]
# ## Exercise 4a: Save a chart as an image
#
# Use this helper function:
# ```python
# def save_fig(fig, filename):
#     path = FIGS / filename
#     if HAS_KALEIDO:
#         fig.write_image(str(path))
#         print(f"Saved: {path}")
#     else:
#         print("Install kaleido to save images: pip install kaleido")
# ```
#
# Save your bar chart as "orders_by_country.png"

# %%
_cell("ex4a")

def save_fig(fig, filename):
    path = FIGS / filename
    if HAS_KALEIDO:
        fig.write_image(str(path))
        print(f"Saved: {path}")
    else:
        print("Install kaleido to save images: pip install kaleido")

# TODO: Save fig_bar_titled as "orders_by_country.png"


# %%
_cell("test_ex4a")
@tracked_test("ex4a")
def test_ex4a():
    if HAS_KALEIDO:
        assert (FIGS / "orders_by_country.png").exists(), "File not saved"
    print("Correct!")
test_ex4a()

# %% [markdown]
# <details>
# <summary><b>Solution</b></summary>
#
# ```python
# save_fig(fig_bar_titled, "orders_by_country.png")
# ```
# </details>

# %% [markdown]
# ## Exercise 4b: Save results to JSON
#
# Save your refund rates to a JSON file:
#
# ```python
# results = {"refund_rates": refund_rate.to_dict()}
# Path("reports/results.json").write_text(json.dumps(results, indent=2))
# ```

# %%
_cell("ex4b")

# TODO: Save refund rates to JSON
results_path = Path("reports/results.json")



# %%
_cell("test_ex4b")
@tracked_test("ex4b")
def test_ex4b():
    assert results_path.exists(), "results.json not created"
    print("Correct!")
    print(results_path.read_text())
test_ex4b()

# %% [markdown]
# <details>
# <summary><b>Solution</b></summary>
#
# ```python
# results = {"refund_rates": refund_rate.to_dict()}
# results_path.parent.mkdir(exist_ok=True)
# results_path.write_text(json.dumps(results, indent=2))
# ```
# </details>

# %% [markdown]
# ---
# # Summary
#
# You learned:
#
# 1. **Data audit**: `len(df)`, `len(df.columns)`, `df["col"].isna().sum()`
#
# 2. **Groupby**:
#    - Count: `df.groupby("col").size()`
#    - Sum: `df.groupby("col")["amount"].sum()`
#    - Filter first: `df[df["status"] == "refund"].groupby("col").size()`
#
# 3. **Charts**:
#    - Bar: `px.bar(data, x="col", y="value")`
#    - Line: `px.line(data, x="col", y="value")`
#    - Histogram: `px.histogram(df, x="col")`
#
# 4. **Saving**: `fig.write_image()`, `Path().write_text(json.dumps())`

# %%
_cell("final")
print("=" * 50)
print("FINAL SUMMARY")
print("=" * 50)
print(f"Exercises completed: {len(_attempts)}/12")
for ex in sorted(_attempts.keys()):
    print(f"   {ex}")
print("=" * 50)
