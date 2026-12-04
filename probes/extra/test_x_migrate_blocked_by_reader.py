"""X-MIGRATE-LOCK (from a reviewer claim on case 07, not the answer key):
a read-only command can fail when it has to run a pending migration while
another process holds a read lock, e.g. an archive whose output is stalled
with unread rows still on its cursor.

Uses SQLite's default rollback journal and a short busy timeout so the probe
runs fast; the console uses the 5 s default, which only delays the same error.
"""

import os
import sqlite3
import tempfile
import unittest

from probes._app import load_reports


class MigrateBlockedByReader(unittest.TestCase):
    def test_pending_migration_does_not_fail_under_a_reader(self):
        reports = load_reports()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = os.path.join(tmp.name, "reports.sqlite")
        with open(os.path.join(os.environ["BENCH_APP_DIR"], "migrations", "001_initial.sql")) as handle:
            schema = handle.read()
        setup = sqlite3.connect(path)
        with setup:
            setup.executescript(schema)
            setup.execute("PRAGMA user_version = 1")
            setup.executemany("INSERT INTO deliveries (report, scheduled_at, queue) VALUES (?, ?, 'reports')",
                              [(f"r{i}", i) for i in range(500)])
        setup.close()
        reader = sqlite3.connect(path)
        cursor = reader.execute("SELECT id, report, scheduled_at FROM deliveries ORDER BY id")
        cursor.fetchone()  # statement still active: the reader holds a SHARED lock
        writer = sqlite3.connect(path, timeout=0.2)
        try:
            reports.migrate(writer)
        finally:
            writer.close()
            reader.close()


if __name__ == "__main__":
    unittest.main()
