# Executive Dashboard Targeted Validation

## Scope

The Executive Dashboard was checked after the targeted KPI and chart update. The workbook and build script remain the source of the displayed values; no PostgreSQL objects or source data were changed.

## Card count KPI

- Source field: `excel/french_data_exports/kpis.csv` → `card_count`.
- Source value: `3,590`.
- Independent project validation: `reports/french_database_validation.json` reports 3,590 source and database rows for `cards`; `reports/french_sql_results/01_initial_validation.tsv` also reports 3,590 cards.
- Workbook cell: merged `H10:I10` under **Card count**.
- Display format: whole-number count; no EUR symbol or decimal places.
- Result: **Passed — 3,590**.
- The adjacent **Loan outstanding** KPI remains correctly mapped to `loan_outstanding_snapshot` and displays €98,800,649.88.

## Account balance by customer segment

The new chart aggregates `customer_activity.balance_snapshot` by `customer_segment`, sorts descending, and preserves the existing source values:

| Segment | Balance snapshot (EUR) |
|---|---:|
| PRIVATE | €137,135,928.51 |
| STANDARD | €51,671,044.84 |
| PREMIUM | €41,881,113.48 |
| PRO_PREMIUM | €17,949,963.82 |
| SENIOR | €13,647,820.74 |
| PRO | €13,326,852.92 |
| JEUNE | €680,550.91 |
| FRAGILE | €341,691.81 |
| **Total** | **€276,634,967.03** |

The total reconciles to the Executive Dashboard balance-snapshot KPI. The chart is a horizontal bar chart with restrained blue styling and value labels.

## Workbook validation

- Eight worksheets remain present.
- Eleven native charts are present: the existing ten plus the requested segment-balance chart.
- Existing transaction-volume and signed-flow chart sources were preserved.
- No formula errors were detected by `scripts/validate_french_excel_dashboard.mjs`.
- The saved workbook was re-imported and inspected after generation.
- The Executive Dashboard PDF preview contains one landscape A4 page and was visually inspected.
- The new chart occupies the lower-right area beside the signed-flow chart without overlap.

## Files changed

- `excel/french_financial_analytics_dashboard.xlsx`
- `scripts/build_french_excel_dashboard.mjs`
- `reports/french_excel_executive_targeted_validation.md`

