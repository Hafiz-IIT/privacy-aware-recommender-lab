from __future__ import annotations

from privacy_aware_recommender_lab import Item, recommend


class ConsentLedger:
    """In-memory consent state with defensive read-only snapshots.

    This is a local prototype ledger, not a durable or tamper-evident consent
    record. Callers cannot mutate the internal preference set through properties.
    """

    def __init__(self) -> None:
        self._preferences: set[str] = set()
        self._events: list[str] = []

    @staticmethod
    def _validate_preference(preference: str) -> None:
        if not isinstance(preference, str) or not preference.strip():
            raise ValueError("preference must be a non-empty string")

    @property
    def preferences(self) -> frozenset[str]:
        return frozenset(self._preferences)

    @property
    def events(self) -> list[str]:
        # Return a copy so external edits cannot rewrite the ledger history.
        return list(self._events)

    def opt_in(self, preference: str) -> None:
        self._validate_preference(preference)
        normalized = preference.strip()
        if normalized not in self._preferences:
            self._preferences.add(normalized)
            self._events.append(f"opt_in:{normalized}")

    def revoke(self, preference: str) -> None:
        self._validate_preference(preference)
        normalized = preference.strip()
        if normalized in self._preferences:
            self._preferences.remove(normalized)
            self._events.append(f"revoke:{normalized}")

    def snapshot(self) -> frozenset[str]:
        return frozenset(self._preferences)


def recommend_with_consent(
    items: list[Item],
    ledger: ConsentLedger,
    *,
    min_cohort_support: int = 5,
    top_k: int = 5,
) -> list[tuple[str, float]]:
    if not isinstance(ledger, ConsentLedger):
        raise TypeError("ledger must be a ConsentLedger")
    return recommend(
        items,
        opted_in_preferences=ledger.snapshot(),
        min_cohort_support=min_cohort_support,
        top_k=top_k,
    )
