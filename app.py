"""Streamlit dashboard for synthetic transaction-risk monitoring.

Run from the repository root with: streamlit run app.py
"""
from pathlib import Path
import sqlite3
import subprocess
import sys

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "reports" / "transactions.db"
SCORED_PATH = ROOT / "reports" / "scored_transactions.csv"
RAW_PATH = ROOT / "data" / "transactions.csv"

st.set_page_config(page_title="Transaction Risk Monitor", page_icon="🔎", layout="wide")


def ensure_demo_data() -> None:
    """Create the synthetic dataset and scored SQLite database on first cloud launch."""
    if DB_PATH.exists() or SCORED_PATH.exists() or RAW_PATH.exists():
        return

    commands = [
        [sys.executable, str(ROOT / "src" / "generate_data.py")],
        [sys.executable, str(ROOT / "src" / "train_model.py")],
        [sys.executable, str(ROOT / "src" / "score_transactions.py")],
        [sys.executable, str(ROOT / "src" / "load_to_sqlite.py")],
    ]
    for command in commands:
        subprocess.run(command, cwd=ROOT, check=True)


@st.cache_data
def load_data() -> pd.DataFrame:
    """Load scored data from SQLite first, then CSV as a fallback."""
    if DB_PATH.exists():
        with sqlite3.connect(DB_PATH) as conn:
            frame = pd.read_sql_query("SELECT * FROM transactions", conn)
        if "review_indicators" not in frame.columns and SCORED_PATH.exists():
            scored = pd.read_csv(SCORED_PATH)
            if "review_indicators" in scored.columns:
                frame = frame.merge(
                    scored[["transaction_id", "review_indicators"]],
                    on="transaction_id",
                    how="left",
                )
        return frame
    if SCORED_PATH.exists():
        return pd.read_csv(SCORED_PATH)
    if RAW_PATH.exists():
        return pd.read_csv(RAW_PATH)
    return pd.DataFrame()


st.title("AI Fraud Detection & Transaction Risk Monitor")
st.caption("Educational dashboard using synthetic transaction data. Risk scores are review signals, not proof of fraud.")

with st.sidebar:
    st.header("Filters")

try:
    if not DB_PATH.exists() and not SCORED_PATH.exists() and not RAW_PATH.exists():
        with st.spinner("Creating the synthetic demo dataset and training the baseline model..."):
            ensure_demo_data()
except subprocess.CalledProcessError as error:
    st.error(f"Could not prepare demo data. A setup command failed: {error}")
    st.stop()

df = load_data()
if df.empty:
    st.error("No transaction data is available. Check the app logs for setup details.")
    st.stop()

required = {"transaction_id", "amount"}
missing = required - set(df.columns)
if missing:
    st.error(f"Dataset is missing required columns: {', '.join(sorted(missing))}")
    st.stop()

if "risk_band" not in df.columns:
    df["risk_band"] = "unscored"
if "risk_score" not in df.columns:
    df["risk_score"] = pd.NA
if "review_indicators" not in df.columns:
    df["review_indicators"] = "Not available — score transactions to generate review indicators"
if "merchant_category" not in df.columns:
    df["merchant_category"] = "unknown"

df["risk_band"] = df["risk_band"].fillna("unscored").astype(str).str.lower()
df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0)
df["risk_score"] = pd.to_numeric(df["risk_score"], errors="coerce")

bands = sorted(df["risk_band"].unique().tolist())
categories = sorted(df["merchant_category"].fillna("unknown").astype(str).unique().tolist())
with st.sidebar:
    selected_bands = st.multiselect("Risk band", bands, default=bands)
    selected_categories = st.multiselect("Merchant category", categories, default=categories)
    min_amount = float(df["amount"].min())
    max_amount = float(df["amount"].max())
    amount_range = st.slider(
        "Transaction amount",
        min_value=min_amount,
        max_value=max_amount if max_amount > min_amount else min_amount + 1.0,
        value=(min_amount, max_amount if max_amount > min_amount else min_amount + 1.0),
    )

filtered = df[
    df["risk_band"].isin(selected_bands)
    & df["merchant_category"].fillna("unknown").astype(str).isin(selected_categories)
    & df["amount"].between(amount_range[0], amount_range[1])
].copy()

total = len(filtered)
high_count = int((filtered["risk_band"] == "high").sum())
medium_count = int((filtered["risk_band"] == "medium").sum())
avg_amount = float(filtered["amount"].mean()) if total else 0.0

c1, c2, c3, c4 = st.columns(4)
c1.metric("Transactions in view", f"{total:,}")
c2.metric("High-risk transactions", f"{high_count:,}")
c3.metric("Medium-risk transactions", f"{medium_count:,}")
c4.metric("Average transaction amount", f"{avg_amount:,.2f}")

st.subheader("Risk overview")
left, right = st.columns(2)
with left:
    st.markdown("**Transactions by risk band**")
    risk_counts = filtered["risk_band"].value_counts().rename_axis("Risk band").to_frame("Transactions")
    st.bar_chart(risk_counts)
with right:
    st.markdown("**Transaction value by merchant category**")
    category_values = (
        filtered.groupby("merchant_category", dropna=False)["amount"]
        .sum()
        .sort_values(ascending=False)
    )
    st.bar_chart(category_values)

st.subheader("Transaction review queue")
if "risk_score" in filtered.columns and filtered["risk_score"].notna().any():
    review_queue = filtered[filtered["risk_band"].isin(["high", "medium"])].sort_values(
        "risk_score", ascending=False
    )
else:
    review_queue = filtered[filtered["risk_band"] == "high"]

display_columns = [
    col for col in [
        "transaction_id", "amount", "risk_score", "risk_band",
        "merchant_category", "hour", "country_mismatch",
        "failed_attempts", "is_new_device", "review_indicators",
    ] if col in review_queue.columns
]
st.dataframe(review_queue[display_columns], use_container_width=True, hide_index=True)

st.subheader("Inspect a transaction")
if not filtered.empty:
    transaction_ids = filtered["transaction_id"].astype(str).tolist()
    chosen_id = st.selectbox("Choose transaction ID", transaction_ids)
    selected = filtered[filtered["transaction_id"].astype(str) == chosen_id].iloc[0]
    a, b = st.columns(2)
    with a:
        st.write("**Transaction details**")
        st.json({key: (None if pd.isna(value) else value) for key, value in selected.to_dict().items()})
    with b:
        st.write("**Review guidance**")
        st.info(str(selected.get("review_indicators", "No review indicators available.")))
        score = selected.get("risk_score")
        if pd.notna(score):
            st.metric("Model risk score", f"{float(score):.1%}")
        st.caption("A reviewer should investigate supporting evidence before making a decision.")
else:
    st.info("No transactions match the selected filters.")

st.download_button(
    "Download filtered transactions as CSV",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name="filtered_transactions.csv",
    mime="text/csv",
    disabled=filtered.empty,
)
st.divider()
st.caption("Demo only • Synthetic data • Not a production fraud decision system")
