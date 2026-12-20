# Improvement round 2: result

Plan, committed before any insider data was downloaded: [research/2026-12-18-round2-plan.md](../../../research/2026-12-18-round2-plan.md). Spec: [S6-insider-clusters.md](../../../strategies/mine/S6-insider-clusters.md). Numbers: [results.md](results.md) (V1 there = run R2-a). Code: `code/project/insider.py` (SEC data), `code/project/s6_insider_clusters.py` (signals and test). Educational, not financial advice.

## Verdict: S6 rejected

S6 = buy when 2 or more of a company's officers or directors buy its shares within 30 days. Same rules and costs as every backtest: $100 trades, 5 slots, 10 bps per side, −8% / +16%, day 20.

| Run | Period | Trades | Net per trade | SPY on the same dates | Difference | t | Sharpe (SPY) | Win rate |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **R2-a S6 V1** | test 2020 – Sep 2026 | 569 | +$0.88 | +$0.63 | **+$0.25** | 0.68 | 0.59 (0.86) | 48% |
| R2-a S6 V1 | build 2013–2019 | 473 | +$0.50 | +$0.78 | −$0.28 | −0.81 | 0.40 (1.00) | 51% |
| R2-b at 20 bps per side | test | 570 | +$0.65 | +$0.63 (SPY at 10 bps) | +$0.01 | – | 0.44 (0.86) | 47% |
| R2-c 3+ insiders | test | 446 | +$0.92 | +$0.53 | +$0.39 | 0.92 | 0.59 (0.86) | 48% |
| R2-c 3+ insiders | build | 387 | +$1.07 | +$0.77 | +$0.30 | 0.81 | 0.80 (1.00) | 52% |

The pre-registered decision rule, for R2-a:

- (a) beats SPY in the test period: **no.** It is ahead per trade (+$0.25), but its Sharpe is 0.59 against SPY's 0.86.
- (b) ahead of SPY in the build period too: **no** (−$0.28 per trade).
- (c) t ≥ 2: **no** (t = 0.68).
- (d) at least 30 test trades: yes (569).
- (e) at most 25% of test signals missing prices: yes (22.0%).

S6 is **rejected**. Flags: not fragile to costs (R2-b is still level with SPY at 10 bps), and not fragile to the cluster size (R2-c has the same sign). My prediction was 15% pass, 35% "ahead per trade but fails on t or Sharpe", 50% "not even ahead per trade". The result landed in the middle bucket.

**The money, test period:** $500 in S6 made +$498 (+100%) from Jan 2020 to Sep 2026. $500 in SPY, bought and held, made +$794 (+159%). S6's worst drawdown was −$223 (−45% of the sleeve), against −$191 for SPY. R7 (−$150 total stop) would have paused it once for a review.

## What round 2 taught

1. **Noise swamps any edge a 5-slot sleeve could prove.**
   - One single-stock trade swings about ±$9 on $100. Compared with SPY on the same days it still swings about ±$8.80.
   - So even if the +$0.25 per trade were real, telling it apart from luck (t = 2) would take about 5,000 trades. At this sleeve's 84 trades a year, that's about 60 years.
   - The published effects are about the size this test can see only by luck. With $100 trades and 5 slots, short-term stock picking can't be confirmed in any reasonable time.
2. **R10 removes most of what insiders buy.**
   - Only 10–22% of the signals with prices pass R10 in any year (price > $5 and 20-day average volume > 1M shares).
   - The small companies, where the published effect is strongest, are filtered out. That's one more data point for H5 (the rules may be the binding constraint).
3. **Routine plan purchases crowded out real ones.**
   - Some companies' officers buy a few shares every month through a company plan. Consolidated Edison: 23 officers, median purchase $2,311, often fractional shares. Terex: median $1,168.
   - Many insiders buying each month always looks like a "cluster", and the priority rule (more insiders first) put them at the front of the queue.
   - ConEd and Terex took 100 of the 473 build-period trades (21%) and 36 of the 569 test-period trades (6%).
   - The research this idea comes from (Cohen, Malloy & Pomorski 2012) separates "routine" insiders from "opportunistic" ones for exactly this reason. My spec didn't. That's a new hypothesis (H7). It was suggested by these results, so it can't be confirmed on 2013–2026.
4. **Single stocks are riskier than SPY.** The sleeve was about 78% invested on average, in 5 stocks at a time, and its drawdown was deeper than SPY's. A small per-trade edge doesn't make up for that risk.

## Honesty checks

- **Survivorship:** 22% of test-period signals (and 47% of build-period signals) were for companies Yahoo no longer has prices for. The direction of the bias is unknown: takeovers (gains) and failures (losses) are both missing. Because so much of the build period is missing, part (b) is weak evidence either way.
- **R11 worked:** 451 of the 457 traded stocks had earnings dates, and no entry fell inside a blackout. 6 had no dates (e.g. CFR, SBSW), so R11 may have missed a few of their entries.
- **Adjusted prices:** Yahoo's split-adjusted history can make a stock that later did a reverse split look pricier than it was, so R10's $5 test is approximate. This affects every backtest in this project.
- **Signals were counted before any test** and recorded in plan §6. 4 of 318,296 purchase rows were dropped for impossible dates (e.g. the year 0013).

## Looks

3 looks this round (R2-a, R2-b, R2-c), for about 65 in the project. Nothing here was tuned after seeing results. No extra slices were run on the results (by year, by company and so on), to keep the count honest.
