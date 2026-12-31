# French PostgreSQL validation

Status: PASS for the French schema load and integrity checks.

## Source-to-database row counts

| Table | Source CSV | PostgreSQL | Result |
|---|---:|---:|---|
| customers | 2,000 | 2,000 | PASS |
| accounts | 6,023 | 6,023 | PASS |
| cards | 3,590 | 3,590 | PASS |
| subscriptions | 13,661 | 13,661 | PASS |
| loans | 814 | 814 | PASS |
| merchants | 148 | 148 | PASS |
| transactions | 4,715,077 | 4,715,077 | PASS |

## Integrity and structure

- Source duplicate IDs: 0 for every table.
- Database duplicate key groups: 0 for every table.
- Database null primary keys: 0 for every table.
- Tested foreign-key unmatched rows: 0 across all nine relationships.
- Currency values: `EUR` only.
- Transaction date range: `2023-12-28 00:05:56` to `2026-12-27 23:57:08`.
- Constraints: 7 primary-key, 9 foreign-key, 1 unique, and 21 check constraints.
- Indexes: 20 in `french_banking`.
- Financial columns use PostgreSQL `numeric` without a restrictive precision/scale, preserving source decimal values without silent rounding.

## Independent monetary comparisons

| Aggregate | Exact source/database value |
|---|---:|
| Account initial balance | 246992792.09 |
| Account current-balance snapshot | 276634967.02511247524466778 |
| Loan principal | 116705305.54 |
| Loan outstanding-balance snapshot | 98800649.88 |
| Loan monthly payments | 779116.21 |
| Subscription amount total | 485653.28 |
| Signed transaction flow | 27064953.02 |

## Fee behavior

The database contains 251,105 `fee` transactions. The generated fee/rejection behavior is preserved; fee rows that have an unchanged `balance_after_transaction` remain unchanged. They are not reclassified as balance movements, revenue, or profit.

Full machine-readable output: `reports/french_database_validation.json`.

The read-only `sql/french_banking/01_initial_validation.sql` script was also executed successfully against the new schema.
