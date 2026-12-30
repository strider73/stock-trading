# News skill: upgrade plan

From the talk between the user and Claude on 30 December 2026. **Nothing is changed in the bot yet.** Every step needs the user's yes.
Marks: FACT = measured or read in the code. GUESS = not checked.

## 1. How it works now (FACT)

1. 9:00 New York: n8n starts the scan. The short list keeps 10 stocks
2. About 9:03: `bot/news_check.py` runs the plugin's `news.py` and gets the Yahoo Finance headlines since the last market close
3. One disposable Claude in Docker reads titles and summaries and says OK or SKIP, by the rules in `bot/news/rules.md`
4. Download failed, or no clear answer: SKIP
5. 9:45 to 15:30: the bot buys only stocks with OK

## 2. The problem

| Hole | Finding |
|---|---|
| Too few headlines | FACT: Yahoo gave at most 20 per stock (4 stocks tested, and 2 days of logs). Our own limit of 25 is never reached, so raising it does not help |
| They do not go back far enough | FACT: META's went back 4.7 hours, STX's about 4 days. From the close to our check it is 17 hours |
| Only one source | FACT: Yahoo Finance. The SEC filings of the plugin are switched off (`--no-sec`) |
| Only one check a day | FACT: news after about 9:03 is not seen |
| Claude cannot notice it | FACT: nothing tells it that older headlines are missing, and no headline means OK |

So an earnings report, a lawsuit or a trading halt of last evening can be gone from the list, most likely for a company with much news.
GUESS: after a real report some headlines would still mention it. No case found yet where the bot missed something.

## 3. Possible sources

| Source | Good for | State |
|---|---|---|
| Yahoo Finance | Wide news, stories about customers and markets | In use. Keep it |
| Alpaca News | Company announcements, including earnings | FACT, tested: works with the bot's paper account, no new sign-up. It had the latest earnings reports of META (21 October), CSCO (12 November) and ORCL (14 December) |
| SEC filings (8-K) | Official reports | Already in `news.py`. Wants a name and an email address with every request. Not tested |
| Google News | Many newspapers | FACT: 45 headlines for META of one day, no account. Terms of use not checked |
| Finnhub | Company news and an earnings calendar | Free plan, 60 requests a minute. Needs an account. Not tested |
| Nasdaq earnings calendar | Dates of reports | Did not answer in two tests |

Alpaca cannot replace Yahoo: for the night before 29 December it had 2 headlines for META, 1 for CSCO, none for ORCL and STX.
It did not have the OpenAI story that made Claude skip ORCL.

## 4. Steps

- [ ] **Step 1, small: add Alpaca next to Yahoo.** Python collects from both, Claude judges as before
  - Ask Alpaca for everything since the last close, page by page, so nothing is cut off
  - If one source fails: decide with the user, SKIP or go on with the other one
  - Show the source of each headline in the log and in the email
  - GUESS: this closes most of the earnings hole. It is based on only three examples
- [ ] **Step 2: tell Claude when the list is cut.** If Yahoo's oldest headline is younger than the last close, say so in the question. Then decide with the user: SKIP or OK
- [ ] **Step 3, later: more sources**, for example Google News, Finnhub or the SEC
- [ ] **Step 4, later: check the news more than once a day**, for example again just before a buy. This costs one more Claude run each time

## 5. How we know that it is better

- Take past days on which a listed company reported earnings, and count how often each source shows the report at 9:03
- After some weeks: how many decisions did the new source change, and were they right? (`news-log.jsonl`, `news-results.jsonl`)
- Tests in `bot/test_news_check.py` first, then the bot on the Pi. Not during market hours

## 6. In the introduction video

The video says that the news part is the next upgrade. See `introduction-video-update-plan.md`, part 3.2.
