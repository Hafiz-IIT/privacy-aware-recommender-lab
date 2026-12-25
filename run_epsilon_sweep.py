"""Measure the synthetic utility cost of binary epsilon-local randomized response."""
from __future__ import annotations

import json
import math
import random
from pathlib import Path
from statistics import mean, pstdev

from randomized_response import privatize_support_reports


def run_epsilon_sweep(
    *,
    participants=1000,
    true_support=300,
    seeds=range(100),
    epsilons=(0.1, 0.25, 0.5, 1.0, 2.0, 4.0),
):
    seed_list = list(seeds)
    if isinstance(participants, bool) or not isinstance(participants, int) or participants < 2:
        raise ValueError("participants must be an integer >= 2")
    if isinstance(true_support, bool) or not isinstance(true_support, int) or not 0 <= true_support <= participants:
        raise ValueError("true_support must be an integer within the cohort size")
    if len(seed_list) < 2 or len(set(seed_list)) != len(seed_list):
        raise ValueError("at least two unique seeds are required")
    if any(isinstance(seed, bool) or not isinstance(seed, int) for seed in seed_list):
        raise ValueError("seeds must be integers")
    if not epsilons or any(isinstance(e, bool) or not isinstance(e, (int, float)) or not math.isfinite(e) or e <= 0 for e in epsilons):
        raise ValueError("epsilons must be a non-empty sequence of finite positive values")

    reports = [True] * true_support + [False] * (participants - true_support)
    rows = []
    summary = {}
    for epsilon in epsilons:
        raw_errors, clipped_errors = [], []
        for seed in seed_list:
            result = privatize_support_reports(reports, float(epsilon), rng=random.Random(seed))
            raw_errors.append(result["raw_unbiased_support_estimate"] - true_support)
            clipped_errors.append(result["clipped_support_estimate"] - true_support)
        raw_mae = mean(abs(value) for value in raw_errors)
        raw_rmse = math.sqrt(mean(value * value for value in raw_errors))
        clipped_mae = mean(abs(value) for value in clipped_errors)
        summary[str(epsilon)] = {
            "epsilon_per_report": float(epsilon),
            "raw_estimator_mae": raw_mae,
            "raw_estimator_rmse": raw_rmse,
            "raw_estimator_bias": mean(raw_errors),
            "raw_estimator_error_sd": pstdev(raw_errors),
            "clipped_estimator_mae": clipped_mae,
            "clipped_estimator_bias": mean(clipped_errors),
            "seeds": len(seed_list),
        }
        rows.extend({
            "epsilon": float(epsilon), "seed": seed,
            "raw_error": raw_errors[i], "clipped_error": clipped_errors[i],
        } for i, seed in enumerate(seed_list))
    return {
        "protocol": {
            "participants": participants, "true_support": true_support,
            "true_support_rate": true_support / participants,
            "seeds": seed_list, "epsilons": [float(e) for e in epsilons],
            "reports_per_participant": 1,
        },
        "summary": summary,
        "per_seed": rows,
        "limitations": [
            "synthetic fixed binary cohort only",
            "one binary report per participant; repeated reports compose",
            "clipping the unbiased estimate introduces bias",
            "no secure aggregation, membership authentication or production privacy audit",
        ],
    }


if __name__ == "__main__":
    result = run_epsilon_sweep()
    output = Path("results/randomized_response_epsilon_sweep.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], indent=2, sort_keys=True))
