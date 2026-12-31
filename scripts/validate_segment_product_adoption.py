"""Independently validate the French customer-segment product scorecard.

The script reads source CSVs without changing them. Product facts are reduced to
customer grain independently, and transactions are processed in chunks.
"""
from __future__ import annotations

from pathlib import Path
import argparse
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPORT_ROOT = PROJECT_ROOT / "reports"
CHUNK_SIZE = 250_000


def grouped(path: Path, usecols: list[str], aggregations: dict) -> pd.DataFrame:
    frame = pd.read_csv(path, usecols=usecols)
    return frame.groupby("customer_id", as_index=False).agg(aggregations)


def transaction_summary(path: Path) -> pd.DataFrame:
    totals: dict[str, list[float]] = {}
    active_date_chunks: list[pd.DataFrame] = []
    for chunk in pd.read_csv(
        path,
        usecols=["customer_id", "transaction_id", "timestamp", "amount"],
        chunksize=CHUNK_SIZE,
    ):
        chunk["activity_date"] = chunk["timestamp"].astype(str).str[:10]
        active_date_chunks.append(chunk[["customer_id", "activity_date"]].drop_duplicates())
        summary = chunk.groupby("customer_id").agg(
            transaction_count=("transaction_id", "nunique"),
            absolute_transaction_flow=("amount", lambda values: values.abs().sum()),
        )
        for customer_id, row in summary.iterrows():
            if customer_id not in totals:
                totals[customer_id] = [0, 0.0]
            totals[customer_id][0] += int(row["transaction_count"])
            totals[customer_id][1] += float(row["absolute_transaction_flow"])
    active_dates = pd.concat(active_date_chunks, ignore_index=True).drop_duplicates()
    active_days = active_dates.groupby("customer_id").size()
    result = pd.DataFrame.from_dict(
        totals,
        orient="index",
        columns=["transaction_count", "absolute_transaction_flow"],
    )
    result.index.name = "customer_id"
    result = result.reset_index()
    result["active_days"] = result["customer_id"].map(active_days).fillna(0).astype(int)
    return result[["customer_id", "transaction_count", "active_days", "absolute_transaction_flow"]]


def count_rows(path: Path) -> int:
    """Count CSV data rows without retaining the file in memory."""
    return sum(len(chunk) for chunk in pd.read_csv(path, usecols=[0], chunksize=CHUNK_SIZE))


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate the French customer-segment product scorecard")
    parser.add_argument("--data-root", type=Path, required=True, help="directory containing the generated French CSV files")
    data_root = parser.parse_args().data_root
    customers = pd.read_csv(data_root / "customers.csv", usecols=["customer_id", "customer_segment"])
    accounts = grouped(
        data_root / "accounts.csv", ["customer_id", "account_id", "current_balance"],
        {"account_id": "nunique", "current_balance": "sum"},
    ).rename(columns={"account_id": "account_count", "current_balance": "balance_snapshot"})
    cards = grouped(data_root / "cards.csv", ["customer_id", "card_id"], {"card_id": "nunique"}).rename(columns={"card_id": "card_count"})
    loans = grouped(data_root / "loans.csv", ["customer_id", "loan_id"], {"loan_id": "nunique"}).rename(columns={"loan_id": "loan_count"})
    subscriptions = grouped(
        data_root / "subscriptions.csv", ["customer_id", "subscription_id"], {"subscription_id": "nunique"}
    ).rename(columns={"subscription_id": "subscription_count"})
    transactions = transaction_summary(data_root / "transactions.csv")

    expected_rows = {"customers": 2_000, "accounts": 6_023, "cards": 3_590, "loans": 814, "subscriptions": 13_661, "transactions": 4_715_077}
    actual_rows = {
        "customers": len(customers),
        "accounts": count_rows(data_root / "accounts.csv"),
        "cards": count_rows(data_root / "cards.csv"),
        "loans": count_rows(data_root / "loans.csv"),
        "subscriptions": count_rows(data_root / "subscriptions.csv"),
        "transactions": count_rows(data_root / "transactions.csv"),
    }
    if actual_rows != expected_rows:
        raise AssertionError(f"Source row counts differ: {actual_rows} != {expected_rows}")

    scorecard = customers.merge(accounts, on="customer_id", how="left").merge(cards, on="customer_id", how="left")
    scorecard = scorecard.merge(loans, on="customer_id", how="left").merge(subscriptions, on="customer_id", how="left").merge(transactions, on="customer_id", how="left")
    count_columns = ["account_count", "card_count", "loan_count", "subscription_count", "transaction_count", "active_days"]
    scorecard[count_columns] = scorecard[count_columns].fillna(0).astype(int)
    scorecard[["balance_snapshot", "absolute_transaction_flow"]] = scorecard[["balance_snapshot", "absolute_transaction_flow"]].fillna(0.0)
    for product in ("account", "card", "loan", "subscription"):
        scorecard[f"{product}_owned"] = scorecard[f"{product}_count"] > 0

    result = scorecard.groupby("customer_segment").agg(
        customers=("customer_id", "nunique"),
        account_customers=("account_owned", "sum"), card_customers=("card_owned", "sum"),
        loan_customers=("loan_owned", "sum"), subscription_customers=("subscription_owned", "sum"),
        total_accounts=("account_count", "sum"), balance_snapshot=("balance_snapshot", "sum"),
        average_balance_per_customer=("balance_snapshot", "mean"), average_transactions_per_customer=("transaction_count", "mean"),
        average_active_days_per_customer=("active_days", "mean"), average_absolute_transaction_flow_per_customer=("absolute_transaction_flow", "mean"),
    ).reset_index()
    for product in ("account", "card", "loan", "subscription"):
        result[f"{product}_ownership_pct"] = result[f"{product}_customers"] / result["customers"] * 100

    assert result["customers"].sum() == 2_000
    assert (result[["account_customers", "card_customers", "loan_customers", "subscription_customers"]].le(result["customers"], axis=0)).all().all()
    output = REPORT_ROOT / "french_segment_product_adoption.csv"
    result.to_csv(output, index=False, float_format="%.6f")
    print(f"PASS: source row counts verified: {actual_rows}")
    print(f"PASS: {len(result)} customer segments; {int(result['customers'].sum())} customers")
    print(f"PASS: scorecard written to {output}")


if __name__ == "__main__":
    main()
