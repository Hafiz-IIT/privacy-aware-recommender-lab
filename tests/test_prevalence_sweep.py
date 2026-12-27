import unittest

from run_prevalence_sweep import run_prevalence_sweep


class PrevalenceSweepTests(unittest.TestCase):
    def test_sweep_varies_prevalence_and_reports_analytic_variance(self):
        result = run_prevalence_sweep(
            participants=1000, prevalences=(0.1, 0.5, 0.8),
            seeds=range(100), epsilons=(0.5, 1.0, 2.0),
        )
        self.assertEqual(set(result["summary_by_prevalence"]), {"0.1", "0.5", "0.8"})
        for prevalence_rows in result["summary_by_prevalence"].values():
            for row in prevalence_rows.values():
                self.assertGreater(row["analytic_raw_estimator_variance"], 0)
                self.assertGreaterEqual(row["empirical_raw_estimator_variance"], 0)
                self.assertGreater(row["empirical_to_analytic_variance_ratio"], 0)
                self.assertEqual(row["seeds"], 100)

    def test_empirical_variance_tracks_analytic_variance_at_moderate_epsilon(self):
        result = run_prevalence_sweep(
            participants=1000, prevalences=(0.1, 0.5, 0.8),
            seeds=range(100), epsilons=(1.0,),
        )
        for prevalence_rows in result["summary_by_prevalence"].values():
            ratio = prevalence_rows["1.0"]["empirical_to_analytic_variance_ratio"]
            self.assertGreater(ratio, 0.6)
            self.assertLess(ratio, 1.4)

    def test_clipping_bias_depends_on_prevalence(self):
        result = run_prevalence_sweep(
            participants=1000, prevalences=(0.1, 0.8),
            seeds=range(100), epsilons=(0.5,),
        )
        low_bias = result["summary_by_prevalence"]["0.1"]["0.5"]["clipped_estimator_bias"]
        high_bias = result["summary_by_prevalence"]["0.8"]["0.5"]["clipped_estimator_bias"]
        self.assertGreater(low_bias, 0)
        self.assertLess(high_bias, 0)

    def test_invalid_prevalence_is_rejected(self):
        with self.assertRaises(ValueError):
            run_prevalence_sweep(prevalences=(-0.1, 0.5))


if __name__ == "__main__":
    unittest.main()
