<sub>[Backtests](../../README.md) · Spec: [S5-etf-pullback.md](../../../strategies/mine/S5-etf-pullback.md) · Numbers: [results.md](results.md)</sub>

# S5 · ETF pullback in an uptrend: backtest summary (2026-12-16)

**Verdict: S5 does NOT beat SPY after costs.**
- The dip-and-bounce effect is visible before costs: the average trade made +$0.19 to +$0.25 gross.
- But each round trip costs about $0.20, so after costs the test period lost $0.01 per trade.
- In 2014–2026 the assumed costs ($263) were larger than the entire gross profit ($247).
- **Even with zero costs**, its test-period Sharpe (0.50) is below simply holding SPY (0.66). No cost assumption rescues it.

*Educational, not financial advice.*

## Headline numbers (V1: −8%/+16% exits plus the bounce exit, no regime filter, 10 bps per side)

| | Build 2000–2013 | Test 2014–2026 |
|---|---:|---:|
| Trades (per year) | 941 (67) | 1,316 (101) |
| Total net profit | +$50 (+10% of $500) | **−$16 (−3%)** |
| Average per $100 trade, net (gross) | +$0.05 (+$0.25) | −$0.01 (+$0.19) |
| Unconditional SPY trade of the same length (§6.6) | −$0.12 | −$0.00 |
| **Excess per trade over that benchmark** | **+$0.18** (naive t 2.3) | **−$0.01** (t −0.2) |
| Matched SPY trades, same dates (for information) | +$0.09 (excess −$0.04) | −$0.02 (excess +$0.00) |
| Win rate | 65% | 61% |
| Average win / average loss | +$1.19 / −$2.02 | +$1.10 / −$1.75 |
| Days held: average (median) | 4.6 (4) | 4.7 (4) |
| Max drawdown | −$90 (−18% of $500) | −$155 (−31%) |
| Longest losing streak | 10 trades | 8 trades |
| Sharpe: sleeve vs $500 SPY buy-and-hold | 0.11 vs 0.24 | **−0.03 vs 0.66** |
| Sharpe with zero costs (best case, information only) | 0.51 vs 0.24 | **0.50 vs 0.66** |
| $500 SPY bought and held instead | +$304 | +$1,841 |

## The rejection tests written before testing

| Test | Result |
|---|---|
| V1 beats SPY after costs in the test period (§6, with §6.6) | **Fail.** Excess −$0.01 per trade (t −0.2), and Sharpe −0.03 vs 0.66 |
| Build-period excess over the unconditional benchmark is above zero | Pass: +$0.18 per trade. But see "decay" below |

## What this means, in plain language

1. **The bounce is real, but it's small and market-wide.**
   - 96% of trades ended on the bounce exit, after a median of 4 days, and about 6 in 10 trades won.
   - That's exactly the pattern I predicted: many small wins, a few bigger losses.
   - But the matched-SPY column is about zero in both periods. Buying XLK on its dip did no better than buying SPY on the same day. The bounce comes from the whole market, not from the chosen fund.
2. **Costs decide it.**
   - Each $100 round trip is charged $0.20 (10 bps per side). The gross edge per trade is $0.19–0.25.
   - A strategy that trades 100 times a year for a 4-day bounce lives or dies on costs, and at our assumed costs it dies.
3. **Even free trading wouldn't pass your rules.**
   - With zero costs, the test-period Sharpe is 0.50 against SPY's 0.66.
   - So it's not "the costs were too pessimistic". Holding SPY simply had a better ride per unit of risk from 2014 to 2026.
4. **The edge decayed.**
   - Against the same-length SPY benchmark, the build period showed +$0.18 per trade (t 2.3). The test period showed nothing.
   - The rule was published in 2008, so this fits the familiar story of an edge shrinking once many people trade it.
   - It's flagged under conventions §7: the test excess is less than half the build excess.
   - Also, that build t of 2.3 overstates the evidence. Trades overlap and cluster on the same market-wide dip days, so they aren't independent.
5. **Mostly idle money.** On average only $96 (build) to $151 (test) of the $500 was invested, because positions last 4–5 days and signals come in bursts. Hence the tiny dollar profits next to +$1,841 for SPY held.

## Variants and checks (none rescues it)

Test-period excess per trade over the unconditional SPY benchmark (t):

| V1 | V2 (+ regime filter) | V3 (ATR exits) | V4 (ATR + filter) |
|---:|---:|---:|---:|
| −$0.01 (−0.2) | −$0.01 (−0.2) | +$0.02 (0.4) | +$0.01 (0.2) |

- **Robustness:**
  - RSI < 5 gave +$0.06 (t 0.7) with fewer, deeper dips.
  - RSI < 15 gave −$0.03, and the 5-day-low definition −$0.04.
  - Deeper dips bounce a little more, but nothing comes close to t 3.
- **Baseline without the 200-day filter:** build +$0.29 (t 3.3), test −$0.02.
  - So the trend filter didn't help even in the build period.
  - And the strongest build number is the one that disappeared completely in the test period: a reminder that a t above 3 in the build period is no guarantee.
- **20 bps cost stress:** test −$0.21 per trade, −$277 in total, and R7 fired.
- **Every variant's sleeve Sharpe is below SPY's** in the test period.

## By market condition

**No reliable pattern.**
- **Down markets:** −$0.29 per trade on 89 trades (build), +$0.07 on 54 trades (test).
- **Sideways:** +$0.46 (build), −$0.13 (test).
- Most trades start in up markets (83% build, 90% test).

## Rules seen in action

- **R8 fired often:** 47 times in the build period, 83 in the test period. With about 100 trades a year, three losses in a row happens regularly even at a 61% win rate.
- **R10 blocked 656 build-period signals,** mostly in the early 2000s when many ETFs traded under 1M shares a day.
- **R7 never fired in V1,** although the test drawdown reached −$155. Same reason as in Phase 2: R7 counts from the start.
- **Stops were rare** (about 3–4% of trades) and the +16% target was never reached in V1. For ETF dips, the bounce exit and costs decide everything.

## Overfitting check

- **Runs:** 4 variants + 1 cost stress + 1 rule diagnostic + 3 robustness checks + 1 baseline = **10**, nothing tuned, all reported. Plus one information-only check (the zero-cost Sharpe).
- **Project total:** about 59 looks at the data across S1–S5.
- **No positive test-period excess anywhere in S1–S5 reaches t ≥ 2,** let alone 3. The best is S1's clusters baseline at 1.3.

## Matches my expectation?

Mostly:
- I predicted a 60–70% win rate (it was 61–65%), small wins (about +1.1%), and rare stops (3–4%).
- I gave it about a 1-in-4 chance of passing. It didn't.
- The surprise is how close the gross edge sits to the cost line: the whole verdict comes down to two tenths of a percent per trade.
