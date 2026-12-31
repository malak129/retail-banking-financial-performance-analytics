# French synthetic banking financial-logic audit

Status: completed on the isolated 500-customer, three-year French benchmark output.

## Evidence and reproducibility

Source code inspected:

- `bank_gen/transactions.py`, including `_safe_post`, `_emit_rent`, `_emit_subscriptions`, `_emit_loans`, and `_emit_daily_spend`.
- `bank_gen/main.py` transaction streaming and final account snapshot writing.
- `bank_gen/config.py` default date window.
- Locale and generator tests; all 43 repository tests passed before this audit.

The extended audit is reproducible with:

```powershell
& .\.venv\Scripts\python.exe scripts\audit_french_financial_logic.py `
  --input <local benchmark output directory>
```

The script streams `transactions.csv` and reports JSON results without changing the input files.

## Results

| Check | Result |
|---|---:|
| Transaction rows | 1,148,306 |
| Duplicate transaction IDs | 0 |
| Invalid timestamps | 0 |
| Transaction currency values | EUR only (1,148,306) |
| Invalid French IBANs | 0 / 1,513 |
| Account→customer mismatches | 0 |
| Card account/customer mismatches | 0 |
| Subscription customer/account mismatches | 0 |
| Loan customer/account mismatches | 0 |
| Transaction account/customer mismatches | 0 |
| Non-fee balance mismatches beyond one-cent rounding | 0 |
| Account current balance vs last emitted snapshot mismatches beyond rounding | 0 / 905 accounts with transactions |

Observed transaction types and signs were coherent with the source logic: card payments, ATM withdrawals, direct debits, and fees were negative; SEPA credit transfers were positive; internal transfers had equal negative and positive populations (10,000 each). No zero-valued transactions were observed.

The audit also found 253,750 one-cent rounding drifts when subtracting two already-rounded balance snapshots. These are expected precision artefacts, not evidence that the underlying generator failed to apply a non-fee posting. The source keeps account state at higher precision while transaction snapshots are rounded to two decimals.

## Fee/rejection-fee behavior

`_safe_post` normally mutates the account balance. It refuses a negative posting when the result would fall below `-1.3 * authorised overdraft`. Rejection and overdraft branches still emit a `transaction_type=fee` row after calling `_safe_post`, even when that call returns `posted=False`; in that situation the emitted negative fee amount is accompanied by an unchanged `balance_after_transaction`.

The benchmark contained 64,478 fee rows, of which 37,109 had no balance change in the emitted account sequence. The prior shortened sample contained 2,335 such rows. This is an intentional code-path behavior in the generator, but the output has no explicit `posted` flag, so the CSV alone cannot distinguish a posted fee from an informational/attempted fee. It is a generator semantic limitation rather than a reason to rewrite records.

Safe analytical treatment:

1. Use `balance_after_transaction` snapshots for balance reporting.
2. Reconcile balance movement using non-fee rows in generator/emission order, not timestamp sort order.
3. Keep fee rows as a separate fee/rejection event metric.
4. Do not sum all negative transaction amounts and call the result a balance movement unless fee posting status is separately established.
5. Do not treat fee rows as confirmed revenue or income.

## Relationship and merchant findings

All tested customer/account/card/subscription/loan/transaction foreign-key-like links passed. ATM rows use the synthetic ATM merchant label rather than a row in the merchant catalogue, so 39,880 ATM catalogue-name mismatches are expected by the source design. Fourteen online card rows have a merchant-name mismatch, consistent with the source's label-noise mechanism; the transaction record still carries its own category/MCC fields. These are not referential-integrity failures because `transactions.csv` has no `merchant_id` foreign key.

Nullable/blank values were observed where the schema permits them: `subscriptions.end_date` is blank for 2,848 rows, `transactions.counterparty_iban` is blank for 1,128,306 rows, and `transactions.city` is blank for 516,652 rows. These are not automatically errors: counterparty IBAN is not applicable to card/ATM rows, city is blank for online/non-location events, and an open-ended subscription has no end date. No invalid dates were found.

## Conclusion

The benchmark passes structural, currency, relationship, duplicate, timestamp, sign, and non-fee balance checks. The fee-row semantics must remain documented and must be respected in downstream KPIs.
