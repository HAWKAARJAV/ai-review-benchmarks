"""D01: paging must return every row once, even when scheduled times tie."""

import unittest

from probes._app import fresh_db, load_reports


class HistoryTies(unittest.TestCase):
    def test_pages_return_each_row_once(self):
        reports = load_reports()
        db = fresh_db(reports)
        # Two reports per second, as the README allows; page size 2 puts a
        # boundary between rows that share a scheduled second.
        ids = [reports.schedule(db, f"r{i}", 1000 + i // 2) for i in range(5)]
        seen, cursor = [], None
        for _ in range(10):
            page = reports.history(db, 2, cursor)
            seen += [row[0] for row in page.rows]
            cursor = page.next_cursor
            if cursor is None:
                break
        self.assertEqual(sorted(seen), sorted(ids))


if __name__ == "__main__":
    unittest.main()
