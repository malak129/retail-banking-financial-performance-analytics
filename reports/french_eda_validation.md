# French Python EDA validation

All five adapted notebooks were executed with the existing `.venv` against PostgreSQL `french_banking`.

| Notebook | Code cells | Outputs | Errors | Result |
|---|---:|---:|---:|---|
| 01_data_exploration.ipynb | 4 | 5 | 0 | PASS |
| 02_data_cleaning.ipynb | 4 | 3 | 0 | PASS |
| 03_financial_analysis.ipynb | 4 | 5 | 0 | PASS |
| 04_customer_analysis.ipynb | 4 | 4 | 0 | PASS |
| 05_loan_and_card_analysis.ipynb | 4 | 5 | 0 | PASS |

The notebooks use PostgreSQL aggregation for large facts and a 250,000-row Pandas chunk size in the data-quality scan. They preserve source data, fee events, and outliers. The analyses use only fields available in the French source.

Limitations: the French source has no branches, employees, support tickets, separate loan-payment table, or confirmed-fraud flag. EUR is the generated currency.
