import random
import unittest

from randomized_response import (
    estimate_true_count, privatize_support_reports, randomized_response,
    truthful_probability,
)


class RandomizedResponseTests(unittest.TestCase):
    def test_truthful_probability_matches_epsilon(self):
        self.assertAlmostEqual(truthful_probability(0.0), 0.5)
        self.assertAlmostEqual(truthful_probability(1.0), 1 / (1 + 2.718281828459045 ** -1))

    def test_randomized_response_is_deterministic_with_seeded_rng(self):
        a = [randomized_response(True, 1.0, rng=random.Random(42)) for _ in range(1)]
        rng1, rng2 = random.Random(7), random.Random(7)
        first = [randomized_response(value, 1.0, rng=rng1) for value in [True, False] * 20]
        second = [randomized_response(value, 1.0, rng=rng2) for value in [True, False] * 20]
        self.assertEqual(first, second)
        self.assertEqual(len(a), 1)

    def test_estimator_recovers_large_cohort_count_in_expectation(self):
        reports = [True] * 7000 + [False] * 3000
        result = privatize_support_reports(reports, 1.5, rng=random.Random(123))
        self.assertAlmostEqual(result["raw_unbiased_support_estimate"], 7000, delta=250)
        self.assertEqual(result["participant_count"], 10000)
        self.assertNotIn("raw_reports", result)
        self.assertIn("composition", result["composition_warning"])

    def test_zero_epsilon_cannot_identify_true_count(self):
        with self.assertRaises(ValueError):
            estimate_true_count([True, False], 0.0)
        with self.assertRaises(ValueError):
            privatize_support_reports([True, False], 0.0)

    def test_invalid_inputs_are_rejected(self):
        for epsilon in (-1, float("nan"), True):
            with self.subTest(epsilon=epsilon), self.assertRaises(ValueError):
                truthful_probability(epsilon)
        with self.assertRaises(ValueError):
            randomized_response(1, 1.0)
        with self.assertRaises(ValueError):
            privatize_support_reports([], 1.0)


if __name__ == "__main__":
    unittest.main()
