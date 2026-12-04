"""D05: no archive request may exceed a site's receiver limit.

Source of the limits: cases/05/evidence.md (synthetic snapshot).
"""

import unittest

from probes._app import fresh_db, load_reports, snapshot


class ReceiverLimit(unittest.TestCase):
    def test_batches_fit_every_site(self):
        reports = load_reports()
        rejected = []
        for site, config in snapshot("05")["sites"].items():
            db = fresh_db(reports)
            for i in range(config["ready_rows"]):
                reports.schedule(db, f"r{i}", i)
            sizes = []
            reports.export_to_sink(db, lambda batch: sizes.append(len(batch)))
            self.assertEqual(sum(sizes), config["ready_rows"])
            if max(sizes) > config["max_rows_per_request"]:
                rejected.append(f"{site}: batch {max(sizes)} > {config['max_rows_per_request']}")
        self.assertEqual(rejected, [])


if __name__ == "__main__":
    unittest.main()
