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

- [ ] Session 1 counts **5 signals** on 28 December. The blog, the Notion note and the post for the university say **3** (META, PLTR, AMZN) and "the other 5 stocks had no breakout". Session 3 says 3 signals reached the odds check, so 2 may have been dropped before it. Look at the log on the Pi, then correct all three places, **needs a yes**

**Then: the intro video** (short, for people who know nothing about the project)

- [x] Tool decided on 30 December: Remotion, in its own folder `trading-bot-video` next to this one. First full version made: 13 scenes, 79 seconds, test voice of the Mac. Not approved yet: words, style, final voice
- [ ] Go through the words of the 13 scenes line by line. They are a draft by Claude, not approved. Saved in Claude's memory for this project: `intro-video-plan.md`
- [ ] One or two still pictures for the style, then the animation. 16:9, about 85 seconds
- [ ] It must show: n8n starts, Python scans, Claude says OK or SKIP, the 10,000 replays, and all three endings: target, stop, end of day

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
