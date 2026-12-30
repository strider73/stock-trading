# Tomorrow: Wednesday 30 December 2026

What is left over from each Claude session. Every session updates **only its own part**, runs `git status` first and
commits at once. This repository is public: no keys, addresses of the Pi, email addresses or names of private people.

Mark a finished job with `[x]`. Jobs marked **needs a yes** wait for the user.

## Start the three sessions again

One terminal each, in this project folder:

| Session | Command |
|---|---|
| 1 | `claude --resume 5f69902b-805b-47ce-a99e-6cc99b777c6e` |
| 2 | `claude --resume 64a59c41-d655-4dfc-a2c2-78272438a678` |
| 3 | `claude --resume 5ed4b45d-558f-4de0-a3b0-d5f5cb61c6a6` |

Then write in each one: "You are session 1 (2, 3). Read tomorrow.md and start with your part."

## Session 1: the trading bot

**First: check the first automatic night** (bot starts 1:00, result email 8:05, Melbourne time)

- [x] Did both emails arrive? **No, neither.** n8n made both, but could not send them: its Gmail connection must be reconnected
- [ ] The user reconnects "Gmail account" in n8n, before the next start at 1:00. The same error came on 22 December. Then find out why it stops
- [x] Did everything run by itself? Yes, except the emails. The guard was running and had nothing to do
- [x] Did the bot buy? Yes: 28 CSCO at $133.99, sold at $134.79 at the end of the day, +$22.28. Now $100,021.81, nothing open
- [x] First "Were the decisions right?" made by the timer: the new day is in the history. 5 signals, 1 bought, 3 right, 2 wrong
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

## Session 2: numbers, charts, blog and intro video

**First: is a public number wrong?**

- [x] Checked in the log of 28 December: both numbers are right. The bot watched 8 stocks, 3 broke out (META, PLTR, AMZN), 5 did not. The other 2 signals are AVGO and CRWV: skipped before the open because of news, they broke out later
- [ ] Add that sentence to the blog and the Notion note, **needs a yes**. The post for the university was not checked

**Finding of 30 December: the bot can miss important news** (all sessions, nothing changed in the bot yet)

- Yahoo Finance is the only news source. It gave at most 20 headlines per stock (4 stocks tested, and 2 days of logs). Our own limit of 25 (`MAX_HEADLINES` in `bot/news_check.py`) is never reached
- For a stock with much news that is too short: the META headlines went back 4.7 hours, STX 4 days. From the close to the check at 9:03 it is 17 hours. An earnings report, a lawsuit or a halt from last evening can be gone from the list
- Claude cannot notice it: nothing tells it that older headlines are missing. No headline means OK (`bot/news/rules.md`)
- The news is checked once, at about 9:03. The bot buys until 15:30
- No case found yet where the bot really missed something
- [ ] Choose a solution together, **needs a yes**. Ideas, none tested: the SEC company filings (the plugin's `news.py` can read them, we switched them off with `--no-sec`; the SEC wants a name and an email address), an earnings calendar, or collecting the headlines several times between the close and 9:03

**Decided on 30 December: the skills Earnings (`trader-analyst`) and Congress (`trader-pelosi`) stay unused.** They are for long-term investing, the bot trades within one day. The day of an earnings report still matters and stays in the news check

**Then: the intro video** (short, for people who know nothing about the project)

- [x] Tool decided on 30 December: Remotion, in its own folder `trading-bot-video` next to this one. First full version made: 13 scenes, 79 seconds, test voice of the Mac. Not approved yet: words, style, final voice
- [x] Second version made by another session: 101 seconds, with subtitles, the four parts and the 11 skills
- [ ] Changes from the user's first review. Before building: only one session edits the video folder
  - 11 cards, each with a very short text. Earnings and Congress get an X: "For long-term investing. Not for day trading."
  - News: show example headlines from Yahoo, and how Claude compares them with the SKIP rules. Real examples of 29 December: ORCL SKIP, STX OK
  - New scene before the market opens: fixed settings (most to lose per trade and per day) and the numbers that are new every day (range high and low, stop, 1R, target), with breakout and stop explained
  - Replays and odds must be connected: the 10,000 lines become the bar, and the bar decides. Real examples: META -0.12R no trade, CSCO +0.08R bought. The old "good odds" bar was made up. The limit (average above zero) is in `trade.py`, not in `config.json`
- [ ] More contrast and colour: chalkboard style, dark board, coloured chalk, red circles. First one clip as a test
- [ ] The user's own voice: text in `voice.md` in the video folder. No recording yet

**Study, step by step together**

- [ ] `trading-numbers.md`: add "meaning" and "reason" for parts 2 to 8, start at part 2, News. Part 1 is done. The user confirms every change
- [ ] Time machine: step 2 (one replay), then step 3 (10,000 replays and the odds). Step 1 is explained

**Later, needs a yes**

- [ ] Test other settings on past data, one at a time, on two different periods: target 1R or 1.5R, stop at the range low, 30-minute range, volume check, odds limit
- [ ] Update the blog after the first night: https://wp.travel-tube.com/ai-trading-bot/. Changes in the Notion note do not reach it by themselves
- [ ] Add the bot to the blog menu, under Blog, AI
- [ ] Push the open commits to GitHub

## Session 3: readiness of the bot, sharing on GitHub

Done on 30 December, 0:11, before the first night: all 55 tests passed, bot files on the Pi same as git, news check and
start of the trading program rehearsed on the Pi with orders off. Session 1 checks the night itself.

**First: only if session 1 finds a problem in the night**

- [ ] Find the cause together with session 1. New last night: the 9:00 New York timer starting by itself, and the whole chain with real paper orders

**Then: small wrong texts, needs a yes**

- [ ] The 1:00 email ends with "No order was placed", also when orders are on. One line in `bot/short_list.py`, then copy it to the Pi
- [ ] The n8n workflow is still called "practice run", but orders are on. Only the name changes

**Later, needs a yes** (from the notes in Claude's memory, not in the parts of sessions 1 and 2)

- [ ] GitHub: add a README, and the MIT licence of the original skill at the top level
- [ ] Notion note: check that readers can open the linked page "Disposable Claude Modules"
- [ ] Post in the university forum. First correct the number of signals (session 2)
- [ ] Save the rone video as Case 10 in `trading-skills-study.md`. Split that file first, it is too long
- [ ] Put the n8n workflow on GitHub, without the email address
