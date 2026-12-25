"""Binary randomized response for local differential privacy of cohort signals."""
from __future__ import annotations

import math
import random
from typing import Any


def truthful_probability(epsilon: float) -> float:
    if isinstance(epsilon, bool) or not isinstance(epsilon, (int, float)) or not math.isfinite(epsilon) or epsilon < 0:
        raise ValueError("epsilon must be finite and non-negative")
    return 1.0 / (1.0 + math.exp(-float(epsilon)))


def randomized_response(value: bool, epsilon: float, *, rng: Any | None = None) -> bool:
    """Return one binary report satisfying epsilon-local DP for a single bit."""
    if not isinstance(value, bool):
        raise ValueError("value must be a boolean")
    generator = random if rng is None else rng
    draw = generator.random()
    if isinstance(draw, bool) or not isinstance(draw, (int, float)) or not math.isfinite(draw) or not 0.0 <= draw < 1.0:
        raise ValueError("rng.random() must return a finite value in [0, 1)")
    return value if draw < truthful_probability(epsilon) else not value


def estimate_true_count(noisy_reports: list[bool], epsilon: float) -> float:
    """Unbiased count estimate before clipping, for one binary signal per user."""
    if not isinstance(noisy_reports, list) or not noisy_reports or any(
        not isinstance(value, bool) for value in noisy_reports
    ):
        raise ValueError("noisy_reports must be a non-empty list of booleans")
    p = truthful_probability(epsilon)
    denominator = 2.0 * p - 1.0
    if denominator <= 0:
        raise ValueError("epsilon must be positive to estimate a count")
    n = len(noisy_reports)
    observed = sum(noisy_reports)
    return (observed - n * (1.0 - p)) / denominator


def privatize_support_reports(
    reports: list[bool],
    epsilon: float,
    *,
    rng: Any | None = None,
) -> dict:
    """Privatize one binary cohort-support report per participant.

    The raw reports are not returned. The clipped integer is convenient for
    threshold-based ranking but is biased by clipping; raw_estimate is retained.
    """
    if not isinstance(reports, list) or not reports or any(not isinstance(value, bool) for value in reports):
        raise ValueError("reports must be a non-empty list of booleans")
    p = truthful_probability(epsilon)
    if epsilon <= 0:
        raise ValueError("epsilon must be positive for support estimation")
    generator = random if rng is None else rng
    noisy = [randomized_response(value, epsilon, rng=generator) for value in reports]
    estimate = estimate_true_count(noisy, epsilon)
    clipped = max(0.0, min(float(len(reports)), estimate))
    return {
        "noisy_report_count": sum(noisy),
        "participant_count": len(reports),
        "raw_unbiased_support_estimate": estimate,
        "clipped_support_estimate": clipped,
        "clipped_support_count": int(math.floor(clipped)),
        "epsilon_per_binary_report": float(epsilon),
        "truthful_probability": p,
        "privacy_scope": "epsilon-local DP for one binary report per participant",
        "composition_warning": "Repeated reports about multiple items/features compose; total privacy loss must be budgeted.",
    }
