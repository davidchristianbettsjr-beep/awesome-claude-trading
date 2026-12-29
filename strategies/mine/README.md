<sub>[Strategies](../README.md)</sub>

# My strategies

The rest of `strategies/` is the course's library of 44 published strategies. My own strategies live in this folder so the two don't get mixed up.

**Rule: write the spec before writing any code.** Changing a spec after seeing backtest results counts as a new variant and goes in that spec's "Variants tried" list. This is how we keep count of how many things we tried, which is the main defence against overfitting.

## Index

Shared rules for every backtest (fills, costs, how R1–R12 are simulated, verdict rules): [backtest-conventions.md](backtest-conventions.md).

All four side by side, and the decision for Phase 3: [backtests/phase2-summary.md](../../backtests/phase2-summary.md).

| # | Strategy | Status | Spec | Backtest |
|---|---|---|---|---|
| S1 | Congress quick filers | backtested: **does not beat SPY** | [S1-congress-quick-filers.md](S1-congress-quick-filers.md) | [2026-12-09](../../backtests/S1-congress-quick-filers/2026-12-09/summary.md) |
| S2 | Earnings-surprise drift | backtested: **does not beat SPY** | [S2-earnings-surprise-drift.md](S2-earnings-surprise-drift.md) | [2026-12-09](../../backtests/S2-earnings-surprise-drift/2026-12-09/summary.md) |
| S3 | Sector momentum | backtested: **does not beat SPY** | [S3-sector-momentum.md](S3-sector-momentum.md) | [2026-12-09](../../backtests/S3-sector-momentum/2026-12-09/summary.md) |
| S4 | FDA first-approval basket | backtested: **fails** (too few trades, loses money) | [S4-fda-first-approval.md](S4-fda-first-approval.md) | [2026-12-09](../../backtests/S4-fda-first-approval/2026-12-09/summary.md) |
| S5 | ETF pullback in an uptrend | backtested: **does not beat SPY** | [S5-etf-pullback.md](S5-etf-pullback.md) | [2026-12-16](../../backtests/S5-etf-pullback/2026-12-16/summary.md) |
| S6 | Insider purchase clusters | backtested (round 2): **does not beat SPY** | [S6-insider-clusters.md](S6-insider-clusters.md) | [2026-12-19](../../backtests/round2-insider/2026-12-19/summary.md) |
| S3b | Industry rotation, 3-month holds (rules v2) | backtested (round 3): **does not beat SPY** | [S3b-industry-rotation.md](S3b-industry-rotation.md) | [2026-12-21](../../backtests/round3-industry/2026-12-21/summary.md) |
| S6b | Opportunistic insider clusters: routine buyers dropped, most dollars first (rules v2) | backtested (round 4): beats SPY in 2009–12 but **not S6 on the same data**; H7 rejected | [S6b-opportunistic-insiders.md](S6b-opportunistic-insiders.md) | [2026-12-28](../../backtests/round4-opportunistic/2026-12-28/summary.md) |
| B | SPY benchmark: matched $100 trades + $500 buy-and-hold | spec v1 (2026-12-09) | [B-spy-benchmark.md](B-spy-benchmark.md) | with each strategy |

## Spec template

```
# <Strategy name>

- Idea in one sentence:
- Why it might work / who loses to us:
- Universe:            which stocks/ETFs, and whether the list has survivorship bias
- Data needed:         each item, plus WHEN it becomes known (e.g. "Senate PTR: on the filing date")
- Entry:               exact condition, checked after the close; fill at next day's open, limit price = ...
- Exit:                target / stop / time / strategy exit; which one wins if two trigger the same day
- Stop:                (R3)
- Sizing:              $100 per trade (R1), max 5 open (R2)
- Market conditions it should work in:
- What result would make me reject it (decided BEFORE testing):
- Parameters, and why they are round numbers:
- Variants tried:      every one, with date
```
