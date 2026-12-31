"""Independent validation of the French PostgreSQL schema against source CSVs."""
from __future__ import annotations

import argparse
import csv
import json
import os
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = "french_banking"
TABLES = {
    "customers": "customer_id", "accounts": "account_id", "cards": "card_id",
    "subscriptions": "subscription_id", "loans": "loan_id", "merchants": "merchant_id",
    "transactions": "transaction_id",
}


def load_env() -> None:
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.lstrip().startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def source_stats(path: Path) -> dict:
    count = 0; nulls = defaultdict(int); sums = defaultdict(Decimal); mins = {}; maxs = {}; seen = set(); duplicates = 0
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        key = TABLES[path.stem]
        for row in reader:
            count += 1
            if not row.get(key, "").strip(): nulls[key] += 1
            if row.get(key) in seen: duplicates += 1
            seen.add(row.get(key))
            for col in ("amount", "initial_balance", "current_balance", "principal", "outstanding_balance", "monthly_payment"):
                if col in row and row[col] != "": sums[col] += Decimal(row[col])
            for col in ("timestamp", "start_date", "end_date", "opened_at", "issued_at", "expires_at", "customer_since", "birth_date"):
                if col in row and row[col]:
                    value = row[col]
                    mins[col] = min(mins.get(col, value), value); maxs[col] = max(maxs.get(col, value), value)
    return {"rows": count, "duplicate_ids": duplicates, "blank_key": nulls[key], "sums": {k: str(v) for k, v in sums.items()}, "date_ranges": {k: [mins[k], maxs[k]] for k in mins}}


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--source", type=Path, required=True); ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args(); load_env()
    engine = create_engine(os.environ["DATABASE_URL"], future=True, pool_pre_ping=True)
    result = {"schema": SCHEMA, "tables": {}, "checks": {}, "aggregates": {}, "fee_validation": {}}
    source = {table: source_stats(args.source / f"{table}.csv") for table in TABLES}
    with engine.connect() as c:
        for table, key in TABLES.items():
            db_count = c.execute(text(f"SELECT COUNT(*) FROM {SCHEMA}.{table}")).scalar_one()
            db_dups = c.execute(text(f"SELECT COUNT(*) FROM (SELECT {key} FROM {SCHEMA}.{table} GROUP BY {key} HAVING COUNT(*) > 1) x")).scalar_one()
            db_null = c.execute(text(f"SELECT COUNT(*) FROM {SCHEMA}.{table} WHERE {key} IS NULL")).scalar_one()
            result["tables"][table] = {"source_rows": source[table]["rows"], "database_rows": db_count, "source_duplicate_ids": source[table]["duplicate_ids"], "database_duplicate_key_groups": db_dups, "database_null_keys": db_null, "row_count_match": source[table]["rows"] == db_count}

        fks = [
            ("accounts", "customer_id", "customers", "customer_id"),
            ("cards", "account_id", "accounts", "account_id"), ("cards", "customer_id", "customers", "customer_id"),
            ("subscriptions", "customer_id", "customers", "customer_id"), ("subscriptions", "account_id", "accounts", "account_id"),
            ("loans", "customer_id", "customers", "customer_id"), ("loans", "account_id", "accounts", "account_id"),
            ("transactions", "account_id", "accounts", "account_id"), ("transactions", "customer_id", "customers", "customer_id"),
        ]
        result["checks"]["foreign_keys"] = {}
        for child, child_col, parent, parent_col in fks:
            name = f"{child}.{child_col}->{parent}.{parent_col}"
            result["checks"]["foreign_keys"][name] = c.execute(text(f"SELECT COUNT(*) FROM {SCHEMA}.{child} x LEFT JOIN {SCHEMA}.{parent} p ON x.{child_col}=p.{parent_col} WHERE p.{parent_col} IS NULL")).scalar_one()

        result["checks"]["currency_values"] = [str(x[0]) for x in c.execute(text(f"SELECT DISTINCT currency FROM {SCHEMA}.transactions ORDER BY 1"))]
        result["checks"]["transaction_date_range"] = [str(x) for x in c.execute(text(f"SELECT MIN(transaction_timestamp), MAX(transaction_timestamp) FROM {SCHEMA}.transactions")).one()]
        result["checks"]["constraint_counts"] = {str(k): v for k, v in c.execute(text("SELECT contype, COUNT(*) FROM pg_constraint WHERE connamespace='french_banking'::regnamespace GROUP BY contype"))}
        result["checks"]["index_count"] = c.execute(text("SELECT COUNT(*) FROM pg_indexes WHERE schemaname='french_banking'" )).scalar_one()

        for table, col in (("accounts", "current_balance"), ("accounts", "initial_balance"), ("loans", "principal"), ("loans", "outstanding_balance"), ("loans", "monthly_payment"), ("subscriptions", "amount"), ("transactions", "amount")):
            result["aggregates"][f"{table}.{col}"] = str(c.execute(text(f"SELECT COALESCE(SUM({col}),0) FROM {SCHEMA}.{table}")).scalar_one())
        result["checks"]["financial_column_data_types"] = {
            f"{table}.{col}": dict(c.execute(text("SELECT data_type, numeric_precision, numeric_scale FROM information_schema.columns WHERE table_schema=:schema AND table_name=:table AND column_name=:column"), {"schema": SCHEMA, "table": table, "column": col}).mappings().one())
            for table, col in (("accounts", "initial_balance"), ("accounts", "current_balance"), ("loans", "principal"), ("loans", "outstanding_balance"), ("transactions", "amount"), ("transactions", "balance_after_transaction"))
        }
        result["fee_validation"]["fee_rows"] = c.execute(text(f"SELECT COUNT(*) FROM {SCHEMA}.transactions WHERE transaction_type='fee'" )).scalar_one()
        # COPY preserves source row order in the heap. ctid is used only for this
        # immediate post-load audit; no analytical query should depend on it.
        result["fee_validation"]["fee_rows_unchanged_from_previous_emitted_snapshot"] = c.execute(text(f"""
            WITH ordered AS (
                SELECT account_id, transaction_type, amount, balance_after_transaction,
                       LAG(balance_after_transaction) OVER (PARTITION BY account_id ORDER BY ctid) AS previous_balance
                FROM {SCHEMA}.transactions
            )
            SELECT COUNT(*) FROM ordered
            WHERE transaction_type='fee' AND previous_balance IS NOT NULL
              AND balance_after_transaction = previous_balance
        """)).scalar_one()
    result["source"] = source
    result["checks"]["all_row_counts_match"] = all(v["row_count_match"] for v in result["tables"].values())
    result["checks"]["all_database_keys_valid"] = all(v["database_duplicate_key_groups"] == 0 and v["database_null_keys"] == 0 for v in result["tables"].values())
    result["checks"]["all_foreign_keys_valid"] = all(v == 0 for v in result["checks"]["foreign_keys"].values())
    result["checks"]["eur_only"] = result["checks"]["currency_values"] == ["EUR"]
    result["checks"]["validation_passed"] = all(result["checks"][k] for k in ("all_row_counts_match", "all_database_keys_valid", "all_foreign_keys_valid", "eur_only"))
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    print(json.dumps(result, indent=2, ensure_ascii=False, default=str))
    return 0


if __name__ == "__main__": raise SystemExit(main())
