# Strategy improvement backlog

**What "learning" means in this project** (my instruction, 2026-12-16): Claude improves the trading strategies from the evidence. I don't want quizzes.

## How the improvement loop works

1. **Evidence comes in.** Every closed paper trade gets a post-mortem in [journal/lessons.md](../journal/lessons.md). Each backtest gives diagnostics. Each concrete, testable idea goes in the table below with the evidence behind it.
2. **Rounds, not tweaks.** Ideas are tested in batches ("rounds") that I approve. They are never tested during an open paper run of the same strategy, and never applied to one (R16).
3. **Spec first.** Each candidate is written down as an exact rule, with round numbers, before it is tested. Each test counts as a look at the data.
4. **Untouched data.** An idea can't be confirmed on the history it came from. Each round tests on data nobody has looked at yet:
   - a validation list of instruments, fixed before any of their returns are seen;
   - forward paper data.
5. **The bar.**
   - To get its own paper run, a change must beat the current version AND SPY on the untouched data ([conventions §6](../strategies/mine/backtest-conventions.md); t ≥ 3 for "convincing").
   - G2 is unchanged: live trading still needs ≥ 30 paper trades that beat the benchmark.
6. **Most ideas should fail.** Killing weak ideas quickly is part of improving. About 62 looks at the data so far have produced no strategy that beats SPY, so the bar for "real" is high.

Looks at the data so far: **about 62** (S1–S5: 59; round 1: 3). Each round adds its own count here.

## Hypotheses

| ID | Strategy | Idea | Evidence | How to test | Status |
|---|---|---|---|---|---|
| H1 | S5 | Trade only deeper pullbacks (2-day RSI < 5). Fewer trades and a bigger edge per trade, so costs take a smaller share | In the S5 backtest, the edge before costs grows as the entry gets stricter. Per trade: RSI < 15 $0.21 → RSI < 10 $0.25 → RSI < 5 $0.40 (2000–13), and $0.17 → $0.19 → $0.25 (2014–26). RSI < 5 in 2014–26: +$0.05 per trade after costs (V1: −$0.01), still weak. Already seen on these 21 ETFs, so it can't be confirmed on them | A validation list of ETFs fixed before any look, then a paper run | **rejected** (round 1): on 30 new ETFs, RSI < 5 earned *less* before costs than RSI < 10 (+$0.02 vs +$0.09 per trade), and both lost after costs. [Result](../backtests/round1-validation/2026-12-16/summary.md) |
| H2 | S5 | Keep the sleeve's idle cash in SPY, with S5's trades on top | S5 had only about $150 of its $500 invested on average (2014–26), and the rest sat in cash. A timing strategy that is mostly in cash can't keep up with SPY in a rising market: −$16 vs +$1,841 for SPY held. Even with zero costs, its 2014–26 Sharpe (0.50) is below SPY's (0.66) | Needs my decision first: it changes what a "sleeve" and R1's $100 per trade mean. Then a backtest on 2000–13 and the validation list | **rejected without a test** (round 1): S5's trades only roughly match SPY held on the same days (+$0.005 to −$0.035 per trade), so funding them from SPY costs about $0.40 per trade in extra trading against simply holding SPY |
| H4 | S5 | Limit pullback strategies to volatile equity ETFs | Round 1: on bond and cash-like funds the bounce lost before costs (−$0.03 per trade, 27% winners); on stock funds it made +$0.16 before costs | Comes from round-1 data, so it needs another untouched test. Low value while costs exceed the bounce | open, low priority |
| H5 | all | The rules may be the binding constraint. Short holds (R12: at most 4 weeks), $100 trades with 10 bps per side, and "beat SPY" leave room only for short-term effects. In large, liquid stocks those effects are small next to costs | S1–S5 all fail after costs; round 1 shows the same for ETFs. The best-documented effects either play out over 3–12 months (momentum), or are strongest in small stocks (which R10 excludes) | A rule question for me, not a backtest. Any change goes through the rules.md change log on a flat evening | open, owner decision |
| H6 | S6 (new) | Insider purchase clusters: buy when 2+ officers or directors buy their own company's shares within 30 days, at the open after the filing that completes the cluster | Peer-reviewed: purchases predict returns, sales mostly don't (Lakonishok & Lee 2001); "opportunistic" purchases earned about 82 bps a month in 1986–2007 (Cohen, Malloy & Pomorski 2012). Filed within 2 business days, so the news is fresh. Weak points: strongest in small stocks (R10 excludes them) and over 6–12 months (R12 caps holds at 4 weeks) | Round 2: SEC Form 4 data 2013–2026, never looked at before; build 2013–19, test 2020–26; [spec](../strategies/mine/S6-insider-clusters.md), [plan](2026-12-18-round2-plan.md) | round 2: plan written, testing |
| H3 | all | Real trading costs may differ from the 10 bps per side assumed: lower for the biggest ETFs (spreads of about 1 cent), possibly higher at the open | The cost assumption has never been measured | Only real fills can measure it (Phase 5 starts at $50 per trade). Never lower the assumption on hope alone | open, later |
| M1 | paper runner (reporting) | Report trades whose order came from a late evening (processed after the open it was meant for) separately in the weekly and final reports, with on-time P/L shown on its own | P-0001 (XLP) and P-0002 (XLV) both came from the 15 Dec evening, which was processed on 16 Dec at 19:20 because Yahoo published the 15 Dec prices a day late. The fills are causal (real 16 Dec opens), but a real trader could not have placed these orders in time | Not a strategy test, so no look at the data. Check it on the historical pipeline window (2025-09-15 to 2025-11-14) with one day held back to make it late: the split must add up to the totals, and no trade, ID or fill may change. Apply only with my OK, never in a way that changes a trading decision | open (added 2026-12-18) |

## Rounds

| Round | Status | Hypotheses | Data used | Looks | Result |
|---|---|---|---|---|---|
| 1 | **done 2026-12-16** | H1, H2 | 30 validation ETFs chosen by a rule using launch date, 2013 volume and co-movement, committed before the test; 2014 to Dec 2026 | 3 | H1 rejected; H2 rejected by arithmetic; S5's bounce is the market's own and smaller than costs. [Plan](2026-12-16-round1-plan.md) · [Result](../backtests/round1-validation/2026-12-16/summary.md) |
| 2 | **running** (plan 2026-12-18) | H6 | SEC insider data sets 2013 Q1 to the newest quarter; matched to Yahoo prices by company ID; build 2013–19, test 2020–26 | 3 | _(pending)_ [Plan](2026-12-18-round2-plan.md) |
