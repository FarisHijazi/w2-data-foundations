# Week 2 Days 4-5: EDA & Pipeline Cheat Sheet

## 5 Skills You'll Use Every Day

### 1. Quick Data Audit (Do This First!)
```python
print(f"Rows: {len(df)}, Cols: {len(df.columns)}")
print(df.dtypes)
print(df.isna().sum().sort_values(ascending=False).head())
```

### 2. Groupby Pattern (Most Important!)
```python
# Answer: "What is [metric] by [segment]?"
df.groupby("country").agg(
    n=("order_id", "size"),
    revenue=("amount", "sum"),
    avg=("amount", "mean"),
).reset_index()

# With rates (always show n!)
df.assign(is_refund=df["status"] == "refund") \
  .groupby("country") \
  .agg(refunds=("is_refund", "sum"), total=("is_refund", "size")) \
  .assign(rate=lambda t: t["refunds"] / t["total"])
```

### 3. Three Chart Types (Covers 90% of Needs)
```python
import plotly.express as px

# Bar: Compare categories
fig = px.bar(data.sort_values("revenue", ascending=False),
             x="country", y="revenue", title="Revenue by Country")

# Line: Trends over time (SORT FIRST!)
fig = px.line(data.sort_values("month"),
              x="month", y="revenue", title="Revenue Trend")

# Histogram: Distribution shape
fig = px.histogram(df, x="amount_winsor", nbins=30, title="Amount Distribution")

# Export
fig.write_image("reports/figures/chart.png", scale=2)  # needs: pip install kaleido
```

### 4. Bootstrap CI (Is the Difference Real?)
```python
def bootstrap_diff(a, b, n_boot=2000, seed=0):
    rng = np.random.default_rng(seed)
    a, b = a.dropna().values, b.dropna().values
    diffs = [rng.choice(a, len(a), replace=True).mean() -
             rng.choice(b, len(b), replace=True).mean() for _ in range(n_boot)]
    return {"diff": a.mean() - b.mean(),
            "ci_low": np.quantile(diffs, 0.025),
            "ci_high": np.quantile(diffs, 0.975)}

# Usage: Compare refund rates SA vs AE
is_refund = (df["status"] == "refund").astype(int)
result = bootstrap_diff(is_refund[df["country"]=="SA"], is_refund[df["country"]=="AE"])
# If CI includes 0 → difference might be noise
# If CI excludes 0 → difference is likely real
```

### 5. Pipeline Mindset (Make It Reproducible)
```python
# Save metadata so others can verify
import json, datetime
meta = {
    "rows": len(df),
    "missing_amount": int(df["amount"].isna().sum()),
    "run_time": datetime.datetime.utcnow().isoformat() + "Z",
}
Path("data/processed/_run_meta.json").write_text(json.dumps(meta, indent=2))
```

---

## Handoff Checklist

Before submitting, verify:
- [ ] `data/processed/` has your outputs (Parquet preferred)
- [ ] `reports/figures/` has exported charts
- [ ] `reports/summary.md` has findings + caveats
- [ ] `_run_meta.json` exists with row counts
- [ ] README explains how to run

---

## Summary Template
```markdown
# Summary

## Key Findings
- [Country] leads revenue with $X (Y% of total)
- Revenue trend: [increasing/stable/decreasing]
- Refund rate difference SA vs AE: X% (CI: [low, high], [significant/not significant])

## Caveats
- Missing amount: X% of rows
- Outliers: capped at 1st/99th percentile for charts

## Next Questions
- Why does [segment] have higher [metric]?
```
