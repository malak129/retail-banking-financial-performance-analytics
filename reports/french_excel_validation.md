# French Excel Dashboard Validation

## Result

The workbook was created at `excel/french_financial_analytics_dashboard.xlsx`.

## Workbook checks

| Check | Result |
|---|---|
| Sheets | Passed: 8 expected French sheets present |
| Native charts | Passed: 11 native charts present: the existing analysis charts plus the Executive Dashboard account-balance-by-segment chart; count and EUR flow remain in separate charts |
| Excel tables | Passed: 12 table XML parts present |
| Formula error scan | Passed: artifact-tool recalculation found no `#REF!`, `#DIV/0!`, `#VALUE!`, `#NAME?`, `#N/A`, `#NUM!`, `#NULL!`, `#SPILL!`, or `#CALC!` |
| Preview render | Passed: all 8 sheets were rendered and visually inspected during final validation; temporary preview files are excluded from the publication package |
| Source scope | Passed: extracts query `financial_analytics.french_banking`; no raw transactions export |
| French content scan | Passed: workbook content uses French tables, supported fields, and EUR formatting |
| Power Query live refresh | Not verified: Excel/Power Query was not automated in this environment |

## KPI reconciliation

Values below are independently produced by PostgreSQL aggregate queries in `scripts/extract_french_excel_data.py` and written into the workbook. The same values were used in the KPI Definitions sheet and Executive Dashboard.

| KPI | PostgreSQL value | Workbook value | Result |
|---|---:|---:|---|
| Customers | 2,000 | 2,000 | PASS |
| Accounts | 6,023 | 6,023 | PASS |
| Account balance snapshot (EUR) | 276,634,967.02511245 | 276,634,967.02511245 | PASS |
| Loans | 814 | 814 | PASS |
| Loan principal (EUR) | 116,705,305.54 | 116,705,305.54 | PASS |
| Loan outstanding snapshot (EUR) | 98,800,649.88 | 98,800,649.88 | PASS |
| Transactions | 4,715,077 | 4,715,077 | PASS |
| Signed transaction flow (EUR) | 27,064,953.02 | 27,064,953.02 | PASS |
| Cards | 3,590 | 3,590 | PASS |
| Card-payment transactions | 3,907,528 | 3,907,528 | PASS |
| Card-payment rate | 82.87% | 82.87% | PASS |
| Active customers | 2,000 | 2,000 | PASS |
| Fee/rejection-fee events | 251,105 | 251,105 | PASS |

The fee KPI counts event rows with `transaction_type IN ('fee','rejection_fee')`. The validated full French output contains 251,105 exact `fee` rows and zero `rejection_fee` rows. Separately, 144,303 fee rows have an unchanged balance snapshot after source-emission-order comparison; those are rejected/unchanged posting signals, not an alternative total. See `reports/french_fee_discrepancy_audit.md`.

## Validation notes

The source aggregates respect table grain. Customer activity first aggregates accounts, transactions, and cards by customer, then joins those compact facts to customers. The workbook therefore avoids multiplying balances or counts through one-to-many joins. Monetary cells are formatted in EUR, with red negative values where applicable.

The workbook was recalculated and rendered with the artifact-tool spreadsheet engine. Native Excel/Power Query refresh was not claimed because Excel COM refresh was not run. The workbook is designed for a reproducible refresh by rerunning the PostgreSQL extraction and builder scripts; the Power Query examples are supplied for manual Excel connection setup. The finalized segment-balance workbook was promoted to the canonical project path, re-opened from disk, and used to regenerate the README Excel screenshots: count fields use integer formats, monetary fields use EUR formats, and the 11 native charts have separate count or monetary series. Chart labels explicitly state that outgoing transaction values are negative.
