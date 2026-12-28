#!/usr/bin/env python3
"""Trading bot: watches the short list, decides, and writes down what it would buy and sell.

The switch: "send_orders" in config.json. Only the value true sends orders, to the Alpaca PAPER account (broker.py).
Missing or anything else = DRY RUN: broker.py is not even loaded and no order is possible.

    python3 trade.py SHORT_LIST.json --skip CRWV,AVGO

The calculations are the skill's own scripts, copied next to this file:
entry.py > exit.py > timemachine.py > alerts.py quote > size.py > check.py

Rules added here (proposals of 2026-12-29): target 2R, average replay result above 0, one open trade
at a time, one try per stock per day, a signal at most 5 minutes old, a price at most 60 seconds old.
Emergency stop: create a file named STOP next to this file. An open trade is closed, then the bot ends.
"""
import argparse
import datetime
import fcntl
import json
import os
import shutil
import subprocess
import sys
import time

import entry as E

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET = "2R"
MAX_SIGNAL_MIN = 5
MAX_PRICE_AGE = 60
EVERY = 20           # seconds between looks
START = "09:45"      # New York time


class Failed(Exception):
    pass


def tool(name, args, cwd):
    """Run one skill script. Returns (exit code, output). Raises Failed when it gives no answer in time."""
    try:
        r = subprocess.run([sys.executable, os.path.join(HERE, name)] + args, cwd=cwd, capture_output=True,
                           text=True, timeout=120)
    except subprocess.TimeoutExpired:
        raise Failed("%s took too long" % name)
    with open(os.path.join(cwd, "tools.log"), "a") as f:
        f.write("$ %s %s -> %d\n%s%s\n" % (name, " ".join(args), r.returncode, r.stdout, r.stderr))
    return r.returncode, r.stdout, (r.stderr or r.stdout).strip().splitlines()[-1:] or ["no answer"]


def js(text, name):
    try:
        return json.loads(text)
    except ValueError:
        raise Failed("%s gave no readable answer" % name)


def read(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path) as f:
        return json.load(f)


def write(path, doc):
    with open(path + ".new", "w") as f:
        json.dump(doc, f, indent=1)
    os.replace(path + ".new", path)


def not_ok(news, today, symbols):
    """The stocks without a clear OK in today's news check. No file or an old file: all of them."""
    stocks = news["stocks"] if news and news.get("date") == today else {}
    return {s for s in symbols if (stocks.get(s) or {}).get("verdict") != "OK"}


def closing_reason(pos, bars, price, now_ts):
    """Has the open trade reached its stop or target? Returns (reason, price) or None.
    A bar that touched both counts as the stop. The bar in which we bought is judged by the live price only."""
    for b in bars:
        if b["t"] < pos["opened_ts"] or b["t"] % 300:
            continue
        if b["l"] <= pos["stop"]:
            return "stop", min(pos["stop"], b["o"])
        if b["h"] >= pos["target"]:
            return "target", pos["target"]
    if price <= pos["stop"]:
        return "stop", price
    if price >= pos["target"]:
        return "target", pos["target"]
    return None


