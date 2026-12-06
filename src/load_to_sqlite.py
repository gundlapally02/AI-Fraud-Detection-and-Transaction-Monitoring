"""Load generated or scored CSV transactions into a local SQLite database."""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "sql" / "schema.sql"
RAW_CSV = ROOT / "data" / "transactions.csv"
SCORED_CSV = ROOT / "reports" / "scored_transactions.csv"
DATABASE = ROOT / "reports" / "transactions.db"

COLUMNS = [
    "transaction_id", "amount", "hour", "merchant_category",
    "country_mismatch", "failed_attempts", "account_age_days",
    "txn_velocity_1h", "is_new_device", "is_fraud",
]


def main() -> None:
    source = SCORED_CSV if SCORED_CSV.exists() else RAW_CSV
    if not source.exists():
        raise SystemExit("No CSV found. Run data generation first.")

    df = pd.read_csv(source)
    missing = set(COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"CSV is missing columns: {sorted(missing)}")

    for optional in ("risk_score", "risk_band"):
        if optional not in df.columns:
            df[optional] = None

    DATABASE.parent.mkdir(exist_ok=True)
    with sqlite3.connect(DATABASE) as connection:
        connection.executescript(SCHEMA.read_text())
        df[COLUMNS + ["risk_score", "risk_band"]].to_sql(
            "transactions", connection, if_exists="replace", index=False
        )
        # Recreate the table constraints and indexes after the DataFrame import.
        # pandas replace creates a simple table, so rebuild with the declared schema.
        connection.execute("ALTER TABLE transactions RENAME TO transactions_import")
        connection.executescript(SCHEMA.read_text())
        connection.execute(
            """INSERT INTO transactions (
                transaction_id, amount, hour, merchant_category,
                country_mismatch, failed_attempts, account_age_days,
                txn_velocity_1h, is_new_device, is_fraud, risk_score, risk_band
            )
            SELECT transaction_id, amount, hour, merchant_category,
                   country_mismatch, failed_attempts, account_age_days,
                   txn_velocity_1h, is_new_device, is_fraud, risk_score, risk_band
            FROM transactions_import"""
        )
        connection.execute("DROP TABLE transactions_import")
        count = connection.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]

    print(f"Loaded {count:,} transactions into {DATABASE}")


if __name__ == "__main__":
    main()
