"""Tests for the order code against a made-up Alpaca. No network, no keys.
Run: PYTHONPATH=.claude/skills/trader-entry python3 bot/test_broker.py"""
import datetime
import json
import os
import subprocess
import sys
import tempfile
import unittest
import urllib.parse

import broker as B
import trade as T
from test_trade import NOW, Fake

ORDER = {"symbol": "TSLA", "side": "buy", "qty": "8", "type": "market", "time_in_force": "day",
         "stop_loss_stop_price": "358.32", "take_profit_limit_price": "375.90"}


class Alpaca:
    """Behaves like the paper account, as far as the bot uses it."""
    def __init__(self):
        self.orders, self.held, self.price, self.log = [], 0, 364.20, []
        self.account = {"account_number": "PA1", "status": "ACTIVE"}
        self.fill, self.lose, self.refuse, self.down = True, None, None, False

    def new(self, body, **kw):
        o = dict(id="o%d" % len(self.orders), client_order_id=body.get("client_order_id"), symbol=body["symbol"], side=body["side"],
                 qty=body["qty"], type=body["type"], status="new", filled_qty="0", filled_avg_price=None, parent=None)
        o.update(kw)
        self.orders.append(o)
        return o

    def done(self, o, price):
        n = int(o["qty"])
        self.held += n if o["side"] == "buy" else -n
        assert self.held >= 0, "sold more than it had"
        o.update(status="filled", filled_qty=str(n), filled_avg_price=str(price))
        if o["parent"] is not None:                      # stop and target cancel each other
            for x in self.orders:
                if x["parent"] == o["parent"] and x is not o:
                    x["status"] = "canceled"

    def leg(self, kind):
        self.done(next(o for o in self.orders if o["parent"] and o["type"] == kind), 358.10 if kind == "stop" else 375.90)

    def is_open(self, o):
        return o["status"] not in B.FINAL

    def __call__(self, method, path, body, keys):
        self.log.append((method, path))
        if self.down:
            raise B.Unsure("no connection")
        url = urllib.parse.urlparse(path)
        q = dict(urllib.parse.parse_qsl(url.query))
        if url.path == "/v2/account":
            return 200, self.account
        if url.path == "/v2/positions":
            return 200, [{"symbol": "TSLA", "qty": str(self.held)}] if self.held else []
        if url.path.startswith("/v2/positions/"):
            return (200, {"qty": str(self.held)}) if self.held else (404, None)
        if method == "DELETE":
            o = next(o for o in self.orders if o["id"] == url.path.split("/")[-1])
            if not self.is_open(o):
                return 422, {"message": "not cancelable"}
            for x in self.orders:
                if self.is_open(x) and (x is o or x["parent"] == o["id"] or (o["parent"] and x["parent"] == o["parent"])):
                    x["status"] = "canceled"
            return 204, None
        if method == "POST":
            if self.refuse:
                return self.refuse
            if self.lose == "before":
                self.lose = None
                raise B.Unsure("lost before it arrived")
            if any(o["client_order_id"] == body["client_order_id"] for o in self.orders):
                return 422, {"message": "client_order_id must be unique"}
            if body["side"] == "sell" and any(self.is_open(o) and o["side"] == "sell" for o in self.orders):
                return 403, {"message": "insufficient qty available"}
            o = self.new(body)
            if "stop_loss" in body:
                self.new(dict(body, side="sell", type="stop", client_order_id="l1"), parent=o["id"], status="held")
                self.new(dict(body, side="sell", type="limit", client_order_id="l2"), parent=o["id"], status="held")
            if self.fill:
                self.done(o, self.price)
            if self.lose == "after":
                self.lose = None
                raise B.Unsure("lost after it arrived")
            return 200, o
        if url.path == "/v2/orders:by_client_order_id":
            o = next((o for o in self.orders if o["client_order_id"] == q["client_order_id"]), None)
            return (200, o) if o else (404, None)
        if url.path == "/v2/orders":
            return 200, [o for o in reversed(self.orders) if self.is_open(o) == (q["status"] == "open")]
        o = next(o for o in self.orders if o["id"] == url.path.split("/")[-1])
        return 200, dict(o, legs=[x for x in self.orders if x["parent"] == o["id"]] or None)


