"""Generate a reproducible synthetic transaction dataset for learning.

The labels are generated from an illustrative rule-based process. They are not
ground truth from a bank and should not be interpreted as real-world fraud rates.
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUTPUT = DATA_DIR / "transactions.csv"


def generate_transactions(rows: int = 12000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    amount = np.round(rng.lognormal(mean=4.0, sigma=1.0, size=rows), 2)
    hour = rng.integers(0, 24, size=rows)
    categories = np.array(["grocery", "fuel", "travel", "electronics", "food", "online"])
    merchant_category = rng.choice(categories, size=rows, p=[.22, .12, .08, .12, .20, .26])
    country_mismatch = rng.binomial(1, .035, size=rows)
    failed_attempts = rng.poisson(.18, size=rows)
    account_age_days = rng.integers(1, 4000, size=rows)
    txn_velocity_1h = rng.poisson(1.2, size=rows)
    is_new_device = rng.binomial(1, .12, size=rows)

    # Illustrative synthetic risk mechanism; intentionally documented and simple.
    logit = (
        -5.0
        + 1.25 * country_mismatch
        + .48 * np.minimum(failed_attempts, 5)
        + .28 * np.minimum(txn_velocity_1h, 8)
        + .95 * is_new_device
        + .75 * (amount > 500)
        + .55 * ((hour <= 4) | (hour >= 23))
        + .45 * (account_age_days < 30)
        + .55 * np.isin(merchant_category, ["electronics", "online"])
    )
    probability = 1 / (1 + np.exp(-logit))
    is_fraud = rng.binomial(1, probability)

    return pd.DataFrame({
        "transaction_id": [f"TXN{i:07d}" for i in range(1, rows + 1)],
        "amount": amount,
        "hour": hour,
        "merchant_category": merchant_category,
        "country_mismatch": country_mismatch,
        "failed_attempts": failed_attempts,
        "account_age_days": account_age_days,
        "txn_velocity_1h": txn_velocity_1h,
        "is_new_device": is_new_device,
        "is_fraud": is_fraud,
    })


if __name__ == "__main__":
    DATA_DIR.mkdir(exist_ok=True)
    df = generate_transactions()
    df.to_csv(OUTPUT, index=False)
    print(f"Generated {len(df):,} synthetic transactions: {OUTPUT}")
    print(f"Synthetic positive-label rate: {df['is_fraud'].mean():.2%}")
