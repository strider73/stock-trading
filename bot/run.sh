#!/bin/bash
# Trading bot: daily scan, short list, news check, then start the trading program. Started by n8n over SSH, or by hand.
# The only AI is the news check. Orders only when send_orders is true in config.json (see trade.py). The result of the day comes from report.py.
# Runs on the Pi in ~/trading-bot, next to copies of scan.py (trader-scanner) and alerts.py (trader-alerts).
# Last stdout line = one JSON line for n8n: {"ok":..,"subject":"..","html":".."}

DIR=$HOME/trading-bot
RUN=$DIR/runs/$(date +%Y%m%d-%H%M%S)
WATCH=$RUN/watchlist.json

fail() { python3 "$DIR/short_list.py" --fail "$1 (details on the Pi: $RUN)"; exit 0; }

mkdir -p "$RUN" || fail "Cannot create the run folder"
exec 9> "$DIR/.lock"; flock -n 9 || fail "Another run is still working"

# 1. Is today a trading day? (NYSE calendar inside alerts.py; exit code 1 only means "not open right now")
python3 "$DIR/alerts.py" clock --json > "$RUN/clock.json" 2> "$RUN/clock.err"
[ -s "$RUN/clock.json" ] || fail "The market calendar check failed"
if ! python3 -c 'import json,sys; sys.exit(0 if json.load(open(sys.argv[1])).get("opens") else 1)' "$RUN/clock.json"; then
  python3 "$DIR/short_list.py" --closed "$RUN/clock.json"; exit 0
fi

# 2. Stock list. If the download fails, the last good list is used
timeout 2m python3 "$DIR/scan.py" universe --out "$RUN/universe.txt" > "$RUN/universe.log" 2>&1 && [ -s "$RUN/universe.txt" ] && cp "$RUN/universe.txt" "$DIR/universe.txt"
[ -s "$DIR/universe.txt" ] || fail "There is no stock list"

# 3. Daily scan, about 3 minutes
timeout 15m python3 "$DIR/scan.py" daily --universe "$DIR/universe.txt" --out "$WATCH" > "$RUN/scan.log" 2>&1
[ -s "$WATCH" ] || fail "The scan gave no list: $(tail -1 "$RUN/scan.log")"

# 4. Short list and the email text
python3 "$DIR/short_list.py" "$WATCH" "$RUN/clock.json" "$RUN/short_list.json" > "$RUN/email.json" 2> "$RUN/short_list.err" || fail "The short list failed"

# 5. News check by one disposable Claude. If it fails, every stock is skipped
[ "$(grep -c '"ok": true' "$RUN/email.json")" = 1 ] && timeout 9m python3 "$DIR/news_check.py" "$RUN/short_list.json" "$RUN/news.json" > "$RUN/news.log" 2>&1

# 6. Start the trading program. It keeps running after this script ends, and allows only one copy of itself
if grep -q '"ok": true' "$RUN/email.json"; then
  setsid nohup python3 "$DIR/trade.py" "$RUN/short_list.json" --news "$RUN/news.json" > "$RUN/trade.out" 2>&1 < /dev/null 9>&- &
  PID=$!; sleep 5
  if python3 -c 'import json,sys; sys.exit(json.load(open(sys.argv[1])).get("send_orders") is not True)' "$DIR/config.json"
  then MODE="ORDERS ARE ON: the bot buys and sells by itself on the Alpaca paper account, with virtual money."
  else MODE="Practice run: the bot places no orders."; fi
  if kill -0 $PID 2> /dev/null; then NOTE="The trading program has started. $MODE The result comes after the market closes."
  else NOTE="The trading program did NOT start: $(tail -1 "$RUN/trade.out")"; fi
  python3 "$DIR/short_list.py" --add "$RUN/email.json" "$NOTE" "$RUN/news.json"
else
  cat "$RUN/email.json"
fi
