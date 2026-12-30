# Hands-Off Trader (stock trading project)

The name of the project is **Hands-Off Trader** (user, 2026-12-30). The folder and the GitHub repository are still called `stock-trading`.

Read this first. It is the shared progress file for every Claude session in this folder.
Update "Progress" and "Next steps" when a step is finished, then commit.

## Goal

1. Study AI trading skills and write down what each one claims to do.
2. Validate that each skill does the job it claims. This does not mean proving that it makes money.
3. Build a day trading bot from the Day Trader Skill and the Alpaca MCP, with **virtual money only**.

## Files

| Path | What it is |
|---|---|
| `trading-skills-study.md` | The 9 cases studied so far, with claims, prompts and what was checked |
| `.claude/skills/trader-*` | Day Trader Skill, 11 skills, from github.com/Jakeschincariol/day-trader-skill at commit 3d0f4ef |
| `trader-bot-numbers.excalidraw` | **Chart 1, How each number is made:** where each number comes from. Example META, 2026-12-28 |
| `trader-bot-sequence.excalidraw` | **Chart 2, Sequence:** what happens next. No setting values here, they belong in chart 1 |
| `trader-bot-interaction.bpmn` | **Chart 3, Interaction (Camunda):** who does what. Same step names as chart 2 |
| `trading-numbers.md` | All numbers of the 11 skills and the bot: value, how it is made, where it is set (Korean with English trading terms) |
| `introduction-video-update-plan.md` | Plan of 2026-12-30: changes to the introduction video, and updates of the bot and the plugin. The first complete video is built, 12 numbered scenes; change only the scene the user names. The video itself is in the folder `trading-bot-video` next to this one |
| `news-skill-upgrade-plan.md` | Plan of 2026-12-30: more news sources, because Yahoo gives only about 20 headlines per stock. Nothing built yet |
| `bot/` | Bot version 1: `run.sh` and `short_list.py` (scan, short list, email text). `trade.py` = trading program, **dry run** while `send_orders` is off, `broker.py` = order code for the Alpaca paper account, `news_check.py` + `news/` = news check by one disposable Claude (image `claude-trading`, no tools), its rules are in `news/rules.md`. `report.py` = result of the day for the email, `test_*.py` = tests. Copied by hand to `~/trading-bot/` on Pi 1, next to the scripts from the skills and `config.json` |
| `trader/` | Settings (`config.json`) and practice trades. Ignored by git |

Notion note: https://app.notion.com/p/44493b066f978187bda0c169970d7d88 (introduction, the three charts, the skill, status)
Blog: https://wp.travel-tube.com/ai-trading-bot/ (made from the Notion note on 2026-12-29, new name on 2026-12-30, its status part is still from 2026-12-29; later changes in Notion do not reach it by themselves)

## Progress (2026-12-29)

