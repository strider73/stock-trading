#!/usr/bin/env python3
"""Trading bot: the guard. Cron starts it every minute, so it does not need n8n or the trading program.

Timer 2: from 15:57 New York time nothing that the bot bought may be left. If something is left, it is sold.
A stock left from an earlier day is sold as soon as the market is open, because its stop ended with that day.
It asks Alpaca directly, and touches only what the bot bought (order numbers starting with "bot-").
It writes to guard.log only when it had to do something. report.py puts those lines into the email.
"""
import datetime
import fcntl
import os
import sys

import broker as B
import entry as E

HERE = os.path.dirname(os.path.abspath(__file__))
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


def main():
    lock = open(os.path.join(HERE, ".guard.lock"), "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        sys.exit(0)                     # the last look is still working
    open(os.path.join(HERE, "guard.alive"), "w").close()
    Guard().timer2()


if __name__ == "__main__":
    main()
