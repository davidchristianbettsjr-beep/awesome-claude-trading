# reports/

| File | When | Contents |
|---|---|---|
| `week-YYYY-MM-DD.md` | Every week (dated by the week's Friday) | Total P/L in $, win rate, best and worst trade, rules broken (by rule ID), comparison to SPY, what to change |
| `month-YYYY-MM.md` | Every month | Review of all lessons. Patterns: which strategies, sectors, market conditions and confidence scores actually win. Proposed rule changes (if adopted, they go in the `journal/rules.md` change log with date and reason) |
| `dashboard.html` | Rebuilt after each update (from Phase 3) | Equity curve vs. SPY, P/L per strategy, win rate over time, open positions |

All reports are generated from `journal/trades.csv` and `journal/paper/`. Trade P/L in the reports comes from the nightly re-run, which includes dividends once the data source records them; where that differs from the fill-based P/L in `journal/trades.csv`, the weekly report says so in a footnote, and its "Restatements" section lists every change in the re-run's view of past orders and fills (`journal/paper/restatements.csv`). Weekly and final reports also split closed trades into **on-time** orders and **late** ones (computed after the open they were meant for, which a real trader could not have placed). During paper trading, `code/project/paper.py` regenerates them every evening. Text written by hand under "## What to change" (weekly) and "## Proposed rule changes" (monthly) is kept when a report is regenerated. When the S5 practice run ends, it also writes `paper-S5-practice-final.md`.
