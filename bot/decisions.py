#!/usr/bin/env python3
"""Trading bot: were the decisions right? Compares every signal of a day with what the price really did.

Bought:      right when the trade made money.
Not bought:  right when buying would have lost money. The "would have" trade uses the bot's own rules
             (stop in the middle of the range, target 2R, out at flat_by), real 5-minute prices, no costs.
A day is right when all its decisions together are worth more than zero dollars.

Files next to this one, one line per trading day:
  decisions.jsonl   everything, the source
  history.csv       the overview, written new from decisions.jsonl every time

    python3 decisions.py DATE [SHORT_LIST.json]     work out one day again (it replaces the old line)
    python3 decisions.py                            print the overview
"""
import csv
import datetime
import html
import json
import math
import os
import sys

import entry as E

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET_R = 2
FIELDS = ["date", "signals", "bought", "right", "wrong", "trades_usd", "saved_usd", "day_usd", "day",
          "days_right", "days_wrong", "total_usd"]


def read(path, default):
    if not os.path.exists(path):
        return default
    with open(path) as f:
        return json.load(f)


def lines(path):
    if not os.path.exists(path):
        return []
    with open(path) as f:
        return [json.loads(x) for x in f if x.strip()]


def if_bought(chart, day, cfg):
    """The trade the rules would have made that day, or None when there was no signal."""
    late = E.eastern_to_utc(datetime.datetime.combine(day, datetime.time(16, 30)))
    r = E.evaluate(chart, late, cfg=cfg)
    if r["status"] != "triggered":
        return None
    entry, box = r["trigger"]["price"], r["opening_range"]
    stop = math.floor((box["high"] + box["low"]) / 2 * 100 + 1e-6) / 100
    risk = entry - stop
    target = round(entry + TARGET_R * risk, 2)
    budget = cfg["budget"]
    qty = int(min(cfg["max_loss_per_trade_usd"] / risk, cfg["max_order_usd"] / entry, budget * cfg["max_position_pct"] / 100 / entry,
                  budget * (1 - cfg["cash_buffer_pct"] / 100) / entry))
    start, how, at = r["trigger"]["close_time"], None, None
    for b in chart["bars"]:
        t = E.to_eastern(E.utc_of(b["t"]))
        if t.date() != day or b["t"] % 300 or t.strftime("%H:%M") < start:
            continue
        if t.strftime("%H:%M") >= cfg["flat_by"]:
            how, at = "end of day", b["o"]
        elif b["l"] <= stop:                       # a bar that touched both counts as the stop
            how, at = "stop", min(stop, b["o"])
        elif b["h"] >= target:
            how, at = "target", target
        if how:
            break
    if not how:
        raise ValueError("the prices end too early")
    return {"time": r["trigger"]["time"], "entry": entry, "stop": stop, "target": target, "qty": qty, "how": how, "exit": round(at, 2),
            "r": round((at - entry) / risk, 2), "usd": round((at - entry) * qty, 2)}


def why_not(symbol, news, done):
    if (news.get(symbol) or {}).get("verdict") == "SKIP":
        return "news: " + news[symbol]["reason"]
    text = done.get(symbol, "not watched")
    for word, short in (("odds", "odds"), ("already open", "another trade was open"), ("BLOCK", "risk limits"), ("too old", "signal too old")):
        if word in text:
            return short
    return text


def judge(run, day, symbols, chart=None):
    """All decisions of one day."""
    chart = chart or (lambda s: E.get_chart(s, "5m", day=day))
    with open(os.path.join(run, "config.json")) as f:
        cfg = dict(E.DEFAULTS, **json.load(f))
    news = read(os.path.join(run, "news.json"), {}).get("stocks", {})
    done = read(os.path.join(run, "done.json"), {})
    out, missing = [], []
    trades = {t["symbol"]: t for t in lines(os.path.join(run, "trades.jsonl"))}
    for s, t in trades.items():
        out.append({"symbol": s, "bought": True, "why": "", "how": t["why"], "usd": t["result"], "right": t["result"] > 0,
                    "practice": bool(t.get("dry_run"))})
    for s in symbols:
        if s in trades:
            continue
        try:
            x = if_bought(chart(s), day, cfg)
        except Exception as e:
            missing.append("%s: %s" % (s, e))
            continue
        if x:
            out.append(dict(x, symbol=s, bought=False, why=why_not(s, news, done), right=x["usd"] <= 0))
    return {"date": day.isoformat(), "decisions": out, "missing": missing}


