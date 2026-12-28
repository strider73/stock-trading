#!/usr/bin/env python3
"""Trading bot: turn the scanner's watchlist into a short list, and print one JSON line for the n8n email.

short_list.py WATCHLIST CLOCK OUT   keep stocks with a strength pattern, take the most traded
short_list.py --closed CLOCK        the market is closed today
short_list.py --fail "REASON"       something went wrong
short_list.py --add EMAIL "TEXT" NEWS  add a line and the news check to an email made before
"""
import html
import json
import sys

SIZE = 10            # proposal, not decided yet
MAX_FAILED = 0.10    # more missing charts than this: do not trust the scan
STRENGTH = {"breakout_20d": "20-day breakout", "bull_flag": "bull flag", "reclaim_ma20": "back above 20-day average"}


def say(ok, subject, body):
    print(json.dumps({"ok": ok, "subject": "Trading bot: " + subject, "html": body}))


def load(path):
    with open(path) as f:
        return json.load(f)


def news_table(path):
    """The news check as a table. Also says so when it did not work."""
    try:
        n = load(path)
    except (OSError, ValueError):
        return "<p><b>WARNING: the news check gave no result, so no stock is watched today.</b></p>"
    esc = html.escape
    rows = "".join("<tr><td>%s</td><td><b>%s</b></td><td>%s%s</td></tr>" % (
        esc(s), d["verdict"], esc(d["reason"]),
        "<br><a href=\"%s\">%s</a>" % (esc(d["link"], True), esc(d["headline"])) if str(d.get("link", "")).startswith("https://") else "")
        for s, d in n["stocks"].items())
    warn = "<p><b>WARNING: the news check failed (%s), so no stock is watched today.</b></p>" % esc(n["problem"]) if n.get("problem") else ""
    return warn + "<p>News check by Claude. SKIP = not watched today:</p><table border=1 cellpadding=6 style='border-collapse:collapse'>%s</table>" % rows


def pick(hits, size=SIZE):
    """Hits with at least one strength pattern, by price x volume, biggest first."""
    strong = [h for h in hits if set(h["setups"]) & set(STRENGTH)]
    return sorted(strong, key=lambda h: h["price"] * h["volume"], reverse=True)[:size], len(strong)


def main(a):
    if a[:1] == ["--fail"]:
        return say(False, "FAILED", "<p>%s</p>" % html.escape(a[1]))
    if a[:1] == ["--add"]:
        e = load(a[1])
        e["html"] = "<p><b>%s</b></p>" % html.escape(a[2]) + e["html"]
        return print(json.dumps(dict(e, html=e["html"] + news_table(a[3]))))
    if a[:1] == ["--closed"]:
        c = load(a[1])
        return say(True, "market closed today", "<p>No scan. New York %s: %s. Next open: %s.</p>" % (
            html.escape(c["date"]), html.escape(c["reason"]), html.escape(c["next_open"])))
    w, c = load(a[0]), load(a[1])
    if w["failed"] > MAX_FAILED * w["universe"]:
        return say(False, "FAILED", "<p>Too many charts are missing: %d of %d.</p>" % (w["failed"], w["universe"]))
    top, strong = pick(w["hits"])
    with open(a[2], "w") as f:
        json.dump({"date": c["date"], "as_of": w["as_of"], "hits": top}, f, indent=1)
    rows = "".join("<tr><td>%d</td><td><b>%s</b></td><td>$%.2f</td><td>%s</td></tr>" % (
        i, html.escape(h["symbol"]), h["price"], ", ".join(STRENGTH[s] for s in h["setups"] if s in STRENGTH))
        for i, h in enumerate(top, 1))
    late = "<p><b>Note:</b> this scan ran while the market was open. The volumes are only today's so far, so the list differs from one made before the open.</p>" if c["open"] else ""
    early = "<p><b>Early close today: %s New York time.</b></p>" % html.escape(c["closes"]) if c.get("early_close") else ""
    say(True, "%d stocks on the short list, %s" % (len(top), c["date"]),
        "<p>Scanned {:,} stocks ({} without data), prices up to {}. {} matched a pattern, {} of them show strength.</p>".format(
            w["universe"], w["failed"], html.escape(w["as_of"]), len(w["hits"]), strong)
        + early + late + "<table border=1 cellpadding=6 style='border-collapse:collapse'><tr><th></th><th>Stock</th><th>Last close</th><th>Pattern</th></tr>"
        + rows + "</table><p>A pattern is not a reason to buy. No order was placed.</p>")


if __name__ == "__main__":
    main(sys.argv[1:])