class Orders(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.now, self.al, self.f = NOW, Alpaca(), RealOrder()
        self.b = self.new()

    def tearDown(self):
        self.tmp.cleanup()

    def new(self):
        chart = lambda s: {"bars": [{"t": 1, "o": 364.18, "h": 364.18, "l": 364.18, "c": 364.18}], "data_time": T.E.ts_of(self.now) - 2}
        return T.Bot(self.tmp.name, ["TSLA"], "c", self.f, chart, lambda: self.now, B.Broker({"k": 1}, self.al, lambda s: None))

    def trade(self):
        with open(os.path.join(self.tmp.name, "trades.jsonl")) as f:
            rows = [json.loads(x) for x in f]
        self.assertEqual(len(rows), 1)
        self.assertFalse(rows[0]["dry_run"])
        self.assertEqual((self.al.held, [o for o in self.al.orders if self.al.is_open(o)]), (0, []))
        self.assertIsNone(self.b.pos)
        return rows[0]["why"], rows[0]["entry"], rows[0]["exit"], rows[0]["result"]

    def buys(self):
        return sum(1 for o in self.al.orders if o["side"] == "buy")

    def later(self, **kw):
        self.now += datetime.timedelta(**kw)

    def test_target_and_stop_use_the_real_prices(self):
        for kind, want in (("limit", ("target", 364.20, 375.90, 93.6)), ("stop", ("stop", 364.20, 358.10, -48.8))):
            with self.subTest(kind):
                self.tearDown(); self.setUp()
                self.b.step(); self.b.step()
                self.assertEqual((self.al.held, self.b.pos["entry"]), (8, 364.20))
                self.al.leg(kind)
                self.assertFalse(self.b.step())
                self.assertEqual(self.trade(), want)

    def test_end_of_day_cancels_first_then_sells(self):
        self.b.step(); self.b.step()
        self.now, self.al.price = datetime.datetime(2026, 10, 19, 19, 55), 366.0
        self.b.step()
        self.assertEqual(self.trade(), ("end of day", 364.20, 366.0, 14.4))

    def test_emergency_stop(self):
        self.b.step()
        self.assertFalse(self.b.step(stop_now=True))
        self.assertEqual(self.trade()[0], "emergency stop")

    def test_answer_lost_after_the_buy_arrived(self):
        self.al.lose = "after"
        self.b.step(); self.b.step()
        self.assertEqual((self.buys(), self.b.pos["state"]), (1, "open"))

    def test_buy_that_never_arrived_is_not_sent_again(self):
        self.al.lose = "before"
        self.b.step(); self.b.step()
        self.assertIsNotNone(self.b.pos)
        self.later(seconds=61); self.b.step()
        self.assertIsNone(self.b.pos)
        self.assertEqual(self.buys(), 0)

    def test_answer_lost_while_selling(self):
        for lose in ("before", "after"):
            with self.subTest(lose):
                self.tearDown(); self.setUp()
                self.b.step(); self.b.step()
                self.al.lose = lose
                self.b.step(stop_now=True); self.b.step(stop_now=True)
                self.assertEqual(self.trade()[0], "emergency stop")

    def test_connection_down_then_back(self):
        self.b.step(); self.b.step()
        self.al.down = True
        self.now = datetime.datetime(2026, 10, 19, 19, 55)
        self.assertTrue(self.b.step())
        self.al.down = False
        self.b.step()
        self.assertEqual(self.trade()[0], "end of day")

    def test_crash_and_restart(self):
        self.b.step()
        self.b = self.new()
        self.b.step()
        self.assertEqual((self.buys(), self.b.pos["state"]), (1, "open"))

    def test_refused(self):
        self.al.refuse = (403, {"message": "insufficient buying power"})
        self.b.step()
        self.assertIsNone(self.b.pos)
        self.assertIn("insufficient buying power", self.b.done["TSLA"])

    def test_not_filled_and_stopped(self):
        self.al.fill = False
        self.b.step(); self.b.step(stop_now=True)
        self.assertIsNone(self.b.pos)
        self.assertEqual(self.al.held, 0)

    def test_never_without_stop_target_or_paper_account(self):
        b = B.Broker({"k": 1}, self.al, lambda s: None)
        for bad in ({"stop_loss_stop_price": None}, {"take_profit_limit_price": None}, {"side": "sell"}, {"qty": "0"}, {"qty": "1.5"},
                    {"stop_loss_stop_price": "380"}):
            self.assertRaises(B.Refused, b.buy, dict(ORDER, **bad), "x")
        self.al.account = {"account_number": "123", "status": "ACTIVE"}
        self.assertRaises(B.Refused, b.buy, ORDER, "x")
        self.al.account, self.al.held = {"account_number": "PA1", "status": "ACTIVE"}, 3
        self.assertRaises(B.Refused, b.buy, ORDER, "x")
        self.assertEqual(self.al.orders, [])

    def test_only_the_paper_address(self):
        with open(B.__file__) as f:
            text = f.read()
        self.assertEqual(text.count("https://"), 1)
        self.assertIn('PAPER = "https://paper-api.alpaca.markets"', text)

    def test_switch_is_off_unless_true(self):
        code = "import sys, trade; sys.exit('broker' in sys.modules)"
        env = dict(os.environ, PYTHONPATH=os.pathsep.join([os.path.dirname(os.path.abspath(T.__file__)), os.path.dirname(T.E.__file__)]))
        self.assertEqual(subprocess.run([sys.executable, "-c", code], env=env).returncode, 0)
        for value in ({}, {"send_orders": False}, {"send_orders": "true"}, {"send_orders": 1}, {"send_orders": None}):
            self.assertFalse(value.get("send_orders") is True)


class RealOrder(Fake):
    """The made-up skill scripts, but with a complete order from the budget step."""
    def __call__(self, name, args, cwd):
        r = super().__call__(name, args, cwd)
        if name == "size.py":
            with open(os.path.join(cwd, "trader", "orders.json"), "w") as f:
                json.dump({"orders": [ORDER]}, f)
        return r


if __name__ == "__main__":
    unittest.main()
