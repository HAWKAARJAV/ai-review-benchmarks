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

    def __init__(self, inlines=(), head="h" * 40, body=None, edits=(), check_runs=(), edits_payload=None):
        self.edits_payload = edits_payload
        self.calls = []
        pr = f.pr(head)
        pr["body"] = body
        self.edits = list(edits)
        self.payloads = {"pulls/1": pr, "pulls/1/reviews": [], "pulls/1/comments": list(inlines),
                         "issues/1/comments": [], f"commits/{head}/check-runs": {"check_runs": list(check_runs)}}

    def run(self, cmd):
        self.calls.append(cmd)
        if cmd[:3] == ["gh", "api", "graphql"]:
            if self.edits_payload is not None:
                return json.dumps(self.edits_payload)
            return json.dumps({"data": {"repository": {"pullRequest": {"userContentEdits": {"nodes": self.edits}}}}})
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

    def test_reviewer_text_added_to_the_pr_description_is_captured(self):
        posted = __import__("bench.prepare", fromlist=["pr_body"]).pr_body("01", "code")
        edits = [{"editedAt": "2026-12-05T10:00:01Z", "editor": {"login": f.OWNER}},
                 {"editedAt": "2026-12-05T10:02:00Z", "editor": {"login": "reviewer-app"}}]
        gh = FakeGh(body=posted + "\n<!-- summary -->\nConfidence 2/5: ties are skipped", edits=edits)
        collect.collect(self.ledger, gh, at=AFTER, echo=lambda *_: None)
        state = self.ledger.attempts()["code/p/01/r1"]
        self.assertEqual(state["status"], "completed")
        raw = json.loads((self.root / state["raw"]).read_text())
        item = [i for i in raw["items"] if i["kind"] == "pr_body_edit"][0]
        self.assertEqual(item["author"], "reviewer-app")
        self.assertEqual(item["body"], "<!-- summary -->\nConfidence 2/5: ties are skipped")

    def test_owner_only_edits_and_unchanged_bodies_are_not_claims(self):
        posted = __import__("bench.prepare", fromlist=["pr_body"]).pr_body("01", "code")
        gh = FakeGh(body=posted, edits=[{"editedAt": "2026-12-05T10:00:01Z", "editor": {"login": f.OWNER}}])
        collect.collect(self.ledger, gh, at=AFTER, echo=lambda *_: None)
        self.assertEqual(self.ledger.attempts()["code/p/01/r1"]["status"], "no_response")

    def test_null_edit_history_is_treated_as_no_edits(self):
        for connection in (None, {"nodes": None}):
            payload = {"data": {"repository": {"pullRequest": {"userContentEdits": connection}}}}
            gh = FakeGh([f.inline(1, "x", "2026-12-05T10:05:00Z")], edits_payload=payload)
            collect.collect(self.ledger, gh, at=AFTER, echo=lambda *_: None, force=True)
            self.assertEqual(self.ledger.attempts()["code/p/01/r1"]["status"], "completed")

    def test_null_edit_node_is_skipped(self):
        posted = __import__("bench.prepare", fromlist=["pr_body"]).pr_body("01", "code")
        edits = [None, {"editedAt": "2026-12-05T10:02:00Z", "editor": {"login": "reviewer-app"}}]
        gh = FakeGh(body=posted + "\nSummary from the reviewer", edits=edits)
        collect.collect(self.ledger, gh, at=AFTER, echo=lambda *_: None)
        self.assertEqual(self.ledger.attempts()["code/p/01/r1"]["status"], "completed")

    def test_check_run_output_is_captured(self):
        run = {"id": 9, "app": {"slug": "reviewer-app"}, "started_at": "2026-12-05T10:01:00Z",
               "completed_at": "2026-12-05T10:03:00Z", "html_url": "u",
               "output": {"title": "Review", "summary": "1 issue", "text": None}}
        collect.collect(self.ledger, FakeGh(check_runs=[run]), at=AFTER, echo=lambda *_: None)
        state = self.ledger.attempts()["code/p/01/r1"]
        raw = json.loads((self.root / state["raw"]).read_text())
        self.assertEqual([(i["kind"], i["body"]) for i in raw["items"]], [("check_run", "Review\n\n1 issue")])

    def test_rerun_skips_terminal_attempts(self):
        gh = FakeGh([f.inline(1, "x", "2026-12-05T10:05:00Z")])
        collect.collect(self.ledger, gh, at=AFTER, echo=lambda *_: None)
        calls = len(gh.calls)
        collect.collect(self.ledger, gh, at=AFTER, echo=lambda *_: None)
        self.assertEqual(len(gh.calls), calls)


if __name__ == "__main__":
    unittest.main()
