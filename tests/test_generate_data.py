import unittest

from src.generate_data import generate_transactions


class GenerateTransactionsTests(unittest.TestCase):
    def test_generation_is_reproducible(self):
        first = generate_transactions(rows=100, seed=7)
        second = generate_transactions(rows=100, seed=7)
        self.assertTrue(first.equals(second))

    def test_expected_columns_and_row_count(self):
        df = generate_transactions(rows=25, seed=1)
        self.assertEqual(len(df), 25)
        self.assertEqual(
            list(df.columns),
            [
                "transaction_id", "amount", "hour", "merchant_category",
                "country_mismatch", "failed_attempts", "account_age_days",
                "txn_velocity_1h", "is_new_device", "is_fraud",
            ],
        )

    def test_values_stay_within_expected_ranges(self):
        df = generate_transactions(rows=500, seed=3)
        self.assertTrue((df["amount"] >= 0).all())
        self.assertTrue(df["hour"].between(0, 23).all())
        self.assertTrue(df["is_fraud"].isin([0, 1]).all())
        self.assertTrue(df["country_mismatch"].isin([0, 1]).all())
        self.assertEqual(df["transaction_id"].nunique(), len(df))


if __name__ == "__main__":
    unittest.main()
