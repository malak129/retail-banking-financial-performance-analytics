"""Reconcile fee definitions across the French source CSV, PostgreSQL, and Excel extract."""
from __future__ import annotations
import argparse, csv, json, os
from collections import Counter
from pathlib import Path
from sqlalchemy import create_engine, text

ROOT=Path(__file__).resolve().parents[1]
for line in (ROOT/'.env').read_text(encoding='utf-8-sig').splitlines():
    if line and not line.startswith('#') and '=' in line:
        k,v=line.split('=',1); os.environ.setdefault(k,v)
parser = argparse.ArgumentParser(description="Reconcile fee definitions across source CSV, PostgreSQL and Excel extract")
parser.add_argument("--source", type=Path, required=True, help="path to the generated transactions.csv")
args = parser.parse_args()
source = args.source
csv_counts=Counter()
previous_balance={}
unchanged_fee_rows=0
fee_rows_with_prior_snapshot=0
with source.open(newline='',encoding='utf-8') as f:
    for row in csv.DictReader(f):
        typ=row['transaction_type']; csv_counts[typ]+=1
        bal=float(row['balance_after_transaction']); amount=float(row['amount']); old=previous_balance.get(row['account_id'])
        if typ == 'fee' and old is not None:
            fee_rows_with_prior_snapshot += 1
            if round(bal-old,2) != round(amount,2): unchanged_fee_rows += 1
        previous_balance[row['account_id']]=bal
engine=create_engine(os.environ['DATABASE_URL'],future=True)
with engine.connect() as c:
    db_counts=dict(c.execute(text('SELECT transaction_type, COUNT(*) FROM french_banking.transactions GROUP BY transaction_type')).all())
    q={
      'fee_exact': "SELECT COUNT(*) FROM french_banking.transactions WHERE transaction_type='fee'",
      'rejection_fee_exact': "SELECT COUNT(*) FROM french_banking.transactions WHERE transaction_type='rejection_fee'",
      'fee_family': "SELECT COUNT(*) FROM french_banking.transactions WHERE transaction_type IN ('fee','rejection_fee')",
      'excel_kpi': "SELECT COUNT(*) FROM french_banking.transactions WHERE transaction_type IN ('fee','rejection_fee')",
    }
    db={k:int(c.execute(text(sql)).scalar_one()) for k,sql in q.items()}
out={'source_csv_counts':dict(csv_counts),'postgres_transaction_type_counts':db_counts,'postgres_definitions':db,'source_emission_order_fee_check':{'fee_rows_with_prior_snapshot':fee_rows_with_prior_snapshot,'fee_rows_unchanged_from_prior_snapshot':unchanged_fee_rows},'excel_extraction_definition':"transaction_type IN ('fee','rejection_fee')",'earlier_144303_definition':'unchanged fee balance snapshots in source emission order, not total fee events'}
(ROOT/'reports'/'french_fee_discrepancy_audit.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps(out,indent=2))
