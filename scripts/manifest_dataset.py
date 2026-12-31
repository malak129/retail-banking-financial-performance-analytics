"""Create an exact, read-only manifest for the generated source dataset."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path


KEYS = {"customers": "customer_id", "accounts": "account_id", "cards": "card_id", "subscriptions": "subscription_id", "loans": "loan_id", "merchants": "merchant_id", "transactions": "transaction_id"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    args = ap.parse_args()
    manifest = {"input": str(args.input), "files": {}}
    for name, key in KEYS.items():
        path = args.input / f"{name}.csv"
        count = 0
        seen: set[str] = set()
        duplicate_count = 0
        with path.open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            headers = reader.fieldnames or []
            for row in reader:
                count += 1
                value = row.get(key, "")
                if value in seen:
                    duplicate_count += 1
                seen.add(value)
        manifest["files"][path.name] = {"bytes": path.stat().st_size, "sha256": sha256(path), "rows": count, "columns": len(headers), "headers": headers, "duplicate_primary_key_values": duplicate_count}
    for filename in ("generation_report.json", "categories.json"):
        path = args.input / filename
        # The generator currently writes categories.json at its working
        # directory, while generation_report.json is inside the output dir.
        if not path.exists() and filename == "categories.json":
            path = args.input.parent / filename
        json.loads(path.read_text(encoding="utf-8"))
        manifest["files"][filename] = {"bytes": path.stat().st_size, "sha256": sha256(path), "json_parse": "pass"}
    manifest["total_bytes"] = sum(v["bytes"] for v in manifest["files"].values())
    args.output.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(manifest, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
