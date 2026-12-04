import tempfile
import unittest
from pathlib import Path
from unittest import mock

from bench import evidence


class EvidenceTest(unittest.TestCase):
    def test_scored_and_late_items_are_separated_and_labelled(self):
        raw = {"pr": {"url": "https://github.com/o/rb-x-code/pull/1", "head_sha": "abc1234def", "created_at": "t0"},
               "collected_at": "t1",
               "items": [{"kind": "review_comment", "id": 1, "author": "bot", "path": "a.py", "line": 3,
                          "created_at": "t0", "url": "https://example/1", "body": "Off by one."},
                         {"kind": "review", "id": 2, "author": "bot", "created_at": "t9", "url": None,
                          "body": "Late."}]}
        claims = [{"claim_id": "c1", "source_kind": "review_comment", "source_id": 1, "body": "Off by one.",
                   "edited_after_window": False}]
        labels = {"c1": [{"label": "hit", "defect": "D01", "reason": "names the mechanism"}]}
        page = evidence.render_attempt("code/x/01/r1", {"status": "completed"}, raw, claims, labels,
                                       {"outcome": "caught"})
        self.assertIn("scored `caught`", page)
        self.assertIn("**hit** `D01`: names the mechanism", page)
        scored, late = page.split("## Not scored")
        self.assertIn("Off by one.", scored)
        self.assertIn("Late.", late)

    def test_fence_outlasts_backticks_in_the_body(self):
        body = "````python\nx\n````"
        fenced = evidence.fence(body)
        self.assertTrue(fenced.startswith("`````markdown"))
        self.assertTrue(fenced.endswith("`````"))

    def test_api_attempt_without_a_pull_request_renders(self):
        raw = {"pr": {"url": None, "created_at": "t0"}, "collected_at": "t1", "items": []}
        page = evidence.render_attempt("code/claude-baseline/01/r1", {"status": "completed"}, raw, [], {}, None)
        self.assertIn("none (API attempt)", page)

    def test_only_the_note_after_the_latest_request_is_current(self):
        state = {"history": [{"status": "requested"}, {"status": "error", "note": "repo not connected"},
                             {"status": "requested"}, {"status": "no_response"}]}
        self.assertIsNone(evidence.current_note(state))
        page = evidence.render_attempt("snapshot/x/04/r1", state, None, [], {}, None)
        self.assertNotIn("| Note | repo not connected", page)
        self.assertIn("repo not connected", page)  # still visible in the ledger history
        state["history"].append({"status": "no_response", "note": "late"})
        self.assertEqual(evidence.current_note(state), "late")

    def test_edited_claims_say_they_were_graded_as_collected(self):
        raw = {"pr": {"url": "https://github.com/o/r/pull/1"}, "items": [
            {"kind": "review", "id": 1, "author": "bot", "created_at": "t0", "url": None, "body": "x"}]}
        claims = [{"claim_id": "c1", "source_kind": "review", "source_id": 1, "body": "x", "edited_after_window": True}]
        page = evidence.render_attempt("code/x/01/r1", {"status": "completed"}, raw, claims, {}, None)
        self.assertIn("graded as collected", page)

    def test_index_is_written_when_there_are_no_attempts(self):
        root = Path(tempfile.mkdtemp()) / "evidence"
        with mock.patch.object(evidence, "EVIDENCE", root):
            self.assertEqual(evidence.write({}, {}, [], {}), 0)
        self.assertTrue((root / "README.md").exists())


if __name__ == "__main__":
    unittest.main()
