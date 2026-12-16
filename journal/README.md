# journal/

The record of what I decided and what happened.

| File | What it is |
|---|---|
| [rules.md](rules.md) | My trading rules (R1–R20), phase gates, the pre-trade checklist and the **rule change log** |
| [trades.csv](trades.csv) | One row per closed trade, paper and live (`mode` column) |
| [lessons.md](lessons.md) | A post-mortem after every trade, plus full reviews |
| `tax-ledger.csv` | *(created in Phase 5)* every **real** trade, with short-term and wash-sale flags |
| [checklists/](checklists/) | One R15 pre-trade checklist per buy order, `<signal date>-<TICKER>.md` (paper: written by `paper.py`) |
| [paper/](paper/) | Working files of the paper run, rewritten by `code/project/paper.py` each evening (below) |

## Paper run files (`journal/paper/`)

`code/project/paper.py` runs after each close. It re-runs the backtest simulator (`tradesim.py`, live mode) from the first signal evening to the latest close, then syncs these files. Every decision on a day uses only data up to that day's close, so re-running from the start gives the same past and adds tonight.

| File | What it is |
|---|---|
| `positions.csv` | Open positions at the last close: entry, stop, target, day count, time-exit date, open P/L |
| `orders.csv` | Everything that can execute in the next session: new buy limits, bounce-exit sell limits, standing stops and targets, time exits |
| `orders-log.csv` | Every buy and bounce-exit order ever placed, with its outcome (filled / not filled / pending) and when it was first seen |
| `equity.csv` | Daily: sleeve P/L (net and gross), day P/L, $ deployed, the $500 SPY control, and the difference |
| `events.csv` | Dated log: orders, entries, exits, signals not taken (and why), rule events (R6/R7/R8 pauses) |
| `ids.csv` | Trade IDs (`P-0001`...), one per buy order, never reused. An unfilled order keeps its ID, so IDs can have gaps |
| `runs.csv` | One row per run: when, data through, evenings processed, **late** evenings (processed after the open they were for), warnings |
| `market-events.csv` | Scheduled market events (from Phase 1 research), used in the checklists |

`trades.csv` is append-only: a closed paper trade is written once and never rewritten. If a later re-run disagrees (e.g. the data source revised a price), the run prints a warning and the journal stays as it was. `lessons.md` gets a post-mortem stub per closed trade and a `### REVIEW` draft per R7/R8 event. Both are prepended, and nothing written by hand is overwritten.

## trades.csv columns

The brief's columns plus a few extras that make later analysis possible:

| Column | Meaning |
|---|---|
| `trade_id` | Unique ID, e.g. `P-0001` (paper) or `L-0001` (live). *Added:* lets lessons.md point at a trade |
| `mode` | `paper` or `live`. *Added:* both live in one file and can be compared |
| `entry_date`, `exit_date` | The brief's "date", split in two so hold time can be checked |
| `ticker`, `strategy` | |
| `entry_price`, `exit_price` | Actual fill prices |
| `shares` | Fractional shares allowed |
| `dollars_in`, `dollars_out` | $ in and $ out, after costs |
| `pnl_dollars`, `pnl_pct` | Profit/loss in dollars and percent. *Added:* `pnl_pct` |
| `hold_days` | Trading days held |
| `stop_price`, `target_price` | *Added:* lets us check whether R3/R4/R5 were followed |
| `exit_reason` | `target`, `stop`, `time`, `strategy`, `manual`. *Added:* tells us what actually ends trades |
| `entry_reason` | The strategy rule that triggered the entry |
| `confidence` | 1–5 from the checklist |
| `market_condition` | `up` / `down` / `sideways` at entry |
