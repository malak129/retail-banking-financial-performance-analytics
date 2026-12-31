from pathlib import Path
import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "notebooks"
COMMON = '''
import os
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine, text
ROOT = Path.cwd()
while ROOT != ROOT.parent and not (ROOT / ".env").exists(): ROOT = ROOT.parent
for line in (ROOT / ".env").read_text(encoding="utf-8-sig").splitlines():
    if line and not line.startswith("#") and "=" in line:
        key, value = line.split("=", 1); os.environ.setdefault(key, value)
engine = create_engine(os.environ["DATABASE_URL"], future=True, connect_args={"options": "-csearch_path=french_banking,public"})
sns.set_theme(style="whitegrid")
'''

def make(title, cells):
    nb = nbf.v4.new_notebook()
    nb.metadata.kernelspec = {"display_name": "Financial Analytics (.venv)", "language": "python", "name": "financial-analytics"}
    nb.cells = [nbf.v4.new_markdown_cell("# " + title), nbf.v4.new_code_cell(COMMON)]
    for kind, body in cells:
        nb.cells.append(nbf.v4.new_markdown_cell(body) if kind == "md" else nbf.v4.new_code_cell(body))
    return nb

table_counts = '''
counts = pd.read_sql(text("""SELECT table_name, row_count FROM (
SELECT 'customers' table_name, COUNT(*) row_count FROM customers UNION ALL SELECT 'accounts', COUNT(*) FROM accounts UNION ALL
SELECT 'cards', COUNT(*) FROM cards UNION ALL SELECT 'subscriptions', COUNT(*) FROM subscriptions UNION ALL
SELECT 'loans', COUNT(*) FROM loans UNION ALL SELECT 'merchants', COUNT(*) FROM merchants UNION ALL SELECT 'transactions', COUNT(*) FROM transactions
) x ORDER BY table_name"""), engine)
display(counts)
assert int(counts.loc[counts.table_name == 'customers', 'row_count'].iloc[0]) == 2000
assert int(counts.loc[counts.table_name == 'transactions', 'row_count'].iloc[0]) == 4715077
'''

