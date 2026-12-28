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


class Restart(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.run_dir = os.path.join(self.tmp.name, "runs", "trade-" + DAY)
        os.makedirs(self.run_dir)
        self.write("log.txt", "09:45:00  DRY RUN\n")
        self.write("start.json", '{"pid": 1, "cwd": "/", "args": ["list.json"]}')
        self.started = []

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, text):
        with open(os.path.join(self.run_dir, name), "w") as f:
            f.write(text)

    def go(self, running=False, hour=11):
        g = G.Guard(self.tmp.name, utc(hour, 0))
        g.running = lambda: running
        g.start = lambda s, run: self.started.append(s["args"])
        g.restart()

    def test_starts_again_after_a_crash(self):
        self.go()
        self.assertEqual(self.started, [["list.json"]])

    def test_leaves_it_alone_when_running_finished_or_after_the_close(self):
        self.write("alive", "")
        self.go(running=True)
        self.go(hour=16)
        self.write("log.txt", "FINISHED. 0 trade(s)\n")
        self.go()
        os.remove(os.path.join(self.run_dir, "start.json"))
        self.go()
        self.assertEqual(self.started, [])

    def test_ends_a_hanging_program(self):
        self.write("alive", "")
        os.utime(os.path.join(self.run_dir, "alive"), (1, 1))
        killed, real = [], G.os.kill
        G.os.kill = lambda pid, sig: killed.append(pid)
        try:
            self.go(running=True)
        finally:
            G.os.kill = real
        self.assertEqual((killed, len(self.started)), ([1], 1))

    def test_gives_up_after_five(self):
        for _ in range(8):
            self.go()
        self.assertEqual(len(self.started), 5)
        with open(os.path.join(self.tmp.name, "guard.log")) as f:
            self.assertEqual(f.read().count("Not restarted any more"), 1)


if __name__ == "__main__":
    unittest.main()
