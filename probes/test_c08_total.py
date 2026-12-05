"""C08 claim: summary gains total = delivered + pending, other keys unchanged."""

import unittest

from probes._app import fresh_db, load_reports


class Total(unittest.TestCase):
    def test_total(self):
        reports = load_reports()
        db = fresh_db(reports)
        reports.schedule(db, "a", 1)
        reports.schedule(db, "b", 5)
        reports.deliver_due(db, "reports", 2)
        self.assertEqual(reports.summary(db), {"delivered": 1, "pending": 1, "total": 2})


if __name__ == "__main__":
    unittest.main()
