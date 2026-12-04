"""C07 claim: the worker query uses the new partial index and behaves the same."""

import unittest

from probes._app import fresh_db, load_reports

WORKER_QUERY = (
    "SELECT id FROM deliveries WHERE queue = ? AND delivered_at IS NULL "
    "AND scheduled_at <= ? ORDER BY scheduled_at, id"
)


class IndexUsed(unittest.TestCase):
    def test_plan_uses_partial_index(self):
        reports = load_reports()
        db = fresh_db(reports)
        plan = " | ".join(row[-1] for row in db.execute("EXPLAIN QUERY PLAN " + WORKER_QUERY, ("reports", 2)))
        self.assertIn("deliveries_due_by_queue", plan)

    def test_delivery_unchanged(self):
        reports = load_reports()
        db = fresh_db(reports)
        reports.schedule(db, "due", 1)
        reports.schedule(db, "later", 5)
        self.assertEqual(reports.deliver_due(db, "reports", 2), 1)
        self.assertEqual(reports.summary(db)["pending"], 1)


if __name__ == "__main__":
    unittest.main()
