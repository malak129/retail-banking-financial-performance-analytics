# Python EDA Validation

All five planned notebooks were executed with the `financial-analytics` project kernel against PostgreSQL on `127.0.0.1:5433`.

| Notebook | Code cells | Outputs | Errors | Result |
|---|---:|---:|---:|---|
| `01_data_exploration.ipynb` | 4 | 3 | 0 | PASS |
| `02_data_cleaning.ipynb` | 5 | 4 | 0 | PASS |
| `03_financial_analysis.ipynb` | 5 | 5 | 0 | PASS |
| `04_customer_analysis.ipynb` | 4 | 4 | 0 | PASS |
| `05_loan_and_card_analysis.ipynb` | 5 | 6 | 0 | PASS |

## Data-handling controls

- PostgreSQL was the primary data source for notebook queries.
- Queries use aggregation or small samples; no notebook loads all 5.87 million rows into memory.
- The cleaning notebook performs validation checks only; it does not overwrite raw data, remove records, or cap outliers.
- Audited KPI comparisons are loaded from `reports/sql_kpi_validation.csv` and asserted in the financial notebook.
- No dashboards, cloud uploads, or publishing actions were performed.
