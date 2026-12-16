<sub>[My strategies](README.md)</sub>

# S5 · ETF pullback in an uptrend

**Spec v1, written 2026-12-16, before any S5 return was computed.** Shared rules: [backtest-conventions.md](backtest-conventions.md), including the new §6.6 on how a *timing* strategy is judged against SPY. Research: idea E1 in the [Phase 1b summary](../../research/2026-12-10-phase1b-summary.md). Course background: [short-term reversal](../equities/short-term-reversal.md).

*Educational, not financial advice.*

- **Idea in one sentence:** buy a liquid ETF that is in a long-term uptrend right after a sharp 1–3 day drop, and sell when it bounces.
- **Why it might work / who loses to us:**
  - Short, sharp drops in broad funds are often driven by forced or nervous selling rather than news about value: margin calls, redemptions, headlines.
  - Whoever buys from those sellers is paid for providing liquidity, through the bounce that often follows.
  - The 200-day filter tries to buy dips only where the longer trend is still up.
  - **The other side:** sellers who need cash now.
  - **When it fails:** a dip that is the start of a real decline (late 2007, 2008, early 2022). The trend filter, the −8% stop and R6 are what limit the damage.
  - **Evidence:** practitioner (Connors & Alvarez, 2008). The one independent out-of-sample check had few trades and was "mixed". Confidence **2**.
- **Universe:** 21 long-lived, liquid US-listed ETFs, fixed in Phase 1b before any return was looked at:
  - US stock indexes: SPY, QQQ, IWM, DIA, MDY.
  - The 11 sector SPDRs: XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY, XLRE, XLC.
  - International stocks: EFA, EEM.
  - Treasuries: TLT, IEF.
  - Gold: GLD.
  - An ETF can trade once it has 200 days of history.
  - **Survivorship bias: mild.** ETFs that closed are not in the list. Big index and sector funds rarely close.
- **Data needed, and when it is known:** daily adjusted open, high, low, close and volume (Yahoo), known at each close.
- **Signal (after the close of day t), for each ETF:**
  - Close > its 200-day simple average of closes (including today), **and**
  - 2-day RSI < 10. This is Wilder's RSI with smoothing 1/2, as in [phase1b_feasibility.py](../../code/project/phase1b_feasibility.py).
  - Every day the condition holds is a signal. It is skipped if the ETF is already held (R9).
- **Priority when there are more signals than free slots:** lowest RSI first; ties A–Z.
- **Entry:** next open, buy limit at the signal close +2% (conventions §2).
- **Exits (whichever comes first):**
  - **Stop:** −8% from the fill, active from day 1 (V1/V2). In V3/V4, 2 × ATR, never wider than −8%.
  - **Target:** +16% (V1/V2) or 4 × ATR (V3/V4), from day 2. Rarely reached; the bounce exit usually comes first.
  - **Bounce exit (the strategy's own exit, R4's "unless"):**
    - After any close, from the entry day's close on, where the close is above the 5-day simple average of closes (including that close).
    - Sell at the next open with a limit at that close −2% (conventions §2).
    - The earliest fill is day 2, so there are no same-day round trips (R12, R13).
  - **Time exit:** close of day 20 (R12).
- **R5 (decision 1, 2026-12-16):** R5 compares the target with the stop at entry. +16% vs −8% (V1/V2) and 4 × ATR vs 2 × ATR (V3/V4) are both 2:1, so **R5 passes**. The bounce exit will make real wins much smaller than the target; that's expected and reported.
- **Sizing:** $100 per trade, at most 5 open (R1, R2).
- **R10:** checked at the signal close. **R11:** ETFs have no earnings, so it is exempt.
- **How it's judged against SPY (§6.6, decision 2, 2026-12-16):**
  - **Per trade:** compared with an *unconditional* SPY trade of the same length. That is $100 of SPY bought at the open of every trading day in the same period and sold after the same number of sessions, with the same costs.
  - **Sleeve Sharpe:** must beat $500 SPY buy-and-hold, as before.
  - Matched SPY trades (same dates) are still reported, for information.
- **Market conditions it should work in:**
  - Up and sideways markets, per ETF (the 200-day filter).
  - **Expected weak spot:** the first leg of a bear market, when dips above the 200-day average keep going.
- **Build / test:**
  - Build Jan 2000 – Dec 2013: 14 years, including the 2000–02 bear market and 2008.
  - Test Jan 2014 – Dec 2026 (data to mid-Dec 2026): 13 years, including 2015–16, 2018, 2020 and 2022.
- **What would make me reject it (decided now):**
  - V1 fails "beats SPY after costs" in the test period (§6, with the §6.6 benchmark), **or**
  - V1's build-period excess per trade over the unconditional SPY benchmark is ≤ 0.
- **Parameters, and why they are round:**
  - 200-day average, 2-day RSI, threshold 10, 5-day exit average: all from the published rule. None was tuned.
  - The ETF list was fixed in Phase 1b before any return was computed.
- **Robustness (V1 only, not for selection):**
  - RSI < 5 and RSI < 15.
  - The "5-day low" definition: close at its lowest of the last 5 closes, in an uptrend.
- **Baseline (not for selection):** RSI < 10 *without* the 200-day filter, to show whether the trend filter matters.
- **Standard extras:** 20 bps cost stress; the no-pauses diagnostic (R6–R8 off).

## Known issues, written in advance

- **Signals cluster.** A market-wide dip triggers many ETFs at once, and 5 slots can't take them all. The priority rule decides, and the skipped count is reported.
- **R6 bites on crash days.** A full sleeve can lose more than $20 in one day, which blocks the next day's entries: exactly when dip signals fire. That's the rule working as written; the diagnostic run shows what it costs or saves.
- **The exit is at the next open, not the close.** The published rule sells at the close of the bounce day. We can only know the close after it happens, so we sell at the next open. That honest timing will cost some of the bounce.
- **Costs matter more than for S3.** Holds are short, so there are many round trips. 10 bps per side is pessimistic for these funds (real spreads are about 1–2 bps), and gross results are reported too.
- **Not all stocks.** TLT, IEF and GLD are bonds and gold; the market-condition labels still come from SPY.
- **Cash account (Q7):** proceeds settle T+1. The earliest exit is day 2, so there are no same-day round trips. Reusing unsettled proceeds is a Phase 3 detail.

## My expectation, written before testing

- A high win rate (60–70%), small average wins (+1–2%), and occasional −8% stops.
- My honest guess is about a 1-in-4 chance that it passes both §6 tests in the test period.

## Variants tried

| Date | Variant | Seen results first? |
|---|---|---|
| 2026-12-10 | Signal counts only (no returns) for RSI < 10 and the 5-day-low definition | No returns seen |
| 2026-12-16 | V1–V4 per conventions; robustness RSI < 5 and < 15, 5-day low; baseline without trend filter; 20 bps; no-pauses diagnostic | No |
