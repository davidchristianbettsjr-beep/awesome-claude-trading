<sub>[My strategies](README.md)</sub>

# S2 · Earnings-surprise drift

**Spec v1, written 2026-12-09, before any backtest.** Shared rules: [backtest-conventions.md](backtest-conventions.md). Research: idea N1 in [news and earnings](../../research/2026-12-09-news-earnings.md).

*Educational, not financial advice.*

- **Idea in one sentence:** after a company beats analysts' profit estimate by 10% or more *and* the stock rises over the two days around the report, buy it and hold for up to 4 weeks.
- **Why it might work / who loses to us:**
  - Post-earnings-announcement drift (Ball & Brown 1968; Bernard & Thomas 1989) is the market under-reacting to good news, so prices keep moving in the surprise's direction for weeks.
  - Requiring a positive price reaction filters out "beats" the market didn't believe (low-quality earnings, weak guidance).
  - The other side is investors anchored on the old estimate.
  - The effect has **shrunk** since it was published, especially in large caps. That's why confidence is only 2.
- **Universe:** every company on the Nasdaq earnings calendar (all US exchanges) that passes R10 at the signal close.
  - **Survivorship bias:** the calendar includes companies that later delisted, but Yahoo has no prices for many of them, so they drop out. The count is reported.
- **Data needed, and when it is known:**
  - Report date E, from the Nasdaq calendar. Report dates are announced weeks in advance.
  - Consensus EPS forecast and actual EPS: the actual is known on the evening of E at the latest.
  - **Before-open vs after-close isn't recorded historically.** So we wait for the close of E+1, by which time the market has reacted to either kind.
- **Event (all checked at the close of E+1):**
  - Surprise = (actual − forecast) ÷ |forecast|, computed by us from the two numbers. It must be **≥ +10%**.
  - |forecast| ≥ $0.10, so tiny denominators can't create fake 500% surprises.
  - Two-day reaction = close(E+1) ÷ close(E−1) − 1 **> 0**.
- **Entry:** buy at the open of E+2 (limit as in the conventions), if R10 passes.
  - R11 does **not** apply: this strategy is about earnings, and the next report is about 60 trading days away anyway.
- **Priority when slots are short:**
  1. Larger surprise.
  2. Then larger market cap.
  3. Then alphabetical.

  In earnings season, dozens of stocks qualify on the same day, so this rule decides most trades.
- **Exit:**
  - −8% stop / +16% target / close of day 20.
  - V3/V4: ATR exits.
  - No strategy-specific exit.
- **Sizing:** $100, max 5 open.
- **Market conditions it should work in:** any. Likely weaker in down markets, where good news gets sold.
- **Build / test:**
  - Build: entries Jan 2014 – Dec 2019. Test: Jan 2020 – Dec 2026.
  - That depends on Nasdaq history being usable from 2014. If it isn't, the build starts at the first full year and this line is updated *before* running.
- **What would make me reject it (decided now):**
  - V1 fails "beats SPY after costs" in the test period.
  - **Or** the build-period result is negative, meaning the effect wasn't there even in the earlier years.
- **Parameters, and why they are round:**
  - +10% surprise: a common definition of a "big beat".
  - $0.10 floor: avoids tiny denominators.
  - Two-day window: forced by the missing report times.
  - Nothing tuned.
- **Robustness (V1 only, not for selection):** surprise thresholds of +5% and +20%; priority by market cap instead of surprise.

## Variants tried

| Date | Variant | Seen results first? |
|---|---|---|
| 2026-12-09 | V1–V4 per conventions; robustness +5%/+20% and market-cap priority | No |
| 2026-12-09 | **Data cleaning:** keep only reports where Nasdaq's own surprise field is present (the surprise itself is still computed by us). Rows without it include placeholder actual EPS of 999 (JMIA, nine times) and unit errors (WHD 431.40, CNQ 368.52), which would otherwise top the priority queue. Removes 29 qualifying events in 13 years | **No**: decided from the raw earnings data before any S2 return was computed |
