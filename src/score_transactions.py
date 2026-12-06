"""Score transactions and attach human-readable review indicators."""
from pathlib import Path

import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "models" / "fraud_model.joblib"
INPUT = ROOT / "data" / "transactions.csv"
OUTPUT = ROOT / "reports" / "scored_transactions.csv"


def explain(row: pd.Series) -> str:
    reasons = []
    if row["country_mismatch"] == 1:
        reasons.append("country mismatch")
    if row["failed_attempts"] >= 2:
        reasons.append("multiple failed attempts")
    if row["txn_velocity_1h"] >= 4:
        reasons.append("high one-hour transaction velocity")
    if row["is_new_device"] == 1:
        reasons.append("new device")
    if row["amount"] > 500:
        reasons.append("high transaction amount (synthetic threshold)")
    if row["account_age_days"] < 30:
        reasons.append("new account")
    if row["hour"] <= 4 or row["hour"] >= 23:
        reasons.append("unusual hour")
    return "; ".join(reasons) if reasons else "no configured review indicator"


def main() -> None:
    if not MODEL.exists():
        raise SystemExit("Model not found. Run: python src/train_model.py")
    if not INPUT.exists():
        raise SystemExit("Dataset not found. Run: python src/generate_data.py")

    artifact = joblib.load(MODEL)
    df = pd.read_csv(INPUT)
    features = artifact["features"]
    df["risk_score"] = artifact["pipeline"].predict_proba(df[features])[:, 1]
    df["risk_band"] = pd.cut(
        df["risk_score"], bins=[-0.001, .30, .70, 1.001],
        labels=["low", "medium", "high"],
    ).astype(str)
    df["review_indicators"] = df.apply(explain, axis=1)
    OUTPUT.parent.mkdir(exist_ok=True)
    df.to_csv(OUTPUT, index=False)
    print(f"Scored {len(df):,} rows: {OUTPUT}")
    print("Risk bands:")
    print(df["risk_band"].value_counts().to_string())


if __name__ == "__main__":
    main()
