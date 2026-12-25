import unittest

from run_epsilon_sweep import run_epsilon_sweep


class EpsilonSweepTests(unittest.TestCase):
    def test_epsilon_sweep_reports_utility_tradeoff(self):
        result = run_epsilon_sweep(
            participants=100, true_support=30, seeds=range(4),
            epsilons=(0.5, 1.0, 2.0),
        )
        self.assertEqual(len(result["summary"]), 3)
        self.assertEqual(len(result["per_seed"]), 12)
        self.assertGreater(
            result["summary"]["0.5"]["raw_estimator_rmse"],
            result["summary"]["2.0"]["raw_estimator_rmse"],
        )

    def test_sweep_is_reproducible(self):
        a = run_epsilon_sweep(participants=50, true_support=15, seeds=range(3), epsilons=(1.0, 2.0))
        b = run_epsilon_sweep(participants=50, true_support=15, seeds=range(3), epsilons=(1.0, 2.0))
        self.assertEqual(a, b)

    def test_invalid_inputs_are_rejected(self):
        with self.assertRaises(ValueError):
            run_epsilon_sweep(participants=1)
        with self.assertRaises(ValueError):
            run_epsilon_sweep(participants=10, true_support=11)
        with self.assertRaises(ValueError):
            run_epsilon_sweep(epsilons=(0.0,))


if __name__ == "__main__":
    unittest.main()
