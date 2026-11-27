"""Tests for the AI cost calculator math module."""

import unittest

from costcalc import math as cost_math


class TestCloudMath(unittest.TestCase):
    def test_cost_per_token_from_per_million(self):
        self.assertAlmostEqual(cost_math.cloud_cost_per_token(1.0), 1e-6)
        self.assertAlmostEqual(cost_math.cloud_cost_per_token(0.75), 7.5e-7)
        self.assertAlmostEqual(cost_math.cloud_cost_per_token(0.0), 0.0)

    def test_cost_for_tokens_scales_linearly(self):
        self.assertAlmostEqual(cost_math.cloud_cost_for_tokens(1.0, 1_000_000), 1.0)
        self.assertAlmostEqual(cost_math.cloud_cost_for_tokens(2.0, 500_000), 1.0)
        self.assertAlmostEqual(cost_math.cloud_cost_for_tokens(1.0, 0), 0.0)

    def test_negative_price_raises(self):
        with self.assertRaises(ValueError):
            cost_math.cloud_cost_per_token(-1.0)


class TestLocalMath(unittest.TestCase):
    def test_hourly_cost_breakdown(self):
        per_hour = cost_math.local_hourly_cost(300.0, 4.0, 120.0, 0.15)
        expected_hardware = 300.0 / cost_math.HOURS_PER_YEAR / 4.0
        expected_electric = (120.0 / 1000.0) * 0.15
        self.assertAlmostEqual(per_hour, expected_hardware + expected_electric)

    def test_cost_per_token_known_values(self):
        # GPU $300, 4 years, 120 W, $0.15/kWh, 50 tokens/sec
        per_token = cost_math.local_cost_per_token(300.0, 4.0, 120.0, 0.15, 50.0)
        per_hour = (300.0 / cost_math.HOURS_PER_YEAR / 4.0) + (0.12 * 0.15)
        expected = per_hour / (50.0 * 3600.0)
        self.assertAlmostEqual(per_token, expected)
        self.assertAlmostEqual(per_token, 1.475646879756469e-7)

    def test_cost_for_tokens(self):
        total = cost_math.local_cost_for_tokens(300.0, 4.0, 120.0, 0.15,
                                                50.0, 1_000_000)
        expected = cost_math.local_cost_per_token(300.0, 4.0, 120.0, 0.15,
                                                  50.0) * 1_000_000
        self.assertAlmostEqual(total, expected)
        self.assertAlmostEqual(total, 0.1475646879756469)

    def test_zero_tokens_costs_nothing(self):
        self.assertAlmostEqual(cost_math.local_cost_for_tokens(300.0, 4.0,
                                                               120.0, 0.15,
                                                               50.0, 0), 0.0)

    def test_invalid_inputs_raise(self):
        with self.assertRaises(ValueError):
            cost_math.local_cost_per_token(300.0, 4.0, 120.0, 0.15, 0.0)
        with self.assertRaises(ValueError):
            cost_math.local_cost_per_token(300.0, 4.0, 120.0, 0.15, -5.0)
        with self.assertRaises(ValueError):
            cost_math.local_hourly_cost(300.0, 0.0, 120.0, 0.15)
        with self.assertRaises(ValueError):
            cost_math.local_hourly_cost(300.0, 4.0, -120.0, 0.15)
        with self.assertRaises(ValueError):
            cost_math.local_hourly_cost(300.0, 4.0, 120.0, -0.15)
        with self.assertRaises(ValueError):
            cost_math.local_hourly_cost(-300.0, 4.0, 120.0, 0.15)


class TestCompare(unittest.TestCase):
    def test_local_cheaper(self):
        result = cost_math.compare(300.0, 4.0, 120.0, 0.15, 50.0,
                                   1.0, 1_000_000)
        self.assertEqual(result["cheaper"], "local")
        self.assertEqual(result["per_token_cheaper"], "local")
        self.assertGreater(result["savings_usd"], 0)

    def test_cloud_cheaper(self):
        result = cost_math.compare(300.0, 4.0, 120.0, 0.15, 1.0,
                                   1.0, 1_000_000)
        self.assertEqual(result["cheaper"], "cloud")
        self.assertLess(result["savings_usd"], 0)

    def test_result_keys(self):
        result = cost_math.compare(300.0, 4.0, 120.0, 0.15, 50.0,
                                   1.0, 1_000_000)
        expected_keys = {
            "local_cost_per_token", "cloud_cost_per_token",
            "local_cost_usd", "cloud_cost_usd", "token_count",
            "savings_usd", "cheaper", "per_token_cheaper",
            "local_hourly_cost_usd",
        }
        self.assertEqual(set(result.keys()), expected_keys)
        self.assertEqual(result["token_count"], 1_000_000)


if __name__ == "__main__":
    unittest.main()
