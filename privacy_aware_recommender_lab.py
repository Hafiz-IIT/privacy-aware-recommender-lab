from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Item:
    item_id: str
    features: frozenset[str]
    cohort_support: int

    def __post_init__(self) -> None:
        if not isinstance(self.item_id, str) or not self.item_id.strip():
            raise ValueError("item_id must be a non-empty string")
        if not isinstance(self.features, frozenset) or any(
            not isinstance(feature, str) or not feature.strip()
            for feature in self.features
        ):
            raise ValueError("features must be a frozenset of non-empty strings")
        if isinstance(self.cohort_support, bool) or not isinstance(self.cohort_support, int) or self.cohort_support < 0:
            raise ValueError("cohort_support must be a non-negative integer")


def recommend(
    items: list[Item],
    *,
    opted_in_preferences: set[str] | frozenset[str],
    min_cohort_support: int = 5,
    top_k: int = 5,
) -> list[tuple[str, float]]:
    if not isinstance(items, list) or any(not isinstance(item, Item) for item in items):
        raise ValueError("items must be a list of Item instances")
    if not isinstance(opted_in_preferences, (set, frozenset)):
        raise ValueError("opted_in_preferences must be a set of strings")
    if isinstance(min_cohort_support, bool) or not isinstance(min_cohort_support, int) or min_cohort_support < 1:
        raise ValueError("min_cohort_support must be an integer >= 1")
    if isinstance(top_k, bool) or not isinstance(top_k, int) or top_k < 0:
        raise ValueError("top_k must be an integer >= 0")
    item_ids = [item.item_id for item in items]
    if len(item_ids) != len(set(item_ids)):
        raise ValueError("item ids must be unique")
    if any(not isinstance(preference, str) or not preference.strip() for preference in opted_in_preferences):
        raise ValueError("opted-in preferences must be non-empty strings")

    results: list[tuple[str, float]] = []
    for item in items:
        if item.cohort_support < min_cohort_support:
            continue
        score = (
            len(item.features & opted_in_preferences) / len(opted_in_preferences)
            if opted_in_preferences else 0.0
        )
        results.append((item.item_id, score))
    return sorted(results, key=lambda x: (-x[1], x[0]))[:top_k]


if __name__ == "__main__":
    items = [
        Item("A", frozenset({"ai", "systems"}), 20),
        Item("B", frozenset({"design"}), 20),
    ]
    print(recommend(items, opted_in_preferences={"ai", "systems"}))
