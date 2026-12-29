<sub>[My strategies](README.md)</sub>

# S6b · Opportunistic insider purchase clusters

**Spec v1, written 2026-12-28 (New York date), before any 2006–2012 insider data was downloaded.** Shared rules: [backtest-conventions.md](backtest-conventions.md), with the rules v2 values (10 slots of $50, R10 in dollars). Hypothesis H7 in the [improvement backlog](../../research/improvement-backlog.md). Tested in improvement round 4: [plan](../../research/2026-12-28-round4-plan.md). Built on [S6](S6-insider-clusters.md), which was rejected in round 2.

*Educational, not financial advice.*

**Status: rejected in round 4 (2026-12-28).** It beat SPY in 2009–2012 (+$0.37 per $50 trade, t 2.11; Sharpe 0.90 vs 0.69), but not S6 run on the same data (+$0.366 vs +$0.372 per trade): the two made 88% the same trades. 58% of the signals had no prices (survivorship). [Result](../../backtests/round4-opportunistic/2026-12-28/summary.md).

- **Idea in one sentence:** S6, but count only purchases by insiders who don't buy on a fixed yearly calendar, and when slots are short, take the clusters with the most money first.
- **Why it might work / who loses to us:**
  - Cohen, Malloy & Pomorski (2012) split insiders into "routine" ones, who trade in the same calendar month year after year, and "opportunistic" ones. They found routine trades carry almost no information. Portfolios of opportunistic trades earned abnormal returns of about 82 bps a month value-weighted (180 bps equal-weighted, which leans on small stocks) in 1986–2007.
  - Round 2 showed the problem in my own data. Officers at Consolidated Edison (23 of them, median purchase $2,311, often fractional shares) and Terex (median $1,168) buy a little every month through company plans. Several insiders buying every month always looks like a "cluster". S6's "more insiders first" priority put them at the front of the queue: 100 of 473 trades in 2013–19 and 36 of 569 in 2020–26.
  - Ranking by dollars puts large, deliberate purchases first and small plan purchases last.
  - Who loses: as in S6, people who sell in the weeks after the filing, without the insiders' information.
- **Why it might not work:**
  - Everything that held S6 back still applies:
    - R10 excludes the small companies where the effect is biggest;
    - R12 ends every hold within 4 weeks;
    - insider filings are now watched by many websites, so the edge may be gone.
  - The filter changes only part of the trades. In S6's 2020–26 test, ConEd and Terex were 6% of trades.
  - Ranking by dollars favours big companies, whose insiders are richer, and big companies may hold less hidden information.
- **Universe:** as S6: US-listed companies whose officers or directors file Form 4 with the SEC.
  - **Survivorship bias:** worse than in round 2. Companies that traded in 2009–2012 have had 14–17 years to be taken over, go private or fail. Yahoo has no prices for them. They are counted as "no price data" and reported. The round 4 decision rule downgrades a pass if too many are missing.
- **Data needed, and when it is known:**
  - **SEC Insider Transactions Data Sets, 2006 Q1 to 2012 Q4**, parsed exactly as in round 2 (`code/project/insider.py`). SEC's files start in 2006 Q1.
  - **Filing date:** as S6. Anything dated D was public by the evening of D. The signal is computed after the close of D, and the buy is at the next open.
  - **Prices:** Yahoo daily bars under each company's current ticker. The ticker comes from the same SEC CIK-to-ticker list round 2 used (downloaded 19 Dec 2026).
    - Adjusted bars give the returns, stops and targets.
    - The actual close (adjusted for splits, not dividends) gives R10's dollar volume.
  - **Earnings dates for R11:** from the company's own 8-K filings under Item 2.02 ("Results of Operations and Financial Condition"). Companies have had to file these with the SEC when they publish results since 2004.
    - Two dates count as report dates: the date of the event and the filing date.
    - The Nasdaq history used in round 2 starts in 2013.
    - Matching is by company ID (CIK), so ticker changes don't matter.
- **Purchases that count:** as S6:
  - original Form 4 filings;
  - non-derivative code **P**, marked acquired, with shares and price above zero;
  - common stock or ADSs (the same title filter);
  - made by a **director or an officer**.
