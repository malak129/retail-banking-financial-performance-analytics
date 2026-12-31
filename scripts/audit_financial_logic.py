"""Independent, streaming audit of a generated French banking dataset.

This audit never writes to the input directory.  It intentionally evaluates
transaction balances in file/emission order: the generator randomises times
within a day, so sorting by timestamp is not a valid reconstruction of the
generator's posting sequence.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path


TABLES = ["customers", "accounts", "cards", "subscriptions", "loans", "merchants", "transactions"]
FR_IBAN = re.compile(r"^FR\d{2}[A-Z0-9]{23}$")


def rows(path: Path):
    with path.open(newline="", encoding="utf-8") as f:
        yield from csv.DictReader(f)


def ids(path: Path, field: str) -> set[str]:
    return {r[field] for r in rows(path)}


def iban_valid(value: str) -> bool:
    if not FR_IBAN.fullmatch(value):
        return False
    rearranged = value[4:] + value[:4]
    numeric = "".join(str(ord(ch) - 55) if ch.isalpha() else ch for ch in rearranged)
    return int(numeric) % 97 == 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, type=Path)
    ap.add_argument("--output", type=Path)
    args = ap.parse_args()
    p = args.input
    out: dict = {"input": str(p), "tables": {}, "relationships": {}, "transactions": {}, "conclusion": {}}

    data = {}
    for table in TABLES:
        path = p / f"{table}.csv"
        data[table] = list(rows(path)) if table != "transactions" else None
        if table != "transactions":
            fields = list(data[table][0]) if data[table] else []
            blanks = {f: sum(not r.get(f, "").strip() for r in data[table]) for f in fields}
            out["tables"][table] = {"rows": len(data[table]), "columns": len(fields), "blank_values": {k: v for k, v in blanks.items() if v}}

    customers = {r["customer_id"]: r for r in data["customers"]}
    accounts = {r["account_id"]: r for r in data["accounts"]}
    cards = data["cards"]
    subs = data["subscriptions"]
    loans = data["loans"]
    merchants = data["merchants"]
    merchant_names = {r["name"] for r in merchants}
    tx_types = Counter()
    sign_by_type = defaultdict(Counter)
    duplicate_tx = set()
    seen_tx = set()
    invalid_dates = []
    currencies = Counter()
    original_currencies = Counter()
    blanks = Counter()
    bad_account_customer = bad_transaction_links = bad_card_links = bad_sub_links = bad_loan_links = 0
    bad_merchant_refs = Counter()
    prev_balance: dict[str, float] = {}
    balance_mismatches = []
    balance_rounding_drift_count = 0
    fee_exceptions = []
    fee_exception_count = 0
    first_last_balance: dict[str, tuple[float, float]] = {}
    tx_count = 0
    amount_by_type = defaultdict(list)

    # Validate non-transaction relationships first.
    bad_account_iban = sum(not iban_valid(r["iban"]) for r in accounts.values())
    for r in accounts.values():
        if r["customer_id"] not in customers:
            bad_account_customer += 1
    for r in cards:
        if r["account_id"] not in accounts or accounts.get(r["account_id"], {}).get("customer_id") != r["customer_id"]:
            bad_card_links += 1
    for r in subs:
        if r["customer_id"] not in customers or r["account_id"] not in accounts or accounts.get(r["account_id"], {}).get("customer_id") != r["customer_id"]:
            bad_sub_links += 1
    for r in loans:
        if r["customer_id"] not in customers or r["account_id"] not in accounts or accounts.get(r["account_id"], {}).get("customer_id") != r["customer_id"]:
            bad_loan_links += 1

    with (p / "transactions.csv").open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        tx_fields = reader.fieldnames or []
        for r in reader:
            tx_count += 1
            tid = r["transaction_id"]
            if tid in seen_tx:
                duplicate_tx.add(tid)
            seen_tx.add(tid)
            for field in tx_fields:
                if not r.get(field, "").strip():
                    blanks[field] += 1
            try:
                datetime.fromisoformat(r["timestamp"])
            except (TypeError, ValueError):
                invalid_dates.append({"transaction_id": tid, "value": r["timestamp"]})
            if r["account_id"] not in accounts or accounts.get(r["account_id"], {}).get("customer_id") != r["customer_id"]:
                bad_transaction_links += 1
            tx_types[r["transaction_type"]] += 1
            amount = float(r["amount"])
            amount_by_type[r["transaction_type"]].append(amount)
            sign_by_type[r["transaction_type"]]["negative" if amount < 0 else "positive" if amount > 0 else "zero"] += 1
            currencies[r["currency"]] += 1
            original_currencies[r["original_currency"]] += 1
            if r["transaction_type"] in {"card_payment", "card_payment_online", "card_payment_contactless", "atm_withdrawal"} and r["merchant_name"] not in merchant_names:
                bad_merchant_refs[r["transaction_type"]] += 1
            try:
                bal = float(r["balance_after_transaction"])
            except ValueError:
                bal = None
            if bal is not None:
                old = prev_balance.get(r["account_id"])
                if old is not None:
                    delta = round(bal - old, 2)
                    if r["transaction_type"] == "fee":
                        if delta != round(amount, 2):
                            fee_exception_count += 1
                            if len(fee_exceptions) < 10:
                                fee_exceptions.append({"transaction_id": tid, "amount": amount, "previous_balance": old, "balance_after": bal, "delta": delta})
                    elif delta != round(amount, 2):
                        if abs(delta - round(amount, 2)) <= 0.011:
                            balance_rounding_drift_count += 1
                        elif len(balance_mismatches) < 10:
                            balance_mismatches.append({"transaction_id": tid, "amount": amount, "previous_balance": old, "balance_after": bal, "delta": delta, "type": r["transaction_type"]})
                if r["account_id"] not in first_last_balance:
                    first_last_balance[r["account_id"]] = (bal, bal)
                else:
                    first_last_balance[r["account_id"]] = (first_last_balance[r["account_id"]][0], bal)
                prev_balance[r["account_id"]] = bal

    out["relationships"] = {
        "account_customer_unmatched": bad_account_customer,
        "card_account_customer_mismatches": bad_card_links,
        "subscription_customer_account_mismatches": bad_sub_links,
        "loan_customer_account_mismatches": bad_loan_links,
        "transaction_customer_account_mismatches_including_account_fk": bad_transaction_links,
        "merchant_reference_mismatches_for_card_or_atm": dict(bad_merchant_refs),
        "account_iban_invalid": bad_account_iban,
    }
    out["transactions"] = {
        "rows": tx_count,
        "duplicate_transaction_ids": len(duplicate_tx),
        "invalid_timestamps": len(invalid_dates),
        "currency_values": dict(currencies),
        "original_currency_values": dict(original_currencies),
        "blank_values": dict(blanks),
        "types": dict(tx_types),
        "signs_by_type": {k: dict(v) for k, v in sign_by_type.items()},
        "amount_ranges_by_type": {k: {"min": round(min(v), 2), "max": round(max(v), 2)} for k, v in amount_by_type.items()},
        "non_fee_balance_mismatches_in_emission_order": balance_mismatches,
        "non_fee_one_cent_rounding_drifts": balance_rounding_drift_count,
        "fee_balance_exceptions_count": fee_exception_count,
        "fee_balance_exception_examples": fee_exceptions,
    }
    out["balance_reconciliation"] = {
        "accounts_with_transactions": len(first_last_balance),
        "account_current_balance_comparison_not_performed": False,
        "account_current_balance_mismatches_beyond_rounding": [
            {"account_id": aid, "current_balance": float(accounts[aid]["current_balance"]), "last_transaction_snapshot": last}
            for aid, (_, last) in first_last_balance.items()
            if abs(float(accounts[aid]["current_balance"]) - last) > 0.011
        ],
        "note": "The final account snapshot is compared with the last emitted transaction snapshot for accounts that have transactions. Timestamp sorting is not used because timestamps are randomised within a day."
    }
    hard_failures = {
        "invalid_iban": bad_account_iban,
        "relationship_mismatches": bad_account_customer + bad_transaction_links + bad_card_links + bad_sub_links + bad_loan_links,
        "duplicate_transaction_ids": len(duplicate_tx),
        "invalid_timestamps": len(invalid_dates),
        "non_fee_balance_mismatches": len(balance_mismatches),
        "currency_not_eur": sum(v for k, v in currencies.items() if k != "EUR"),
    }
    out["conclusion"] = {"hard_failure_counts": hard_failures, "all_hard_checks_pass": all(v == 0 for v in hard_failures.values()), "invalid_timestamp_examples": invalid_dates[:5]}
    text = json.dumps(out, indent=2, ensure_ascii=False)
    if args.output:
        args.output.write_text(text, encoding="utf-8")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
