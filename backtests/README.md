# backtests/

**Phase 2 results (2026-12-09):** [phase2-summary.md](phase2-summary.md). S1–S4 each have a dated folder below. None beats SPY after costs.

**Phase 2b (2026-12-16):** [S5 ETF pullback](S5-etf-pullback/2026-12-16/summary.md) doesn't beat SPY either.

**Improvement loop:** [round 1](round1-validation/2026-12-16/summary.md) (S5 with deeper pullbacks, on 30 untouched ETFs), [round 2](round2-insider/2026-12-19/summary.md) (S6 insider purchase clusters) and [round 3](round3-industry/2026-12-21/summary.md) (S3b industry rotation with 3-month holds, the first backtest under rules v2): all rejected.

One folder per run: `backtests/<strategy>/<YYYY-MM-DD>/`, containing:

| File | What it is |
|---|---|
| `summary.md` | Metrics tables plus a plain-English interpretation and an overfitting check |
| `trades.csv` | Every simulated trade, same columns as `journal/trades.csv` |
| `equity.csv` | Daily equity, used by the dashboard |

## What every run reports

In **percent and in dollars per $100 trade**, **net and gross of costs**, for the **build period and the later test period** separately:

- total profit, number of trades, win rate
- average win vs. average loss
- max drawdown, longest losing streak
- Sharpe (and its t-stat ≈ Sharpe × √years)
- the same numbers in **up / down / sideways** markets
- the same numbers for the **SPY benchmark**

## Honesty rules

- Signals use only data public on that date. Fills happen at the **next** day's open, never at a price already used to make the signal.
- Costs and slippage on every trade.
- The test period is looked at **once**. If we go back and tweak, that's a new variant and gets counted.
- If a strategy doesn't beat SPY after costs, the summary says so in its first line.

*Note:* `.gitignore` ignores `*.png`, so charts live in `reports/dashboard.html`, not in image files.
