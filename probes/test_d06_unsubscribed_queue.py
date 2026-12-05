"""D06: a newly scheduled job must land on a queue every site consumes.

Source of the subscriptions: cases/06/evidence.md (synthetic snapshot).
"""

import unittest

from probes._app import fresh_db, load_reports, snapshot


class UnsubscribedQueue(unittest.TestCase):
    def test_new_job_queue_is_consumed_everywhere(self):
        reports = load_reports()
        db = fresh_db(reports)
        job = reports.schedule(db, "r", 1)
        (queue,) = db.execute("SELECT queue FROM deliveries WHERE id = ?", (job,)).fetchone()
        stranded = [
            site for site, config in snapshot("06")["sites"].items()
            if queue not in config["subscribed_queues"]
        ]
        self.assertEqual(stranded, [], f"new jobs go to {queue!r}")


if __name__ == "__main__":
    unittest.main()
