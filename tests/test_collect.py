import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

from bench import collect
from bench.ledger import Ledger
from tests import fixtures as f

AFTER = datetime(2026, 12, 5, 12, 0, tzinfo=timezone.utc)
DURING = datetime(2026, 12, 5, 10, 30, tzinfo=timezone.utc)


class FakeGh:
    """Answers `gh api` calls from canned payloads and counts them."""
    execute = True

    def __init__(self, inlines=(), head="h" * 40):
        self.calls = []
        self.payloads = {"pulls/1": f.pr(head), "pulls/1/reviews": [], "pulls/1/comments": list(inlines),
                         "issues/1/comments": []}

    def run(self, cmd):
        self.calls.append(cmd)
        path = cmd[-1].split("o/r/", 1)[1]
        data = self.payloads[path]
        return json.dumps([data] if "--slurp" in cmd else data)


class CollectTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        patches = [mock.patch("bench.review.RUNS", self.root / "runs"), mock.patch("bench.collect.ROOT", self.root)]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)
        self.ledger = Ledger(self.root / "runs" / "ledger.jsonl")
        self.ledger.record("code/p/01/r1", status="requested", repo="o/r", pr_number=1, head_sha="h" * 40)

    def test_completed_review_is_saved_and_recorded(self):
        gh = FakeGh([f.inline(1, "ties skipped", "2026-12-05T10:05:00Z")])
        collect.collect(self.ledger, gh, at=AFTER, echo=lambda *_: None)
        state = self.ledger.attempts()["code/p/01/r1"]
        self.assertEqual(state["status"], "completed")
        self.assertEqual(state["authors"], ["reviewer[bot]"])
        raw = json.loads((self.root / state["raw"]).read_text())
        self.assertEqual(raw["github_raw"]["review_comments"][0]["body"], "ties skipped")

    def test_open_window_is_left_pending(self):
        collect.collect(self.ledger, FakeGh([]), at=DURING, echo=lambda *_: None)
        self.assertEqual(self.ledger.attempts()["code/p/01/r1"]["status"], "requested")

    def test_silence_after_window_is_no_response(self):
        collect.collect(self.ledger, FakeGh([]), at=AFTER, echo=lambda *_: None)
        self.assertEqual(self.ledger.attempts()["code/p/01/r1"]["status"], "no_response")

    def test_wrong_head_is_invalid(self):
        collect.collect(self.ledger, FakeGh([], head="z" * 40), at=AFTER, echo=lambda *_: None)
        self.assertEqual(self.ledger.attempts()["code/p/01/r1"]["status"], "invalid")

    def test_rerun_skips_terminal_attempts(self):
        gh = FakeGh([f.inline(1, "x", "2026-12-05T10:05:00Z")])
        collect.collect(self.ledger, gh, at=AFTER, echo=lambda *_: None)
        calls = len(gh.calls)
        collect.collect(self.ledger, gh, at=AFTER, echo=lambda *_: None)
        self.assertEqual(len(gh.calls), calls)


if __name__ == "__main__":
    unittest.main()
