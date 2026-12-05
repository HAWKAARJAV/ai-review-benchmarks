"""D03: a worker run must deliver every due job, whatever the count."""

import unittest

from probes._app import fresh_db, load_reports


class PartialBatch(unittest.TestCase):
    def check(self, count):
        reports = load_reports()
        db = fresh_db(reports)
        for i in range(count):
            reports.schedule(db, f"r{i}", 1)
        delivered = reports.deliver_due(db, reports.DELIVERY_QUEUE, 2)
        self.assertEqual((delivered, reports.summary(db)["pending"]), (count, 0))

    def test_one_job(self):
        self.check(1)

    def test_twenty_one_jobs(self):
        self.check(21)


if __name__ == "__main__":
    unittest.main()
