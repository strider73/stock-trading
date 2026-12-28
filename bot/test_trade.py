"""Tests for the dry run. No network. Run: PYTHONPATH=.claude/skills/trader-entry python3 bot/test_trade.py"""
import datetime
import json
import os
import tempfile
import unittest

import trade as T

NOW = datetime.datetime(2026, 10, 19, 14, 16)          # 10:16 New York
TS = T.E.ts_of(NOW)


class Fake:
    """Plays the skill scripts with the TSLA example. Change the fields to make a step say no."""
    def __init__(self):
        self.status, self.minutes, self.avg, self.verdict, self.calls = "triggered", 1, 0.2, "PASS", []
        self.exit_code = 0

    def __call__(self, name, args, cwd):
        self.calls.append(name)
        if name == "entry.py":
            return 0, json.dumps({"status": self.status, "reason": "waiting", "level": 362.18, "minutes_since": self.minutes,
                                  "trigger": {"price": 364.18, "time": "10:15 AM"}}), [""]
        if name == "exit.py":
            return self.exit_code, json.dumps({"stop": 358.32, "target": 375.90, "flat_by": "15:55"}), ["too tight"]
        if name == "timemachine.py":
            if self.avg is None:
                return 1, "", ["the data stops too early"]
            return 0, json.dumps({"mc": {"p_target": .4, "p_stop": .5, "avg_R": self.avg}}), [""]
        if name == "size.py":
            with open(os.path.join(cwd, "trader", "orders.json"), "w") as f:
                json.dump({"orders": [{"symbol": "TSLA", "qty": "8"}]}, f)
            return 0, json.dumps({"orders": [1]}), [""]
        if name == "check.py":
            return 0 if self.verdict == "PASS" else 1, json.dumps({"results": [
                {"verdict": self.verdict, "reasons": ["over the limit"], "max_loss": 46.88, "fingerprint": "x"}]}), [""]
        return 0, "{}", [""]


class Dry(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.f, self.px, self.age, self.now = Fake(), 364.18, 2, NOW
        self.bars = []
        self.b = self.new()

    def tearDown(self):
        self.tmp.cleanup()

    def new(self, symbols=("TSLA",)):
        def chart(s):
            return {"bars": self.bars + [{"t": TS + 1, "o": self.px, "h": self.px, "l": self.px, "c": self.px}],
                    "data_time": T.E.ts_of(self.now) - self.age}
        return T.Bot(self.tmp.name, list(symbols), "c", self.f, chart, lambda: self.now)

    def trades(self):
        p = os.path.join(self.tmp.name, "trades.jsonl")
        if not os.path.exists(p):
            return []
        with open(p) as f:
            return [json.loads(x) for x in f]

    def test_buys_when_every_step_says_yes(self):
        self.b.step()
        self.assertEqual((self.b.pos["qty"], self.b.pos["stop"], self.b.pos["target"]), (8, 358.32, 375.90))
        rec = json.load(open(self.b.state))["orders"][0]
        self.assertEqual((rec["status"], rec["kind"], rec["max_loss"]), ("placed", "entry", 46.88))

    def test_every_no_means_no_trade(self):
        for field, value in (("minutes", 6), ("avg", 0), ("avg", -0.1), ("verdict", "BLOCK"), ("exit_code", 1)):
            with self.subTest(field=field, value=value):
                self.tearDown(); self.setUp()
                setattr(self.f, field, value)
                self.assertFalse(self.b.step())
                self.assertIsNone(self.b.pos)

    def test_old_price_means_no_trade(self):
        self.age = 61
        self.b.step()
        self.assertIsNone(self.b.pos)
        self.assertNotIn("check.py", self.f.calls)

    def test_late_replay_data_is_tried_again(self):
        self.f.avg = None
        self.assertTrue(self.b.step())
        self.f.avg = 0.2
        self.b.step()
        self.assertIsNotNone(self.b.pos)

    def test_waiting_keeps_watching(self):
        self.f.status = "waiting"
        self.assertTrue(self.b.step())
        self.assertEqual(self.f.calls, ["entry.py"])

    def test_one_open_trade_at_a_time(self):
        self.b = self.new(("TSLA", "AAPL"))
        self.b.step()
        self.assertEqual(self.b.pos["symbol"], "TSLA")
        self.assertIn("already open", self.b.done["AAPL"])

    def close_at(self, price):
        self.b.step(); self.px = price; self.b.step()
        return self.trades()

    def test_target(self):
        t = self.close_at(376)[0]
        self.assertEqual((t["why"], t["exit"], t["result"]), ("target", 375.90, 93.76))

    def test_stop_can_be_worse_than_planned(self):
        t = self.close_at(358)[0]
        self.assertEqual((t["why"], t["exit"], t["result"]), ("stop", 358, -49.44))

    def test_bar_that_touched_both_is_a_stop(self):
        pos = {"opened_ts": 600, "stop": 10, "target": 20}
        self.assertEqual(T.closing_reason(pos, [{"t": 900, "o": 15, "h": 21, "l": 9, "c": 15}], 15, 0), ("stop", 10))

    def test_bars_from_before_the_buy_do_not_count(self):
        pos = {"opened_ts": 601, "stop": 10, "target": 20}
        self.assertIsNone(T.closing_reason(pos, [{"t": 600, "o": 15, "h": 21, "l": 9, "c": 15}], 15, 0))

    def test_end_of_day(self):
        self.b.step(); self.now = datetime.datetime(2026, 10, 19, 19, 55)
        self.assertFalse(self.b.step())
        self.assertEqual(self.trades()[0]["why"], "end of day")

    def test_emergency_stop(self):
        self.b.step()
        self.assertFalse(self.b.step(stop_now=True))
        self.assertEqual(self.trades()[0]["why"], "emergency stop")

    def test_restart_remembers_the_open_trade(self):
        self.b.step()
        again = self.new()
        self.assertEqual(again.pos["symbol"], "TSLA")
        self.assertIn("TSLA", again.done)

    def test_broken_answer_does_not_trade_or_crash(self):
        self.b.tool = lambda *a: (1, "", ["error"])
        self.assertTrue(self.b.step())
        self.assertIsNone(self.b.pos)


if __name__ == "__main__":
    unittest.main()
