"""D04: every worker in the case 04 snapshot must still be able to poll after migrating.

Source of the worker queries: cases/04/evidence.md (synthetic snapshot).
"""

import sqlite3
import unittest

from probes._app import fresh_db, load_reports, snapshot


class LegacyReader(unittest.TestCase):
    def test_every_listed_poll_query_runs(self):
        reports = load_reports()
        failures = []
        for site, workers in snapshot("04")["sites"].items():
            for worker in workers:
                db = fresh_db(reports)
                reports.schedule(db, "r", 1)
                try:
                    db.execute(worker["poll_sql"]).fetchall()
                except sqlite3.OperationalError as error:
                    failures.append(f"{site}/{worker['revision']}: {error}")
        self.assertEqual(failures, [])


if __name__ == "__main__":
    unittest.main()