class Bot:
    def __init__(self, run, symbols, config, run_tool=tool, chart=None, clock=None, broker=None):
        self.run, self.symbols, self.config = run, symbols, config
        self.tool = run_tool
        self.chart = chart or (lambda s: E.get_chart(s, "5m"))
        self.clock = clock or E.utc_now
        self.state = os.path.join(run, "broker.json")
        self.pos_file = os.path.join(run, "position.json")
        self.done_file = os.path.join(run, "done.json")
        self.done = read(self.done_file, {})          # symbol -> why it is finished for today
        self.pos = read(self.pos_file)
        self.last_say = {}
        self.broker = broker                          # None = dry run
        self.sending = broker is not None             # False: only look after a paper trade that is still open
        self.broker_no = self.broker_unsure = Failed
        if broker is not None:
            import broker as B
            self.broker_no, self.broker_unsure, self.fills, self.final = B.Refused, B.Unsure, B.fills, B.FINAL

    def ny(self):
        return E.to_eastern(self.clock())

    def say(self, text, key=None):
        """One line in the log. With a key, only when the text changed."""
        if key and self.last_say.get(key) == text:
            return
        self.last_say[key] = text
        line = "%s  %s" % (self.ny().strftime("%H:%M:%S"), text)
        print(line, flush=True)
        with open(os.path.join(self.run, "log.txt"), "a") as f:
            f.write(line + "\n")

    def finish(self, sym, why):
        self.done[sym] = why
        write(self.done_file, self.done)
        self.say("%s: %s" % (sym, why))

    def price(self, sym):
        """Newest price, its age in seconds, and the bars."""
        ch = self.chart(sym)
        if not ch["bars"] or not ch["data_time"]:
            raise Failed("no price for %s" % sym)
        return ch["bars"][-1]["c"], E.ts_of(self.clock()) - ch["data_time"], ch["bars"]

    # ---- steps 3 to 7
    def look(self, sym):
        d = os.path.join(self.run, sym)
        os.makedirs(os.path.join(d, "trader"), exist_ok=True)
        code, out, err = self.tool("entry.py", ["check", sym, "--write", "--json", "--config", self.config], d)
        r = js(out, "entry.py")
        if r["status"] == "expired":
            return self.finish(sym, "no breakout before the last entry time")
        if r["status"] != "triggered":
            return self.say("%s: %s" % (sym, r["reason"]), key=sym)
        t = r["trigger"]
        signal = "bar closed at %.2f, above the range high %.2f, at %s" % (t["price"], r["level"], t["time"])
        if self.pos:
            return self.finish(sym, "%s, but a trade is already open: skipped" % signal)
        if r["minutes_since"] > MAX_SIGNAL_MIN:
            return self.finish(sym, "%s, %d minutes ago: too old, skipped" % (signal, r["minutes_since"]))
        self.say("%s: SIGNAL, %s" % (sym, signal), key="signal" + sym)
        self.decide(sym, d)

    def decide(self, sym, d):
        code, out, err = self.tool("exit.py", ["plan", "--target", TARGET, "--write", "--json", "--config", self.config], d)
        if code:
            return self.finish(sym, "no trade, exit plan refused: %s" % err[0])
        plan = js(out, "exit.py")
        code, out, err = self.tool("timemachine.py", ["run", "--json", "--until", plan["flat_by"]], d)
        if code:
            raise Failed("no replay yet: %s" % err[0])    # late data: the signal stays valid for 5 minutes
        mc = js(out, "timemachine.py")["mc"]
        odds = "target first %.0f%%, stop first %.0f%%, average result %+.2fR" % (
            100 * mc["p_target"], 100 * mc["p_stop"], mc["avg_R"])
        if mc["avg_R"] <= 0:
            return self.finish(sym, "no trade, odds not good enough (%s)" % odds)
        self.say("%s: odds OK (%s)" % (sym, odds))
        price, age, _ = self.price(sym)
        if age > MAX_PRICE_AGE:
            return self.finish(sym, "no trade, the price is %d seconds old" % age)
        code, out, err = self.tool("alerts.py", ["quote", sym, "--write", "--json"], d)
        if code:
            return self.finish(sym, "no trade, no fresh price: %s" % err[0])
        code, out, err = self.tool("size.py", ["--write", "--json", "--config", self.config], d)
        if code or not js(out, "size.py").get("orders"):
            return self.finish(sym, "no trade, budget refused: %s" % err[0])
        code, out, err = self.tool("check.py", ["--json", "--config", self.config, "--state", self.state], d)
        res = js(out, "check.py").get("results") or []
        if code or len(res) != 1 or res[0]["verdict"] != "PASS":
            return self.finish(sym, "no trade, risk BLOCK: %s" % ("; ".join(res[0]["reasons"]) if res else err[0]))
        order = read(os.path.join(d, "trader", "orders.json"))["orders"][0]
        (self.buy if self.sending else self.open)(sym, order, res[0], plan, price)

    # ---- step 8, dry run
    def open(self, sym, order, risk, plan, price):
        now = self.clock()
        ts = E.ts_of(now)
        self.pos = {"symbol": sym, "qty": int(order["qty"]), "entry": price, "stop": plan["stop"],
                    "target": plan["target"], "flat_by": plan["flat_by"], "opened_ts": ts, "max_loss": risk["max_loss"]}
        write(self.pos_file, self.pos)
        self.record(sym, order, risk, "DRY RUN, nothing was sent")
        self.finish(sym, "WOULD BUY %s at %.2f, stop %.2f, target %.2f, max loss $%.2f" % (
            order["qty"], price, plan["stop"], plan["target"], risk["max_loss"]))

    def record(self, sym, order, risk, note):
        """For the daily limits in check.py."""
        st = read(self.state, {"orders": []})
        st["orders"].append({"at": self.ny().isoformat(), "date": self.ny().date().isoformat(), "symbol": sym,
                             "side": "buy", "kind": "entry", "qty": order["qty"], "max_loss": risk["max_loss"],
                             "fingerprint": risk["fingerprint"], "status": "placed", "note": note})
        write(self.state, st)

    # ---- step 8, orders to the paper account
    def buy(self, sym, order, risk, plan, price):
        """Saved before it is sent, so a crash or a lost connection can never lead to a second order."""
        cid = "bot-%s-%s" % (self.ny().date().isoformat(), sym)
        self.pos = {"symbol": sym, "qty": int(order["qty"]), "entry": price, "stop": plan["stop"], "target": plan["target"],
                    "flat_by": plan["flat_by"], "opened_ts": E.ts_of(self.clock()), "max_loss": risk["max_loss"],
                    "paper": True, "client_id": cid, "state": "sent"}
        write(self.pos_file, self.pos)
        self.record(sym, order, risk, "PAPER order " + cid)
        self.finish(sym, "BUY %s sent, stop %.2f, target %.2f, max loss $%.2f" % (order["qty"], plan["stop"], plan["target"], risk["max_loss"]))
        try:
            self.broker.buy(order, cid)
        except self.broker_no as e:
            self.forget("not bought, %s" % e)
        except self.broker_unsure as e:
            self.say("%s: %s. Looking the order up, not sending it again" % (sym, e))

    def forget(self, why):
        sym, self.pos = self.pos["symbol"], None
        os.remove(self.pos_file)
        self.finish(sym, why)

    # ---- step 9, paper account: Alpaca holds the stop and the target, so this needs no Yahoo prices
    def watch_paper(self, stop_now=False):
        p, b = self.pos, self.broker
        sym = p["symbol"]
        o = b.find(p["client_id"])
        if not o:
            if E.ts_of(self.clock()) - p["opened_ts"] < 60:
                return self.say("%s: the order is not at Alpaca yet" % sym, key="pos")
            return self.forget("not bought, the order never arrived")
        qty, entry = self.fills(o)
        legs = o.get("legs") or []
        if not qty and o["status"] in self.final:
            return self.forget("not bought, Alpaca says: %s" % o["status"])
        if qty and p["state"] == "sent":
            p.update(state="open", qty=qty, entry=entry)
            write(self.pos_file, p)
            self.say("%s: BOUGHT %d at %.2f" % (sym, qty, entry))
        out_id = p["client_id"] + "-out%d" % p.get("tries", 0)
        why = "emergency stop" if stop_now else "end of day" if self.ny().strftime("%H:%M") >= p["flat_by"] else None
        if (why or p.get("closing")) and not self.sold(legs, p, qty):
            p["closing"] = p.get("closing") or why
            p["tries"] = p.get("tries", 0) + 1                 # a new number for every try, saved first
            write(self.pos_file, p)
            out_id = p["client_id"] + "-out%d" % p["tries"]
            self.say("%s: closing (%s)" % (sym, p["closing"]))
            if not b.close(sym, out_id):
                raise Failed("%s is not closed yet" % sym)
            o = b.find(p["client_id"])
            qty, entry = self.fills(o)
            legs = o.get("legs") or []
            if not qty:
                return self.forget("not bought, canceled in time")
            p.update(qty=qty, entry=entry)
        outs = legs + [b.find(p["client_id"] + "-out%d" % i) for i in range(1, p.get("tries", 0) + 1)]
        n, at = self.fills(*outs)
        if qty and n >= qty and o["status"] in self.final:
            leg = next((x for x in legs if float(x.get("filled_qty") or 0) > 0), None)
            reason = p.get("closing") if not leg else "stop" if leg["type"].startswith("stop") else "target"
            return self.close_book(at, reason, dry=False)
        if qty and b.position(sym) == 0:
            p["gone"] = p.get("gone", 0) + 1
            if p["gone"] >= 3:
                return self.forget("sold outside the bot, look at Alpaca for the price")
        self.say("%s: open at Alpaca, bought %s at %s" % (sym, qty, entry), key="pos")

    def sold(self, legs, p, qty):
        return bool(qty) and self.fills(*legs)[0] >= qty

    def close_book(self, at, why, dry):
        p = self.pos
        result = round((at - p["entry"]) * p["qty"], 2)
        with open(os.path.join(self.run, "trades.jsonl"), "a") as f:
            f.write(json.dumps(dict(p, exit=at, why=why, result=result, closed=self.ny().isoformat(), dry_run=dry)) + "\n")
        self.pos = None
        os.remove(self.pos_file)
        self.say("%s: %s %d at %.2f (%s), result %+.2f$" % (p["symbol"], "WOULD SELL" if dry else "SOLD", p["qty"], at, why, result))

    # ---- step 9, dry run
    def watch(self, stop_now=False):
        p = self.pos
        if p.get("paper"):
            return self.watch_paper(stop_now)
        price, age, bars = self.price(p["symbol"])
        hit = closing_reason(p, bars, price, E.ts_of(self.clock()))
        if not hit and stop_now:
            hit = "emergency stop", price
        if not hit and self.ny().strftime("%H:%M") >= p["flat_by"]:
            hit = "end of day", price
        if not hit:
            return self.say("%s: open, price %.2f, now %+.2f$" % (p["symbol"], price, (price - p["entry"]) * p["qty"]), key="pos")
        self.close_book(hit[1], hit[0], dry=True)

    def step(self, stop_now=False):
        """One look at everything. Returns False when the day is finished."""
        if self.pos:
            self.safe(self.pos["symbol"], lambda: self.watch(stop_now))
        if stop_now:
            return bool(self.pos)
        for s in self.symbols:
            if s not in self.done:
                self.safe(s, lambda: self.look(s))
        return bool(self.pos) or any(s not in self.done for s in self.symbols)

    def safe(self, sym, work):
        try:
            work()
        except (Failed, E.EntryError, OSError, KeyError, ValueError, TypeError, self.broker_no, self.broker_unsure) as e:
            self.say("%s: problem, trying again: %s" % (sym, e), key="err" + sym)


