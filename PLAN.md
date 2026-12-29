# My trading research project

A personal, phased project built on top of the awesome-claude-trading course. **Educational, not financial advice.** Each phase stops for my review before the next one starts.

## Status

| Phase | Status | Notes |
|---|---|---|
| 0. Repo review and setup | ✅ done 2026-12-09 | Findings below; rules drafted in [journal/rules.md](journal/rules.md) |
| 1. Research | ✅ done 2026-12-09 | [Summary](research/2026-12-09-phase1-summary.md): 12 ideas scored; congressional buys don't beat SPY after the delay |
| 2. Build and backtest | ✅ done 2026-12-10 (reviewed: I chose option a) | [Phase 2 summary](backtests/phase2-summary.md): **none of S1–S4 beats SPY after costs**, so none qualifies for paper trading under the rule set in advance. Specs: [strategies/mine/](strategies/mine/README.md). Simulator enforcing R1–R12: `code/project/tradesim.py` (unit tests: `test_tradesim.py`) |
| 1b. Research, round 2 | ✅ done 2026-12-10 (reviewed 2026-12-16: S5 approved, S6 skipped, G2 kept) | [Phase 1b summary](research/2026-12-10-phase1b-summary.md): no returns looked at. Proposes S5 (ETF pullbacks) and S6 (insider buying, needs SEC data OK). TradingAgents fork reviewed ([review](research/2026-12-10-tradingagents-review.md)) and wired in as a helper, not a strategy. 5 decisions for me |
| 2b. Specs and backtests for new ideas | ✅ done 2026-12-16, **awaiting my review** | S5 ETF pullback ([spec](strategies/mine/S5-etf-pullback.md), [summary](backtests/S5-etf-pullback/2026-12-16/summary.md)): **does not beat SPY**. Its small gross edge is used up by costs, and even with zero costs its test Sharpe (0.50) is below SPY's (0.66). Still no strategy qualifies for paper trading |
| Improvement loop | 🔄 rounds 1–4 done (2026-12-16, 2026-12-19, 2026-12-21, 2026-12-28); **round 4 awaiting my review** | [Backlog](research/improvement-backlog.md). Round 1 ([result](backtests/round1-validation/2026-12-16/summary.md)): stricter S5 entries (H1) **rejected** on 30 untouched ETFs; idle cash in SPY (H2) rejected by arithmetic. Round 2 ([result](backtests/round2-insider/2026-12-19/summary.md)): insider purchase clusters (new S6) **rejected**: ahead of SPY per trade in 2020–26 but not clear of noise (t 0.68), behind in 2013–19 and on Sharpe. Rules review (H5, [review](research/2026-12-19-rules-review.md)): R12's 4-week cap, R10 counted in shares and 5 × $100 slots do most of the blocking. **Adopted by me 2026-12-20:** holds up to 3 months when a spec defines its own exit, R10 in dollars (> $20M a day), 10 positions of $50. rules.md is v2 since 2026-12-21, the first flat evening of the S5 practice run, which finishes under v1. Round 3 ([plan](research/2026-12-20-round3-plan.md), [result](backtests/round3-industry/2026-12-21/summary.md)), the first backtest under v2: industry rotation with 3-month holds on 18 SPDR S&P industry ETFs (new S3b) **rejected**: behind SPY per $50 trade in 2016–26 (−$0.68, t −2.73) and 2007–15 (−$0.05). The funds lagged SPY as a group, and picking the 6-month leaders made it worse. Round 4 ([plan](research/2026-12-28-round4-plan.md), [result](backtests/round4-opportunistic/2026-12-28/summary.md)): S6 with routine buyers dropped and clusters ranked by dollars (H7, new S6b), on SEC insider files 2006–2012 that nobody here had looked at. **Rejected:** it beat SPY in 2009–12 (+$0.37 per $50 trade, t 2.11) but not S6 on the same data; the two made 88% the same trades. Information: S6 itself, under v2, beat SPY there too (t 2.19, Sharpe 0.91 vs 0.69). But 58% of the signals couldn't be tested (survivorship), so this is weak; it is recorded as H9, and the next step is my decision. About 72 looks so far; no strategy convincingly beats SPY |
| 3. Paper trading (4–8 weeks) | 🔄 **practice run** of S5, 15 Dec 2026 – 12 Feb 2027 | S5 failed its backtest, so this run **can't count toward G2**. Purpose: build and test the paper process ([declaration](journal/rules.md#practice-paper-run-s5-declared-2026-12-16-before-its-first-signal-was-computed)). Runner: `code/project/paper.py` after each close (scheduled on weekdays). Results: [journal/paper/](journal/README.md#paper-run-files-journalpaper), [reports/](reports/README.md), `reports/dashboard.html`. **Runner fixes M1 and M2 applied 2026-12-22** (my OK; [backlog](research/improvement-backlog.md)): reports split on-time from late orders; orders and fills are frozen as issued, and dividend restatements or changed decisions are logged in `journal/paper/restatements.csv` instead of rewriting the record. Tested: no trade, ID or fill changed |
| 4. Choose a strategy | not started | Gate G2 |
| 5. Live trading | 🔒 locked | Only after my written approval (R17), recorded in `journal/rules.md` |

