import unittest

from utils.performance import calculate_metrics


class CalculateMetricsTests(unittest.TestCase):
    def test_normal_values(self):
        result = calculate_metrics(2.4, 45, 1_800_000_000)
        self.assertEqual(
            result,
            {"response_time": 2.4, "generated_tokens": 45, "tokens_per_second": 25.0},
        )

    def test_zero_eval_duration_returns_none_speed(self):
        result = calculate_metrics(1.0, 45, 0)
        self.assertEqual(result["generated_tokens"], 45)
        self.assertIsNone(result["tokens_per_second"])

    def test_zero_tokens(self):
        result = calculate_metrics(1.0, 0, 1_000_000_000)
        self.assertEqual(result["generated_tokens"], 0)
        self.assertEqual(result["tokens_per_second"], 0.0)

    def test_missing_values_become_none(self):
        result = calculate_metrics(None, None, None)
        self.assertEqual(
            result,
            {"response_time": None, "generated_tokens": None, "tokens_per_second": None},
        )

    def test_negative_and_invalid_values_become_none(self):
        result = calculate_metrics(-1, "abc", -5)
        self.assertEqual(
            result,
            {"response_time": None, "generated_tokens": None, "tokens_per_second": None},
        )

    def test_nan_and_bool_are_rejected(self):
        result = calculate_metrics(float("nan"), True, 1_000_000_000)
        self.assertIsNone(result["response_time"])
        self.assertIsNone(result["generated_tokens"])
        self.assertIsNone(result["tokens_per_second"])

    def test_speed_is_rounded_to_two_decimals(self):
        result = calculate_metrics(1.0, 10, 3_000_000_000)
        self.assertEqual(result["tokens_per_second"], 3.33)


if __name__ == "__main__":
    unittest.main()