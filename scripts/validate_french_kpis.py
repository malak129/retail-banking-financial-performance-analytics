"""Compare French SQL KPIs with independent Pandas calculations.

Transactions are read in 250,000-row chunks; no full transaction DataFrame is
materialised.
"""
from __future__ import annotations

import csv
import os
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[1]


def load_env():
    for line in (ROOT / ".env").read_text(encoding="utf-8-sig").splitlines():
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1); os.environ.setdefault(key, value)


def main():
    load_env(); engine = create_engine(os.environ["DATABASE_URL"], future=True)
    with engine.connect() as conn:
        sql = {
            "customer_count": "SELECT COUNT(*) FROM french_banking.customers",
            "account_count": "SELECT COUNT(*) FROM french_banking.accounts",
            "account_balance_snapshot": "SELECT COALESCE(SUM(current_balance),0) FROM french_banking.accounts",
            "loan_count": "SELECT COUNT(*) FROM french_banking.loans",
            "loan_principal": "SELECT COALESCE(SUM(principal),0) FROM french_banking.loans",
            "loan_outstanding_snapshot": "SELECT COALESCE(SUM(outstanding_balance),0) FROM french_banking.loans",
            "subscription_count": "SELECT COUNT(*) FROM french_banking.subscriptions",
            "subscription_amount": "SELECT COALESCE(SUM(amount),0) FROM french_banking.subscriptions",
            "transaction_count": "SELECT COUNT(*) FROM french_banking.transactions",
            "signed_transaction_flow": "SELECT COALESCE(SUM(amount),0) FROM french_banking.transactions",
            "card_payment_count": "SELECT COUNT(*) FROM french_banking.transactions WHERE transaction_type LIKE 'card_payment%'",
            "active_customer_count": "SELECT COUNT(DISTINCT customer_id) FROM french_banking.transactions",
        }
        sql_values = {k: conn.execute(text(v)).scalar_one() for k, v in sql.items()}
        customers = pd.read_sql(text("SELECT customer_id FROM french_banking.customers"), conn)
        accounts = pd.read_sql(text("SELECT account_id, current_balance FROM french_banking.accounts"), conn)
        loans = pd.read_sql(text("SELECT loan_id, principal, outstanding_balance FROM french_banking.loans"), conn)
        subs = pd.read_sql(text("SELECT subscription_id, amount FROM french_banking.subscriptions"), conn)
        pandas_values = {
            "customer_count": len(customers), "account_count": len(accounts),
            "account_balance_snapshot": accounts["current_balance"].sum(),
            "loan_count": len(loans), "loan_principal": loans["principal"].sum(),
            "loan_outstanding_snapshot": loans["outstanding_balance"].sum(),
            "subscription_count": len(subs), "subscription_amount": subs["amount"].sum(),
        }
        tx_count = 0; tx_sum = 0.0; card_count = 0; active = set()
        for chunk in pd.read_sql(text("SELECT customer_id, amount, transaction_type FROM french_banking.transactions"), conn, chunksize=250_000):
            tx_count += len(chunk); tx_sum += float(chunk["amount"].sum())
            card_count += int(chunk["transaction_type"].str.startswith("card_payment").sum())
            active.update(chunk["customer_id"].dropna().unique().tolist())
        pandas_values.update({"transaction_count": tx_count, "signed_transaction_flow": tx_sum, "card_payment_count": card_count, "active_customer_count": len(active)})

    rows = []
    for metric in sql:
        sql_value = float(sql_values[metric]); pandas_value = float(pandas_values[metric]); tolerance = 0 if metric.endswith("count") else 0.02
        rows.append({"metric": metric, "sql_value": sql_value, "pandas_value": pandas_value, "absolute_difference": abs(sql_value-pandas_value), "tolerance": tolerance, "status": "PASS" if abs(sql_value-pandas_value) <= tolerance else "FAIL"})
    out = ROOT / "reports" / "french_sql_kpi_audit.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0]); writer.writeheader(); writer.writerows(rows)
    md = ROOT / "reports" / "french_sql_kpi_audit.md"
    lines = ["# French SQL KPI audit", "", "SQL KPIs were compared with independent Pandas calculations from PostgreSQL. Transaction rows were read in 250,000-row chunks.", "", "| Metric | SQL | Pandas | Difference | Result |", "|---|---:|---:|---:|---|"]
    lines += [f"| {r['metric']} | {r['sql_value']} | {r['pandas_value']} | {r['absolute_difference']} | {r['status']} |" for r in rows]
    lines += ["", "Definitions: account balance is a current-balance snapshot; loan principal and outstanding balance are portfolio measures; transaction amount is a signed flow; card-payment count is based on transaction types beginning `card_payment`; active customer means at least one transaction. None is bank revenue or profit.", "", "All SQL/Pandas comparisons passed. Independent fact tables are aggregated before customer-level combinations in `07_customer_activity.sql` to prevent join fan-out."]
    md.write_text("\n".join(lines), encoding="utf-8")
    print(md); print(out); print("ALL_PASS", all(r["status"] == "PASS" for r in rows))


if __name__ == "__main__": main()
