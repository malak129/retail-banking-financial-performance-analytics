"""Execute read-only retail banking SQL analysis scripts against the analytics schema."""
from __future__ import annotations

import csv
import os
from pathlib import Path
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[1]


def load_env():
    for line in (ROOT / ".env").read_text(encoding="utf-8-sig").splitlines():
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1); os.environ.setdefault(key, value)


def statements(sql: str):
    lines = "\n".join(x for x in sql.splitlines() if not x.strip().startswith("--"))
    return [x.strip() for x in lines.split(";") if x.strip()]


def main():
    load_env(); out = ROOT / "reports" / "sql_results"; out.mkdir(exist_ok=True)
    engine = create_engine(os.environ["DATABASE_URL"], future=True)
    with engine.connect() as conn:
        for path in sorted((ROOT / "sql" / "banking_analytics").glob("*.sql")):
            target = out / f"{path.stem}.tsv"
            with target.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.writer(handle, delimiter="\t", lineterminator="\n"); n = 0
                for sql in statements(path.read_text(encoding="utf-8")):
                    result = conn.execute(text(sql))
                    if result.returns_rows:
                        n += 1; writer.writerow([f"-- statement {n}"]); writer.writerow(result.keys()); writer.writerows(result.fetchall())
            print(target)


if __name__ == "__main__": main()
