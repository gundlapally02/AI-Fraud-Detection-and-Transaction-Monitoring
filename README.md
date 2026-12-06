# AI Fraud Detection and Transaction Monitoring

An educational financial-risk analytics project that demonstrates how transaction data can be generated, validated, analysed with SQL, scored with a machine-learning baseline, and prioritised for human review.

> **Project status:** Initial end-to-end learning implementation. It uses synthetic data only. Run the steps below on your machine to generate the dataset, train the model, create scores, and load the records into SQLite. Reported evaluation values are generated locally and are not pre-claimed here.

## What it demonstrates

- Transaction data generation and basic input validation
- SQL schema design, indexes, aggregation, and review-queue queries
- A scikit-learn Random Forest baseline with a train/test split
- ROC-AUC, average precision, confusion matrix, and classification report
- Transaction risk scores, risk bands, and readable review indicators
- SQLite loading for simple transaction monitoring analysis

## Technology

Python, pandas, NumPy, scikit-learn, joblib, SQLite, and SQL.

## Repository structure

```text
.
├── data/
│   └── README.md
├── reports/                 # generated outputs; ignored by Git
├── models/                  # generated model; ignored by Git
├── sql/
│   ├── schema.sql
│   └── risk_monitoring_queries.sql
├── src/
│   ├── generate_data.py
│   ├── train_model.py
│   ├── score_transactions.py
│   └── load_to_sqlite.py
├── tests/
│   └── test_generate_data.py
├── .gitignore
└── requirements.txt
```

## Setup (macOS / Linux)

Open Terminal and run:

```bash
git clone https://github.com/gundlapally02/AI-Fraud-Detection-and-Transaction-Monitoring.git
cd AI-Fraud-Detection-and-Transaction-Monitoring

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run the complete workflow

Run these commands from the repository root, in this order:

```bash
# 1. Create 12,000 reproducible synthetic transactions
python src/generate_data.py

# 2. Train the baseline model and save evaluation metrics
python src/train_model.py

# 3. Score transactions and add review indicators
python src/score_transactions.py

# 4. Load scored transactions into a local SQLite database
python src/load_to_sqlite.py
```

Generated outputs:
- `data/transactions.csv` — synthetic labelled transactions
- `models/fraud_model.joblib` — trained pipeline
- `reports/evaluation.json` — evaluation metrics
- `reports/scored_transactions.csv` — model scores and review indicators
- `reports/transactions.db` — SQLite database

These generated files are excluded from Git to keep the repository lightweight.

## Run tests

```bash
python -m unittest discover -s tests -v
```

## SQL practice

Open `reports/transactions.db` with a SQLite client, or use Python's built-in `sqlite3` module. The example queries in `sql/risk_monitoring_queries.sql` cover:
1. Transaction volume and value by merchant category
2. High-risk transactions for manual review
3. Failed-attempt and country-mismatch indicators
4. Risk-band distribution
5. Synthetic positive-label rate by category

## How the risk score should be interpreted

The model outputs a probability-like score between 0 and 1. The script groups scores into illustrative low, medium, and high bands using fixed thresholds. The review indicators are simple, visible rules (for example, multiple failed attempts or a new device) that help a reviewer understand why a record may deserve attention.

A high score is **not proof of fraud**. It is only a prioritisation signal for human investigation.

## Important limitations

- All generated transactions and labels are synthetic. Labels are created by an illustrative rule-based mechanism, so model performance primarily reflects that artificial mechanism.
- The data does not represent real banking customers, actual fraud patterns, or any financial institution.
- The risk thresholds and review indicators are demonstration choices, not validated operational controls.
- A production system would need appropriately licensed and governed data, temporal validation, leakage checks, calibration, fairness and privacy review, monitoring, access controls, and human oversight.
- Do not upload bank statements, card details, personal data, or confidential customer information.

## Learning and attribution

This repository is an independent educational implementation. It is not a wholesale copy of another developer's source code. External datasets, libraries, or ideas should be credited and their licences checked before use.
