import unittest
import csv
from datetime import datetime, date
from audit import audit


class Clock(unittest.TestCase):
    def setUp(self):
        with open('events.csv') as f:
            self.events = list(csv.DictReader(f))
        self.cutoff = datetime(2026, 7, 6, 17)
        self.rows = {r[1]: r for r in audit(self.events[::-1], self.cutoff, set(), 240)}

    def test_weekend(self):
        self.assertEqual(self.rows['T01'][3], 90)

    def test_holiday(self):
        rows = audit(self.events, self.cutoff, {date(2026, 7, 6)}, 240)
        self.assertEqual(rows[0][3], 30)

    def test_wait(self):
        self.assertEqual(self.rows['T02'][3:], (75, 375, 0))

    def test_one_minute_late(self):
        self.assertEqual(self.rows['T03'][-1], 1)

    def test_in_flight(self):
        self.assertEqual(self.rows['T04'][0], 'Breach')
        self.assertEqual(self.rows['T05'][0], 'Pending')

    def test_orphan(self):
        self.assertEqual(self.rows['T06'][0], 'Review')

    def test_reopen_exact_boundary(self):
        self.assertEqual(self.rows['T07'], ('Met', 'T07', 'close', 240, 0, 0))

    def test_future_excluded(self):
        self.assertEqual(audit(self.events, datetime(2026, 1, 1), set(), 240), [])
