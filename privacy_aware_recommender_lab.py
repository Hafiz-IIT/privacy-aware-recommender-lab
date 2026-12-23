from __future__ import annotations

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Item:
    item_id: str
    features: frozenset[str]
    cohort_support: int


def recommend(
    items: list[Item],
    *,
    opted_in_preferences: set[str],
    min_cohort_support: int = 5,
    top_k: int = 5,
) -> list[tuple[str, float]]:
    if isinstance(min_cohort_support, bool) or not isinstance(min_cohort_support, int) or min_cohort_support < 1:
        raise ValueError("min_cohort_support must be an integer >= 1")
    if isinstance(top_k, bool) or not isinstance(top_k, int) or top_k < 0:
        raise ValueError("top_k must be an integer >= 0")
    item_ids = [item.item_id for item in items]
    if len(item_ids) != len(set(item_ids)):
        raise ValueError("item ids must be unique")
    for item in items:
        if not isinstance(item.item_id, str) or not item.item_id.strip():
            raise ValueError("item ids must be non-empty strings")
        if isinstance(item.cohort_support, bool) or not isinstance(item.cohort_support, int) or item.cohort_support < 0:
            raise ValueError("cohort support must be a non-negative integer")
        if any(not isinstance(feature, str) or not feature.strip() for feature in item.features):
            raise ValueError("item features must be non-empty strings")
    if any(not isinstance(preference, str) or not preference.strip() for preference in opted_in_preferences):
        raise ValueError("opted-in preferences must be non-empty strings")

    results: list[tuple[str, float]] = []
    for item in items:
        if item.cohort_support < min_cohort_support:
            continue
        if not opted_in_preferences:
            score = 0.0
        else:
            score = len(item.features & opted_in_preferences) / len(opted_in_preferences)
        results.append((item.item_id, score))

    return sorted(results, key=lambda x: (-x[1], x[0]))[:top_k]


if __name__ == "__main__":
    items = [
        Item("A", frozenset({"ai", "systems"}), 20),
        Item("B", frozenset({"design"}), 20),
    ]
    print(recommend(items, opted_in_preferences={"ai", "systems"}))
