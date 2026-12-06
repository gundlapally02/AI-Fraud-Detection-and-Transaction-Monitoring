-- SQLite schema for the educational transaction-monitoring project.
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id TEXT PRIMARY KEY,
    amount REAL NOT NULL CHECK (amount >= 0),
    hour INTEGER NOT NULL CHECK (hour BETWEEN 0 AND 23),
    merchant_category TEXT NOT NULL,
    country_mismatch INTEGER NOT NULL CHECK (country_mismatch IN (0, 1)),
    failed_attempts INTEGER NOT NULL CHECK (failed_attempts >= 0),
    account_age_days INTEGER NOT NULL CHECK (account_age_days >= 0),
    txn_velocity_1h INTEGER NOT NULL CHECK (txn_velocity_1h >= 0),
    is_new_device INTEGER NOT NULL CHECK (is_new_device IN (0, 1)),
    is_fraud INTEGER CHECK (is_fraud IN (0, 1)),
    risk_score REAL CHECK (risk_score BETWEEN 0 AND 1),
    risk_band TEXT CHECK (risk_band IN ('low', 'medium', 'high'))
);

CREATE INDEX IF NOT EXISTS idx_transactions_risk_band
    ON transactions(risk_band);
CREATE INDEX IF NOT EXISTS idx_transactions_amount
    ON transactions(amount);
CREATE INDEX IF NOT EXISTS idx_transactions_category
    ON transactions(merchant_category);
