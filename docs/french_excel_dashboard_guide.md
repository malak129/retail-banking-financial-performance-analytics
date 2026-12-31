# French Excel Dashboard Guide

## Source and refresh model

`excel/french_financial_analytics_dashboard.xlsx` is a separate workbook for the validated French replacement dataset. Its source of truth is PostgreSQL database `financial_analytics`, schema `french_banking`, at `127.0.0.1:5433`. The workbook contains PostgreSQL-produced aggregate extracts in `excel/french_data_exports/`; it does not contain the 4.7-million-row transactions fact.

To rebuild the extracts, keep the PostgreSQL instance running and run:

```powershell
.\.venv\Scripts\python.exe scripts\extract_french_excel_data.py
node scripts\build_french_excel_dashboard.mjs
node scripts\validate_french_excel_dashboard.mjs
```

The Python script reads `DATABASE_URL` from the project `.env` without copying the password into the workbook. It aggregates each fact table independently before combining customer activity, preventing one-to-many join fan-out.

The checked-in workbook at `excel/french_financial_analytics_dashboard.xlsx` is the finalized presentation workbook. The builder command regenerates a fresh workbook from the extracts; treat that output as a candidate and compare it with the finalized workbook before replacing the portfolio version, because manual presentation refinements are intentionally preserved in the finalized file.

## Workbook contents

- **Executive Dashboard** — headline counts, balance and portfolio snapshots, transaction flow, card-payment rate, and documented observations.
- **Customer Analysis** — segment/profile summaries and independently aggregated customer activity.
- **Account Analysis** — account type/status counts and current-balance snapshots.
- **Transaction Analysis** — monthly transaction volume, signed flow, incoming/outgoing flows, and type/channel detail.
- **Card Analysis** — card-payment activity and top merchant labels by absolute spend.
- **Loan Analysis** — loan type/status portfolio, principal, outstanding balance snapshot, rates and payment fields.
- **Subscription Analysis** — subscription category/status and recurring amount summaries.
- **KPI Definitions** — calculation logic, source tables, relevant fields and limitations.

The final workbook contains eleven native charts and Excel tables. The account-balance-by-customer-segment chart is on the Executive Dashboard; its auditable source table is kept in the supporting section of Customer Analysis. It does not use native PivotTables because the project build environment cannot reliably author and validate Excel PivotTable caches.

## Power Query examples

Reusable M examples are in `excel/french_power_query/`. In Excel, use **Data → Get Data → From Database → From PostgreSQL Database**, enter `127.0.0.1:5433` and database `financial_analytics`, then select schema `french_banking`. Credentials should be entered through Excel's credential dialog and not placed in M code. The scripts show the connection, type conversion, null handling, renaming/aggregation, and independently aggregated customer activity pattern.

## Metric conventions and limitations

- EUR is the generated/source reporting currency.
- `current_balance` and `outstanding_balance` are snapshots, not revenue, profit, or margin.
- `transactions.amount` is a signed account flow, not bank revenue.
- Card-payment activity is spending flow. The French source has no fraud label, so no fraud rate is reported.
- Fee and rejection-fee events are retained. The generator documents that rejected postings may not change `balance_after_transaction`; they are not silently reclassified.
- The French data has no branches, employees, support tickets, or separate loan-payment table, so branch scorecards, support KPIs, and payment-history analysis are not included.
- Excel refresh through a live PostgreSQL connection was not automated or tested in this build. The reproducible extract-and-build workflow above was tested; Power Query M scripts were syntax-reviewed but not executed by Excel here.
