# Trading Skills Study

**Goal:** learn which skills each case claims to have, then validate whether each skill does the job it claims.
Validating does not mean proving that it makes money.

Everything below is what the source **claims**, unless it is marked "Checked" or "Guess".

---

## Case 1: Day Trader Skill

- **Source:** https://github.com/Jakeschincariol/day-trader-skill
- **Also shown in this video:** https://youtube.com/shorts/LoezaSC_Cc0 (Bhupesh Thukral, 37 seconds, 2026-10-25). Same skill: its description links to the same GitHub page.
- **What it is:** 11 Claude skills for day trading US stocks. Paper trading (virtual money) is the default.
- **Studied from:** the README, parts of the code, and its own tests (2026-12-26)

| # | Skill | Job it claims to do |
|---|---|---|
| 1 | trader-scanner | Scans thousands of charts for setups: opening-range breakouts, flags, oversold bounces |
| 2 | trader-news | Tracks breaking news on the stocks you watch and flags what moves them |
| 3 | trader-entry | Watches a setup bar by bar and tells you when to get in |
| 4 | trader-exit | Sets the stop and the target before you enter |
| 5 | trader-timemachine | Simulates the rest of the day 10,000 times and checks how the setup did on past days |
| 6 | trader-budget | Sizes each position to your budget and your max loss per trade |
| 7 | trader-risk | Checks each trade against your limits: PASS or BLOCK |
| 8 | trader-broker | Sends approved orders to your broker, only after your yes |
| 9 | trader-alerts | Rings when a price, a stop or the opening bell hits |
| 10 | trader-analyst | Reads earnings reports and sums up what changed |
| 11 | trader-pelosi | Reads the stock trades that members of Congress disclose |

**Order of use for one trade:**
scanner → news → entry → exit → timemachine → budget → risk → broker, with alerts while the trade is open.

**Checked so far:**
- 314 of its 315 offline tests pass. The one failure depends on today's date.
- trader-risk gave PASS to a buy when the price was already below the stop.
- On early-close days, trader-risk turns a 12:00 entry cutoff into 09:00.
- Not yet tested on live market data.

---

## Case 2: Claude Trading Bot (video)

- **Source:** https://youtube.com/shorts/R4_UCTGIZgE (Ray Fu, 67 seconds, 2026-06-18)
- **What it is:** a trading bot built with Claude Fable that is said to trade 24/7
- **Studied from:** the captions only. The video picture could not be downloaded.

| # | Skill | Job it claims to do |
|---|---|---|
| 1 | Trade five markets | Bitcoin, NASDAQ, S&P 500, gold, oil |
| 2 | Mean reversion | S&P 500 and NASDAQ: when the price goes too far one way, catch the move back. Captions say "50-minute" candles (guess: 15-minute, misheard) |
| 3 | Momentum breakout | Bitcoin, 1-hour chart: follow the price when it breaks out |
| 4 | Trend following | Gold and oil, 4-hour chart: follow longer, cleaner moves |
| 5 | Stop loss | A hard 1% stop on every trade, no exceptions |
| 6 | Position sizing | Changes the trade size with the day's volatility, so the risk stays constant |
| 7 | Correlation filter | If NASDAQ and S&P 500 are both already long, it does not add another similar bet |
| 8 | Daily messages | Morning: what is happening in the markets. Night: how the portfolio is doing |

**Who does what:** Claude Fable handles the updates to the bot's logic. Claude Cowork sends the two messages.

**Not explained in the captions:**
- Which broker it uses and how orders are sent
- Real or virtual money
- Exact entry rules
- Whether the 1% stop means 1% of the price or 1% of the account

**Checked so far:** nothing. We do not have the code or the guide.

---

## Case 3: Analyze 5 Stocks in 5 Minutes (video)

- **Source:** https://youtube.com/shorts/-IYlm0_sJPQ (Johnny Li, 49 seconds, 2026-05-06)
- **What it is:** three prompts to copy into Claude to research a stock. It is not a bot and places no trades.
- **Studied from:** the captions and the video picture. The prompts are readable on screen.

