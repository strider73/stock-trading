#!/usr/bin/env python3
"""Trading bot: the only part that talks to Alpaca. PAPER account only: the address is fixed, there is no live setting.

It can buy with stop and target attached (a bracket), look up an order, and close one stock.
The keys come from alpaca.env next to this file. They are never printed.

    python3 broker.py status      read only: account, open trades, open orders
"""
import json
import os
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
PAPER = "https://paper-api.alpaca.markets"
FINAL = ("filled", "canceled", "expired", "rejected", "done_for_day", "replaced")


class Refused(Exception):
    """Alpaca answered no. Nothing happened."""


class Unsure(Exception):
    """No clear answer. The order may or may not have arrived: look it up, never send it again."""


def load_keys(path=os.path.join(HERE, "alpaca.env")):
    with open(path) as f:
        k = dict(x.strip().split("=", 1) for x in f if "=" in x and not x.startswith("#"))
    if not k["ALPACA_API_KEY"].startswith("PK"):
        raise Refused("this is not a paper key")
    return k


def http(method, path, body, keys):
    """(status, answer). Raises Unsure when the connection fails."""
    req = urllib.request.Request(PAPER + path, method=method, data=json.dumps(body).encode() if body else None, headers={
        "APCA-API-KEY-ID": keys["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": keys["ALPACA_SECRET_KEY"],
        "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, json.loads(r.read() or b"null")
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read() or b"null")
        except ValueError:
            return e.code, None
    except (urllib.error.URLError, socket.timeout, OSError, ValueError) as e:
        raise Unsure("no connection to Alpaca: %s" % type(e).__name__)


class Broker:
    def __init__(self, keys=None, call=http, sleep=time.sleep):
        self.keys, self._call, self.sleep = keys or load_keys(), call, sleep

    def call(self, method, path, body=None, missing=False):
        code, doc = self._call(method, path, body, self.keys)
        if code < 300:
            return doc
        if code == 404 and missing:
            return None
        text = "Alpaca said %d: %s" % (code, (doc or {}).get("message", "") if isinstance(doc, dict) else "")
        raise (Unsure if code >= 500 or code in (408, 429) else Refused)(text)

    # ---- look
    def position(self, symbol):
        """Shares held now."""
        p = self.call("GET", "/v2/positions/" + urllib.parse.quote(symbol), missing=True)
        return int(float(p["qty"])) if p else 0

    def open_orders(self, symbol):
        q = urllib.parse.urlencode({"status": "open", "symbols": symbol, "nested": "false", "limit": 100})
        return self.call("GET", "/v2/orders?" + q)

    def find(self, client_id):
        """The order with our own number, with its stop and target, or None when it never arrived."""
        o = self.call("GET", "/v2/orders:by_client_order_id?" + urllib.parse.urlencode({"client_order_id": client_id}), missing=True)
        return self.call("GET", "/v2/orders/%s?nested=true" % o["id"]) if o else None

    def bot_positions(self):
        """[(symbol, shares, day)] that the bot itself bought, asked from Alpaca and not from our own files.
        A stock whose last buy was not made by the bot is left alone."""
        out = []
        for p in self.call("GET", "/v2/positions"):
            q = urllib.parse.urlencode({"status": "closed", "symbols": p["symbol"], "side": "buy", "direction": "desc", "limit": 100})
            buys = [o for o in self.call("GET", "/v2/orders?" + q) if o["side"] == "buy" and float(o.get("filled_qty") or 0) > 0]
            if buys and buys[0]["client_order_id"].startswith("bot-"):
                out.append((p["symbol"], int(float(p["qty"])), buys[0]["client_order_id"][4:14]))
        return out

    # ---- buy
    def ready(self, symbol):
        """Raises Refused unless this is the paper account, free to trade, and holds nothing of this stock."""
        a = self.call("GET", "/v2/account")
        if not str(a.get("account_number", "")).startswith("PA"):
            raise Refused("this is not a paper account")
        if a.get("status") != "ACTIVE" or a.get("trading_blocked") or a.get("account_blocked") or a.get("trade_suspended_by_user"):
            raise Refused("the account may not trade now")
        if self.position(symbol) or self.open_orders(symbol):
            raise Refused("the account already has %s" % symbol)

    def buy(self, order, client_id):
        """Send one bracket order from size.py, exactly once."""
        qty = str(order.get("qty", ""))
        stop, target = order.get("stop_loss_stop_price"), order.get("take_profit_limit_price")
        if not (order.get("side") == "buy" and qty.isdigit() and int(qty) > 0 and order.get("type") == "market"
                and order.get("time_in_force") == "day" and stop and target and 0 < float(stop) < float(target)):
            raise Refused("not a complete buy order with stop and target")
        self.ready(order["symbol"])
        return self.call("POST", "/v2/orders", {
            "symbol": order["symbol"], "side": "buy", "qty": qty, "type": "market", "time_in_force": "day",
            "order_class": "bracket", "stop_loss": {"stop_price": str(stop)}, "take_profit": {"limit_price": str(target)},
            "client_order_id": client_id})

    # ---- sell
    def close(self, symbol, client_id):
        """Cancel the open orders of this stock, then sell what is held. Safe to call again after a failure.
        True when nothing is left."""
        for o in self.open_orders(symbol):
            try:
                self.call("DELETE", "/v2/orders/" + o["id"], missing=True)
            except Refused:
                pass            # already filled or canceled: the next look shows it
        for _ in range(20):
            if not self.open_orders(symbol):
                break
            self.sleep(0.5)
        else:
            raise Unsure("the open orders of %s are not canceled yet" % symbol)
        qty = self.position(symbol)
        if qty > 0:
            self.call("POST", "/v2/orders", {"symbol": symbol, "side": "sell", "qty": str(qty), "type": "market",
                                             "time_in_force": "day", "position_intent": "sell_to_close", "client_order_id": client_id})
            for _ in range(20):
                if not self.position(symbol):
                    break
                self.sleep(0.5)
        return self.position(symbol) == 0 and not self.open_orders(symbol)


def fills(*orders):
    """(shares, average price) of what was really filled."""
    got = [(float(o["filled_qty"]), float(o["filled_avg_price"])) for o in orders if o and float(o.get("filled_qty") or 0) > 0]
    n = sum(q for q, _ in got)
    return int(n), round(sum(q * p for q, p in got) / n, 4) if n else None


def main():
    if sys.argv[1:] != ["status"]:
        sys.exit("usage: broker.py status")
    b = Broker()
    a = b.call("GET", "/v2/account")
    print("Paper account %s, cash $%s" % (a["status"], a["cash"]))
    print("Open trades: %s" % (", ".join("%s %s" % (p["qty"], p["symbol"]) for p in b.call("GET", "/v2/positions")) or "none"))
    print("Open orders: %d" % len(b.call("GET", "/v2/orders?status=open")))


if __name__ == "__main__":
    main()
