import unittest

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


if __name__ == "__main__":
    unittest.main()