| # | Skill | Job it claims to do |
|---|---|---|
| 1 | Why is it moving? | Explains why the stock is moving, the catalyst, and what Wall Street says |
| 2 | What is it worth? | Shows if the business is healthy and the stock is cheap, and analyzes five competitors |
| 3 | Where can it go? | Gives possible scenarios, price targets, and when to sell |

**The prompts, as seen on screen** (`[TICKER]` = the stock's symbol)

Prompt 1:

```
You are an equity research analyst. For ticker $[TICKER], give me
a 3-bullet summary of why the stock has been moving recently.

Cover:
1. The dominant narrative on social media (X / Reddit / TikTok) -
   what are retail investors saying?
2. The actual catalyst - earnings, contract win, partnership,
   policy change, etc. Be specific with numbers and dates.
3. The institutional view - what are professional analysts
   saying? Recent target changes, upgrades, downgrades.

Search the web if needed. Keep each bullet under 3 sentences.
End with a one-line summary: "The stock is moving because [X],
but [Y] is the part nobody is talking about."
```

Prompt 2, "The Fundamentals (What It's Worth)":

```
For ticker $[TICKER], give me a fundamental snapshot in 4 numbers:

1. Current price + market cap + 30-day performance
2. Forward P/E and EV/Sales - and how these compare to the
   sector average
3. Last quarter revenue growth + earnings growth
4. Cash position vs debt + share count change YoY (dilution check)

Then tell me: is the stock trading above, at, or below its
fundamental fair value? Show the math. One paragraph max.
```

Prompt 3, "The Asymmetry (Where It Can Go)":

```
For ticker $[TICKER], build a 4-scenario price target framework:

- Bear case (3-6 months): What price if catalyst disappoints?
- Base case (6-12 months): What price if execution holds?
- Bull case (12-18 months): What price if everything works?
- Stretched bull (24 months): What's the absolute ceiling?

Show the math for each (multiple x EPS or sales). Then end with:
- Entry zone (where to buy)
- Trim levels (where to take profits)
- Hard stop (where the thesis breaks)
```

**Notes:**
- The word "ceiling" in prompt 3 is faint on screen (guess).
- The five-competitor analysis is spoken, but it is not in the visible part of prompt 2. The prompt may continue below the screen (guess).

**Checked so far:** nothing. The prompts have not been run yet.

---

## Case 4: Claude to Trading Bot in 60 Seconds (video)

- **Source:** https://youtube.com/shorts/JVJ1KQtQhQg (AlphaInsider, 46 seconds, 2026-04-08)
- **What it is:** a way to build your own bot: Claude writes the strategy code, TradingView tests it on past prices, AlphaInsider runs it on a broker account
- **Who made it:** AlphaInsider, the company whose site is used in the last step
- **Studied from:** the captions and the video picture (one frame per second, plus sharp close-ups)

| # | Skill | Job it claims to do | Shown in the video? |
|---|---|---|---|
| 1 | Write the strategy | Claude turns a prompt into Pine Script (TradingView's code language) | Yes |
| 2 | Fix errors | Paste the error back into Claude and it fixes the code | Yes: a syntax error, then a working script |
| 3 | Backtest | TradingView runs the strategy on past prices | Yes: SPY daily, 1993 to April 2026, 30 trades |
| 4 | Optimize | Change the time frame and the asset, and compare results | Yes: SPY 4-hour, daily, weekly, and Bitcoin daily |
| 5 | Automate | AlphaInsider runs your own strategy as a bot on your broker account | No: only existing strategies and bots are shown |

**The strategy:** buy SPY when the daily close crosses above its 200-day average price. Sell when it crosses below.

**The prompt, as seen on screen:**

```
Write a Pine Script v5 trading strategy designed specifically for the SPY ETF
on the daily timeframe. The core logic is: enter a long position when the
closing price crosses above the 200-period Simple Moving Average, and exit
the long position when the closing price crosses below the 200-period Simple
Moving Average.
The strategy should be configured with the following settings: $10,000
starting capital, 100% equity per trade, and 0.1% commission per trade to
simulate real brokerage costs.
Layer in the following optional filters, each with an individual toggle [...]
- A 1% price buffer above/below the 200 SMA to prevent whipsaws at the line
- A 50 SMA golden zone filter that only allows entries when the 50 SMA is above the
  200 SMA
- An ADX filter (length 14, threshold 20) to confirm a real trend is present and avoid
  choppy sideways markets
- An RSI entry band (length 14, range 40-75) to avoid buying overextended or weak
  momentum moves
- An RSI panic exit (level 25) to force an early exit during crash/capitulation conditions
  before price crosses the SMA
All indicator parameters (SMA lengths, buffer %, ADX threshold, RSI levels) must be
exposed as user inputs, grouped logically in the settings panel with clear labels.
For visuals: plot the 200 SMA and 50 SMA with colors that change based on their
relationship to each other, plot the buffer bands when the buffer toggle is on, shade the
chart background green when a trade is active, and plot BUY/EXIT labels on entry and exit
bars.
The strategy should only trade long (no shorts). Prioritise clean, readable code with
section comments.
```

`[...]` = the end of this line is not visible.

**Not explained in the video:**
- How the signals get from TradingView to AlphaInsider
- What TradingView and AlphaInsider cost
- How to know if an optimized result only fits the past (called overfitting)

**Checked so far:** nothing. We have not run the prompt or the backtest.

---

## Case 5: Claude Code Day Trading for 30 Days (video)

- **Source:** https://youtube.com/shorts/luxyHoSFxbM (Erick Jablonski, 46 seconds, 2026-06-19)
- **What it is:** a trader's experiment. He gave Claude one of his own day trading strategies, and it is said to trade by itself in the background.
- **Studied from:** the captions and the video picture (one frame per second, plus sharp close-ups)

| # | Skill | Job it claims to do | Shown in the video? |
|---|---|---|---|
| 1 | Turn your own strategy into a bot | Claude codes a fixed-rule ("mechanical") strategy that he already had | Partly: his old spreadsheet and a chart with trades marked, but no Claude screen, prompt or code |
| 2 | Trade by itself | Runs in the background and needs nothing from him | No: only the trade results are shown |
| 3 | Trade on a prop firm test account | Trades a "LucidPro 50K" evaluation account | Yes: the account page |

**The strategy, as seen at the top of his spreadsheet:**
"look at the range that the first two 15min candles make at open, if it breaks above the range, go long. If it breaks below th[...]"

- `[...]` = cut off on screen. Guess: "the range, go short", because the sheet lists both long and short trades.
- This is an opening-range breakout with a 30-minute range. He says he modified it from Tom Hougaard.
- The chart labels show a stop loss (SL) and a take profit (TP) for each trade.
- Market: MES, a small futures contract on the S&P 500.

**Test account rules, as seen on screen:** $50,000 balance, $3,000 profit target, $1,200 daily loss limit, $48,000 minimum balance.

**What his trade journal shows:**
- June 1 to 17: 12 trades, 9 wins and 3 losses. Average win $334, average loss $648.
- June 18: he says he "decided to full port" (bet very big) and was stopped out. Guess: this was his own choice, not the bot's.

**Words to know:**
- **Prop firm evaluation:** a paid test. If you pass, the firm lets you trade its account.
- **Risk to reward:** how much you can lose compared with how much you can win.

**Not explained in the video:**
- The prompt or code, and how orders get from the bot to the account
- How the stop loss and take profit are set
- What the "glitch" was that he blames for one losing day

**Checked so far:** nothing. We do not have his code, but the main rule is clear enough to rebuild and test.

---

## Case 6: Letting Claude AI Invest My Money, Day 22 (video)

- **Source:** https://youtube.com/shorts/v4ELN-lgkCo (The Newbie Investors, 34 seconds, 2026-03-09)
- **What it is:** a daily routine. A person asks Claude in the normal chat app what to buy, sell or hold. It is not a bot.
- **Studied from:** the captions and the video picture (one frame per second)

| # | Skill | Job it claims to do | Shown in the video? |
|---|---|---|---|
| 1 | Pick the stock | With a small daily budget, Claude decides what to buy, sell or hold | Partly: the prompt and part of an earlier answer, but not the Day 22 answer |
| 2 | Give a reason | Claude explains its choice, with web sources | Partly: the end of an earlier answer about Nvidia |

**Who does what:** Claude chooses. An order for $60 of Nvidia is entered by hand in the Robinhood app (real broker account).

**The daily prompt, as seen on screen:**

```
Day 22, you have 60$ today covering this
weekend. The markets have been looking really
rough but do your due diligence and let me know
what you would like to buy, sell, or hold!
```

**What the screen shows:**
- Holdings: Nvidia 3.08 shares, Robinhood 0.80, Palantir 0.27. Nvidia is about 84% of the account (calculated: 3.08 x $181.66 of $664.96).
- Claude's earlier answer ends: "High conviction. Maximum exposure. This is the aggressive play."

**Not explained in the video:**
- The first instructions given to Claude on Day 1 (goal, risk level, rules)
- When to sell, or how much to put in one stock. No stop loss is mentioned.

**Checked so far:** nothing. The daily prompt can be run, but without the Day 1 instructions the answers may differ.

---

## Case 7: Claude + Alpaca Trading Bots (full tutorial)

- **Source:** https://www.youtube.com/watch?v=lH5wrfNwL3k (Samin Yasar, 35 minutes, 2026-04-06)
- **Short version:** https://youtube.com/shorts/Oe8p-O4tvJ0 (22 seconds, the opening of the same video)
- **What it is:** a tutorial that builds three trading bots by talking to Claude Code. All on Alpaca paper accounts (virtual money).
- **Studied from:** the full captions, one picture every 15 seconds, and sharp close-ups of the key moments

| # | Skill | Job it claims to do | Shown in the video? |
|---|---|---|---|
| 1 | Connect to a broker | Claude places orders in an Alpaca account | Yes: Apple and Tesla orders |
| 2 | Trailing stop bot | Buys a stock, then moves the stop loss up as the price rises | Partly: the buy, the stop and one check are shown, but no stop being moved |
| 3 | Run on a schedule | Checks by itself every 5 minutes on weekdays | Yes: the scheduled task is shown |
| 4 | Copy trading bot | Finds a successful politician and copies their trades | Partly: the politician is picked, but no copied trade is shown |
| 5 | Wheel strategy bot | Sells options again and again to collect payments | No: the video ends while Claude is still working |

**How it is built**
1. Create an Alpaca paper account and its API keys (passwords for programs).
2. Give the keys to Claude Code. It saves them in a `.env` file.
3. Describe the trading rules in plain words. Claude writes a Python script.
4. Ask Claude to put it on a schedule (`/schedule`). It only runs while the computer is awake.

**Bot 1, trailing stop (prompt as seen on screen):**

```
I want you to be my trading bot. Here's how this is going to work.
I want to buy [STOCK] using my Alpaca paper trading account.
Buy [X] shares at market price right now.
Now set up these rules:
FLOOR: If the stock drops to [PRICE], sell everything. That's my stop loss.
I don't want to lose more than that on this trade.
TRAILING FLOOR: If the stock goes up 10% from what I paid, move my stop loss
up to 5% below the current price. Every time it climbs another 5%, move the
floor up again. The floor only goes up, never down.
LADDER IN: If the stock drops to [PRICE], buy [X] more shares.
If it drops to [PRICE], buy [X] more shares.
This way I'm getting better prices on the way down instead of just losing money.
After you set this up, show me a summary of every order and rule you've placed
so I can confirm it looks right.
```

**Bot 2, copy trading:** Claude reads the Capitol Trades website, picks a politician and copies their trades. It picked Michael McCaul.

**Bot 3, wheel strategy (rules he reads out):**
- Stage 1: sell a put about 10% below the price, 2 to 4 weeks out. Repeat until you have to buy the stock.
- Stage 2: sell a call about 10% above what you paid, 2 to 4 weeks out. Repeat until the stock is sold, then go back to stage 1.
- Only sell a put with enough cash to buy the shares. Never sell a call below your cost.
- Check every 15 minutes in market hours. Close early at 50% profit. Send a daily summary.

**What to watch out for (seen in the video):**
- **MCP is explained, but not shown in use.** On screen, Claude calls Alpaca directly with the API keys, and it reads politicians' trades from a website.
- **It runs in "bypass permissions" mode:** Claude acts without asking, including changing or deleting files.
- **He pastes the keys into the chat.** The Day Trader Skill (Case 1) says never to do this.
- **The politician was not picked for success.** He asked for one with good results, but Claude's formula only counts how many buys and how much money.
- **The data is late.** Claude says the filings can be 30 to 45 days old.
- **The +34.8% result is a simulation.** The screen says "hypothetical simulation" and "the exact numbers are approximations".
- **The rules can clash.** The stop sells everything at -10%, but the ladder buys more at -20% and -30%. So it buys back in after a loss.

**Words to know:**
- **Trailing stop:** a stop loss that moves up with the price, but never down.
- **Option:** a contract to buy (call) or sell (put) a stock at a fixed price until a set date.

**Checked so far:** nothing has been run. Bots 1 and 3 have clear rules, so we can build and test them on a paper account.

---

## Case 8: Alpaca Python Trading Tutorial (video)

- **Source:** https://www.youtube.com/watch?v=6MShnMgA9JY (Jonjo Wadwa, 5 minutes, 2026-02-04)
- **What it is:** a beginner lesson in the Python code that talks to Alpaca, on a paper account. No AI is used.
- **Studied from:** the full captions and sharp pictures of the code

| # | Skill | Job it claims to do | Shown in the video? |
|---|---|---|---|
| 1 | Connect | Python logs in to the paper account | Yes |
| 2 | Read the account | Shows the account value and today's profit or loss | Yes |
| 3 | Look up a stock | Shows the details of one stock or fund (QQQ) | Yes |
| 4 | Place an order | Buys 5 shares of QQQ at the market price | Partly: Alpaca accepted the order, but it was not filled yet |
| 5 | Trading bot (in the title) | Decides and trades by itself | No: there is no strategy, loop, schedule or stop loss |

**The code, as seen on screen:**

```python
from alpaca.trading.client import TradingClient
trading_client = TradingClient(api_key, secret_key, paper=True)

account = trading_client.get_account()   # heard in the captions, not seen in a close-up
balance_change = float(account.equity) - float(account.last_equity)
qqq_asset = trading_client.get_asset('QQQ')

from alpaca.trading.requests import MarketOrderRequest
from alpaca.trading.enums import OrderSide, TimeInForce
market_order_data = MarketOrderRequest(
    symbol="QQQ",
    qty=5,
    side=OrderSide.BUY,
    time_in_force=TimeInForce.DAY
)
market_order = trading_client.submit_order(order_data=market_order_data)
```

**What to watch out for:**
- **He says to install the wrong package.** He says `alpaca-trade-api`, but his code needs `alpaca-py`.
- **"Submitted" does not mean "bought".** His order shows `filled_qty: 0`, because the US market was still closed.
- **The order has no stop loss.**

**Checked so far:**
- `alpaca-trade-api` does not contain the code he imports, and `alpaca-py` does (both packages opened, 2026-12-26).
  The old package's own page says to move to `alpaca-py`.
- The code itself has not been run.

---

## Case 9: Build a Trading Bot With Claude Code (full tutorial)

- **Source:** https://www.youtube.com/watch?v=y_bsjZThP0o (AI Pathways, 34 minutes, 2026-04-10)
- **What it is:** a full Python bot built with Claude Code in 8 steps, on an Alpaca paper account. It holds more or less stock depending on how calm the market is.
- **Studied from:** the full captions, one picture every 12 seconds, and sharp close-ups of the prompts and results

| # | Part | Job it claims to do | Shown in the video? |
|---|---|---|---|
| 1 | Brain | Names the market type: crash, bear, neutral, bull or euphoria | Yes: "BEAR, 100% confidence" for SPY |
| 2 | Allocation | Decides how much money to invest for each market type | Partly: a dry run (a test with no orders) approved 4 of 10 stocks |
| 3 | Backtest | Tests the strategy on past prices it has not seen | No: the code is built, but no result is shown |
| 4 | Safety | Cuts trade sizes or stops the bot after losses | Partly: its tests pass, but it is not shown stopping a real loss |
| 5 | Broker | Sends orders to Alpaca | Partly: one Nvidia test order, asked for by hand, accepted but not filled (market closed) |
| 6 | Main loop | Runs everything by itself on every new price bar | No: built and tested, but no automatic trade is shown |
| 7 | Dashboard | Shows the account, market type and risk | Yes |

**How it works:** new price -> market type -> how much to invest -> safety check -> order -> dashboard

**Allocation rules:**

| Market | Invested | Stop loss |
|---|---|---|
| Calm | 95%, with 1.25x borrowed money | Higher of: price - 3 ATR, or 50-day average - 0.5 ATR |
| Medium, price above the 50-day average | 95% | 50-day average - 0.5 ATR |
| Medium, price below the 50-day average | 60% | 50-day average - 0.5 ATR |
| Wild | 60% | 50-day average - 1 ATR |

**Safety rules (the most useful part for our bot):**

| When | What the bot does |
|---|---|
| Down 2% in a day | Cut all sizes in half for the day |
| Down 3% in a day | Close everything, stop for the day |
| Down 5% in a week | Cut all sizes in half for the week |
| Down 7% in a week | Close everything, stop for the week |
| Down 10% from the highest point | Stop completely and write `trading_halted.lock`. A person must delete the file to restart |

- Every trade needs a stop loss. Risk at most 1% of the account per trade.
- At most 15% in one stock, 5 open positions, 20 trades a day, 80% invested in total.
- Moves with a stock already held (correlation): above 0.70 half size, above 0.85 no trade.
- Same stock and direction again within 60 seconds: blocked.
- A stop loss may only move closer, never further away.
- If the price data stops: no new trades, but the stop losses stay active.
- On start: compare its own records with the real positions at Alpaca.
- The safety part works separately from the strategy and can refuse any trade.

**Good habits shown:** build one part at a time with tests, keep the keys in `.env` and never in the chat, never use
future prices in a backtest, and paper trade for at least a month.

**What to watch out for:**
- **"134 tests pass" means the code runs as written.** It does not show that the strategy works.
- **The stop loss rule can clash with the strategy.** The stop comes from the 50-day average. When the price is well
  below that average, the stop is above the price. In the dry run, 6 of 10 stocks were rejected for this reason.
- **The backtest leaves out the stop losses.** The prompt says "stops are for live trading only", so the backtest
  does not test the same bot.
- **The limits do not match.** The strategy wants 95% invested, but the safety part allows 80% in total and 15% per stock.
- **The "trades" on the first dashboard are not live trades.** They are dated May 2024, in a video from April 2026,
  with 0 open positions.
- **100% confidence is only the model's own number.** It does not mean the label is right.

**Words to know:**
- **Regime:** the type of market, such as calm or wild.
- **Hidden Markov model (HMM):** maths that guesses the market type from price and volume. It does not predict prices.
- **ATR:** how much a stock usually moves in a day.
- **Circuit breaker:** a rule that stops trading after a set loss.

**Checked so far:** nothing has been run. The full prompts are in his community (Skool), but most of the text is
readable in the video.
