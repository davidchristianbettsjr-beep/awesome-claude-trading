<sub>[My strategies](README.md)</sub>

# S6 · Insider purchase clusters

**Spec v1, written 2026-12-18 (New York date), before any insider data was downloaded.** Shared rules: [backtest-conventions.md](backtest-conventions.md). Research: idea E2 in the [Phase 1b summary](../../research/2026-12-10-phase1b-summary.md). Tested in improvement round 2: [plan](../../research/2026-12-18-round2-plan.md).

*Educational, not financial advice.*

**Status: rejected in round 2 (2026-12-19).** Ahead of SPY per trade in 2020–26 (+$0.25, t 0.68), behind in 2013–19 and on Sharpe. [Result](../../backtests/round2-insider/2026-12-19/summary.md).

*Information from round 4 (2026-12-28), not a change of status:* under rules v2, on SEC data for 2009–2012 nobody had looked at, S6 beat SPY: +$0.37 per $50 trade over SPY on the same dates, t 2.19, Sharpe 0.91 vs 0.69. 58% of its signals couldn't be tested (survivorship), so this is weak evidence. [Round 4 result](../../backtests/round4-opportunistic/2026-12-28/summary.md).

- **Idea in one sentence:** when two or more of a company's own officers or directors buy its shares within 30 days, buy the stock at the open after the filing that completes the cluster becomes public.
- **Why it might work / who loses to us:**
  - Insiders know their company best. Buying with their own money is a costly signal. Selling isn't, because insiders sell for many personal reasons.
  - Lakonishok & Lee (2001): insider purchases predict returns; sales mostly don't. Cohen, Malloy & Pomorski (2012): "opportunistic" insider purchases earned about 82 bps a month in 1986–2007.
  - Several insiders buying at once is harder to explain by one person's private reasons than a single purchase.
  - Since 2002 (Sarbanes-Oxley), purchases must be reported within 2 business days, so the news is fresh when it becomes public. That fixes S1's main problem (Congress can wait up to 45 days).
  - Who loses: people who sell in the weeks after the filing, without the insiders' information.
- **Why it might not work:**
  - The effect is strongest in small companies. R10 (price > $5 and 20-day average volume > 1M shares) excludes most of them.
  - R12 caps holds at 4 weeks, but part of the published effect plays out over 6–12 months.
  - The research is 14–25 years old and insider filings are now followed by many websites, so the edge may have been traded away.
- **Universe:** US-listed companies whose officers or directors file Form 4 with the SEC.
  - **Survivorship bias:** Yahoo has no prices for companies that no longer trade (taken over, bankrupt, gone private). Their signals can't be tested. They are counted as "no price data" and reported. The round 2 decision rule downgrades the result if too many are missing. The bias can't be signed: takeovers (usually gains) and failures (losses) are both missing.
- **Data needed, and when it is known:**
  - **SEC Insider Transactions Data Sets.** These are quarterly files built from the XML part of Forms 3, 4 and 5. They give the filing date, issuer (CIK and trading symbol), reporting owner and relationship, and each transaction's code, date, shares and price.
  - **Filing date.** EDGAR gives filings accepted after 17:30 New York time the next business day's date. So anything dated D was public by the evening of D. The signal is computed after the close of D and the buy is at the next open (conventions §1).
  - **Prices:** Yahoo daily bars (adjusted), under each company's *current* ticker from SEC's CIK-to-ticker list (`company_tickers.json`). Matching by CIK, not by the old symbol, avoids buying the wrong company when a ticker has been reused.
  - **Earnings dates for R11:** the Nasdaq calendar history (2013 onward). For each company they are looked up under its current ticker and under every symbol it used in its own Form 4 filings, in the years it used them. That way renamed companies (e.g. FB to META) keep their earnings blackouts.
- **Purchases that count:**
  - Original Form 4 filings only: no 4/A amendments, no Forms 3 or 5.
  - Non-derivative transactions with code **P** (open-market or private purchase), marked acquired (A), with shares > 0 and price > 0.
  - The security title doesn't contain "preferred", "note", "debenture", "warrant", "right", "unit" or "bond". So common stock and ADSs count.
  - The reporting owner is a **director or an officer** (the relationship field). An owner who is only a 10% holder or "other" doesn't count.
- **Signal (V1):**
  - On filing date D, take the qualifying purchases filed on or before D with transaction dates from D − 30 calendar days to D.
  - If they come from **2 or more different insiders** (distinct reporting-owner CIKs), and at least one of them was filed on D, the company signals on D.
  - A company can signal again on a later filing date when a new qualifying purchase is filed. If it's still held, the signal is skipped (no duplicates, R9).
  - If D isn't a trading day, the next trading day's close is the signal day (conventions).
- **Entry:** buy limit at the signal-day close + 2% for the next open (R14), if R10 and R11 pass.
- **Priority when slots are short (R2):**
  1. More distinct insiders in the 30-day window.
  2. Then more dollars bought in the window (shares × price).
  3. Then alphabetical.
- **Exit:** −8% stop (R3), +16% target (R4), close of day 20 (R12). No strategy exit. A later insider *sale* is ignored.
- **Sizing:** $100 per trade, at most 5 open, $500 sleeve.
- **Market conditions it should work in:** any; the information is about one company. Insider buying jumps after market falls (e.g. March 2020), so signals bunch up then.
- **Benchmark:** a stock-picking strategy, so matched $100 SPY trades on the same dates (conventions §6.1), and $500 of SPY bought and held for the Sharpe test.
- **Build / test:**
  - Build: signals from 1 Jan 2013 to 31 Dec 2019.
  - Test: signals from 1 Jan 2020 to the last filing date in the newest SEC quarterly file (expected 30 Sep 2026).
  - Why 2013: it is the first year with earnings dates for R11. The test period is the most recent one, where the fewest companies have since disappeared, so its survivorship bias is the smallest.
  - Nobody on this project has looked at insider data or insider returns before this spec.
- **What would make me reject it (decided now):** any of these, from the round 2 plan §3:
  - V1 fails "beats SPY after costs" in the test period;
  - or its excess per trade over matched SPY is ≤ 0 in the build period;
  - or t < 2 on the test-period excess;
  - or fewer than 30 test-period trades.
  - If more than 25% of test-period signals have no prices, a pass is downgraded to "not confirmed".
- **Parameters, and why they are round:**
  - 2 insiders within 30 days: from the Phase 1b outline, written 2026-12-10 before any data. 30 days is about a month; 2 is the smallest possible cluster.
  - Everything else is the shared rules.
- **Robustness (V1 only, not for selection):** 3 or more insiders. The 30-day window isn't varied, to keep the number of looks down.
- **Not run in this round:** conventions variants V2–V4 (regime filter, ATR exits). Fewer variants means fewer looks.

## Variants tried

| Date | Variant | Seen results first? |
|---|---|---|
| 2026-12-10 (Phase 1b) | Outline only: 2+ insiders within 30 days, entry after the filing date, R10 applies | No: no data was downloaded |
| 2026-12-18 | Round 2: V1 (R2-a), V1 at 20 bps (R2-b), 3+ insiders (R2-c). Run 2026-12-19: rejected | No: plan and spec committed before any data |
| 2026-12-28 | Round 4 reference run (R4-b): V1 unchanged, under rules v2, on SEC files 2006–2012 (test 2009–12). Beat SPY: +$0.37 per $50 trade, t 2.19, Sharpe 0.91 vs 0.69, but 58% of signals had no prices. Information only: S6 stays rejected | No: round 4 plan committed before any 2006–2012 data |
