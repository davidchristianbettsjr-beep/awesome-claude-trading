# reports/

| File | When | Contents |
|---|---|---|
| `week-YYYY-MM-DD.md` | Every week (dated by the week's Friday) | Total P/L in $, win rate, best and worst trade, rules broken (by rule ID), comparison to SPY, what to change |
| `month-YYYY-MM.md` | Every month | Review of all lessons. Patterns: which strategies, sectors, market conditions and confidence scores actually win. Proposed rule changes (if adopted, they go in the `journal/rules.md` change log with date and reason) |
| `dashboard.html` | Rebuilt after each update (from Phase 3) | Equity curve vs. SPY, P/L per strategy, win rate over time, open positions |

All reports are generated from `journal/trades.csv` and `journal/paper/`, so the numbers always match the journal. During paper trading, `code/project/paper.py` regenerates them every evening. Text written by hand under "## What to change" (weekly) and "## Proposed rule changes" (monthly) is kept when a report is regenerated. When the S5 practice run ends, it also writes `paper-S5-practice-final.md`.
