<sub>[My strategies](README.md)</sub>

# S4 · FDA first-approval basket

**Spec v1, written 2026-12-09, before any backtest.** Shared rules: [backtest-conventions.md](backtest-conventions.md). Research: idea I1 in [innovation](../../research/2026-12-09-innovation.md).

*Educational, not financial advice.*

- **Idea in one sentence:** when a listed company gets its **first-ever** genuinely new drug approved by the FDA, buy the stock the next morning and hold it for up to 4 weeks.
- **Why it might work / who loses to us:**
  - A first approval turns a research company into a selling company. Analysts often under-estimate how fast launch sales ramp up, especially for small companies with few analysts.
  - The other side is holders who sell the news.
  - **Why it might not:** approval dates (PDUFA dates) are public in advance, so most of the news is priced. Phase 1 examples ranged from −53% to +22%.
- **Universe:**
  - Approvals in openFDA Drugs@FDA from 2015 to 2026 that are either:
    - original NDA approvals of chemical type 1 (new molecular entity), or
    - original BLA approvals (new biologic).
  - The sponsor must map to a US-listed ticker that has Yahoo prices.
  - The sponsor→ticker map is built once, before any returns are computed, and saved as `code/project/fda_sponsor_tickers.csv` for you to check.
  - **"First":** no earlier NME or original BLA approval in openFDA (back to 1939) for any sponsor name that maps to the same ticker.
  - **Survivorship bias, big here:** many first-approval biotechs were later acquired and have no Yahoo prices. Acquisitions usually came at a premium, so dropping them probably makes the result *worse* than reality. Events lost at each step are counted.
- **Data needed, and when it is known:**
  - Approval date (openFDA action date).
  - FDA letters often arrive after the close, so the approval is treated as public by the evening of the approval date.
- **Entry:** buy at the next trading day's open (limit as in the conventions), if R10 and R11 pass.
- **Priority:** events are rare, so slots should almost never be short. If they are: earlier approval first, then alphabetical.
- **Exit:**
  - −8% stop / +16% target / close of day 20.
  - V3/V4: ATR exits. For volatile biotechs, the ATR stop will usually hit the −8% cap.
- **Sizing:** $100, max 5 open.
- **Extra benchmark:** matched XBI (the SPDR biotech ETF, from 2006) next to matched SPY, because biotech as a whole moves differently from the market.
- **Market conditions it should work in:** any. Biotech-sector swings dominate.
- **Build / test:** build: approvals 2015–2020; test: 2021–2026.
- **Reported alongside, not a candidate:** **all novel approvals** by listed sponsors, including big pharma and repeat approvers (the I1 baseline).
- **What would make me reject it (decided now):**
  - V1 fails "beats SPY after costs" in the test period.
  - **Or** there are fewer than 30 trades across both periods (too rare to paper trade: 30 paper trades would take years).
- **Parameters:** none beyond the shared rules.
- **Robustness (V1 only):** entry 1 extra day later.

## Variants tried

| Date | Variant | Seen results first? |
|---|---|---|
| 2026-12-09 (Phase 1) | Looked at a handful of 2025–26 approvals' moves (−53% to +22%) | Yes, anecdotes only |
| 2026-12-09 | V1–V4 per conventions; baseline all novel approvals; robustness +1 day | No |
