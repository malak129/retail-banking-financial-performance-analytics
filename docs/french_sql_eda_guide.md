# French SQL and Python EDA guide

## Source and schema

All French analyses use PostgreSQL database `financial_analytics`, schema `french_banking`, and the existing `.env` connection on `127.0.0.1:5433`. EUR is the generated currency.

## Run SQL analysis

```powershell
& .\.venv\Scripts\python.exe scripts\run_french_sql.py
```

This executes the read-only scripts under `sql/french_banking/` and writes tab-delimited result files to `reports/french_sql_results/`.

The scripts respect table grain: customers, accounts, cards, subscriptions, loans, merchants, and transactions are separate grains. Customer scorecards aggregate accounts, transactions, and cards independently before joining. Transaction amounts are signed account flows, not revenue. Account current balances are snapshots, and loan principal/outstanding balances are portfolio measures, not profit or income.

## Run KPI reconciliation

```powershell
& .\.venv\Scripts\python.exe scripts\validate_french_kpis.py
```

The validator compares SQL results with independent Pandas calculations. Transactions are read in 250,000-row chunks, and no full transaction DataFrame is materialised.

## Execute notebooks

```powershell
foreach ($nb in Get-ChildItem notebooks -Filter '0*.ipynb' | Sort-Object Name) {
  & .\.venv\Scripts\jupyter.exe nbconvert --to notebook --execute --inplace `
    --ExecutePreprocessor.timeout=1800 $nb.FullName
}
```

The five adapted notebooks use PostgreSQL aggregation for large facts and only narrow chunked reads for validation. They do not modify raw CSVs or database data.

## Limitations

The French source has no branches, employees, support tickets, separate loan-payment fact table, or confirmed-fraud flag. Fee/rejection-fee rows are preserved and must be separated from confirmed balance movements. Synthetic data does not establish real-world causal, profitability, fraud, or revenue conclusions.
