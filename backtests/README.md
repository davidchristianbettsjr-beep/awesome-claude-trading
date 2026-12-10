# backtests/

**Phase 2 results (2026-12-09):** [phase2-summary.md](phase2-summary.md). S1–S4 each have a dated folder below. None beats SPY after costs.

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
