import unittest
from datetime import datetime, timezone

from bench import review
from tests import fixtures as f


def normalized(reviews=(), inlines=(), comments=(), head="h" * 40):
    return review.normalize_github(f.pr(head), list(reviews), list(inlines), list(comments))


class WindowTest(unittest.TestCase):
    def test_owner_comments_and_late_comments_are_excluded(self):
        raw = normalized(
            inlines=[f.inline(1, "bug here", "2026-12-05T10:05:00Z")],
            comments=[f.comment(2, "my note", "2026-12-05T10:06:00Z", login=f.OWNER),
                      f.comment(3, "late", "2026-12-05T11:30:00Z")])
        kept = review.in_window(raw, 60)
        self.assertEqual([i["id"] for i in kept], [1])

    def test_boundary_is_inclusive(self):
        raw = normalized(comments=[f.comment(1, "x", "2026-12-05T11:00:00Z")])
        self.assertEqual(len(review.in_window(raw, 60)), 1)

    def test_edit_after_window_is_flagged(self):
        raw = normalized(inlines=[f.inline(1, "x", "2026-12-05T10:05:00Z", updated="2026-12-05T12:00:00Z")])
        self.assertTrue(review.in_window(raw, 60)[0]["edited_after_window"])

    def test_window_closed(self):
        raw = normalized()
        self.assertFalse(review.window_closed(raw, datetime(2026, 12, 5, 10, 59, tzinfo=timezone.utc), 60))
        self.assertTrue(review.window_closed(raw, datetime(2026, 12, 5, 11, 0, tzinfo=timezone.utc), 60))


class AddedTextTest(unittest.TestCase):
    def test_only_the_appended_part_is_kept(self):
        self.assertEqual(review.added_text("Body.\n", "Body.\n\n<h2>Score</h2>"), "<h2>Score</h2>")
        self.assertEqual(review.added_text("Body.", "Body."), "")
        self.assertEqual(review.added_text("Body.", "Rewritten by bot"), "Rewritten by bot")


class ClaimsTest(unittest.TestCase):
    def test_each_non_empty_item_is_one_claim_with_a_stable_id(self):
        raw = normalized(
            reviews=[f.review(10, "", "2026-12-05T10:05:00Z"), f.review(11, "Summary: risky", "2026-12-05T10:05:00Z")],
            inlines=[f.inline(1, "cursor skips ties", "2026-12-05T10:04:00Z")])
        claims = review.extract_claims("code/p/01/r1", raw)
        self.assertEqual([(c["source_kind"], c["source_id"]) for c in claims],
                         [("review_comment", 1), ("review", 11)])
        again = review.extract_claims("code/p/01/r1", raw)
        self.assertEqual([c["claim_id"] for c in claims], [c["claim_id"] for c in again])
        self.assertEqual(claims[0]["path"], "reports.py")
        self.assertEqual(claims[0]["line"], 45)

    def test_claim_ids_differ_across_attempts(self):
        raw = normalized(inlines=[f.inline(1, "x", "2026-12-05T10:04:00Z")])
        a = review.extract_claims("code/p/01/r1", raw)[0]["claim_id"]
        b = review.extract_claims("code/q/01/r1", raw)[0]["claim_id"]
        self.assertNotEqual(a, b)


if __name__ == "__main__":
    unittest.main()