notebooks = {
"01_data_exploration.ipynb": make("French Data Exploration and Profiling", [
    ("md", "Use `french_banking` as the source of truth. Large transaction data is queried through PostgreSQL aggregation."),
    ("code", table_counts),
    ("code", "segments = pd.read_sql(text(\"SELECT customer_segment, COUNT(*) AS customers FROM customers GROUP BY customer_segment ORDER BY customers DESC\"), engine)\naccounts = pd.read_sql(text(\"SELECT account_type, COUNT(*) AS accounts, SUM(current_balance) AS balance_snapshot FROM accounts GROUP BY account_type ORDER BY accounts DESC\"), engine)\ndisplay(segments); display(accounts)"),
    ("code", "monthly = pd.read_sql(text(\"SELECT date_trunc('month', transaction_timestamp)::date AS month, COUNT(*) AS transactions, SUM(amount) AS signed_amount FROM transactions GROUP BY 1 ORDER BY 1\"), engine)\ndisplay(monthly.head())\nmonthly.plot(x='month', y='transactions', figsize=(12,4), title='French transaction volume by month'); plt.tight_layout()"),
]),
"02_data_cleaning.ipynb": make("French Data Quality and Validation", [
    ("md", "Validation only: no source data is modified, fee events are not deleted, and outliers are not capped."),
    ("code", "quality = pd.read_sql(text(\"\"\"SELECT COUNT(*) AS transactions, COUNT(*) - COUNT(DISTINCT transaction_id) AS duplicate_transaction_ids, COUNT(*) FILTER (WHERE currency <> 'EUR') AS non_eur_transactions, COUNT(*) FILTER (WHERE transaction_timestamp IS NULL) AS null_timestamps, COUNT(*) FILTER (WHERE transaction_type='fee') AS fee_rows, COUNT(*) FILTER (WHERE city IS NULL) AS null_city FROM transactions\"\"\"), engine)\ndisplay(quality)\nassert tuple(quality.iloc[0][['duplicate_transaction_ids','non_eur_transactions','null_timestamps']]) == (0,0,0)"),
    ("code", "bounds = pd.read_sql(text(\"\"\"SELECT 'transaction_amount' AS field, MIN(amount) AS min_value, MAX(amount) AS max_value FROM transactions UNION ALL SELECT 'balance_after_transaction', MIN(balance_after_transaction), MAX(balance_after_transaction) FROM transactions UNION ALL SELECT 'account_current_balance', MIN(current_balance), MAX(current_balance) FROM accounts UNION ALL SELECT 'loan_principal', MIN(principal), MAX(principal) FROM loans\"\"\"), engine)\ndisplay(bounds)"),
    ("code", "rows = 0; signed_total = 0.0; currencies = set()\nfor chunk in pd.read_sql(text(\"SELECT amount, currency FROM transactions\"), engine, chunksize=250000):\n    rows += len(chunk); signed_total += float(chunk.amount.sum()); currencies.update(chunk.currency.dropna().unique())\nprint({'rows': rows, 'signed_total': signed_total, 'currencies': currencies})\nassert rows == 4715077 and currencies == {'EUR'}"),
    ("md", "Fee/rejection-fee rows are retained. The generator can emit a fee with an unchanged balance snapshot when the posting is declined at the overdraft boundary."),
]),
"03_financial_analysis.ipynb": make("French Financial and Transaction Analysis", [
    ("md", "Signed transaction amounts describe account flows. Balances and loan principal are snapshots/portfolio measures, not bank profit or revenue."),
    ("code", "monthly = pd.read_sql(text(\"SELECT date_trunc('month', transaction_timestamp)::date AS month, transaction_type, COUNT(*) AS transactions, SUM(amount) AS signed_amount FROM transactions GROUP BY 1,2 ORDER BY 1,2\"), engine)\ndirections = pd.read_sql(text(\"SELECT CASE WHEN amount > 0 THEN 'incoming' WHEN amount < 0 THEN 'outgoing' ELSE 'zero' END AS direction, COUNT(*) AS transactions, SUM(amount) AS signed_amount FROM transactions GROUP BY 1 ORDER BY 1\"), engine)\ndisplay(directions); display(monthly.head(12))"),
    ("code", "monthly.pivot(index='month', columns='transaction_type', values='transactions').fillna(0).plot(figsize=(14,5), title='Transaction volume by type'); plt.tight_layout()"),
    ("code", "portfolio = pd.read_sql(text(\"SELECT status, COUNT(*) AS loans, SUM(principal) AS principal, SUM(outstanding_balance) AS outstanding_balance_snapshot FROM loans GROUP BY status ORDER BY principal DESC\"), engine)\naccounts = pd.read_sql(text(\"SELECT account_type, SUM(current_balance) AS balance_snapshot FROM accounts GROUP BY account_type ORDER BY balance_snapshot DESC\"), engine)\ndisplay(portfolio); display(accounts)"),
]),
"04_customer_analysis.ipynb": make("French Customer and Account Analysis", [
    ("md", "Customer scorecards aggregate accounts, transactions, and cards independently before joining to prevent fact-table fan-out."),
    ("code", "rollup = pd.read_sql(text(\"\"\"WITH acct AS (SELECT customer_id, COUNT(*) account_count, SUM(current_balance) balance_snapshot FROM accounts GROUP BY customer_id), tx AS (SELECT customer_id, COUNT(*) transaction_count FROM transactions GROUP BY customer_id), card AS (SELECT customer_id, COUNT(*) card_count FROM cards GROUP BY customer_id) SELECT c.customer_segment, COUNT(*) customers, AVG(COALESCE(acct.account_count,0)) average_accounts, SUM(COALESCE(acct.balance_snapshot,0)) balance_snapshot, SUM(COALESCE(tx.transaction_count,0)) transaction_count, SUM(COALESCE(card.card_count,0)) card_count FROM customers c LEFT JOIN acct USING(customer_id) LEFT JOIN tx USING(customer_id) LEFT JOIN card USING(customer_id) GROUP BY c.customer_segment ORDER BY balance_snapshot DESC\"\"\"), engine)\ndisplay(rollup)"),
    ("code", "profiles = pd.read_sql(text(\"SELECT profile, COUNT(*) AS customers, AVG(age) AS average_age, AVG(monthly_income) AS average_monthly_income FROM customers GROUP BY profile ORDER BY customers DESC\"), engine)\ndisplay(profiles)\nsns.barplot(data=profiles, y='profile', x='customers'); plt.tight_layout()"),
    ("code", "ownership = pd.read_sql(text(\"SELECT account_type, COUNT(*) AS accounts, COUNT(DISTINCT customer_id) AS customers, AVG(current_balance) AS average_balance_snapshot FROM accounts GROUP BY account_type ORDER BY accounts DESC\"), engine)\ndisplay(ownership)"),
]),
"05_loan_and_card_analysis.ipynb": make("French Loans, Cards, Merchants and Subscriptions", [
    ("md", "The source has no separate loan-payment fact table, fraud flag, branch, employee, or support-ticket table. Flagged-fraud rates are not supported."),
    ("code", "loans = pd.read_sql(text(\"SELECT loan_type, status, COUNT(*) AS loans, SUM(principal) AS principal, SUM(outstanding_balance) AS outstanding_balance_snapshot FROM loans GROUP BY loan_type,status ORDER BY principal DESC\"), engine)\nsubscriptions = pd.read_sql(text(\"SELECT category, status, COUNT(*) AS subscriptions, SUM(amount) AS recurring_amount FROM subscriptions GROUP BY category,status ORDER BY recurring_amount DESC\"), engine)\ndisplay(loans); display(subscriptions)"),
    ("code", "cards = pd.read_sql(text(\"SELECT transaction_type, payment_channel, COUNT(*) AS transactions, SUM(ABS(amount)) AS absolute_spend FROM transactions WHERE transaction_type LIKE 'card_payment%' GROUP BY transaction_type,payment_channel ORDER BY absolute_spend DESC\"), engine)\nmerchants = pd.read_sql(text(\"SELECT merchant_name, COUNT(*) AS transactions, SUM(ABS(amount)) AS absolute_spend FROM transactions WHERE transaction_type LIKE 'card_payment%' GROUP BY merchant_name ORDER BY absolute_spend DESC LIMIT 20\"), engine)\ndisplay(cards); display(merchants)"),
    ("code", "fig, axes = plt.subplots(1,2,figsize=(14,5))\nsns.barplot(data=loans.head(10), y='loan_type', x='principal', ax=axes[0]); axes[0].set_title('Loan principal by type')\nsns.barplot(data=merchants.head(10), y='merchant_name', x='absolute_spend', ax=axes[1]); axes[1].set_title('Top card-payment merchant labels by absolute flow')\nplt.tight_layout()"),
])
}

OUT.mkdir(exist_ok=True)
for name, notebook in notebooks.items():
    nbf.write(notebook, OUT / name)
    print(OUT / name)
