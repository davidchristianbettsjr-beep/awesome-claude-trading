<sub>[My strategies](README.md)</sub>

# S3 · Sector momentum

**Spec v1, written 2026-12-09, before any backtest.** Shared rules: [backtest-conventions.md](backtest-conventions.md). Research: idea M2 in [market conditions](../../research/2026-12-09-market-conditions.md). Course background: [time-series and cross-sectional momentum](../README.md).

*Educational, not financial advice.*

- **Idea in one sentence:** every 4 weeks, own the 3 US sectors that went up the most over the last 6 months.
- **Why it might work / who loses to us:**
  - Investors react slowly to slow-moving news: an industry's profits improving, or a policy shift. Money flows into winning sectors over months, not days.
  - Sector momentum is one of the better-documented effects (Moskowitz & Grinblatt 1999, and many ETF studies since).
  - The other side is investors who rebalance back into losing sectors too early.
  - It fails in sharp reversals (2009, Nov 2020), when the leaders suddenly become the laggards.
- **Universe:** the 11 Select Sector SPDR ETFs: XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY (from Dec 1998), XLRE (from Oct 2015), XLC (from Jun 2018).
  - An ETF can be picked once it has 126 trading days of history.
  - **No survivorship bias:** none of these funds has closed. (The sectors were redefined in 2018, when XLC took names from XLK and XLY. We accept that.)
- **Data needed, and when it is known:** daily adjusted closes and volume, known at each close.
- **Rebalance calendar:** every 20 trading days, counted from the first day on which at least 3 ETFs are eligible. The calendar is fixed in advance and does not depend on results.
- **Entry:**
  - On each rebalance day, after the close, rank the eligible ETFs by total return over the last 126 trading days (about 6 months).
  - Buy the top 3 at the next open with $100 each, if R10 passes.
  - Priority if fewer than 3 slots are free: by rank.
- **Exit:**
  - Time exit at the close of day 20, which is the next rebalance day.
  - If an ETF is still in the top 3, it is bought again at the next open. R12 forces the sale and repurchase, and that costs a round trip each time: counted.
  - The −8% stop applies.
  - The +16% target applies, but sector ETFs rarely move 16% in 4 weeks (Note C).
  - **No re-entry after a stop** until the next rebalance.
- **Stop:** −8% (R3), or 2× ATR in V3/V4.
- **Sizing:** $100 per ETF, 3 positions, so at most $300 of the $500 sleeve. R2 holds.
- **R11:** ETFs have no earnings, so it is exempt.
- **Market conditions it should work in:** trending markets, up or down, as long as sector leadership persists. Expected weak spot: sharp V-shaped reversals.
- **Build / test:** build Jan 1999 – Dec 2014, test Jan 2015 – Dec 2026 (data to 8 Dec 2026). Both periods are long. The test period includes 2020 and 2022.
- **What would make me reject it (decided now):**
  - V1 fails "beats SPY after costs" in the test period (convention §6).
  - The +3-month and +12-month look-back neighbours are both negative vs SPY, which would mean 6 months was a lucky number.
- **Parameters, and why they are round:**
  - Top 3 of 11: a quarter to a third of the sectors.
  - 6 months: the textbook middle choice between 3 and 12.
  - 20 days: R12's maximum hold.
  - None of these was tuned.
- **Robustness (V1 only, not for selection):** 3-month and 12-month look-backs.
- **Known issues:**
  - **R10 in early years:** some sector ETFs traded under 1M shares a day around 1999–2004, so R10 will block them. That's correct under the rules, and the blocked count is reported.
  - **Cost assumption:** 10 bps per side is far above the real spread on these funds (about 1 bp), so costs here are deliberately pessimistic.

## Variants tried

| Date | Variant | Seen results first? |
|---|---|---|
| 2026-12-09 | V1–V4 per conventions; robustness look-backs 63 and 252 days | No |
