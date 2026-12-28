#!/usr/bin/env python3
"""Trading bot: the guard. Cron starts it every minute, so it does not need n8n or the trading program.

Timer 2: from 15:57 New York time nothing that the bot bought may be left. If something is left, it is sold.
A stock left from an earlier day is sold as soon as the market is open, because its stop ended with that day.
Restart: if the trading program died or hangs, it is started again with the same arguments, at most 5 times a day.

Timer 2 asks Alpaca directly, and touches only what the bot bought (order numbers starting with "bot-").
It writes to guard.log only when it had to do something. report.py puts those lines into the email.
"""
import datetime
import fcntl
import json
import os
import signal
import subprocess
import sys
import time

import broker as B
import entry as E

HERE = os.path.dirname(os.path.abspath(__file__))
MAX_RESTARTS = 5
HANGS_AFTER = 600               # seconds without a sign of life
MINUTES_BEFORE_CLOSE = 3        # the trading program sells at 15:55, this is the second look


class Guard:
    def __init__(self, folder=HERE, now=None, broker=None):
        self.folder, self.now = folder, now or E.utc_now()
        self.ny = E.to_eastern(self.now)
        self.broker = broker

    def log(self, text):
        with open(os.path.join(self.folder, "guard.log"), "a") as f:
            f.write("%s  %s\n" % (self.ny.strftime("%Y-%m-%d %H:%M"), text))

    def timer2(self):
        """Sell what should not be there any more."""
        day = self.ny.date()
        if not E.trading_day(day)[0]:
            return
        opens, closes = [datetime.datetime.combine(day, t) for t in E.session(day)]
        if not opens + datetime.timedelta(minutes=1) <= self.ny < closes + datetime.timedelta(minutes=3):
            return
        late = self.ny >= closes - datetime.timedelta(minutes=MINUTES_BEFORE_CLOSE)
        if not late and self.ny.minute % 5:
            return                      # during the day every 5 minutes is enough for old leftovers
        try:
            b = self.broker or B.Broker()
            for symbol, qty, bought in b.bot_positions():
                if not late and bought == day.isoformat():
                    continue            # today's trade, the trading program looks after it
                if self.ny >= closes:
                    self.log("%d %s could NOT be sold before the close. It has no stop now" % (qty, symbol))
                    continue
                ok = b.close(symbol, "bot-%s-%s-guard%s" % (day.isoformat(), symbol, self.ny.strftime("%H%M")))
                self.log("%d %s from %s was still there: %s" % (qty, symbol, bought, "sold" if ok else "NOT sold yet, trying again"))
        except (B.Refused, B.Unsure, OSError, KeyError) as e:
            if late:
                self.log("could not check that everything is sold: %s" % e)


    def restart(self):
        """Start the trading program again when it stopped before its day was finished."""
        run = os.path.join(self.folder, "runs", "trade-" + self.ny.date().isoformat())
        start = os.path.join(run, "start.json")
        if not os.path.exists(start) or self.ny.strftime("%H:%M") >= "16:00":
            return                      # not started today, or the day is over
        with open(os.path.join(run, "log.txt")) as f:
            if "FINISHED" in (f.read().strip().splitlines() or [""])[-1]:
                return
        with open(start) as f:
            s = json.load(f)
        if self.running():
            if time.time() - os.path.getmtime(os.path.join(run, "alive")) < HANGS_AFTER:
                return
            self.log("the trading program was hanging, ended it")
            os.kill(s["pid"], signal.SIGKILL)
            time.sleep(1)
        count = os.path.join(run, "restarts")
        n = os.path.getsize(count) if os.path.exists(count) else 0
        if n >= MAX_RESTARTS:
            if n == MAX_RESTARTS:
                self.log("the trading program stopped again. Not restarted any more today")
                with open(count, "a") as f:
                    f.write("x")
            return
        with open(count, "a") as f:
            f.write("x")
        self.start(s, run)
        self.log("the trading program had stopped, started it again (%d of %d)" % (n + 1, MAX_RESTARTS))

    def running(self):
        path = os.path.join(self.folder, ".trade.lock")
        if not os.path.exists(path):
            return False
        with open(path) as f:
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return False
            except OSError:
                return True

    def start(self, s, run):
        with open(os.path.join(run, "restart.out"), "a") as out:
            subprocess.Popen([sys.executable, os.path.join(self.folder, "trade.py")] + s["args"], cwd=s["cwd"],
                             stdin=subprocess.DEVNULL, stdout=out, stderr=out, start_new_session=True)


def main():
    lock = open(os.path.join(HERE, ".guard.lock"), "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        sys.exit(0)                     # the last look is still working
    open(os.path.join(HERE, "guard.alive"), "w").close()
    for job in (Guard().timer2, Guard().restart):
        try:
            job()
        except Exception as e:          # one job must never stop the other
            Guard().log("problem in %s: %r" % (job.__name__, e))


if __name__ == "__main__":
    main()
