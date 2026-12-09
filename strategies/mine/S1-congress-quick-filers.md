<sub>[My strategies](README.md)</sub>

# S1 · Congress quick filers

**Spec v1, written 2026-12-09, before any Phase 2 backtest.** Shared rules: [backtest-conventions.md](backtest-conventions.md). Research: ideas C1–C3 in [congress trades](../../research/2026-12-09-congress-trades.md).

*Educational, not financial advice.*

- **Idea in one sentence:** when a member of Congress buys a stock and discloses it within 15 days, buy it the morning after the disclosure is public.
- **Why it might work / who loses to us:**
  - A member who files quickly hands us more of whatever information they had before it goes stale.
  - Phase 1 found the average House purchase is worthless by the time it's public (median delay 28 days). Quick filers looked better: +0.48% over SPY per 20-day trade, but t ≈ 2 after about 10 slices.
  - So this is a **weak hypothesis**.
  - Who loses: whoever sells to us in the days after the filing, if the information is still fresh.
- **Universe:** stocks (House asset type ST, Senate "Stock") with a ticker, bought by a member, their spouse or a dependent, disclosed in a Periodic Transaction Report.
  - House: electronic PTRs 2019–2026.
  - Senate: electronic PTRs 2019–2026. Paper (scanned) Senate filings are skipped.
  - **Survivorship bias:** Yahoo has no prices for delisted tickers. Pure renames are mapped (META←FB and others); merged or delisted names are dropped. The number dropped is reported.
- **Data needed, and when it is known:**
  - House PTR: filing date from the Clerk's index, assumed public by that evening.
  - Senate PTR: the "date received", posted electronically.
  - **Look-ahead risk:** if the Clerk posts PDFs a day or more after the filing date, we'd be trading too early. The robustness check delays every entry by 1 extra day.
- **Event:**
  - One member + one ticker + one filing date = one event. Several lots in the same filing are combined.
  - Purchases only: no sales or exchanges.
  - **Quick filer** = (filing date − transaction date) ≤ 15 calendar days. For a combined event, the latest transaction date is used: the most recent information.
- **Entry:**
  - Signal day = the filing date (if it isn't a trading day, the next trading day's close).
  - Buy at the next open (limit as in the conventions), if R10 and R11 pass.
- **Priority when slots are short:**
  1. More distinct members buying the same ticker in qualifying filings that day (a cluster first).
  2. Then larger total disclosed minimum amount.
  3. Then alphabetical.
- **Exit:**
  - −8% stop (R3) / +16% target (R4) / close of day 20 (R12).
  - V3/V4: ATR exits.
  - No strategy-specific exit. A later *sale* filing by the same member is ignored: it would be public too late to help.
- **Sizing:** $100, max 5 open.
- **Market conditions it should work in:** any. The edge, if it exists, is stock-specific.
- **Build / test:**
  - Build: entries Jan 2019 – Dec 2022. Test: Jan 2023 – Dec 2026.
  - **Honesty note:** the 15-day cut-off was chosen in Phase 1 after looking at House data for 2019–2026, so the *House* test period is **not** truly unseen.
  - The **Senate** trades have not been looked at, so they are reported separately as a cleaner out-of-sample check.
- **Reported alongside, not candidates for selection:**
  - **All purchases** (any delay, same rules): the C1 baseline.
  - **Clusters only** (2+ members, same ticker, within 30 days): C3.
- **What would make me reject it (decided now):**
  - V1 fails "beats SPY after costs" in the test period.
  - **Or** quick filers do no better than all purchases.
  - **Or** the Senate-only result has the opposite sign.
- **Parameters, and why they are round:**
  - 15 days: about half the 28-day median delay. *Not innocent:* it was picked from the Phase 1 slices.
  - The rest are the shared rules.
- **Robustness (V1 only, not for selection):** cut-offs of 10 and 30 days; entry 1 extra day later.

## Variants tried

| Date | Variant | Seen results first? |
|---|---|---|
| 2026-12-09 (Phase 1) | ~10 slices of House 2019–2026 (lag buckets, cluster, committee, size, ...) | **Yes**: that's where the 15-day cut-off came from |
| 2026-12-09 | V1–V4 per conventions; baselines all-buys and clusters; robustness 10/30 days and +1 day delay | No |
