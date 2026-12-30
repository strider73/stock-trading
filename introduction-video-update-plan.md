# Introduction video: update plan

Summary of the talk between the user and Claude on 30 December 2026, for every session of this project.
**The chalk video has 12 scenes, about 4 minutes. The user's last feedback for version 1 is built in (30 December). Now the user checks it again.** Marks: DECIDED = the user said so. DRAFT = Claude's words, not approved. GUESS = not checked.

The news part of the bot has its own plan: `news-skill-upgrade-plan.md`.

## 1. Where the video is now

- Folder: `AI-video-creation`, next to this project. Tool: Remotion (code becomes an MP4). Local git since 30 December (old folder name: trading-bot-video)
- `out/intro.mp4`: second version, 101 seconds, Mac test voice, subtitles, light style. `out/intro-v1.mp4`: first version, 79 seconds
- `voice.md`: text for the user's own voice, scenes 1 to 6. `script.md`: scenes 5 to 13, words not checked with the user yet
- Only one session edits this folder: the one that wrote the first version. The user closed all other sessions on 30 December

## 2. What the video must explain

For people who know nothing about the project.

**The main difference (DECIDED):** the original plugin is a set of 11 skills for a person working with Claude Code. We use the
same skills as the strategy of an autonomous bot. Three things changed:

| | Original plugin | Our bot |
|---|---|---|
| Control | Claude Code runs the skills while a person talks to it | n8n starts it, Python runs the whole process |
| News | Claude Code writes a brief, the person makes the final call | Python collects, a disposable Claude in Docker says OK or SKIP |
| Orders | A person approves every order | The bot orders by itself, inside fixed limits, virtual money only |

## 3. Changes, scene by scene

### 3.1 The 11 cards (12 to 15 seconds for the change from plugin to bot)

- Each card flies in with a very short text
- A human symbol on News and Orders. It fades away when the module becomes autonomous. No person in the picture (DECIDED)
- Earnings and Congress get a clear X with the reason (DECIDED): "For long-term investing. Not for day trading."

| Card | Short text (DRAFT) | In our bot |
|---|---|---|
| Scanner | Finds stocks with a strong chart | Python. Our own short list then keeps 10 |
| Entry | Waits for the breakout | Python. It does not buy |
| Exit | Sets stop and target | Python |
| Time Machine | 10,000 replays: are the odds good? | Python |
| Budget | How many shares? | Python |
| Risk | Inside the limits? PASS or BLOCK | Python |
| Alerts | Current price and market hours | Python |
| News | Collects headlines | Python runs the skill's script, Claude judges |
| Orders | Sends the order | Our own code, `bot/broker.py` |
| Earnings | Reads company results | X, not used |
| Congress | Trades of politicians | X, not used |

### 3.2 News: show what the AI does

- Show example headlines, then Claude comparing them with our 6 SKIP rules, then the reason, then the stamp OK or SKIP
- Real examples of 29 December. Headline and reason are two different things, never show a reason as a headline:
  - ORCL = SKIP. Headline: "Oracle (ORCL), Why Is The Stock Getting Attention Now?". Claude's reason: "Major customer OpenAI reportedly missed targets, pulling stock lower"
  - STX = OK. No single headline decided it (3 were read). Claude's reason: "Only analysis and news about peers, nothing bad"
- Correct words: Yahoo Finance is the only source today. Claude reads headlines and short summaries, not whole articles
- **Say in the video that this part will be upgraded (DECIDED).** DRAFT for the screen: "Next upgrade: more news sources."
  DRAFT for the voice: "Today the bot reads one news source. More sources are the next upgrade."
- The whole Docker box with Claude is thrown away, not only the word "Claude"
- **Built on 30 December, waiting for the user's OK:** `out/news-test.mp4`, 26 seconds. Code: `src/News.tsx`. It shows the real list of
  29 December: 6 OK, 4 SKIP. The rules on the screen are a short form of `bot/news/rules.md`

### 3.3 New scene before "The market opens": two kinds of numbers

Without it, the rest is hard to understand.

| Fixed, until the user changes them | New every day, from the first 15 minutes |
|---|---|
| Most to lose per trade: $50 | Range high and range low |
| Most to lose per day: $150 | Breakout: a 5-minute bar closes above the range high |
| At most 3 trades a day | Stop: the middle of the range |
| Sell everything by 15:55 | 1R: from entry to stop. Target: 2R above the entry |

Explain breakout, stop, 1R and target here, briefly, with one example and the same numbers as later: box 94.50 to 99.50, buy 100, stop 97, target 106.

### 3.4 Replays and odds must be connected

- Problem: the 10,000 replays end, and suddenly two bars appear. It looks random
- New picture: the 10,000 lines fall down and become the bar. The bar decides: buy, or no trade
- Use real results. The "good odds" bar in the video was made up and is too good

| | Target first | Stop first | Average result | Decision |
|---|---|---|---|---|
| META, 28 December | 26% | 67% | -0.12R | No trade |
| CSCO, 29 December | 29% | 57% | +0.08R | Bought at 133.99, sold at 134.79, +$22.28 virtual |

- Why CSCO is a buy although the stop comes first more often: a win is 2R, a loss is 1R
- It is 10,000 replays, not 50,000
- The limit "average above zero" can be changed, but it is in the code (`bot/trade.py`), not in `config.json`

### 3.5 New scene after the sale: the daily result by email (DECIDED, "very important part")