- **Routine buyers (new):**
  - An insider is a **routine buyer of a company in calendar year Y** if there is a calendar month in which they made a qualifying purchase of that company's shares in **each of the 3 previous years** (Y−1, Y−2 and Y−3).
  - Each company is handled separately. A director who buys every March at company A is routine at A only.
  - All of a routine buyer's purchases dated in year Y (by transaction date) are ignored.
  - Only purchases filed by the day the signal is computed count towards the test. A late filing can't make someone routine before it was public.
  - **Everyone else counts as opportunistic**, including insiders with less than 3 years of purchase history. This follows the backlog's wording ("drop routine buyers").
  - The paper's own classification text couldn't be checked: its PDF wouldn't load from here. The definition above is H7 as written in the backlog on 2026-12-19, before any of this data was seen.
- **Signal (V1):** S6's rule, applied to opportunistic purchases only.
  - On filing date D, take the opportunistic purchases filed on or before D with transaction dates from D − 30 calendar days to D.
  - If they come from **2 or more different insiders**, and at least one of them was filed on D, the company signals on D.
  - Repeat signals while a stock is held are skipped (R9).
  - If D isn't a trading day, the next trading day's close is the signal day.
- **Entry:** buy limit at the signal-day close + 2% for the next open (R14), if R10 and R11 pass.
  - R10 v2: actual close > $5 and 20-day average dollar volume > $20M.
- **Priority when slots are short (R2), changed from S6:**
  1. **More dollars bought in the window** (opportunistic purchases only, shares × price).
  2. Then more distinct insiders.
  3. Then alphabetical.
- **Exit:** as S6: −8% stop (R3), +16% target (R4), close of day 20 (R12). S6b has no exit of its own, so R12's 4-week limit applies under rules v2 too.
- **Sizing:** rules v2: $50 per trade, at most 10 open, a $500 sleeve.
- **Market conditions it should work in:** any. Insider buying jumps after market falls, so signals bunch up in late 2008 and early 2009, and again in mid-2011.
- **Benchmark:** a stock-picking strategy, so it is compared with matched $50 SPY trades on the same dates (conventions §6.1), and with $500 of SPY bought and held for the Sharpe test.
- **Test period:** signals from 1 Jan 2009 to 31 Dec 2012. Open trades run to their exits.
  - 2006–2008 is only the look-back for the routine test, because 2009 is the first year with 3 full previous years of data.
  - There is no build period. 2013–2026 is where H7 came from, so it can't test H7.
  - Nobody on this project has looked at insider data from before 2013.
- **What would make me reject it (decided now):** the round 4 plan §3. In short:
  - it fails to beat SPY in 2009–2012 (per trade and Sharpe);
  - or it doesn't beat S6 run on the same data under the same rules;
  - or t < 2;
  - or fewer than 30 trades.
  - A pass is downgraded to "not confirmed" if more than 25% of its signals have no prices.
- **Parameters, and why they are round:**
  - 3 previous years and "same calendar month": from the backlog (H7), after the paper. Both were written down before any of this data was seen.
  - 2 insiders and 30 days: unchanged from S6.
  - Everything else is the shared rules.
- **Robustness (V1 only, not for selection):** routine = the same month in each of the **2** previous years (run R4-d). Nothing else is varied, to keep the number of looks down.
- **Not run in this round:**
  - S6b on 2013–2026: in-sample for H7, and 2 more looks.
  - Conventions variants V2–V4.

## Variants tried

| Date | Variant | Seen results first? |
|---|---|---|
| 2026-12-19 | H7 written into the backlog after round 2: drop routine buyers (same month in each of the 3 previous years), rank by dollars | Yes: suggested by round 2's 2013–26 trades (who took the slots). It is never tested on that data |
| 2026-12-28 | Round 4: S6b V1 (R4-a), S6 V1 under rules v2 as the reference (R4-b), S6b at 20 bps (R4-c), routine over 2 years (R4-d). Data: SEC files 2006–2012, test 2009–2012 | No: plan and spec committed before any 2006–2012 data was downloaded. Run 2026-12-28: rejected (doesn't beat S6) |
