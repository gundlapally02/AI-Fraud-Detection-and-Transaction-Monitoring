-- Run these after loading data with src/load_to_sqlite.py.
-- 1. Transaction volume and value by merchant category.
SELECT merchant_category,
       COUNT(*) AS transaction_count,
       ROUND(SUM(amount), 2) AS total_amount,
       ROUND(AVG(amount), 2) AS average_amount
FROM transactions
GROUP BY merchant_category
ORDER BY total_amount DESC;

-- 2. High-risk review queue (requires scored_transactions.csv to be loaded).
SELECT transaction_id, amount, merchant_category, risk_score, risk_band
FROM transactions
WHERE risk_band = 'high'
ORDER BY risk_score DESC;

-- 3. Transactions with multiple failed attempts or a country mismatch.
SELECT transaction_id, amount, failed_attempts, country_mismatch
FROM transactions
WHERE failed_attempts >= 2 OR country_mismatch = 1
ORDER BY amount DESC;

-- 4. Risk-band distribution.
SELECT risk_band, COUNT(*) AS transaction_count,
       ROUND(AVG(risk_score), 3) AS average_risk_score
FROM transactions
WHERE risk_band IS NOT NULL
GROUP BY risk_band
ORDER BY transaction_count DESC;

-- 5. Labelled synthetic records by merchant category.
SELECT merchant_category, COUNT(*) AS transaction_count,
       SUM(is_fraud) AS positive_labels,
       ROUND(AVG(is_fraud) * 100, 2) AS positive_label_percent
FROM transactions
WHERE is_fraud IS NOT NULL
GROUP BY merchant_category
ORDER BY positive_label_percent DESC;
