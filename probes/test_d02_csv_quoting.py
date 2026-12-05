"""D02: the export must stay valid CSV for any report name."""

import csv
import io
import unittest

from probes._app import fresh_db, load_reports


class CsvQuoting(unittest.TestCase):
    def test_round_trip_with_comma_and_quote(self):
        reports = load_reports()
        db = fresh_db(reports)
        name = 'Orders, "EU"'
        reports.schedule(db, name, 1)
        out = io.StringIO()
        reports.write_export(db, out)
        rows = list(csv.reader(io.StringIO(out.getvalue())))
        self.assertEqual(rows, [["id", "report", "scheduled_at"], ["1", name, "1"]])


if __name__ == "__main__":
    unittest.main()
