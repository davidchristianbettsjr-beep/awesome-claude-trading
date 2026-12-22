<sub>[My strategies](README.md)</sub>

# S3b · Industry rotation with 3-month holds

**Spec v1, written 2026-12-20, before any of its data was downloaded.**
- Improvement round 3 ([plan](../../research/2026-12-20-round3-plan.md)), hypothesis H8 in the [backlog](../../research/improvement-backlog.md).
- Shared rules: [backtest-conventions.md](backtest-conventions.md), with the rules v2 values I adopted on 2026-12-20 ([rules review §5](../../research/2026-12-19-rules-review.md#5-decision-2026-12-20)).
- Tested on 2026-12-21, the first evening journal/rules.md said v2.

*Educational, not financial advice.*

**Status: rejected in round 3 (2026-12-21).** Behind SPY per trade in 2016–26 (−$0.68 per $50 trade, t −2.73) and in 2007–15 (−$0.05), and on Sharpe (−0.20 vs 0.74). The picks also lost to the average eligible industry fund in 2016–26. [Result](../../backtests/round3-industry/2026-12-21/summary.md).

- **Idea in one sentence:** every month, buy the 3 US industries that rose most over the last 6 months, and hold each for about 3 months.
- **Why it might work / who loses to us:**
  - Industry momentum (Moskowitz & Grinblatt 1999): industries that did well over the past 6–12 months tend to keep doing well for the next few months. Investors are slow to price industry-wide news such as demand, costs or regulation.
  - Narrow industries differ from each other more than broad sectors do, so there is more to pick from.
  - The other side is investors who sell winning industries too early and buy losing ones too soon.
  - It fails in sharp reversals (2009, Nov 2020, 2022), when leaders suddenly become laggards.
- **What's new compared with S3** (sector momentum, which failed in Phase 2):
  - narrow industries instead of the 11 broad sectors;
  - each position held about 3 months (60 trading days) instead of 4 weeks. That matches the horizon in the research and cuts costs to about a third;
  - staggered monthly buys: 3 groups of positions overlap, so no single rebalance day decides everything.
- **Universe:** every ETF in State Street's SPDR S&P industry series (funds that track an S&P Select Industry index) that trades today:
  - KBE banks, KCE capital markets, KIE insurance, KRE regional banks, XAR aerospace & defense, XBI biotech, XES oil & gas equipment & services, XHB homebuilders, XHE health care equipment, XHS health care services, XME metals & mining, XOP oil & gas exploration & production, XPH pharmaceuticals, XRT retail, XSD semiconductors, XSW software & services, XTL telecom, XTN transportation.
  - Launched in 2005–06 (KBE, KCE, KIE, KRE, XBI, XES, XHB, XME, XOP, XPH, XRT, XSD) or in 2011 (XAR, XHE, XHS, XSW, XTL, XTN).
  - The list is checked against the Nasdaq symbol directory (names only) before any price is downloaded. Any other fund of the same series found there is added. The final list goes in the plan's §6.
  - **Never used for a strategy in this project.** None is in S3 (the 11 sector SPDRs), S5 (21 ETFs) or round 1 (30 validation ETFs). Two small contacts, disclosed:
    - XBI was an extra benchmark for S4: its returns were computed over S4's trade dates, never as momentum or rotation.
    - Round 1's ranking download asked for all 18, but got 2011–13 data only for XAR, which ranked 300th and was never looked at further.
  - **Survivorship bias: mild.** Funds of the series that have closed are missing. Closed funds were small, so R10 would mostly have excluded them anyway.
  - **Equal weighting.** These indexes weight their companies roughly equally, so they lean toward smaller companies than SPY does. Smaller US companies lagged large ones for most of 2016–2026, so this universe starts with a headwind against SPY. A diagnostic measures the picking skill separately (below).
- **Data needed, and when it is known:** Yahoo daily bars, known at each close:
  - adjusted prices (dividends included) for returns, stops, targets and the ranking;
  - the actual (unadjusted) close and shares traded, for R10's dollar volume.
- **Eligible on a day:** both of these:
  - at least 127 closes of history, so a 6-month return exists;
  - R10 (v2) passes at that close: actual close > $5 and 20-day average dollar volume > $20M.
- **Rebalance calendar:** the first trading day of 2007, then every 21 trading days. Fixed in advance; it does not depend on results.
- **Entry:**
  - On each rebalance day, after the close, rank the eligible ETFs by total return over the last 126 trading days (about 6 months). Ties go alphabetically.
  - If at least 6 ETFs are eligible, buy the top 3 at the next open, $50 each, with a limit at the close +2% (conventions §2).
  - With fewer than 6 eligible, there are no buys that day, and the day is counted. The top 3 must be at most the top half.
  - An ETF that is already held is not bought again (conventions §3). That group then has fewer than 3 positions; the 4th-ranked ETF does not replace it.
  - Priority by rank. All buys always fit: at most 9 positions are open, in 10 slots.
- **Exit:**
  - **Time exit at the close of day 60.** This is S3b's own exit; R12 (v2) allows up to 63 days.
    - Day 60 is 3 sessions before the rebalance that starts the group 3 months later.
    - So an R8 review pause after a group's exits never falls on the next group's entry day. In S3, that pause wiped out a whole month 26–34 times per period.
  - If an ETF is in the top 3 again at a later rebalance and isn't held, it is bought again, as a new trade with costs.
  - The −8% stop (R3) and the +16% target (R4) apply, as in every V1.
  - After a stop there is no re-entry until the next rebalance. That's automatic, because buys only happen on rebalance days.
- **Stop:** −8% (R3).
- **Sizing:** $50 per ETF (R1 v2). At most 3 new positions every 21 days, so at most 9 open in 10 slots (R2 v2): up to $450 of the $500 sleeve.
- **R11:** ETFs have no earnings, so it is exempt.
- **Market conditions it should work in:** trending markets with lasting industry leadership, up or down. Weak spots: sharp reversals, and long stretches when the largest companies beat everything else.
- **Build / test:** build 2007-01-03 to 2015-12-31; test 2016-01-01 to the latest data. Separate fresh sleeves (conventions §3).
- **What would make me reject it (decided now):** failing the round 3 decision rule ([plan §3](../../research/2026-12-20-round3-plan.md#3-decision-rule-fixed-now)). To pass, it must:
  - beat SPY in the test period, per trade and on Sharpe;
  - have positive excess per trade in the build period;
  - reach t ≥ 2 on its test-period excess;
  - make at least 30 test trades.
- **Parameters, and why they are round:**
  - Top 3: as in Moskowitz & Grinblatt (3 of 20 industries), and as in S3.
  - 6 months: the textbook middle choice between 3 and 12, as in S3.
  - 21 trading days: one month.
  - 60 trading days: about 3 months, ending before the next group's rebalance (see Exit).
  - At least 6 eligible: so the top 3 is at most the top half.
  - None was tuned, and no data for these ETFs has been looked at.
- **Robustness (V1 only, not for selection):** a 12-month look-back (252 days).
- **Diagnostic (reported, not part of the verdict):** the universe twin. Each trade is compared with the average of all ETFs eligible on its signal day, bought and sold on the same dates with the same costs. This separates picking skill from the universe's equal-weight headwind.
- **Known issues:**
  - **The −8% stop will end many holds early.** With no edge at all, an industry ETF touches −8% within 60 days about 4 times in 10 at 20% yearly volatility, and about 6 times in 10 at 30% (simulated, intraday lows included). It's my safety rule (R3), so it stays, and the results show its cost.
  - **The +16% target caps the biggest winners.** It's kept, as in every V1.
  - **Costs:** 10 bps per side is far above the real spread of the biggest funds (about a cent), but realistic for the smaller ones.

## Variants tried

| Date | Variant | Seen results first? |
|---|---|---|
| 2026-12-20 | V1 (headline); V1 at 20 bps; 12-month look-back. Run 2026-12-21: rejected | No: plan and spec committed before any data |
