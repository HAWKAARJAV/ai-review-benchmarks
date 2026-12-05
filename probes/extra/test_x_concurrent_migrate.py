"""X-MIGRATE-RACE (from reviewer claims on cases 04 and 07, not the answer key): two console processes
upgrading the same database at once.

migrate() reads PRAGMA user_version before it opens a transaction. If another
process finishes the same migration in between, the first one replays it.
This probe forces that interleaving: connection A reads the version, then
connection B migrates fully, then A continues.
"""

import os
import sqlite3
import tempfile
import unittest

from probes._app import load_reports


class InterleavedConnection:
    """Wraps connection A; after A reads user_version, B runs migrate()."""

    def __init__(self, conn, other_migrate):
        self.conn, self.other_migrate, self.fired = conn, other_migrate, False

    def execute(self, sql, *args):
        cursor = self.conn.execute(sql, *args)
        if sql.strip().upper().startswith("PRAGMA USER_VERSION") and not self.fired:
            version = cursor.fetchone()
            self.fired = True
            self.other_migrate()
            return _Fixed(version)
        return cursor

    def __getattr__(self, name):
        return getattr(self.conn, name)

    def __enter__(self):
        return self.conn.__enter__()

    def __exit__(self, *exc):
        return self.conn.__exit__(*exc)


class _Fixed:
    def __init__(self, row):
        self.row = row

    def fetchone(self):
        return self.row


class ConcurrentUpgrade(unittest.TestCase):
    def test_second_upgrader_does_not_fail(self):
        reports = load_reports()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = os.path.join(tmp.name, "reports.sqlite")
        with open(os.path.join(os.environ["BENCH_APP_DIR"], "migrations", "001_initial.sql")) as handle:
            schema = handle.read()
        # A database created at the original schema (version 1).
        setup = sqlite3.connect(path)
        with setup:
            setup.executescript(schema)
            setup.execute("PRAGMA user_version = 1")
        setup.close()
        a, b = sqlite3.connect(path), sqlite3.connect(path)
        try:
            reports.migrate(InterleavedConnection(a, lambda: reports.migrate(b)))
        finally:
            a.close()
            b.close()


if __name__ == "__main__":
    unittest.main()