- [x] 9 cases studied
- [x] Day Trader Skill installed in this project only
- [x] Local git started. Public GitHub repository since 2026-12-29: https://github.com/strider73/stock-trading
- [x] Stop loss bug fixed in `trader-risk/check.py` (commit 2ff613c) and tested
- [x] Alpaca account created by the user
- [x] Alpaca MCP 2.4.1 downloaded; it starts
- [x] Alpaca MCP connected (local scope, paper): status Connected, $100,000 virtual cash read, no orders placed
- [x] `trader/config.json` created with the example values, confirmed by the user. `sec_user_agent` is still the placeholder
- [x] `trader-scanner` rules checked on past market data (Dec 23 and 24): 12 of 12 stocks match Alpaca, daily and breakout
- [x] `trader-scanner` daily scan run on the Raspberry Pi 5: 5,894 of 5,895 stocks, 196 matches, 3 min 9 s (one run)
- [x] Bot proposal drawn as two charts, Notion note created. Nothing built. Open: short list rule, news rules, odds limit, where it runs
- [x] Bot version 1 on Pi 1, run once by hand over SSH: works. n8n workflow `PQrXcUZuzoQ1wAfV` "Trading bot: daily scan - Mon-Fri 9am New York" created, **timer off**, not run in n8n yet. No orders, no keys, no AI in it
- [x] `bot/trade.py` dry run built, 14 tests pass, first live start on Pi 1 on 2026-12-28 09:46 New York. Rules confirmed by the user: target 2R, average replay result above 0, 1 open trade at a time, 3 a day. Not started by n8n yet. Log on the Pi: `~/trading-bot/runs/trade-DATE/log.txt`. Emergency stop: create `~/trading-bot/STOP`
- [x] n8n workflow `PQrXcUZuzoQ1wAfV` extended, **timer on** since 2026-12-29: 9:00 New York scan, then `run.sh` starts `trade.py` (dry run); 16:05 result email. No news check yet
- [x] Yahoo price age on Pi 1, full test 2026-12-28 09:49 to 09:56 New York (AAPL META AMZN PLTR TSLA, 210 reads, no errors): median 2 to 3 s, at most 17 s. Closed 5-minute bars were final within about 11 s. 10 closes differ from Alpaca (IEX) by $0.09 at most
- [x] News check tested on 2026-12-28: 9 of 9 made-up headlines right, twice (one with a hidden order to the AI). Real list: CRWV, AVGO and WMT skipped
- [x] First real signals in the dry run, 2026-12-28 10:00 New York: META and PLTR broke out, both refused because of the odds (-0.12R, -0.07R)
- [ ] Skills validated on live market data: none completely yet
- [x] Decision check since 2026-12-30: `bot/decisions.py`, called by `report.py`, compares every signal with the real price and adds the part "Were the decisions right?" to the 16:05 email. History on the Pi, one line per day: `~/trading-bot/history.csv` (overview) and `decisions.jsonl` (source). Show it: `python3 decisions.py`. First day 2026-12-28: 5 signals, 0 bought, 2 right, 3 wrong, saved $54.44 (calculated, no costs)
- [ ] Next for the decision check: compare with random buying and with just holding (idea from https://www.youtube.com/watch?v=FtKRBpHFbhY)
- [ ] Later, after about 4 weeks of results (idea of the user, 2026-12-30): copy the history into PostgreSQL on Pi 1, for questions across many days and charts. A separate database with its own user, so other projects are not disturbed. The bot still writes `decisions.jsonl` first and copies it afterwards, so trading and history work when the database is down. Nothing built yet

## The stop loss fix

- The **higher** of the planned price and the current price is used only to calculate the possible loss.
- The **current price** decides whether to buy. At or below the stop: BLOCK.
- No current price, or one older than 15 minutes: BLOCK. Refresh it first with `alerts.py quote SYMBOL --write`.
- Tested with plan 364.18 and stop 358.32: PASS at 364.18 and 360; BLOCK at 358.32, 358, 350 and with no price.
- 19 of the author's risk and broker tests now fail, because they give no current price. They are not in this
  repo. Update them if we add the tests here.

## Next steps: missing for autonomous paper trading, one by one

1. [x] n8n starts the trading program and emails the result
2. [x] Claude news check, part of `run.sh`. No clear OK = SKIP. The user approves every new line in `bot/news/rules.md` (section "Learned"). Decisions: `news-log.jsonl`, price afterwards: `news-results.jsonl`, both on the Pi
3. [x] Alpaca paper keys on Pi 1: `~/trading-bot/alpaca.env`, readable only by its owner. Account read works, the live account refuses the key. Never copy the whole `~/trading-bot` folder: it holds the keys
4. [x] Order code `bot/broker.py`, **switched ON since 2026-12-29 02:23**, first night with orders: Wed 2026-12-30 01:00 Melbourne time. The switch is `send_orders` in `config.json` on the Pi: only `true` sends orders, to the paper account only (fixed address). The user gave the permission (point 8). 13 tests against a made-up Alpaca. Read-only look at the account: `python3 broker.py status`
5. [x] Tested on the paper account, 1 AAPL each, 2026-12-28: stop at 343.72 was sold by Alpaca itself at 343.66 and the target was canceled. Second order: cancel stop and target, then sell, took 7 s. Nothing left over, cost $0.44 virtual
6. [x] Timer 2 in `bot/guard.py`: cron on Pi 1 every minute, from 15:57 it sells what the bot bought and did not sell. Needs no n8n. Its lines (`guard.log`) come with the 16:05 email. Not yet tried on the real paper account
7. [x] Restart after a crash, also in `guard.py`, at most 5 times a day. Tried on the Pi with a killed program. Not covered: the Pi stays off, or it dies between 9:00 and the start of `trade.py` (then start n8n by hand). Old crontab: `~/crontab.before-trading-guard`
8. [x] The user's permission that the bot orders without a yes, paper account only (2026-12-29). Turn `send_orders` on only after point 5 has passed

## Known problems, not fixed

- News check: Yahoo gives only about 20 headlines per stock, and it is the only source. For a stock with much news they go
  back only a few hours, so an earnings report of last evening can be missed. Plan: `news-skill-upgrade-plan.md`.
- Early-close days: a 12:00 entry cutoff becomes 09:00 (`trader-risk`), and the "flat by close" alert rings at
  09:55 instead of 12:55 (`trader-alerts`). Next early close: 2027-11-26.
- `trader-scanner`: a full-market `orb` scan took 19 minutes on 2026-12-26 (`SKILL.md` says about 4). Use a short list.
- `trader-scanner`: `orb` keeps a stock on the list after it falls back under the range. Example: PLTR on Dec 23,
  listed at 207.54 (10:00), but 206.61 at 10:15, under the range high of 207.24.
- `trader-entry` treats an opening range with missing bars as complete.
- `trader-broker` needs the user's yes for every order and must not run from a scheduled task. A bot needs
  new rules for this, for the paper account only. Not designed yet.

## Rules

- Paper trading only. Never switch to live trading.
- **`trading-numbers.md` is the main file for every number of the bot** (user, 2026-12-29). Change it only after the user
  confirms that exact change. The bot does not read this file: after a confirmed change of a value, change the code or
  `config.json` too, so that both always say the same.
- Never ask for, print or commit API keys. The user enters them outside the chat.
- Place no order, not even a paper one, without the user's yes. **One exception** (user, 2026-12-29): the bot on Pi 1 may
  buy and sell by itself, only on the paper account and only inside the limits in `config.json`. The user can take it back
  at any time: `send_orders` to `false`, or create `~/trading-bot/STOP`.
- Explain a change and get a yes before making it. Mark facts and guesses.
- Explain with one example and the same numbers. Say the main point first.
- **Translating to Korean** (user, 2026-12-29): write the sentences in Korean, but leave every trading term in English, not
  translated: entry, target, stop, 1R, range high, 5-minute bar, close, breakout, odds, replay. The user studies them in
  English and asks when a term is not clear. No invented names or metaphors, and the same word every time.
- More than one session may work here: run `git status` and `git log` before editing, and commit small changes.
- **Commit every code change at once** (user, 2026-12-29). Never end a step with uncommitted code. Run the tests first.
  The commit message says what changed and why, in plain words: "Skip a signal older than 5 minutes, because the
  price has moved on", not "update trade.py". One topic per commit. Push only when the user says so.
