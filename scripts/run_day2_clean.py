#!/usr/bin/env python
"""Day 2 ETL Script: Quality checks, cleaning, and deduplication.

This script demonstrates data quality validation and cleaning:
1. Load schema-enforced orders from Day 1
2. Generate missingness report
3. Normalize status values
4. Deduplicate orders
5. Write cleaned output

Usage:
    python scripts/run_day2_clean.py

Requires:
    - data/processed/orders.parquet (from Day 1)
"""

import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path

# Make `src/` importable when running as a script
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from bootcamp_data.cleaning import dedupe_orders, normalize_status
from bootcamp_data.config import make_paths
from bootcamp_data.io import read_parquet, write_parquet
from bootcamp_data.quality import assert_unique_key, missingness_report

log = logging.getLogger(__name__)


def main() -> None:
    """Main ETL entry point for Day 2."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s %(name)s: %(message)s",
    )

    # Initialize paths
    p = make_paths(ROOT)
    log.info("Project root: %s", p.root)

    # Load Day 1 output
    log.info("Loading orders from Day 1...")
    orders = read_parquet(p.processed / "orders.parquet")
    log.info("Loaded %d orders", len(orders))

    # Generate missingness report
    log.info("Generating missingness report...")
    miss_report = missingness_report(orders)
    log.info("Missingness:\n%s", miss_report.to_string())

    # Normalize status
    log.info("Normalizing status values...")
    orders = normalize_status(orders, "status")
    log.info("Status values: %s", orders["status"].value_counts().to_dict())

    # Deduplicate orders
    orders_before = len(orders)
    log.info("Deduplicating orders...")
    orders = dedupe_orders(orders, key_column="order_id", sort_by="created_at")
    dups_removed = orders_before - len(orders)
    log.info("Removed %d duplicate orders", dups_removed)

    # Validate unique key
    orders = assert_unique_key(orders, "order_id", "order_id")
    log.info("Unique key validation passed")

    # Write cleaned output
    out_path = p.processed / "orders_clean.parquet"
    write_parquet(orders, out_path)
    log.info("Wrote: %s", out_path)

    # Write run metadata
    meta = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "step": "day2_clean",
        "input": str(p.processed / "orders.parquet"),
        "output": str(out_path),
        "stats": {
            "rows_in": orders_before,
            "rows_out": len(orders),
            "duplicates_removed": dups_removed,
        },
    }
    meta_path = p.processed / "_run_meta_day2.json"
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    log.info("Run metadata: %s", meta_path)

    log.info("Day 2 cleaning complete!")


if __name__ == "__main__":
    main()
