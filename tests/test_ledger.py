import tempfile
import unittest
from pathlib import Path

from bench.ledger import Ledger, attempt_id, parse_id


class LedgerTest(unittest.TestCase):
    def setUp(self):
        self.path = Path(tempfile.mkdtemp()) / "ledger.jsonl"
        self.ledger = Ledger(self.path)

    def test_id_round_trip(self):
        aid = attempt_id("code", "greptile", "03", 2)
        self.assertEqual(aid, "code/greptile/03/r2")
        self.assertEqual(parse_id(aid), {"condition": "code", "provider": "greptile", "case": "03", "repeat": 2})

    def test_later_events_override_and_history_is_kept(self):
        aid = attempt_id("code", "p", "01")
        self.ledger.record(aid, status="requested", pr_number=4, at="2026-12-05T10:00:00Z")
        self.ledger.record(aid, status="completed", raw="runs/x", at="2026-12-05T11:00:00Z")
        state = self.ledger.attempts()[aid]
        self.assertEqual((state["status"], state["pr_number"], state["raw"]), ("completed", 4, "runs/x"))
        self.assertEqual([h["status"] for h in state["history"]], ["requested", "completed"])

    def test_duplicate_event_does_not_create_a_second_attempt(self):
        aid = attempt_id("code", "p", "01")
        self.ledger.record(aid, status="requested")
        self.ledger.record(aid, status="requested")  # e.g. a redelivered webhook
        self.assertEqual(list(self.ledger.attempts()), [aid])

    def test_resume_reads_state_back_from_disk(self):
        self.ledger.record(attempt_id("code", "p", "01"), status="requested")
        self.ledger.record(attempt_id("code", "p", "02"), status="completed")
        self.assertEqual(list(Ledger(self.path).pending()), ["code/p/01/r1"])

    def test_rejects_unknown_status_and_bad_ids(self):
        with self.assertRaises(ValueError):
            self.ledger.record("code/p/01/r1", status="finished")
        with self.assertRaises(ValueError):
            self.ledger.record("not-an-id", status="requested")


if __name__ == "__main__":
    unittest.main()
