# French sample validation report

Status: passed for the staged 500-customer sample.

## Run

Source: [synthetic-bank-dataset](https://github.com/mbazouz/synthetic-bank-dataset), French locale  
Command: `python -m bank_gen.main --country fr --customers 500 --start 2025-01-01 --end 2025-03-31 --output sample_fr_500 --seed 4242 --format csv`  
Seed: `4242`  
Window: `2025-01-01` through `2025-03-31`

## Generator output

| File/entity | Rows | File size |
|---|---:|---:|
| customers | 500 | 79,666 bytes |
| accounts | 1,513 | 211,354 bytes |
| cards | 933 | 117,198 bytes |
| subscriptions | 3,336 | 306,929 bytes |
| loans | 147 | 16,409 bytes |
| merchants | 148 | 9,251 bytes |
| transactions | 113,386 | 27,210,821 bytes |

The generator report states `country=fr`, `currency=EUR`, `locale_distribution.fr=1.0`, and zero foreign transactions.

## Independent checks

| Check | Result | Evidence |
|---|---|---|
| Generator tests | PASS | 43 tests passed in 23.47 seconds |
| French locale active | PASS | 500/500 customers have `locale_code=fr` and `country=France` |
| EUR consistency | PASS | Transaction currency set is exactly `{EUR}` |
| French labels | PASS | 12,679 labels use French-style `VIR`, `PRELV`, `RETRAIT DAB`, or `FRAIS` patterns |
| FR IBAN shape/checksum | PASS | 1,513 unique IBANs; all pass FR mod-97 validation |
| Account/customer integrity | PASS | 0 invalid account customer references |
| Transaction/account integrity | PASS | 0 invalid transaction account references |
| Transaction/customer integrity | PASS | 0 invalid transaction customer references |
| Date parsing | PASS | 0 invalid ISO timestamps |
| Non-fee balance transitions | PASS | 0 mismatches in emitted account sequence |
| Same-seed determinism | PASS | `customers.csv` and `accounts.csv` hashes match on repeated seed-4242 run |
| Synthetic-data statement | PASS as documented | Repository states all identities are synthetic; no real-person lookup was performed |

## Important observed limitation

The sample contains 2,335 fee rows whose `balance_after_transaction` does not change by the fee amount. Source inspection shows this occurs when `_safe_post` declines the fee at the overdraft boundary, while the caller still emits the fee signal. Normal non-fee emitted account transitions are coherent. Fee/rejection-fee rows should not be treated as cash-balance movements without an explicit posted-status field; this is documented rather than silently corrected.

## Full-window benchmark and extended audit

The independent full-window benchmark is documented in [reports/french_volume_benchmark.md](french_volume_benchmark.md). The extended relationship, sign, currency, duplicate-ID, null, date, and balance audit is in [reports/french_financial_logic_audit.md](french_financial_logic_audit.md) and is reproducible with `scripts/audit_french_financial_logic.py`. It was run on the 500-customer benchmark output, not on the production database.

The raw format does not contain email, phone, or street-address columns. The delivery converter can synthesize those fields for its contract format; those generated delivery fields must be validated separately if that format is selected.

## Licence and publication limitation

The source is licensed under PolyForm Noncommercial 1.0.0. Educational, research, personal, and other noncommercial portfolio use is permitted if `LICENSE`, `NOTICE`, and the required copyright notice are preserved. Commercial use or commercial redistribution is not permitted without a separate licence.

## Conclusion

The sample validates the generator's French locale, relationships, currency, identifiers, and financial logic on a reproducible small run.
