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
6. **Most ideas should fail.** Killing weak ideas quickly is part of improving. About 59 looks at the data so far have produced no strategy that beats SPY, so the bar for "real" is high.

Looks at the data so far: **about 59** (S1–S5). Each round adds its own count here.

## Hypotheses

| ID | Strategy | Idea | Evidence | How to test | Status |
|---|---|---|---|---|---|
| H1 | S5 | Trade only deeper pullbacks (2-day RSI < 5). Fewer trades and a bigger edge per trade, so costs take a smaller share | In the S5 backtest, the edge before costs grows as the entry gets stricter. Per trade: RSI < 15 $0.21 → RSI < 10 $0.25 → RSI < 5 $0.40 (2000–13), and $0.17 → $0.19 → $0.25 (2014–26). RSI < 5 in 2014–26: +$0.05 per trade after costs (V1: −$0.01), still weak. Already seen on these 21 ETFs, so it can't be confirmed on them | A validation list of ETFs fixed before any look, then a paper run | proposed for round 1 |
| H2 | S5 | Keep the sleeve's idle cash in SPY, with S5's trades on top | S5 had only about $150 of its $500 invested on average (2014–26), and the rest sat in cash. A timing strategy that is mostly in cash can't keep up with SPY in a rising market: −$16 vs +$1,841 for SPY held. Even with zero costs, its 2014–26 Sharpe (0.50) is below SPY's (0.66) | Needs my decision first: it changes what a "sleeve" and R1's $100 per trade mean. Then a backtest on 2000–13 and the validation list | needs owner decision |
| H3 | all | Real trading costs may differ from the 10 bps per side assumed: lower for the biggest ETFs (spreads of about 1 cent), possibly higher at the open | The cost assumption has never been measured | Only real fills can measure it (Phase 5 starts at $50 per trade). Never lower the assumption on hope alone | open, later |

## Rounds

| Round | Status | Hypotheses | Data used | Looks | Result |
|---|---|---|---|---|---|
| 1 | proposed, waiting for my go-ahead | H1 (and H2 if I decide on it) | A validation ETF list chosen by a rule that uses only launch date and volume, committed before any test | to be counted | — |
