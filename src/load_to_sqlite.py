"""Load raw or scored transaction CSV data into SQLite."""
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
    "risk_score", "risk_band",
]


def main() -> None:
    source = SCORED_CSV if SCORED_CSV.exists() else RAW_CSV
    if not source.exists():
        raise SystemExit("No CSV found. Run: python src/generate_data.py")

    df = pd.read_csv(source)
    missing = set(COLUMNS[:10]) - set(df.columns)
    if missing:
        raise ValueError(f"CSV is missing columns: {sorted(missing)}")

    for optional in ("risk_score", "risk_band"):
        if optional not in df.columns:
            df[optional] = None

    df = df[COLUMNS].where(pd.notna(df[COLUMNS]), None)
    records = [tuple(row) for row in df.itertuples(index=False, name=None)]

    DATABASE.parent.mkdir(exist_ok=True)
    with sqlite3.connect(DATABASE) as connection:
        connection.executescript(SCHEMA.read_text())
        connection.executemany(
            """INSERT OR REPLACE INTO transactions (
                transaction_id, amount, hour, merchant_category,
                country_mismatch, failed_attempts, account_age_days,
                txn_velocity_1h, is_new_device, is_fraud, risk_score, risk_band
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            records,
        )
        count = connection.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]

    print(f"Loaded {count:,} transactions into {DATABASE}")


if __name__ == "__main__":
    main()
