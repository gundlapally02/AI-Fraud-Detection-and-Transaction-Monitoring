# AI Fraud Detection and Transaction Monitoring

An educational financial-risk analytics project that demonstrates how transaction data can be generated, validated, analysed with SQL, scored with a machine-learning baseline, and prioritised for human review through a Streamlit dashboard.

> **Project status:** Learning implementation using synthetic data only. The local workflow and automated data-generation tests have been run. Dashboard setup instructions are below; run it locally to verify the interactive interface.

## What it demonstrates

- Reproducible synthetic transaction generation and validation
- SQL schema design, indexes, aggregation, and review-queue queries
- A scikit-learn Random Forest baseline with a train/test split
- ROC-AUC, average precision, confusion matrix, and classification report
- Transaction risk scores, risk bands, and readable review indicators
- SQLite loading for transaction monitoring analysis
- Streamlit dashboard with filters, summary metrics, charts, transaction inspection, and CSV export

## Technology

Python, pandas, NumPy, scikit-learn, joblib, SQLite, SQL, and Streamlit.

## Repository structure

```text
.
├── app.py                    # Streamlit dashboard
├── data/                     # generated synthetic CSV (ignored by Git)
├── models/                   # trained model (ignored by Git)
├── reports/                  # metrics, scored CSV, SQLite DB (ignored by Git)
├── sql/
│   ├── schema.sql
│   └── risk_monitoring_queries.sql
├── src/
│   ├── generate_data.py
│   ├── train_model.py
│   ├── score_transactions.py
│   └── load_to_sqlite.py
├── tests/
├── .gitignore
└── requirements.txt
```

## Setup (macOS / Linux)

```bash
git clone https://github.com/gundlapally02/AI-Fraud-Detection-and-Transaction-Monitoring.git
cd AI-Fraud-Detection-and-Transaction-Monitoring
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run the data and model workflow

Run these commands from the repository root, in order:

```bash
python src/generate_data.py
python src/train_model.py
python src/score_transactions.py
python src/load_to_sqlite.py
```

Generated outputs:
- `data/transactions.csv` — synthetic labelled transactions
- `models/fraud_model.joblib` — trained pipeline
- `reports/evaluation.json` — evaluation metrics
- `reports/scored_transactions.csv` — model scores and review indicators
- `reports/transactions.db` — SQLite database

## Launch the Streamlit dashboard

After completing the workflow above:

```bash
streamlit run app.py
```

Streamlit will print a local URL (normally `http://localhost:8501`). Open it in your browser. The dashboard supports:
- Filtering by risk band, merchant category, and transaction amount
- Viewing transaction counts and average transaction amount
- Comparing risk-band counts and transaction values by category
- Reviewing medium/high-risk transactions
- Inspecting an individual transaction and its review indicators
- Downloading the filtered transactions as CSV

The dashboard reads from `reports/transactions.db` first, then falls back to the scored CSV or raw CSV if available. If you change or regenerate the underlying data while the dashboard is open, use Streamlit's rerun/refresh control to reload it.

## Run tests

```bash
python -m unittest discover -s tests -v
```

## SQL practice

Open `reports/transactions.db` with a SQLite client, or use Python's built-in `sqlite3` module. The example queries in `sql/risk_monitoring_queries.sql` cover transaction volume and value by merchant category, high-risk review queues, failed attempts, country mismatch, risk-band distribution, and synthetic positive-label rates.

## Interpreting risk scores

The model outputs a probability-like score between 0 and 1. The scoring script groups scores into illustrative low, medium, and high bands using fixed thresholds. Review indicators are simple visible rules that help explain why a record may deserve attention.

A high score is **not proof of fraud**. It is only a prioritisation signal for human investigation.

## Important limitations

- All generated transactions and labels are synthetic. Labels are created by an illustrative rule-based mechanism, so model performance primarily reflects that artificial mechanism.
- The data does not represent real banking customers, actual fraud patterns, or any financial institution.
- The risk thresholds and review indicators are demonstration choices, not validated operational controls.
- A production system would need appropriately licensed and governed data, temporal validation, leakage checks, calibration, fairness and privacy review, monitoring, access controls, and human oversight.
- Do not upload bank statements, card details, personal data, or confidential customer information.

## Learning and attribution

This repository is an independent educational implementation. It is not a wholesale copy of another developer's source code. External datasets, libraries, or ideas should be credited and their licences checked before use.
