"""Tests for the guard against the made-up Alpaca. No network, no keys.
Run: PYTHONPATH=.claude/skills/trader-entry python3 bot/test_guard.py"""
import datetime
import os
import tempfile
import unittest

import broker as B
import guard as G
import report as R
from test_broker import ORDER, Alpaca

DAY = "2026-10-19"


def utc(hour, minute, day=19):
    return datetime.datetime(2026, 10, day, hour + 4, minute)       # New York summer time


class Timer2(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.al = Alpaca()
        self.b = B.Broker({"k": 1}, self.al, lambda s: None)

    def tearDown(self):
        self.tmp.cleanup()

    def go(self, *when, **kw):
        G.Guard(self.tmp.name, utc(*when, **kw), self.b).timer2()
        p = os.path.join(self.tmp.name, "guard.log")
        if not os.path.exists(p):
            return ""
        with open(p) as f:
            return f.read()

    def buy(self, client_id="bot-%s-TSLA" % DAY):
        self.b.buy(ORDER, client_id)

    def test_sells_what_is_left_at_the_end_of_the_day(self):
        self.buy()
        self.assertEqual(self.go(15, 50), "")
        self.assertEqual(self.al.held, 8)
        self.assertIn("8 TSLA from 2026-10-19 was still there: sold", self.go(15, 57))
        self.assertEqual((self.al.held, self.b.open_orders("TSLA")), (0, []))

    def test_nothing_left_means_no_line(self):
        self.assertEqual(self.go(15, 57), "")

    def test_leftover_from_an_earlier_day_is_sold_in_the_morning(self):
        self.buy()
        self.assertIn("sold", self.go(9, 35, day=20))
        self.assertEqual(self.al.held, 0)

    def test_does_not_touch_what_the_bot_did_not_buy(self):
        self.buy("my-own-order")
        self.assertEqual(self.go(15, 57), "")
        self.assertEqual(self.al.held, 8)

    def test_connection_down_then_back(self):
        self.buy()
        self.al.down = True
        self.assertIn("could not check", self.go(15, 57))
        self.al.down = False
        self.assertIn("sold", self.go(15, 58))

    def test_says_so_when_it_is_too_late(self):
        self.buy()
        self.assertIn("could NOT be sold", self.go(16, 1))

    def test_closed_market(self):
        self.buy()
        self.assertEqual(self.go(15, 57, day=18), "")                # Sunday

    def test_report_shows_the_guard(self):
        self.buy(); self.go(15, 57)
        alive = os.path.join(self.tmp.name, "guard.alive")
        open(alive, "w").close()
        t = os.path.getmtime(alive)
        self.assertEqual(len(R.guard_lines(self.tmp.name, DAY, t)), 1)
        self.assertEqual(R.guard_lines(self.tmp.name, "2026-10-20", t), [])
        self.assertIn("not running", R.guard_lines(self.tmp.name, "2026-10-20", t + 600)[0])


if __name__ == "__main__":
    unittest.main()
