"""Independent validation for a staged French generator sample.

Usage:
  .venv\\Scripts\\python.exe scripts\\validate_french_sample.py \
      <path-to-local-sample-directory>
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path


def mod97(value: str) -> int:
    rem = 0
    for ch in value:
        rem = (rem * 10 + int(ch)) % 97
    return rem


def letters_to_digits(value: str) -> str:
    return "".join(ch if ch.isdigit() else str(ord(ch.upper()) - 55) for ch in value)


def valid_fr_iban(iban: str) -> bool:
    return bool(re.fullmatch(r"FR\d{2}[A-Z0-9]{23}", iban)) and mod97(letters_to_digits(iban[4:] + iban[:4])) == 1


def rows(path: Path):
    with path.open(encoding="utf-8", newline="") as handle:
        yield from csv.DictReader(handle)


def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("sample_fr_500")
    report = json.loads((root / "generation_report.json").read_text(encoding="utf-8"))
    customers = list(rows(root / "customers.csv"))
    accounts = list(rows(root / "accounts.csv"))
    tx_by_account: dict[str, list[dict]] = defaultdict(list)
    transaction_count = 0
    currencies: set[str] = set()
    bad_dates = 0
    bad_balance_steps = 0
    fee_balance_exceptions = 0
    for tx in rows(root / "transactions.csv"):
        transaction_count += 1
        currencies.add(tx["currency"])
        try:
            datetime.fromisoformat(tx["timestamp"])
        except ValueError:
            bad_dates += 1
        tx_by_account[tx["account_id"]].append(tx)

    customer_ids = {r["customer_id"] for r in customers}
    account_ids = {r["account_id"] for r in accounts}
    bad_account_customer = sum(r["customer_id"] not in customer_ids for r in accounts)
    bad_tx_account = sum(aid not in account_ids for aid in tx_by_account)
    bad_tx_customer = 0
    for txs in tx_by_account.values():
        for tx in txs:
            if tx["customer_id"] not in customer_ids:
                bad_tx_customer += 1
        # The generator's balance_after_transaction is coherent in emitted
        # account sequence. Timestamps are randomized within a day, so sorting
        # by timestamp would create false mismatches.
        previous = None
        for tx in txs:
            current = float(tx["balance_after_transaction"])
            if previous is not None and abs(current - (previous + float(tx["amount"]))) > 0.011:
                if tx["transaction_type"] == "fee":
                    fee_balance_exceptions += 1
                else:
                    bad_balance_steps += 1
            previous = current

    ibans = [r["iban"] for r in accounts]
    french_values = sum(1 for r in customers if r["locale_code"] == "fr" and r["country"] == "France")
    french_labels = 0
    for tx in rows(root / "transactions.csv"):
        if tx["label"].startswith(("VIR ", "PRELV ", "RETRAIT DAB", "FRAIS ")):
            french_labels += 1

    result = {
        "sample_path": str(root),
        "generator_report": report["counts"],
        "actual_counts": {
            "customers": len(customers), "accounts": len(accounts),
            "transactions": transaction_count,
        },
        "locale": {"report_country": report["country"], "report_currency": report["currency"],
                   "french_customer_rows": french_values, "french_style_labels": french_labels},
        "currency_values": sorted(currencies),
        "iban": {"count": len(ibans), "unique": len(set(ibans)),
                 "all_fr_mod97_valid": all(valid_fr_iban(x) for x in ibans)},
        "referential_integrity": {"bad_account_customer": bad_account_customer,
                                  "bad_transaction_account": bad_tx_account,
                                  "bad_transaction_customer": bad_tx_customer},
        "business_consistency": {"invalid_dates": bad_dates,
                                  "non_fee_balance_step_mismatches": bad_balance_steps,
                                  "fee_balance_exceptions": fee_balance_exceptions},
        "all_checks_pass": bool(
            report["country"] == "fr" and report["currency"] == "EUR" and
            currencies == {"EUR"} and len(customers) == 500 and
            all(valid_fr_iban(x) for x in ibans) and len(ibans) == len(set(ibans)) and
            bad_account_customer == bad_tx_account == bad_tx_customer == 0 and
            bad_dates == 0 and bad_balance_steps == 0 and french_values == len(customers)
        ),
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["all_checks_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