## Where things live

| Folder | Contents |
|---|---|
| [research/](research/README.md) | Dated idea files `YYYY-MM-DD-<topic>.md` |
| [strategies/mine/](strategies/mine/README.md) | Plain-English rules for my strategies. The rest of `strategies/` is the course's library |
| [backtests/](backtests/README.md) | One folder per backtest run: summary, trade list, equity |
| [journal/](journal/README.md) | `rules.md`, `trades.csv`, `lessons.md` (later `tax-ledger.csv`) |
| [reports/](reports/README.md) | Weekly reports, monthly reviews, `dashboard.html` |
| [code/](code/README.md) | The course engine `qtlib.py` plus 13 example scripts |
| `code/project/` | My project code: data loader (OHLCV, cached), market regime, congress trades (House + Senate), earnings calendar, innovation APIs, trade simulator, one backtest script per strategy, the paper runner (`paper.py`, `paper_dashboard.py`). `code/project/tradingagents/`: runner and skills for my TradingAgents fork |
| `data/` | Downloaded raw data and caches. **Git-ignored**: rebuilt by the scripts, never committed |

## Step 0 findings (2026-12-09)

**What the repo already has**

- `code/qtlib.py`: a small, honest *portfolio-weight* backtester. It covers Yahoo Finance prices (or random "synthetic" data offline), flat costs in basis points, and a last-30% hold-out. Stats: CAGR, vol, Sharpe, t-stat, max drawdown, daily hit rate.
- 13 example strategies (momentum, trend, pairs, calendar effects…), all ETF or index level and rebalanced on a schedule.
- 44 written strategy guides, a backtest checklist, risk and sizing guides, and Claude slash commands (`/backtest`, `/critique`, `/explain`, `/quiz`, `/learn`).
- **No broker code at all.** Brokers, including Robinhood, appear only as links in `tools/brokers-and-apis.md`. Guardrails exist as documentation only; no hooks are installed.

**Findings**

1. **qtlib's timing differs from its docs.** The docstring says a signal is "traded at the close of day t+1". A test shows `backtest(..., lag=1)` actually earns the return from the close of the signal day itself. That's a common convention, but it's optimistic. On a 1-week reversal strategy (synthetic data) the gap changes the Sharpe from −0.31 to +0.22. My new code fills at the **next day's open**, which is what a retail order placed after the close would get.
2. **qtlib's "Hit rate %" is the share of positive days, not the share of winning trades.** It counts flat days as misses, so turn-of-month shows ~9%. Per-trade win rate needs a trade-level simulator.
3. **This cloud environment can't reach any data site yet.** Yahoo, SEC, House/Senate disclosures, Capitol Trades, Quiver, FDA, USAspending, FRED and Robinhood are all refused by the network policy. Nothing beyond the offline `--synthetic` mode runs until hosts are allowed.
4. `yfinance` and `matplotlib` weren't installed in the container (they are in `code/requirements.txt`).

**What's missing for this plan** (to build, mostly in Phases 1–3)

- A **trade-level simulator**: $100 positions, fractional shares, stops and targets checked on daily high/low, gaps, next-open fills, slippage, max 5 slots, daily and total loss limits, time exits. It will use the same rules and code for backtest and paper trading.
- **OHLCV data loader**: qtlib loads only close (and open). Stops need high/low; the liquidity filter needs volume.
- **Event data**: earnings calendar, congressional trades (with filing dates), committee assignments, FDA, contracts, news. None exists yet.
- **Market-condition labels** (up / down / sideways) for the regime breakdown.
- **Paper-trading runner**: a daily job after the close, because this container isn't permanent.
- **Journal tooling**: weekly reports, dashboard, tax ledger with wash-sale flags.
- **Guardrail hooks** before any broker connection (Phase 5).
