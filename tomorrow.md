# Tomorrow: Wednesday 30 December 2026

What is left over from each Claude session. Every session updates **only its own part**, runs `git status` first and
commits at once. This repository is public: no keys, addresses of the Pi, email addresses or names of private people.

Mark a finished job with `[x]`. Jobs marked **needs a yes** wait for the user.

## Session 1: the trading bot

**First: check the first automatic night** (bot starts 1:00, result email 8:05, Melbourne time)

- [ ] Did both emails arrive: the list a few minutes after 1:00, the result at 8:05?
- [ ] Did everything run by itself: n8n, scan, news check, trading program, guard?
- [ ] Did the bot buy? If yes: bought, sold, and nothing left open at Alpaca. Before the night: $99,999.53, nothing open
- [ ] First "Were the decisions right?" made by the timer. Is the new day in the history? (28 December: 5 signals, saved $54.44)
- [ ] Go through the decisions together, one stock at a time

**Then: study, step by step together**

- [ ] rone video (youtube.com/watch?v=FtKRBpHFbhY), part by part. Start at 4:13, the random buyer
- [ ] Next video: 김쿤 (youtube.com/watch?v=GGLhbhscKjQ), the closest to this bot
- [ ] Bot chart: continue at the box "3 Entry: every 20 seconds, read each closed bar"

**Later, needs a yes**

- [ ] Compare each day with random buying and with just holding from 9:45 to 15:55
- [ ] Move the hidden settings (20 seconds, 5 minutes, 60 seconds, 10 stocks) into `config.json`
- [ ] Daily copy of the logs from the Pi to the Mac. Today they exist only on the Pi
- [ ] Network cable for the Pi. On 29 December the Mac could not reach it directly, the bot was fine
- [ ] After about 4 weeks: history into PostgreSQL

## Session 2

(this session adds its open jobs here)

## Session 3

(this session adds its open jobs here)
