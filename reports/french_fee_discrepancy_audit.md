# French fee-count discrepancy audit

## Reconciled result

The two figures measure different things. They are not competing totals:

| Definition | Source CSV / independent check | PostgreSQL | Result |
|---|---:|---:|---|
| All fee/rejection-fee event rows (`transaction_type IN ('fee','rejection_fee')`) | 251,105 | 251,105 | Reconciled |
| Exact `fee` rows | 251,105 | 251,105 | Reconciled |
| Exact `rejection_fee` rows | 0 | 0 | Reconciled |
| Fee rows whose balance snapshot is unchanged from the previous emitted account snapshot | 144,303 | Same loaded source rows; event count reconciles | Reconciled |

The earlier 144,303 figure is therefore the count of unchanged fee/rejected-posting snapshots, not the total number of fee events. The Excel extraction uses the broader event definition and is correct at 251,105. The current generator output does not contain a separate `rejection_fee` transaction type; the generator emits `fee` rows for both accepted and declined fee-posting paths.

## Why the distinction matters

For fee rows, the source generator can emit a negative fee signal even when the safe-posting function declines the balance mutation at the overdraft boundary. Those rows have an unchanged `balance_after_transaction`. The CSV contains no explicit `posted` flag, so the unchanged-snapshot classification is reproducible only by scanning the source in its emitted account order and comparing the previous snapshot.

The 251,105 metric is appropriate for a fee-event KPI. The 144,303 metric is appropriate for the documented rejected/unchanged-posting limitation. Neither metric is bank revenue or profit, and neither should be added to balance movement without a posted-status field.

## Independent evidence

`scripts/audit_french_fee_discrepancy.py` independently streamed the source CSV and queried PostgreSQL. It found identical transaction-type counts in both systems. `reports/french_fee_discrepancy_audit.json` contains the exact counts and definitions.

The existing database-validation JSON contains a nearby 144,235 value from a different balance-comparison implementation. That implementation is not used as the authoritative discrepancy result because it applies a different reconciliation path. The source-emission-order scan is the reproducible definition used here and matches the earlier 144,303 audit.
