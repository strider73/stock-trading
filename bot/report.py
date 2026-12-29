#!/usr/bin/env python3
"""Trading bot: the result of the day, as one JSON line for the n8n email. Reads files only.

report.py            today (New York)
report.py --date D   another day
"""
import argparse
import datetime
import fcntl
import html
import json
import os
import sys
import time

import entry as E

HERE = os.path.dirname(os.path.abspath(__file__))
T = "<table border=1 cellpadding=6 style='border-collapse:collapse'>%s</table>"


def read(path, default):
    if not os.path.exists(path):
        return default
    with open(path) as f:
        return f.read()


def after_news(run):
    """What the price did after each news decision: first price of the day to the last. To improve the rules later."""
    news = json.loads(read(os.path.join(run, "news.json"), "null"))
    if not news:
        return ""
    rows = ""
    for s, d in news["stocks"].items():
        try:
            bars = E.get_chart(s, "5m", day=datetime.date.fromisoformat(news["date"]))["bars"]
            move = "%+.1f%%" % (100 * (bars[-1]["c"] / bars[0]["o"] - 1))
        except Exception:
            move = "no price"
        rows += "<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (html.escape(s), d["verdict"], move, html.escape(d["reason"]))
        with open(os.path.join(HERE, "news-results.jsonl"), "a") as f:
            f.write(json.dumps({"date": news["date"], "symbol": s, "verdict": d["verdict"], "rule": d["rule"], "move": move}) + "\n")
    return "<p>News check, and what the price did from open to close:</p>" + T % ("<tr><th>Stock</th><th>News</th><th>Price</th><th>Reason</th></tr>" + rows)


def guard_lines(folder, day, now):
    """What guard.py had to do today, and whether it runs at all."""
    lines = [x for x in read(os.path.join(folder, "guard.log"), "").splitlines() if x.startswith(day)]
    alive = os.path.join(folder, "guard.alive")
    if not os.path.exists(alive) or now - os.path.getmtime(alive) > 180:
        lines.append("it is not running, so nobody checks that everything is sold")
    return lines


def is_running(path):
    """trade.py holds this lock as long as it lives."""
    if not os.path.exists(path):
        return False
    with open(path) as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return False
        except OSError:
            return True


def build(run, day, running, halted, guard=()):
    """(ok, subject, html) from the files of one day."""
    esc = html.escape
    log = read(os.path.join(run, "log.txt"), "").strip().splitlines()
    trades = [json.loads(x) for x in read(os.path.join(run, "trades.jsonl"), "").splitlines()]
    done = json.loads(read(os.path.join(run, "done.json"), "{}"))
    left = json.loads(read(os.path.join(run, "position.json"), "null"))
    problems = []
    if not log:
        problems.append("The trading program did not run today.")
    elif "FINISHED" not in log[-1]:
        problems.append("The trading program is still running." if running else "The trading program stopped too early. Last line: " + log[-1])
    if left:
        problems.append("%s is still open %s." % (left["symbol"], "at ALPACA: look at it now" if left.get("paper") else "in the practice run"))
    if halted:
        problems.append("The STOP file is there: the bot does nothing until you remove it.")
    paper = any("PAPER ORDERS ON" in x for x in log) or any(not t.get("dry_run", True) for t in trades)
    problems += ["Guard: " + x for x in guard]
    total = sum(t["result"] for t in trades)
    body = "".join("<p><b>WARNING: %s</b></p>" % esc(p) for p in problems)
    body += "<p>%s %d trade(s), result <b>%+.2f$</b>.</p>" % (
        "Orders on the Alpaca paper account, virtual money." if paper else "Practice run, no orders were placed.", len(trades), total)
    if trades:
        body += T % ("<tr><th>Stock</th><th>Shares</th><th>Buy</th><th>Sell</th><th>Why</th><th>Result</th></tr>" + "".join(
            "<tr><td>%s</td><td>%d</td><td>%.2f</td><td>%.2f</td><td>%s</td><td>%+.2f$</td></tr>" % (
                esc(t["symbol"]), t["qty"], t["entry"], t["exit"], esc(t["why"]), t["result"]) for t in trades))
    if done:
        body += "<p>What happened to each stock:</p>" + T % "".join(
            "<tr><td>%s</td><td>%s</td></tr>" % (esc(s), esc(w)) for s, w in done.items())
    subject = "Trading bot: %s, %d %s trade(s), %+.2f$" % (day, len(trades), "paper" if paper else "practice", total)
    return not problems, ("WARNING, " if problems else "") + subject, body


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    a = ap.parse_args()
    today = E.to_eastern(E.utc_now()).date()
    day = a.date or today.isoformat()
    if not a.date and not E.trading_day(today)[0]:
        return print(json.dumps({"ok": True, "send": False, "subject": "", "html": ""}))   # the morning email said so
    running = is_running(os.path.join(HERE, ".trade.lock"))
    ok, subject, body = build(os.path.join(HERE, "runs", "trade-" + day), day, running, os.path.exists(os.path.join(HERE, "STOP")), guard_lines(HERE, day, time.time()))
    body += after_news(os.path.join(HERE, "runs", "trade-" + day))
    try:
        import decisions
        body += decisions.section(os.path.join(HERE, "runs", "trade-" + day), day)
    except Exception as e:          # the rest of the email must always arrive
        body += "<p>Decisions not checked: %s</p>" % html.escape(repr(e))
    print(json.dumps({"ok": ok, "send": True, "subject": subject, "html": body}))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:      # the email must say so, whatever went wrong
        print(json.dumps({"ok": False, "send": True, "subject": "Trading bot: the report FAILED", "html": "<p>%s</p>" % html.escape(repr(e))}))
        sys.exit(0)
