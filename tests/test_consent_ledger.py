import unittest

from consent_ledger import ConsentLedger, recommend_with_consent
from privacy_aware_recommender_lab import Item


class ConsentLedgerTests(unittest.TestCase):
    def test_revocation_changes_ranking_signal(self):
        ledger = ConsentLedger()
        ledger.opt_in("ai")
        items = [
            Item("A", frozenset({"ai"}), 10),
            Item("B", frozenset({"sports"}), 10),
        ]
        before = recommend_with_consent(items, ledger)
        self.assertEqual(before[0][0], "A")

        ledger.revoke("ai")
        after = recommend_with_consent(items, ledger)
        self.assertEqual(after, [("A", 0.0), ("B", 0.0)])

    def test_invalid_preference_and_top_k_are_rejected(self):
        ledger = ConsentLedger()
        with self.assertRaises(ValueError):
            ledger.opt_in(" ")
        with self.assertRaises(ValueError):
            ledger.revoke("")
        with self.assertRaises(ValueError):
            recommend_with_consent([], ledger, top_k=-1)

    def test_events_record_consent_changes(self):
        ledger = ConsentLedger()
        ledger.opt_in("systems")
        ledger.revoke("systems")
        self.assertEqual(ledger.events, ["opt_in:systems", "revoke:systems"])

    def test_consent_state_and_event_history_are_defensive(self):
        ledger = ConsentLedger()
        ledger.opt_in(" ai ")
        self.assertEqual(ledger.preferences, frozenset({"ai"}))
        with self.assertRaises(AttributeError):
            ledger.preferences.add("sports")
        events = ledger.events
        events.append("forged")
        self.assertEqual(ledger.events, ["opt_in:ai"])

    def test_duplicate_opt_in_and_absent_revoke_are_idempotent(self):
        ledger = ConsentLedger()
        ledger.opt_in("ai")
        ledger.opt_in("ai")
        ledger.revoke("missing")
        self.assertEqual(ledger.events, ["opt_in:ai"])



if __name__ == "__main__":
    unittest.main()