- When: 16:05 in New York, 5 minutes after the market closes. In Melbourne that is 8:05 the next morning
- What happens (FACT, from the code): n8n starts `bot/report.py` on the Pi. Python collects the trades of the day, checks every
  decision against the real price, and writes the day into the history (`decisions.jsonl`, `history.csv`). n8n sends the email. No AI in it
- Picture: the day closes, the results fall into a log book, one new line appears, an envelope flies from the Pi to a phone at 8:05
- Example, the real day of 29 December: 5 signals, 1 bought (CSCO), +$22.28 virtual, 3 decisions right, 2 wrong
- DRAFT for the screen: "8:05 in the morning: the result is in my inbox."
- DRAFT for the voice: "After the market closes, the bot writes down the day, and checks if its decisions were right. At eight in the
  morning in Melbourne, the result arrives by email."
- The last scene (all steps in one row) gets this step too: n8n, "emails the result"
- Before the video is published: the email must really work. In the night of 29 December both emails failed (Gmail connection in n8n).
  The user reconnected it on 30 December. The trading bot's own email has not been sent since then: check it after the next night

### 3.6 Style and voice

- More contrast and colour (DECIDED): like the user's screenshot. Dark chalkboard, chalk letters, coloured drawings, red circles. No hand, no logo of others. One short clip first, as a test
- The user's own voice replaces the Mac voice (DECIDED). No recording yet: first finish the words, `voice.md` is older than this plan
- The user likes the 5,900 dots that become 10 cards. Keep them

## 4. Update plan for the bot and the plugin

What we know about the plugin: compared with the author's version (commit 3d0f4ef), only the risk check is changed (one bug fix of
26 December). The bot runs scripts of 8 of the 11 skills.

| # | Update | Status |
|---|---|---|
| 1 | More news sources | See `news-skill-upgrade-plan.md`. Needs a yes |
| 2 | Move the odds limit and the target (2R) from the code to `config.json`, so that they are real settings | Idea by Claude, needs a yes |
| 3 | Earnings and Congress | DECIDED: stay unused, they are for long-term investing. The day of an earnings report stays in the news check |

## 5. The chalkboard test clip

Built and corrected on 30 December: `out/chalk-test.mp4`, 16 seconds, Mac test voice. **The user likes the chalkboard style (DECIDED).**

- Code: `src/chalk.tsx` (the style, for all scenes) and `src/ChalkTest.tsx` (the clip). Voice: `public/voice/mac/chalk-0.wav` to `chalk-4.wav`
- Look: letters Permanent Marker and Patrick Hand (Google Fonts), 4 x 3 grid with 11 cards, the reason for the X in the 12th place,
  one coloured drawing and one coloured bar on each card, red circles only around News and Orders
- Corrected: Python runs eight skills, not seven. `bot/news_check.py` runs the `news.py` of the plugin too.
  The old mistake is still in the 11 skills scene of `out/intro.mp4`. `voice.md` is already corrected
- Voice in the clip, DRAFT: "The plugin has eleven skills, made for a person with Claude Code. Two are for long-term investing. We don't need them.
  Python now runs eight. For news, a disposable Claude makes the decision. For orders, the bot has its own code."
- The News card then belongs to both: Python collects, Claude decides

## 6. How we change the video (DECIDED by the user on 30 December)

**Every scene has a number. A change is always "scene N: ...", and only that scene is made again, never the whole video.**

In the folder `AI-video-creation`:

- `python3 make-video.py 7` makes scene 7 again (15 to 65 seconds) and joins the video: `out/video.mp4`. More numbers are possible
- `words.md`: all words. `src/scenes.tsx`: the list of the scenes. The number is shown in the top right corner
- To look at single scenes without making an MP4: the app "Remotion Studio" in the Applications folder of the Mac (made on 30 December)
- `python3 make-video.py final` makes all scenes without the number: `out/final.mp4`

| Scene | Starts at | Content | Code |
|---|---|---|---|
| 1 | 0:00 | Title: Hands-Off Trader | `Opening.tsx` |
| 2 | 0:09 | The four parts | `Opening.tsx` |
| 3 | 0:21 | The 11 skill cards | `ChalkTest.tsx` |
| 4 | 0:37 | n8n wakes the Raspberry Pi | `Opening.tsx` |
| 5 | 0:44 | Scan: 5,900 stocks become 10 | `Opening.tsx` |
| 6 | 0:53 | News: OK or SKIP | `News.tsx` |
| 7 | 1:18 | Two kinds of numbers | `Trade.tsx` |
| 8 | 1:54 | The box and the breakout | `Trade.tsx` |
| 9 | 2:09 | 10,000 replays and the odds | `Trade.tsx` |
| 10 | 2:58 | Three ways out | `Trade.tsx` |
| 11 | 3:20 | The result email | `Closing.tsx` |
| 12 | 3:41 | The whole bot in one row | `Closing.tsx` |

Next steps:

- [x] All 12 scenes built with the Mac voice
- [x] Feedback of the user built in: name Hands-Off Trader (scene 1), buying, selling and review each start with a clear page and end with "done" (scenes 9 to 11), the simulation leads to the odds (8, 9), questions on the blog page (12). Version before it: `out/video-before-feedback.mp4`
- [ ] The user checks the video again. The words are still a DRAFT by Claude
- [ ] The user records their voice, once, with the final words from `words.md` (`voice.md` and `script.md` are old)
- [ ] Final MP4. Publish only after the user's yes, and only when the result email really works

## 7. Questions for the user

1. Which scenes must change?
2. The video is about 4 minutes long. OK, or cut something?
3. Are the DRAFT words right?
