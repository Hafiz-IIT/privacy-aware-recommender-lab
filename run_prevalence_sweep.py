"""Prevalence sensitivity and analytic-variance check for binary randomized response."""
from __future__ import annotations

import json
import math
import random
from pathlib import Path
from statistics import mean, pstdev

from randomized_response import privatize_support_reports, truthful_probability


def run_prevalence_sweep(
    *,
    participants=1000,
    prevalences=(0.1, 0.3, 0.5, 0.8),
    seeds=range(100),
    epsilons=(0.1, 0.25, 0.5, 1.0, 2.0, 4.0),
):
    seed_list = list(seeds)
    if isinstance(participants, bool) or not isinstance(participants, int) or participants < 2:
        raise ValueError("participants must be an integer >= 2")
    if len(seed_list) < 2 or len(set(seed_list)) != len(seed_list):
        raise ValueError("at least two unique seeds are required")
    if any(isinstance(seed, bool) or not isinstance(seed, int) for seed in seed_list):
        raise ValueError("seeds must be integers")
    if not prevalences or any(
        isinstance(value, bool) or not isinstance(value, (int, float))
        or not math.isfinite(value) or not 0.0 <= value <= 1.0
        for value in prevalences
    ):
        raise ValueError("prevalences must be finite values in [0, 1]")
    if not epsilons or any(
        isinstance(value, bool) or not isinstance(value, (int, float))
        or not math.isfinite(value) or value <= 0
        for value in epsilons
    ):
        raise ValueError("epsilons must be finite positive values")

    output = {}
    per_seed = []
    for prevalence in prevalences:
        true_support = round(participants * float(prevalence))
        reports = [True] * true_support + [False] * (participants - true_support)
        summary = {}
        for epsilon in epsilons:
            p = truthful_probability(float(epsilon))
            analytic_variance = participants * p * (1.0 - p) / ((2.0 * p - 1.0) ** 2)
            raw_errors, clipped_errors = [], []
            for seed in seed_list:
                result = privatize_support_reports(
                    reports, float(epsilon), rng=random.Random(seed)
                )
                raw_error = result["raw_unbiased_support_estimate"] - true_support
                clipped_error = result["clipped_support_estimate"] - true_support
                raw_errors.append(raw_error)
                clipped_errors.append(clipped_error)
                per_seed.append({
                    "prevalence": float(prevalence),
                    "true_support": true_support,
                    "epsilon": float(epsilon),
                    "seed": seed,
                    "raw_error": raw_error,
                    "clipped_error": clipped_error,
                })
            empirical_variance = pstdev(raw_errors) ** 2
            summary[str(epsilon)] = {
                "epsilon_per_report": float(epsilon),
                "true_support": true_support,
                "true_prevalence": true_support / participants,
                "analytic_raw_estimator_variance": analytic_variance,
                "empirical_raw_estimator_variance": empirical_variance,
                "empirical_to_analytic_variance_ratio": empirical_variance / analytic_variance,
                "raw_estimator_bias": mean(raw_errors),
                "raw_estimator_mae": mean(abs(value) for value in raw_errors),
                "raw_estimator_rmse": math.sqrt(mean(value * value for value in raw_errors)),
                "clipped_estimator_bias": mean(clipped_errors),
                "clipped_estimator_mae": mean(abs(value) for value in clipped_errors),
                "seeds": len(seed_list),
            }
        output[str(float(prevalence))] = summary
    return {
        "protocol": {
            "participants": participants,
            "prevalences": [float(value) for value in prevalences],
            "epsilons": [float(value) for value in epsilons],
            "seeds": seed_list,
            "reports_per_participant": 1,
            "analytic_variance_formula": "N*p*(1-p)/(2*p-1)^2 where p=1/(1+exp(-epsilon))",
            "common_random_numbers_across_prevalences_and_epsilons": True,
        },
        "summary_by_prevalence": output,
        "per_seed": per_seed,
        "limitations": [
            "synthetic fixed binary cohort only",
            "analytic variance assumes independent one-shot reports and fixed participant truths",
            "repeated reports compose and require a separate privacy budget",
            "clipping introduces prevalence-dependent bias",
            "no secure aggregation, membership authentication or production privacy audit",
        ],
    }


if __name__ == "__main__":
    result = run_prevalence_sweep()
    output = Path("results/prevalence_sensitivity_sweep.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result["summary_by_prevalence"], indent=2, sort_keys=True))
