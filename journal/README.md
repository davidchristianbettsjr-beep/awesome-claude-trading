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
| `orders-log.csv` | Every buy and bounce-exit order ever placed, **frozen as issued**: side, limit and date never change; a `pending` outcome is filled in once, the evening after. `first_seen` says when the order was first computed (later than the open it was for = a late order) |
| `prices-seen.csv` | Each day's open, high, low and close for the 21 ETFs **as first seen**, and by which run. Never rewritten. The 15–21 Dec 2026 rows were filled in once, on 22 Dec, from unadjusted Yahoo prices and the fills recorded in `orders-log.csv` (`source` column) |
| `restatements.csv` | Every time the re-run's view of a past order, fill, trade or price differs from what was recorded, with the `kind` and `cause`: `adjustment` (the data source recorded a dividend or split and rescaled earlier prices), `revision` (it revised a bar), or `MISMATCH` (a past decision differs: the owner decides). Logged once, when found |
| `equity.csv` | Daily: sleeve P/L (net and gross), day P/L, $ deployed, the $500 SPY control, and the difference |
| `events.csv` | Dated log: orders, entries, exits, signals not taken (and why), rule events (R6/R7/R8 pauses) |
| `ids.csv` | Trade IDs (`P-0001`...), one per buy order, never reused. An unfilled order keeps its ID, so IDs can have gaps |
| `runs.csv` | One row per run: when, data through, evenings processed, **late** evenings (processed after the open they were for), warnings |
| `market-events.csv` | Scheduled market events (from Phase 1 research), used in the checklists |

`trades.csv` is append-only and **as filled**: a closed paper trade is written once, at the entry and exit prices actually filled, and never rewritten. A trade goes in only if its buy order (and, for a bounce exit, its sell order) is in the frozen order log; a trade that appears only in hindsight is reported, never added.

**When the data changes (backlog M2, 22 Dec 2026).** Yahoo rescales all earlier prices when a fund goes ex-dividend (and sometimes revises a bar), so the nightly re-run can later show different limits, fills and P/L for past trades. The journal keeps what was issued and filled; each difference goes into `restatements.csv` with its cause, and the evening summary lists the new ones. Reports use the re-run, which counts dividends once Yahoo records them (like the SPY control); a footnote shows any trade whose P/L there differs from `trades.csv`. A `MISMATCH` (a past decision differs, e.g. a signal that only existed in the unadjusted prices of an ex-dividend evening) is repeated as a warning every evening until the owner decides what to do; the runner changes nothing on its own. `lessons.md` gets a post-mortem stub per closed trade and a `### REVIEW` draft per R7/R8 event. Both are prepended, and nothing written by hand is overwritten.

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
