"""Tests for the decision check. No network. Run: PYTHONPATH=.claude/skills/trader-entry python3 bot/test_decisions.py"""
import csv
import datetime
import json
import os
import tempfile
import unittest

import decisions as D

DAY = datetime.date(2026, 10, 19)
OPEN = 1792416600                       # 9:30 New York
CFG = {"budget": 5000, "cash_buffer_pct": 10, "max_position_pct": 75, "max_order_usd": 4000, "max_loss_per_trade_usd": 50, "flat_by": "15:55"}


def chart(*later, trigger=364.18):
    """TSLA: range 354.47 to 362.18, signal at 9:50. later = (low, high) of the bars after it."""
    bars = [(354.47, 362.18), (356, 361), (356, 361), (360, 364.5)] + list(later)
    bars += [(363, 365)] * (78 - len(bars))
    out = [{"t": OPEN + 300 * i, "o": 364.0, "l": l, "h": h, "c": 361.0, "v": 1} for i, (l, h) in enumerate(bars)]
    out[3]["c"] = trigger
    return {"symbol": "TSLA", "bars": out, "data_time": OPEN + 300 * 78, "prev_close": 1}


class Decisions(unittest.TestCase):
    def trade(self, *later):
        return D.if_bought(chart(*later), DAY, dict(D.E.DEFAULTS, **CFG))

    def test_same_plan_as_the_bot(self):
        t = self.trade((358, 365))
        self.assertEqual((t["entry"], t["stop"], t["target"], t["qty"]), (364.18, 358.32, 375.90, 8))
        self.assertEqual((t["how"], t["r"], t["usd"]), ("stop", -1.0, -46.88))

    def test_target_end_of_day_and_both(self):
        t = self.trade((363, 376))
        self.assertEqual((t["how"], t["usd"]), ("target", 93.76))
        t = self.trade()
        self.assertEqual((t["how"], t["exit"], t["usd"]), ("end of day", 364.0, -1.44))
        self.assertEqual(self.trade((358, 376))["how"], "stop")

    def test_no_signal(self):
        self.assertIsNone(D.if_bought(chart(trigger=361), DAY, dict(D.E.DEFAULTS, **CFG)))

    def day(self, charts, trades=(), done=None, news=None):
        with tempfile.TemporaryDirectory() as run:
            for name, doc in (("config.json", CFG), ("done.json", done or {}), ("news.json", {"stocks": news or {}})):
                with open(os.path.join(run, name), "w") as f:
                    json.dump(doc, f)
            with open(os.path.join(run, "trades.jsonl"), "w") as f:
                f.writelines(json.dumps(t) + "\n" for t in trades)
            return D.judge(run, DAY, list(charts), lambda s: charts[s])

    def test_right_and_wrong(self):
        r = self.day({"AAA": chart((358, 365)), "BBB": chart((363, 376)), "CCC": chart(trigger=361), "DDD": chart()},
                     trades=[{"symbol": "DDD", "why": "target", "result": 20.0}], done={"AAA": "no trade, odds not good enough"},
                     news={"BBB": {"verdict": "SKIP", "reason": "bad <news>"}})
        got = {i["symbol"]: (i["bought"], i["right"], i["why"]) for i in r["decisions"]}
        self.assertEqual(got, {"DDD": (True, True, ""), "AAA": (False, True, "odds"), "BBB": (False, False, "news: bad <news>")})
        row = D.overview([r])[0]
        self.assertEqual((row["trades_usd"], row["saved_usd"], row["day_usd"], row["day"]), (20.0, -46.88, -26.88, "wrong"))
        self.assertIn("bad &lt;news&gt;", D.as_html(r, [row]))

    def test_missing_prices_do_not_stop_the_rest(self):
        r = self.day({"AAA": None, "BBB": chart((358, 365))})
        self.assertEqual((len(r["decisions"]), len(r["missing"])), (1, 1))

    def test_history_grows_and_a_day_is_never_counted_twice(self):
        def one(date, usd):
            return {"date": date, "missing": [], "decisions": [] if usd is None else [
                {"symbol": "X", "bought": False, "right": usd <= 0, "usd": usd, "why": "odds", "how": "stop"}]}
        with tempfile.TemporaryDirectory() as d:
            for date, usd in (("2026-12-29", 5.0), ("2026-12-28", -20.5), ("2026-12-30", None), ("2026-12-29", 7.0)):
                rows = D.store(d, one(date, usd))
            self.assertEqual([(r["date"], r["day"]) for r in rows], [("2026-12-28", "right"), ("2026-12-29", "wrong"), ("2026-12-30", "no signal")])
            self.assertEqual((rows[-1]["days_right"], rows[-1]["days_wrong"], rows[-1]["total_usd"]), (1, 1, 13.5))
            with open(os.path.join(d, "history.csv")) as f:
                self.assertEqual(len(list(csv.DictReader(f))), 3)


if __name__ == "__main__":
    unittest.main()
