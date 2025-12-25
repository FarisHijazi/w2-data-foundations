#!/usr/bin/env python
"""Day 1 ETL Script: Load raw data and produce processed Parquet outputs.

This script demonstrates the core offline-first workflow:
1. Load raw CSVs with explicit dtypes
2. Apply schema enforcement (type coercion)
3. Write idempotent Parquet outputs

Usage:
    python scripts/run_day1_load.py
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

from bootcamp_data.config import make_paths
from bootcamp_data.io import read_orders_csv, read_users_csv, write_parquet
from bootcamp_data.transforms import enforce_schema

log = logging.getLogger(__name__)


def main() -> None:
    """Main ETL entry point."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s %(name)s: %(message)s",
    )

    # Initialize paths
    p = make_paths(ROOT)
    log.info("Project root: %s", p.root)

    # Load raw data
    log.info("Loading raw data...")
    orders = read_orders_csv(p.raw / "orders.csv")
    users = read_users_csv(p.raw / "users.csv")
    log.info("Loaded rows: orders=%d users=%d", len(orders), len(users))

    # Apply schema enforcement to orders
    log.info("Enforcing schema on orders...")
    orders = enforce_schema(orders)
    log.info("Orders dtypes:\n%s", orders.dtypes)

    # Write processed outputs (idempotent - overwrites each run)
    out_orders = p.processed / "orders.parquet"
    out_users = p.processed / "users.parquet"

    write_parquet(orders, out_orders)
    write_parquet(users, out_users)
    log.info("Wrote: %s", out_orders)
    log.info("Wrote: %s", out_users)

    # Write run metadata for reproducibility
    meta = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "rows": {
            "orders": len(orders),
            "users": len(users),
        },
        "outputs": {
            "orders": str(out_orders),
            "users": str(out_users),
        },
    }
    meta_path = p.processed / "_run_meta.json"
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    log.info("Run metadata: %s", meta_path)

    log.info("Day 1 ETL complete!")


if __name__ == "__main__":
    main()
