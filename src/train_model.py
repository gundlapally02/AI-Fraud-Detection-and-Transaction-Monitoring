"""Train and evaluate a baseline model on the generated synthetic data."""
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    average_precision_score,
    classification_report,
    confusion_matrix,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "transactions.csv"
MODEL_DIR = ROOT / "models"
REPORT_DIR = ROOT / "reports"

NUMERIC = [
    "amount", "hour", "country_mismatch", "failed_attempts",
    "account_age_days", "txn_velocity_1h", "is_new_device",
]
CATEGORICAL = ["merchant_category"]
FEATURES = NUMERIC + CATEGORICAL
TARGET = "is_fraud"


def main() -> None:
    if not DATA.exists():
        raise SystemExit("Dataset not found. Run: python src/generate_data.py")

    df = pd.read_csv(DATA)
    required = set(FEATURES + [TARGET])
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    if df[FEATURES + [TARGET]].isna().any().any():
        raise ValueError("Missing values detected; clean the data before training.")
    if not set(df[TARGET].unique()).issubset({0, 1}):
        raise ValueError("Target must contain only 0/1 labels.")

    X_train, X_test, y_train, y_test = train_test_split(
        df[FEATURES], df[TARGET], test_size=0.25, random_state=42,
        stratify=df[TARGET],
    )
    preprocessing = ColumnTransformer([
        ("categorical", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
        ("numeric", "passthrough", NUMERIC),
    ])
    pipeline = Pipeline([
        ("preprocessing", preprocessing),
        ("model", RandomForestClassifier(
            n_estimators=200, min_samples_leaf=3, class_weight="balanced",
            random_state=42, n_jobs=-1,
        )),
    ])
    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)
    probabilities = pipeline.predict_proba(X_test)[:, 1]
    metrics = {
        "dataset": "synthetic generated transactions",
        "rows": int(len(df)),
        "positive_label_rate": float(df[TARGET].mean()),
        "test_rows": int(len(y_test)),
        "roc_auc": float(roc_auc_score(y_test, probabilities)),
        "average_precision": float(average_precision_score(y_test, probabilities)),
        "confusion_matrix_labels_order": ["actual_0", "actual_1"],
        "confusion_matrix": confusion_matrix(y_test, predictions).tolist(),
        "classification_report": classification_report(
            y_test, predictions, output_dict=True, zero_division=0
        ),
        "note": "Synthetic educational data; metrics do not represent bank performance.",
    }

    MODEL_DIR.mkdir(exist_ok=True)
    REPORT_DIR.mkdir(exist_ok=True)
    joblib.dump({"pipeline": pipeline, "features": FEATURES}, MODEL_DIR / "fraud_model.joblib")
    (REPORT_DIR / "evaluation.json").write_text(json.dumps(metrics, indent=2))
    print(json.dumps({k: v for k, v in metrics.items() if k != "classification_report"}, indent=2))


if __name__ == "__main__":
    main()
