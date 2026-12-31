"""Bulk-load the validated French CSV dataset into french_banking.

The loader uses PostgreSQL COPY, streams source files, refuses non-empty target
tables, and never modifies data/raw, the banking schema, or source CSV values.
"""
from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path

from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = "french_banking"
TABLE_COLUMNS = {
    "customers": ["customer_id", "first_name", "last_name", "sex", "age", "birth_date", "city", "postal_code", "country", "locale_code", "family_situation", "num_children", "profession", "customer_segment", "profile", "bank_preset", "monthly_income", "estimated_wealth", "financial_score", "risk_appetite", "customer_since"],
    "accounts": ["account_id", "customer_id", "iban", "bic", "bank_name", "account_type", "role", "opened_at", "initial_balance", "current_balance", "overdraft_limit", "status"],
    "cards": ["card_id", "account_id", "customer_id", "card_number_masked", "scheme", "type", "product", "issued_at", "expires_at", "status", "monthly_payment_limit", "monthly_withdrawal_limit", "contactless"],
    "subscriptions": ["subscription_id", "customer_id", "account_id", "merchant_name", "category", "subcategory", "amount", "frequency_months", "billing_day", "start_date", "end_date", "status"],
    "loans": ["loan_id", "customer_id", "account_id", "loan_type", "principal", "outstanding_balance", "annual_rate", "term_months", "monthly_payment", "start_date", "end_date", "payment_day", "status"],
    "merchants": ["merchant_id", "name", "mcc", "category", "subcategory", "amount_mu", "amount_sigma", "channel", "weight"],
    "transactions": ["transaction_id", "account_id", "customer_id", "timestamp", "amount", "currency", "merchant_name", "merchant_category", "merchant_mcc", "transaction_type", "payment_channel", "city", "country", "counterparty_iban", "label", "category", "subcategory", "is_subscription", "is_salary", "is_transfer", "is_cash_withdrawal", "balance_after_transaction", "is_foreign", "original_amount", "original_currency", "fx_rate", "foreign_fee"],
}
TARGET_COLUMNS = {"timestamp": "transaction_timestamp"}


def load_env() -> None:
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.lstrip().startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def db_url() -> str:
    if os.getenv("DATABASE_URL"):
        return os.environ["DATABASE_URL"]
    return "postgresql+psycopg://{user}:{password}@{host}:{port}/{db}".format(
        user=os.getenv("POSTGRES_USER", "postgres"), password=os.getenv("POSTGRES_PASSWORD", ""),
        host=os.getenv("POSTGRES_HOST", "127.0.0.1"), port=os.getenv("POSTGRES_PORT", "5433"),
        db=os.getenv("POSTGRES_DB", "financial_analytics"))


def execute_schema(engine) -> None:
    sql = (ROOT / "database" / "05_create_banking_analytics_schema.sql").read_text(encoding="utf-8")
    with engine.begin() as conn:
        conn.exec_driver_sql(sql)


def source_stats(path: Path) -> tuple[int, str]:
    h = hashlib.sha256(); rows = 0
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(chunk); rows += chunk.count(b"\n")
    return max(0, rows - 1), h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", type=Path, required=True, help="directory containing the generated French CSV files")
    ap.add_argument("--resume", action="store_true", help="resume only tables that are empty or already match the exact source row count")
    args = ap.parse_args()
    load_env()
    engine = create_engine(db_url(), future=True, pool_pre_ping=True)
    execute_schema(engine)
    with engine.connect() as conn:
        counts = {table: conn.execute(text(f"SELECT COUNT(*) FROM {SCHEMA}.{table}")).scalar_one() for table in TABLE_COLUMNS}
    if any(counts.values()) and not args.resume:
        raise RuntimeError(f"Refusing duplicate load: french_banking is not empty: {counts}")
    for table, columns in TABLE_COLUMNS.items():
        path = args.source / f"{table}.csv"
        if not path.is_file():
            raise FileNotFoundError(path)
        source_count, digest = source_stats(path)
        if args.resume and counts[table] == source_count:
            print(f"skipping already matching {table}: {source_count} rows")
            continue
        if args.resume and counts[table] != 0:
            raise RuntimeError(f"Cannot resume {table}: target has {counts[table]} rows but source has {source_count}; refusing to alter it")
        target_cols = [TARGET_COLUMNS.get(c, c) for c in columns]
        copy_sql = f"COPY {SCHEMA}.{table} ({', '.join(target_cols)}) FROM STDIN WITH (FORMAT CSV, HEADER TRUE)"
        raw = engine.raw_connection()
        try:
            pgconn = raw.driver_connection
            with pgconn.transaction():
                with pgconn.cursor().copy(copy_sql) as copy:
                    with path.open("rb") as f:
                        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b""):
                            copy.write(chunk)
        finally:
            raw.close()
        with engine.connect() as conn:
            loaded = conn.execute(text(f"SELECT COUNT(*) FROM {SCHEMA}.{table}")).scalar_one()
        if loaded != source_count:
            raise RuntimeError(f"Row count mismatch for {table}: source={source_count}, database={loaded}, sha256={digest}")
        print(f"loaded {table}: {loaded} rows; sha256={digest}")
    print("Retail banking schema load completed successfully")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
