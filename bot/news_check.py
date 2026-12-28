#!/usr/bin/env python3
"""Trading bot: news check. Downloads the headlines, lets one disposable Claude judge them, checks its answer.

news_check.py SHORT_LIST.json NEWS.json

A stock is OK only with a clear OK from Claude. No answer, a strange answer or missing headlines means SKIP.
Every decision goes into news-log.jsonl, so the rules in news/rules.md can be improved later.
"""
import datetime
import json
import os
import re
import subprocess
import sys

import entry as E

HERE = os.path.dirname(os.path.abspath(__file__))
LOGIN = os.path.expanduser("~/tennis-rendering/claude-momentale.env.off")   # shared with the other modules, never printed
MAX_HEADLINES = 25


def hours_since_close(now_utc):
    """Hours since the last session ended, so Monday also covers the weekend."""
    ny = E.to_eastern(now_utc)
    day = ny.date() - datetime.timedelta(days=1)
    while not E.trading_day(day)[0]:
        day -= datetime.timedelta(days=1)
    return round((ny - datetime.datetime.combine(day, E.session(day)[1])).total_seconds() / 3600 + 0.5, 1)


def headlines(symbols, hours, cwd):
    """{symbol: [items]} and the symbols whose feed failed."""
    r = subprocess.run([sys.executable, os.path.join(HERE, "news.py"), "--tickers"] + symbols + [
        "--hours", str(hours), "--no-sec", "--no-moves", "--all", "--dry-run", "--json"],
        cwd=cwd, capture_output=True, text=True, timeout=180)
    doc = json.loads(r.stdout)
    failed = {s for s in symbols if any(re.search(r"\b%s\b" % re.escape(s), str(x)) for x in doc.get("notes") or [])}
    return {s: [i for i in doc["items"] if s in i["touches"]][:MAX_HEADLINES] for s in symbols}, failed


def question(rules, news, today):
    lines = [rules, "", "Today is %s, before or during the New York session." % today, "", "<headlines>"]
    for s, items in news.items():
        lines.append("STOCK %s" % s)
        for n, i in enumerate(items, 1):
            text = " | ".join(re.sub(r"[<>\s]+", " ", str(i.get(k) or ""))[:300] for k in ("title", "summary"))
            lines.append("%d. [%s] %s" % (n, i["time"][:16], text))
        if not items:
            lines.append("(no headlines)")
    return "\n".join(lines + ["</headlines>", "", "Answer now with the JSON object for: " + ", ".join(news)])


def ask(text):
    """One disposable Claude. Returns its answer text, or raises."""
    try:
        r = subprocess.run(["docker", "run", "--rm", "-i", "--name", "claude-trading", "--memory", "1500m", "--memory-swap", "1500m",
                            "--dns", "1.1.1.1", "--dns", "8.8.8.8", "--env-file", LOGIN, "claude-trading", "check-news"],
                           input=text, capture_output=True, text=True, timeout=330)
    except subprocess.TimeoutExpired:
        subprocess.run(["docker", "stop", "claude-trading"], capture_output=True)
        raise RuntimeError("Claude took too long")
    try:
        doc = json.loads(r.stdout)
    except ValueError:
        raise RuntimeError("Claude gave no answer")
    if r.returncode or doc.get("is_error"):
        raise RuntimeError("Claude failed: %s" % str(doc.get("result"))[:200])
    u = doc.get("usage") or {}
    return doc["result"], {k: u.get(k) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")}


def judge(answer, news, failed):
    """Claude's text -> one clean decision per stock. Anything unclear becomes SKIP."""
    m = re.search(r"\{.*\}", answer or "", re.S)
    try:
        doc = json.loads(m.group(0)) if m else {}
    except ValueError:
        doc = {}
    out = {}
    for s, items in news.items():
        a = doc.get(s) if isinstance(doc, dict) else None
        good = isinstance(a, dict) and a.get("verdict") in ("OK", "SKIP") and isinstance(a.get("reason"), str)
        d = {"verdict": a["verdict"], "reason": a["reason"][:200], "rule": a.get("rule")} if good else {
            "verdict": "SKIP", "reason": "no clear answer from Claude", "rule": None}
        if s in failed:
            d = {"verdict": "SKIP", "reason": "the headlines could not be downloaded", "rule": None}
        n = a.get("headline") if good else None
        if isinstance(n, int) and 1 <= n <= len(items):
            d["headline"], d["link"] = items[n - 1]["title"], items[n - 1]["link"]
        d["headlines"] = len(items)
        out[s] = d
    return out


def main(short_list, target):
    with open(short_list) as f:
        doc = json.load(f)
    symbols = [h["symbol"] for h in doc["hits"]]
    folder = os.path.dirname(os.path.abspath(target))
    news, failed, used, why = {s: [] for s in symbols}, set(), None, None
    try:
        news, failed = headlines(symbols, hours_since_close(E.utc_now()), folder)
        with open(os.path.join(HERE, "news", "rules.md")) as f:
            text = question(f.read(), news, doc["date"])
        with open(os.path.join(folder, "news-question.txt"), "w") as f:
            f.write(text)
        answer, used = ask(text)
        with open(os.path.join(folder, "news-answer.txt"), "w") as f:
            f.write(answer)
    except Exception as e:           # whatever went wrong: nobody gets an OK
        answer, why = "", "%s: %s" % (type(e).__name__, e)
    out = judge(answer, news, failed)
    with open(target, "w") as f:
        json.dump({"date": doc["date"], "problem": why, "tokens": used, "stocks": out}, f, indent=1)
    with open(os.path.join(HERE, "news-log.jsonl"), "a") as f:
        for s, d in out.items():
            f.write(json.dumps(dict(d, date=doc["date"], symbol=s)) + "\n")
    print("OK: %s | SKIP: %s%s" % (", ".join(s for s in out if out[s]["verdict"] == "OK") or "none",
                                   ", ".join(s for s in out if out[s]["verdict"] == "SKIP") or "none", " | " + why if why else ""))


if __name__ == "__main__":
    main(*sys.argv[1:3])
