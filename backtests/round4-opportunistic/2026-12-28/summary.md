# Improvement round 4: result

Plan, committed before any 2006–2012 data was downloaded: [research/2026-12-28-round4-plan.md](../../../research/2026-12-28-round4-plan.md). Spec: [S6b-opportunistic-insiders.md](../../../strategies/mine/S6b-opportunistic-insiders.md). Numbers: [results.md](results.md) (V1 there = run R4-a). Code: `code/project/s6b_opportunistic.py`. Educational, not financial advice.

## Verdict: H7 rejected (S6b doesn't beat S6)

S6b is S6 with two changes: routine buyers are dropped, and clusters are ranked by dollars instead of headcount.

All runs use rules v2:
- $50 trades, 10 slots;
- R10: dollar volume > $20M a day;
- 10 bps per side, −8% / +16%, day 20.

The test covers signals from 2009–2012, in SEC insider files nobody here had opened before.

| Run | Trades | Net per $50 trade | SPY on the same dates | Difference | t | Sharpe (SPY) | Win rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| **R4-a S6b V1** | 447 | +$0.70 | +$0.34 | **+$0.37** | 2.11 | 0.90 (0.69) | 51% |
| R4-b S6 V1, the reference | 457 | +$0.69 | +$0.32 | +$0.37 | 2.19 | 0.91 (0.69) | 52% |
| R4-c S6b at 20 bps per side | 447 | +$0.60 | +$0.34 (SPY at 10 bps) | +$0.27 | – | 0.77 (0.69) | 51% |
| R4-d routine over 2 years | 404 | +$0.71 | +$0.29 | +$0.42 | 2.32 | 0.86 (0.69) | 53% |

The pre-registered decision rule, for R4-a:

- (a) beats SPY: **yes**. +$0.70 per trade against +$0.34, and Sharpe 0.90 against 0.69.
- (b) beats the current version, S6 on the same data: **no**. Excess per trade +$0.366, against S6's +$0.372.
- (c) t ≥ 2: yes (2.11). Not convincing: that needs 3.
- (d) at least 30 trades: yes (447).
- (e) at most 25% of signals missing prices: **no** (57.7%). That alone would have made any pass "not confirmed".

**H7 is rejected.** Dropping routine buyers and ranking by dollars didn't improve S6. The plan's branch for this case: "beats SPY with t ≥ 2 but not R4-b: dropping routine buyers didn't help". S6's own result here is information only. S6 stays rejected, because it failed on 2013–2026 in round 2.

**Flags: none.**
- Not fragile to costs: at 20 bps, S6b still made +$0.60 against SPY's +$0.34.
- Not fragile to the routine definition: R4-d has the same sign.
- Doesn't depend on 2009: +$0.39 per trade on 2010–12 signals alone.
- Doesn't depend on one company: without EQT, the biggest contributor, it is +$0.34.

**Prediction check.**
- I gave 37% to "beats SPY per trade but fails on t, Sharpe or (b)". It landed there, failing only (b).
- I gave 55% to S6b beating S6. It lost by $0.006 a trade, which is a tie in practice.
- The edge over SPY was bigger than I expected: +$0.37 per $50 trade, against $0.10–0.25.
- There were fewer trades than expected: 447, against 500–650.

## Why the filter made no difference

1. **The two runs made almost the same trades.** 394 of S6b's 447 trades were also S6 trades: same stock, same entry day.
2. **R10 already does most of the filtering.**
   - Routine buyers cluster in small companies (York Water, many small banks), and R10 excludes those.
   - Routine buyers make 7–16% of all purchases. But among signals that pass R10, S6b has only 5% fewer than S6.
3. **The slots were rarely full.**
   - In 4 years, only 137 signals were turned away for lack of a free slot.
   - When there is room, every signal that passes the rules gets bought, whatever its priority. So ranking by dollars rarely changed anything.
4. **The 3-year rule misses new plan buyers.**
   - Terex and ConEd still took 35 and 25 of S6b's 447 trades. In S6 they took 45 and 32.
   - At Terex, 7 of the 12 buyers counted as "opportunistic" in 2009–12 first appear buying in 2009 or later. An officer who joins a monthly purchase plan looks opportunistic for their first 3 years. Their purchases are small: median $457 to $4,440 a year.
   - A filter on purchase size would catch them. That idea comes from this data, though, so only forward data could test it.

## What else round 4 showed (information, not part of the verdict)

**S6 itself, under rules v2, beat SPY in 2009–2012.**
- +$0.37 per $50 trade over SPY on the same dates (t 2.19).
- Sharpe 0.91 against 0.69.
- Ahead in each of the 4 years, and not fragile to costs.

S6 and S6b are the first strategies in this project to beat SPY on data no one had looked at. It is still weak evidence:
- **Survivorship.** 58% of the signals couldn't be tested, because those companies no longer trade. Companies that failed after 2012 were often already sliding in 2009–12, and they are missing. That probably flatters the result, by an unknown amount.
- **Noise.** t = 2.2 after about 72 looks. Only t ≥ 3 would really impress.
- **The period.** 2009–2012 was a recovery. In round 2, under rules v1, S6 was behind SPY in 2013–19 (−$0.28 per $100 trade) and ahead in 2020–26 by an amount within noise (t 0.68).

**The money, S6b.**
- $500 made +$314 (+63%) in 2009–2012. $500 in SPY, bought and held, made +$355 (+71%).
- Only $278 was invested on average, so the sleeve made fewer dollars despite its higher Sharpe.
- Worst drawdown: −$123 (−25%), against −$147 for SPY.
- R7 never fired. R8 (3 losses in a row) fired 42 times.

## Honesty checks

- **Untouched data.** The 2006–2012 SEC files had never been opened in this project. Three commits came before any backtest:
  - c77684e: the plan and spec;
  - 590e5fc: the code, tested on made-up data;
  - f8936ea: the counts.
- **Survivorship:** 57.7% of S6b's test signals had no prices. I had given 95% to "more than 25%".
- **R11 worked.** All 209 stocks traded by R4-a or R4-b had 8-K results dates, and the blackout blocked 5 of R4-a's entries.
- **Round 2 is untouched.** Its inputs were re-counted after the download and came out identical.
- **Adjusted prices:** R10's $5 test is approximate for stocks that later did a reverse split, as in every backtest here.
- **Counts after the run.** I counted Terex's and ConEd's trades and their buyers' history. These are counts of trades and purchases, not returns. No other slices of the results were run.

## Looks

4 looks this round (R4-a to R4-d), for about 72 in the project. Nothing was tuned after seeing results.

## What next (my decision)

- As pre-registered, **H7 is rejected** and S6 stays rejected.
- The plan said the insider line closes "unless new evidence comes in". S6 beating SPY under v2 in 2009–12 is new evidence, but it is weak and biased. No untouched history is left: 2006–12 is now used, and round 2 used 2013–26.
- My options:
  1. **Close the insider line.**
  2. **A falsification check first:** run S6 under rules v2 on 2013–2026.
     - The data has been seen, so this can only reject, never confirm. It costs 2 looks.
     - If S6 under v2 is behind SPY in either 2013–19 or 2020–26, the line closes.
     - If not, the clean test is a forward shadow log: S6's daily signals and what they would have made, from SEC's daily Form 4 filings, with no orders and no money. At about 110 trades a year, reaching t ≈ 2 at an edge this size would take 3–4 years.
- **Recommended: option 2.** It can kill the idea cheaply before anyone commits to a multi-year log.
