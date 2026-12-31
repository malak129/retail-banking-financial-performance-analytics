"""Extract compact French analytical aggregates for the Excel dashboard.

The 4.7M-row transactions fact is never exported in full.  All extracts are
aggregated in PostgreSQL against french_banking and written as typed CSVs.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "excel" / "french_data_exports"
for line in (ROOT / ".env").read_text(encoding="utf-8-sig").splitlines():
    if line and not line.startswith("#") and "=" in line:
        key, value = line.split("=", 1)
        os.environ.setdefault(key, value)
url = os.environ.get("DATABASE_URL")
if not url:
    raise RuntimeError("DATABASE_URL is not set in .env")
engine = create_engine(url, future=True, connect_args={"options": "-csearch_path=french_banking,public"})

QUERIES = {
    "kpis": """
        SELECT
          (SELECT COUNT(*) FROM customers) AS customer_count,
          (SELECT COUNT(*) FROM accounts) AS account_count,
          (SELECT COALESCE(SUM(current_balance),0) FROM accounts) AS account_balance_snapshot,
          (SELECT COUNT(*) FROM loans) AS loan_count,
          (SELECT COALESCE(SUM(principal),0) FROM loans) AS loan_principal,
          (SELECT COALESCE(SUM(outstanding_balance),0) FROM loans) AS loan_outstanding_snapshot,
          (SELECT COUNT(*) FROM transactions) AS transaction_volume,
          (SELECT COALESCE(SUM(amount),0) FROM transactions) AS signed_transaction_flow,
          (SELECT COUNT(*) FROM cards) AS card_count,
          (SELECT COUNT(*) FROM transactions WHERE transaction_type LIKE 'card_payment%%') AS card_payment_count,
          (SELECT COUNT(DISTINCT customer_id) FROM transactions) AS active_customer_count,
          (SELECT COUNT(*) FROM transactions WHERE transaction_type IN ('fee','rejection_fee')) AS fee_event_count
    """,
    "monthly_transactions": """
        SELECT date_trunc('month', transaction_timestamp)::date AS month,
          COUNT(*) AS transaction_count, COALESCE(SUM(amount),0) AS signed_flow,
          AVG(amount) AS average_amount,
          COUNT(*) FILTER (WHERE amount > 0) AS incoming_count,
          COALESCE(SUM(amount) FILTER (WHERE amount > 0),0) AS incoming_amount,
          COUNT(*) FILTER (WHERE amount < 0) AS outgoing_count,
          COALESCE(SUM(amount) FILTER (WHERE amount < 0),0) AS outgoing_amount
        FROM transactions GROUP BY 1 ORDER BY 1
    """,
    "transaction_types": """
        SELECT transaction_type, COALESCE(payment_channel,'(blank)') AS payment_channel,
          COUNT(*) AS transaction_count, COALESCE(SUM(amount),0) AS signed_flow, AVG(amount) AS average_amount
        FROM transactions GROUP BY 1,2 ORDER BY transaction_count DESC
    """,
    "customer_segments": """
        SELECT customer_segment, profile, COUNT(*) AS customer_count,
          AVG(age) AS average_age, AVG(financial_score) AS average_financial_score,
          AVG(monthly_income) AS average_monthly_income
        FROM customers GROUP BY 1,2 ORDER BY customer_count DESC
    """,
    "account_types": """
        SELECT account_type, COALESCE(status,'(blank)') AS status, COUNT(*) AS account_count,
          COALESCE(SUM(current_balance),0) AS balance_snapshot, AVG(current_balance) AS average_balance
        FROM accounts GROUP BY 1,2 ORDER BY balance_snapshot DESC
    """,
    "customer_activity": """
        WITH a AS (SELECT customer_id, COUNT(*) account_count, SUM(current_balance) balance_snapshot FROM accounts GROUP BY customer_id),
        t AS (SELECT customer_id, COUNT(*) transaction_count, SUM(amount) signed_flow FROM transactions GROUP BY customer_id),
        c AS (SELECT customer_id, COUNT(*) card_count FROM cards GROUP BY customer_id)
        SELECT cu.customer_segment, cu.profile, COUNT(*) AS customer_count,
          SUM(COALESCE(a.account_count,0)) AS account_count,
          SUM(COALESCE(a.balance_snapshot,0)) AS balance_snapshot,
          SUM(COALESCE(t.transaction_count,0)) AS transaction_count,
          SUM(COALESCE(t.signed_flow,0)) AS signed_flow,
          SUM(COALESCE(c.card_count,0)) AS card_count
        FROM customers cu LEFT JOIN a USING(customer_id) LEFT JOIN t USING(customer_id) LEFT JOIN c USING(customer_id)
        GROUP BY 1,2 ORDER BY balance_snapshot DESC
    """,
    "card_activity": """
        SELECT transaction_type, COALESCE(payment_channel,'(blank)') AS payment_channel,
          COUNT(*) AS transaction_count, COALESCE(SUM(ABS(amount)),0) AS absolute_spend,
          AVG(ABS(amount)) AS average_spend
        FROM transactions WHERE transaction_type LIKE 'card_payment%%'
        GROUP BY 1,2 ORDER BY absolute_spend DESC
    """,
    "top_merchants": """
        SELECT COALESCE(merchant_name,'(blank)') AS merchant_name,
          COALESCE(merchant_category,'(blank)') AS merchant_category,
          COUNT(*) AS transaction_count, COALESCE(SUM(ABS(amount)),0) AS absolute_spend
        FROM transactions WHERE transaction_type LIKE 'card_payment%%'
        GROUP BY 1,2 ORDER BY absolute_spend DESC LIMIT 20
    """,
    "loans": """
        SELECT loan_type, status, COUNT(*) AS loan_count, COALESCE(SUM(principal),0) AS principal,
          COALESCE(SUM(outstanding_balance),0) AS outstanding_balance_snapshot,
          AVG(annual_rate) AS average_annual_rate, AVG(monthly_payment) AS average_monthly_payment
        FROM loans GROUP BY 1,2 ORDER BY principal DESC
    """,
    "subscriptions": """
        SELECT category, COALESCE(subcategory,'(blank)') AS subcategory, status,
          COUNT(*) AS subscription_count, COALESCE(SUM(amount),0) AS recurring_amount,
          AVG(frequency_months) AS average_frequency_months
        FROM subscriptions GROUP BY 1,2,3 ORDER BY recurring_amount DESC
    """,
}

OUT.mkdir(parents=True, exist_ok=True)
manifest = {"source": "PostgreSQL financial_analytics.french_banking", "files": {}}
with engine.connect() as conn:
    for name, sql in QUERIES.items():
        df = pd.read_sql(text(sql), conn)
        path = OUT / f"{name}.csv"
        df.to_csv(path, index=False)
        manifest["files"][name] = {"rows": int(len(df)), "columns": list(df.columns)}
(OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
print(json.dumps(manifest, indent=2))
