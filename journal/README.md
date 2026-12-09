# journal/

The record of what I decided and what happened.

| File | What it is |
|---|---|
| [rules.md](rules.md) | My trading rules (R1–R20), phase gates, the pre-trade checklist and the **rule change log** |
| [trades.csv](trades.csv) | One row per closed trade, paper and live (`mode` column) |
| [lessons.md](lessons.md) | A post-mortem after every trade, plus full reviews |
| `tax-ledger.csv` | *(created in Phase 5)* every **real** trade, with short-term and wash-sale flags |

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
