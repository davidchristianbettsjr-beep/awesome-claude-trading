<sub>[Backtests](../../README.md) · Spec: [S2-earnings-surprise-drift.md](../../../strategies/mine/S2-earnings-surprise-drift.md) · Numbers: [results.md](results.md)</sub>

# S2 · Earnings-surprise drift: backtest summary (2026-12-09)

**Verdict: S2 does NOT beat SPY after costs.**
- It trailed SPY per trade in the build period and edged it in the test period, by amounts that are pure noise (t −0.4 and +0.5).
- Its Sharpe is below buy-and-hold SPY in both periods.
- Both rejection tests decided in advance fail.
- **It failed even though its stock list is tilted in its favour** (see "Survivorship" below).

*Educational, not financial advice.*

## Headline numbers (V1: fixed −8%/+16% exits, no regime filter, 10 bps per side)

| | Build 2014–2019 | Test 2020–2026 |
|---|---:|---:|
| Trades | 364 | 550 |
| Total net profit | +$154 (+31% of $500) | +$453 (+91% of $500) |
| Average per $100 trade, net (gross) | +$0.42 (+$0.62) | +$0.82 (+$1.03) |
| Same days in SPY (matched $100 trades) | +$0.56 | +$0.64 |
| **Excess over SPY per trade** | **−$0.14** (t −0.4) | **+$0.18** (t 0.5) |
| Win rate | 51% | 48% |
| Average win / average loss | +$6.18 / −$5.53 | +$9.15 / −$6.86 |
| Max drawdown | −$109 (−22% of $500) | **−$213 (−43%)** |
| Longest losing streak | 8 trades | 16 trades |
| Sharpe: sleeve vs $500 SPY buy-and-hold | 0.34 vs 0.89 | 0.59 vs 0.74 |
| $500 SPY bought and held instead | +$482 | +$731 |

## The rejection tests written before testing

| Test | Result |
|---|---|
| V1 beats SPY after costs in the test period | **Fail.** Excess +$0.18 per trade (t 0.5), Sharpe 0.59 vs 0.74 |
| Build period isn't negative | **Fail.** Excess over SPY was −$0.14 per trade in 2014–2019. The sleeve made money (+$0.42 per trade), but less than SPY on the same days |

## What this means, in plain language

1. **The famous drift has been arbitraged away, at least in this form.**
   - Post-earnings drift was one of the strongest effects in the 1990s papers.
   - After it was published, funds started trading it automatically within seconds of the report.
   - By the time a retail trader buys at the open two days later, what's left is smaller than costs and noise.
2. **The −8% stop cuts winners off early.**
   - Stocks that just reported are volatile. 206 of 550 test trades (37%) were stopped out, 31 of them through a gap.
   - Your rules limit damage, but they also cut the occasional big winner before it runs.
   - The ATR exits (V3/V4) made this worse, not better.
3. **Too many signals, five slots.**
   - Dozens of stocks qualify on the same day in earnings season.
   - 5,140 test-period signals were skipped for lack of a slot, and 11,573 for R10.
   - So the priority rule (biggest surprise first) decides almost everything. Ranking by company size instead did a little better (+$0.28 per trade in the test period, t 0.8). That's still noise, and it's a robustness check, not a candidate.
4. **Bumpy:**
   - The test-period drawdown reached −$213, deeper than your R7 total-stop level, without R7 firing (R7 counts from the start, not the peak).
   - R8 fired 50 times in the test period.
5. **By market condition:**
   - Test-period entries in **down** markets did well: +$2.15 excess per trade, over 83 trades.
   - The build period said the opposite (−$0.93, 30 trades).
   - Two periods that disagree is the signature of noise.

## Survivorship: the universe is tilted in S2's favour

- Nasdaq's historical earnings calendar mostly lists only companies that still trade today.
- Spot checks: Time Warner, Monsanto, Yahoo, LinkedIn, Celgene, Activision, Twitter, Silicon Valley Bank and First Republic are all **absent** from the 2014–2023 history.
- So S2 never "bought" a company that later went bust or disappeared. That usually makes a backtest look *better* than reality.
- **S2 still didn't beat SPY.** Fixing the bias would almost certainly make it worse.

## Data cleaning (decided before any S2 return was computed)

- Reports are kept only where Nasdaq's own surprise field is present.
- The rows without it include placeholder actual EPS of 999 (Jumia, nine times) and unit errors (Cactus 431.40, CNQ 368.52). These would otherwise have jumped to the front of the priority queue.
- 29 events in 13 years were removed. Logged in the spec's change list before running.

## Overfitting check

- **Runs:** 4 variants + 1 cost stress + 1 rule diagnostic + 3 robustness checks = 9, nothing tuned.
- **The neighbours agree:** test excess at a +5% threshold is +$0.13, at +20% it's +$0.21, and with company-size priority it's +$0.28. All are within noise of zero.

## Matches my expectation?

Roughly. I gave N1 a confidence of 2 because the effect is well known and had shrunk. The backtest says it's now too small for your costs and holding rules.
