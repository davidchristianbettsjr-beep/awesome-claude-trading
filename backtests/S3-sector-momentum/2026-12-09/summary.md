<sub>[Backtests](../../README.md) · Spec: [S3-sector-momentum.md](../../../strategies/mine/S3-sector-momentum.md) · Numbers: [results.md](results.md)</sub>

# S3 · Sector momentum: backtest summary (2026-12-09)

**Verdict: S3 does NOT beat SPY after costs.** It fails in the build period and in the test period, in all four variants, and with 3- and 12-month look-backs. Do not paper trade it.

*Educational, not financial advice.*

## Headline numbers (V1: fixed −8%/+16% exits, no regime filter, 10 bps per side)

| | Build 1999–2014 | Test 2015–2026 |
|---|---:|---:|
| Trades | 370 | 378 |
| Total net profit | +$44 (+9% of $500) | +$241 (+48% of $500) |
| Average per $100 trade, net (gross) | +$0.12 (+$0.32) | +$0.64 (+$0.84) |
| Same days in SPY (matched $100 trades) | +$0.22 | +$0.79 |
| **Excess over SPY per trade** | **−$0.10** (t −0.5) | **−$0.15** (t −0.8) |
| Win rate | 55% | 56% |
| Average win / average loss | +$3.78 / −$4.38 | +$3.81 / −$3.46 |
| Max drawdown | −$165 (−33% of $500) | −$56 (−11%) |
| Longest losing streak | 9 trades | 6 trades |
| Sharpe: sleeve vs $500 SPY buy-and-hold | 0.08 vs 0.35 | 0.54 vs 0.70 |
| $500 SPY bought and held instead | +$608 | +$1,628 |

## What this means, in plain language

1. **It picked sectors no better than the market.** Over the same days, the 3 "strongest" sectors returned slightly *less* than SPY. The t-stat is about −0.5 to −0.8: no evidence of skill in either direction.
2. **Costs and R12 eat what little there is.** Costs take about a quarter of the gross profit ($0.84 → $0.64 per trade). R12 makes every position close on day 20, even when the same ETF is bought back the next morning. That's a round trip of costs every 4 weeks.
3. **Sector ETFs mostly move with the market.** Each one holds dozens of large companies, so the difference between the best 3 sectors and SPY is small next to day-to-day noise. Twelve years isn't enough to separate a small edge from luck.
4. **Note C confirmed.** 89% of trades ended on the time exit. The +16% target was hit 4 times in 12 years. For ETFs, the −8%/+16% rules barely matter: the 20-day clock decides.
5. **By market condition (test period):**
   - In **down** and **sideways** markets, S3 beat SPY (+$0.22 and +$0.62 per trade).
   - It lagged in **up** markets (−$0.30).
   - **Don't read anything into this.** It's 48 and 33 trades, and the build period showed no such pattern (down −$0.01, sideways −$0.16). That inconsistency is what noise looks like.
6. **Variants:**
   - The regime filter (V2) cut the build-period drawdown from −$165 to −$87, but lowered test-period profit.
   - ATR exits (V3/V4) turned many time exits into stops and targets, with no gain.
   - V4 build is the only cell with positive excess (+$0.02), and its Sharpe (0.12) is still far below SPY's.

## What it taught us about the rules (for the first monthly review, no change now)

- **R8 and batch exits:**
  - S3's three positions all close on the same day. Three losers on one rebalance day count as "3 losses in a row".
  - The 1-session review pause then lands exactly on the next rebalance, so a whole month is skipped. This fired 26–34 times per period.
  - With the pauses switched off (diagnostic run), results were about the same (excess −$0.03 build, −$0.14 test), so here R8 neither saved nor cost much.
  - For strategies that open and close in batches, "3 losses in a row" is closer to "one bad day" than three independent mistakes.
- **R10 in the early years:** sector ETFs often traded under 1M shares a day in 1999–2005, so R10 blocked 154 build-period signals. Today they all pass easily. This is one reason the build sleeve was often under-invested.

## Overfitting check

- **Nothing was tuned.** Runs: 4 variants + 1 cost stress + 2 look-back neighbours + 1 rule diagnostic = 8, all reported.
- **The neighbours agree** (test excess: 3-month −$0.21, 12-month −$0.12), so 6 months wasn't an unlucky pick. The idea just doesn't beat SPY in this form.

## My expectation vs the result

Before testing, I wrote that S3 was "the most likely to survive". **It didn't.** That's useful: a well-known, published effect, tested honestly with realistic costs and your holding rules, still doesn't beat simply holding SPY.
