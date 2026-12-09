<sub>[Backtests](../../README.md) · Spec: [S1-congress-quick-filers.md](../../../strategies/mine/S1-congress-quick-filers.md) · Numbers: [results.md](results.md)</sub>

# S1 · Congress quick filers: backtest summary (2026-12-09)

**Verdict: S1 does NOT beat SPY after costs.**
- Per trade it edges SPY by a few cents to a quarter of a dollar, which is statistical noise (t ≈ 0.4–0.6).
- Its Sharpe is below simply holding SPY in both periods.
- Two of the three rejection tests decided in advance fail. Do not paper trade it as specified.

*Educational, not financial advice.*

## Headline numbers (V1: fixed −8%/+16% exits, no regime filter, 10 bps per side)

| | Build 2019–2022 | Test 2023–2026 |
|---|---:|---:|
| Trades | 255 | 238 |
| Total net profit | +$173 (+35% of $500) | +$254 (+51% of $500) |
| Average per $100 trade, net (gross) | +$0.68 (+$0.88) | +$1.07 (+$1.27) |
| Same days in SPY (matched $100 trades) | +$0.43 | +$0.88 |
| **Excess over SPY per trade** | **+$0.25** (t 0.6) | **+$0.18** (t 0.4) |
| Win rate | 51% | 56% |
| Average win / average loss | +$7.65 / −$6.46 | +$6.65 / −$6.12 |
| Max drawdown | −$185 (−37% of $500) | −$130 (−26%) |
| Longest losing streak | **19 trades** | 14 trades |
| Sharpe: sleeve vs $500 SPY buy-and-hold | 0.47 vs 0.52 | 0.82 vs 1.04 |
| $500 SPY bought and held instead | +$329 | +$486 |

## The three rejection tests written before testing

| Test | Result |
|---|---|
| V1 beats SPY after costs in the test period | **Fail.** Per-trade excess is positive (+$0.18) but tiny, and the Sharpe is below SPY's (0.82 vs 1.04) |
| Quick filers do better than all purchases | **Fail.** All purchases, same rules: +$0.45 excess per trade in the test period, vs +$0.18 for quick filers |
| Senate-only result has the same sign | Pass, weakly. +$0.45 (build) and +$0.50 (test) per trade, but only 131 and 73 trades, t < 1 |

## What this means, in plain language

1. **Quick disclosure didn't help.**
   - The Phase 1 idea was that a member who files fast hands us fresher information. Once your rules are applied (5 slots, R10 liquidity, stops, costs), quick filers did no better than *all* congressional purchases.
   - Neither beat SPY convincingly.
2. **The tiny edge is fragile.**
   - Entering just **one day later** wipes it out (+$0.06 build, −$0.07 test).
   - Widening the cut-off to 30 days makes it negative (−$0.03, −$0.31).
   - Tightening to 10 days looks better (+$0.52, +$0.50, t ≈ 1), but that's exactly the kind of number you'd find by searching. With this many slices, t ≈ 1 is nothing.
   - An effect that lives or dies on one day's timing, in data whose posting time we can't verify exactly, is not something to put money on.
3. **The 5-slot limit made it a different strategy.**
   - Far more signals than slots: 592 build and 726 test signals were skipped for lack of a free slot (R2).
   - So the priority rule (clusters first, then bigger disclosed amounts) chose most trades, not the quick-filing itself.
   - That probably explains why the all-purchases baseline did better here than in Phase 1's raw event study. The slots favour big, multi-member purchases of liquid stocks.
4. **It's a bumpy ride.**
   - A 19-trade losing streak in the build period.
   - A −$185 drawdown, worse than the R7 total-stop level, though R7 didn't fire because R7 counts from the start, not from the peak.
   - R8 fired 28 times in the build period.
5. **Market conditions:** most trades started in up markets (160 build, 212 test). The down and sideways buckets have 11–56 trades each, too few to conclude anything, and they disagree between periods.

## Things worth knowing for later

- **Clusters (2+ members buying the same stock within 30 days)** had the best test-period number: +$0.65 per trade, t 1.3. But the build period was +$0.13, and t 1.3 after this many cuts is well within luck. It's reported, not recommended.
- **Survivorship:** 291 of 2,048 tickers (14%) have no Yahoo prices (delisted or merged), and 137 build-period signals were lost to it. The bias direction is unknown.
- **A spec detail that differs from Phase 1:** for filings that combine several purchases, the spec measures the delay from the *latest* purchase, whereas Phase 1 used the earliest. That's a small change, decided before testing, and noted here for completeness.
- **ETFs filed as "stock":** some House filings list ETFs (e.g. DIA) as stock (ST). They're included, as the spec says "asset type ST".

## Overfitting check

- **Variant count:** about 10 slices in Phase 1 (where 15 days came from), plus 4 variants, 1 cost stress, 1 rule diagnostic, 3 robustness checks, 2 chamber splits and 2 baselines here. That's roughly 23 looks at the same data.
- **What the bar means:** at that count, the best number should be ignored unless t ≥ 3. **Nothing here is close.**
- **Decay:** the test-period excess (+$0.18) is below the build-period excess (+$0.25), but both are noise.

## Matches my expectation?

Yes. Before testing, I wrote that S1 was "the least likely" to survive. It didn't, and the reason is instructive: the effect, if any, is smaller than costs and timing uncertainty.
