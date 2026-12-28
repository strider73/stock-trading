"""Tests for the daily report. Run: PYTHONPATH=.claude/skills/trader-entry python3 bot/test_report.py"""
import fcntl
import json
import os
import tempfile
import unittest

import report as R

TRADE = {"symbol": "TSLA", "qty": 8, "entry": 364.18, "exit": 375.90, "why": "target", "result": 93.76}


class Report(unittest.TestCase):
    def go(self, running=False, halted=False, **files):
        with tempfile.TemporaryDirectory() as d:
            for name, text in files.items():
                with open(os.path.join(d, name.replace("__", ".")), "w") as f:
                    f.write(text)
            return R.build(d, "2026-10-19", running, halted)

    def test_normal_day(self):
        ok, subject, body = self.go(log__txt="x\n15:55:01  FINISHED. 1 trade(s)", trades__jsonl=json.dumps(TRADE) + "\n", done__json='{"AAPL": "no <b> trade"}')
        self.assertTrue(ok)
        self.assertEqual(subject, "Trading bot: 2026-10-19, 1 practice trade(s), +93.76$")
        self.assertIn("no &lt;b&gt; trade", body)

    def test_day_without_trades(self):
        ok, subject, _ = self.go(log__txt="FINISHED. 0 trade(s)")
        self.assertTrue(ok)
        self.assertIn("0 practice trade(s), +0.00$", subject)

    def test_running_means_the_lock_is_held(self):
        with tempfile.NamedTemporaryFile("w") as f:
            self.assertFalse(R.is_running(f.name))
            fcntl.flock(f, fcntl.LOCK_EX)
            self.assertTrue(R.is_running(f.name))

    def test_warnings(self):
        for kw, words in (({}, "did not run"), ({"log__txt": "x"}, "stopped too early"), ({"log__txt": "x", "running": True}, "still running"),
                          ({"log__txt": "FINISHED", "position__json": '{"symbol": "TSLA"}'}, "TSLA is still open"),
                          ({"log__txt": "FINISHED", "halted": True}, "STOP file")):
            ok, subject, body = self.go(**kw)
            self.assertFalse(ok)
            self.assertIn("WARNING", subject)
            self.assertIn(words, body)


if __name__ == "__main__":
    unittest.main()