def overview(days):
    """One row per day, with the running totals."""
    rows, good, bad, total = [], 0, 0, 0.0
    for d in sorted(days, key=lambda x: x["date"]):
        x = d["decisions"]
        made = round(sum(i["usd"] for i in x if i["bought"]), 2)
        saved = round(-sum(i["usd"] for i in x if not i["bought"]), 2)
        value = round(made + saved, 2)
        word = "no signal" if not x else "right" if value > 0 else "wrong" if value < 0 else "even"
        good, bad, total = good + (word == "right"), bad + (word == "wrong"), round(total + value, 2)
        rows.append(dict(zip(FIELDS, [d["date"], len(x), sum(i["bought"] for i in x), sum(i["right"] for i in x),
                                      sum(not i["right"] for i in x), made, saved, value, word, good, bad, total])))
    return rows


def store(folder, result):
    """Add the day, or replace it. Written to a new file first, so a crash never damages the history."""
    path = os.path.join(folder, "decisions.jsonl")
    days = [d for d in lines(path) if d["date"] != result["date"]] + [result]
    days.sort(key=lambda d: d["date"])
    with open(path + ".new", "w") as f:
        f.writelines(json.dumps(d) + "\n" for d in days)
    os.replace(path + ".new", path)
    rows = overview(days)
    with open(os.path.join(folder, "history.csv.new"), "w", newline="") as f:
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        w.writerows(rows)
    os.replace(os.path.join(folder, "history.csv.new"), os.path.join(folder, "history.csv"))
    return rows


def as_html(result, rows):
    esc, now = html.escape, rows[-1]
    row = next(r for r in rows if r["date"] == result["date"])
    text = "<h3>Were the decisions right?</h3>"
    if result["decisions"]:
        cells = "".join("<tr><td>%s</td><td>%s</td><td>%s</td><td>%+.2f$</td><td>%s</td></tr>" % (
            esc(i["symbol"]), "bought" if i["bought"] else "not bought, " + esc(i["why"]),
            {"stop": "fell to the stop", "target": "reached the target"}.get(i["how"], esc(i["how"])),
            i["usd"], "right" if i["right"] else "wrong") for i in result["decisions"])
        text += ("<table border=1 cellpadding=6 style='border-collapse:collapse'><tr><th>Stock</th><th>Decision</th><th>What happened</th>"
                 "<th>Bought, or if bought</th><th>Decision was</th></tr>%s</table>" % cells)
        text += "<p>Trades made <b>%+.2f$</b>. Saying no %s <b>%.2f$</b>. The day was <b>%s</b>.</p>" % (
            row["trades_usd"], "saved" if row["saved_usd"] >= 0 else "missed", abs(row["saved_usd"]), row["day"])
    else:
        text += "<p>No stock on the list gave a signal, so there was nothing to decide.</p>"
    if result["missing"]:
        text += "<p>Without prices: %s</p>" % esc("; ".join(result["missing"]))
    return text + ("<p><b>All days so far:</b> %d right, %d wrong, %d without a signal. Together %+.2f$.</p>"
                   "<p>Virtual money. The \"if bought\" results are calculated, without costs. A few days can be luck.</p>") % (
        now["days_right"], now["days_wrong"], sum(r["day"] == "no signal" for r in rows), now["total_usd"])


def symbols_of(run, short_list=None):
    path = short_list or (read(os.path.join(run, "start.json"), {}).get("args") or [None])[0]
    return [h["symbol"] for h in read(path, {"hits": []})["hits"]] if path else []


def section(run, day, short_list=None, folder=HERE):
    """Work out one day, store it, and return the part for the email."""
    symbols = symbols_of(run, short_list)
    if not symbols:
        return "<p>Decisions not checked: the list of this day is missing.</p>"
    result = judge(run, datetime.date.fromisoformat(day), symbols)
    return as_html(result, store(folder, result))


def main(argv):
    if argv:
        print(section(os.path.join(HERE, "runs", "trade-" + argv[0]), argv[0], argv[1] if len(argv) > 1 else None))
    rows = overview(lines(os.path.join(HERE, "decisions.jsonl")))
    print("%-10s %7s %6s %5s %5s %9s %9s %-9s %s" % ("date", "signals", "bought", "right", "wrong", "trades $", "saved $", "day", "total $"))
    for r in rows:
        print("%-10s %7d %6d %5d %5d %+9.2f %+9.2f %-9s %+.2f" % tuple(r[k] for k in (
            "date", "signals", "bought", "right", "wrong", "trades_usd", "saved_usd", "day", "total_usd")))
    if rows:
        print("Days: %d right, %d wrong" % (rows[-1]["days_right"], rows[-1]["days_wrong"]))


if __name__ == "__main__":
    main(sys.argv[1:])