def make_broker():
    import broker
    return broker.Broker()


def main(argv=None):
    ap = argparse.ArgumentParser(description="Dry run, unless send_orders is true in config.json")
    ap.add_argument("short_list")
    ap.add_argument("--skip", default="", help="stocks to leave out because of news, e.g. CRWV,AVGO")
    ap.add_argument("--news", help="the file from news_check.py: only stocks with OK are watched")
    ap.add_argument("--until", help="end at this New York time, HH:MM (an open trade is closed)")
    a = ap.parse_args(argv)
    lock = open(os.path.join(HERE, ".trade.lock"), "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        sys.exit("The trading program is already running")
    now = E.to_eastern(E.utc_now())
    today = now.date()
    ok, why = E.trading_day(today)
    if not ok:
        sys.exit("The market is closed today: %s" % why)
    if today.isoformat() in E.NYSE_EARLY_CLOSE:
        sys.exit("Early close today. The skill has known time errors on these days, so the bot does not trade")
    doc = read(a.short_list)
    if not doc or doc.get("date") != today.isoformat():
        sys.exit("The short list is not from today")
    skip = {s.strip().upper() for s in a.skip.split(",") if s.strip()}
    if a.news:
        skip |= not_ok(read(a.news), today.isoformat(), [h["symbol"] for h in doc["hits"]])
    run = os.path.join(HERE, "runs", "trade-%s" % today.isoformat())
    os.makedirs(run, exist_ok=True)
    if a.news and os.path.exists(a.news):
        shutil.copy(a.news, os.path.join(run, "news.json"))      # for the report
    config = os.path.join(run, "config.json")
    if not os.path.exists(config):
        shutil.copy(os.path.join(HERE, "config.json"), config)
    symbols = [h["symbol"] for h in doc["hits"] if h["symbol"] not in skip]
    sending = read(config).get("send_orders") is True
    left = read(os.path.join(run, "position.json")) or {}
    bot = Bot(run, symbols, config, broker=make_broker() if sending or left.get("paper") else None)
    if not sending:
        bot.sending = False
    bot.say(("PAPER ORDERS ON." if sending else "DRY RUN, no orders.") + " Watching %s. Skipped because of news: %s" % (
        ", ".join(symbols), ", ".join(sorted(skip)) or "none"))
    halt = os.path.join(HERE, "STOP")
    argv = list(sys.argv[1:] if argv is None else argv)
    write(os.path.join(run, "start.json"), {"pid": os.getpid(), "cwd": os.getcwd(), "args": argv})   # guard.py restarts with this
    alive = os.path.join(run, "alive")
    open(alive, "w").close()
    if bot.ny().strftime("%H:%M") < START:
        bot.say("Waiting until %s, when the range of the first 15 minutes is ready" % START)
    while bot.ny().strftime("%H:%M") < START and not os.path.exists(halt):
        time.sleep(5)
        os.utime(alive)
    while True:
        t0 = time.time()
        os.utime(alive)
        stop_now = os.path.exists(halt) or bool(a.until and bot.ny().strftime("%H:%M") >= a.until)
        if bot.ny().strftime("%H:%M") >= "16:00":
            bot.say("The market is closed. Still open: %s" % (bot.pos["symbol"] if bot.pos else "nothing"))
            break
        if not bot.step(stop_now):
            break
        time.sleep(max(1, EVERY - (time.time() - t0)))
    trades = [json.loads(x) for x in open(os.path.join(run, "trades.jsonl"))] if os.path.exists(os.path.join(run, "trades.jsonl")) else []
    bot.say("FINISHED. %d trade(s), result %+.2f$ (%s)" % (len(trades), sum(t["result"] for t in trades), "paper orders" if sending else "dry run"))


if __name__ == "__main__":
    main()
