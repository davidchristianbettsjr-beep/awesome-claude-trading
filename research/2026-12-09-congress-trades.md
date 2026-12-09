# Congressional trades: 2026-12-09

*Data: official House Clerk Periodic Transaction Reports (STOCK Act), 2019 – 8 Dec 2026. Committees: [unitedstates/congress-legislators](https://github.com/unitedstates/congress-legislators) (current seats). Sectors: Nasdaq stock screener. Prices: Yahoo. Code: [`congress.py`](../code/project/congress.py), [`congress_study.py`](../code/project/congress_study.py), [`congress_scan.py`](../code/project/congress_scan.py). Educational, not financial advice.*

> **Legal note:** 5 U.S.C. app. § 105(c) makes it unlawful to obtain or use these reports for any commercial purpose (other than news media), for credit ratings, or for fundraising. Penalty: up to $10,000. This project is personal, educational research.

## Bottom line

**After the disclosure delay, buying what House members buy has not beaten SPY, before or after costs, from 2019 to 2026.** On average, members' purchases didn't even beat SPY between their trade and their filing. Two variants lean slightly positive (quick filers, multi-member clusters), but neither is statistically reliable, and they were found by slicing the data, which is how chance results are made.

## Data and coverage

| Item | Value |
|---|---|
| House PTR filings 2019–2026 | 4,643 |
| Electronic, machine-readable | 3,857 (83%). Scanned paper filings skipped |
| Transactions parsed | 26,764. All ticker-bearing entries in a 25-filing spot check were captured; bonds and notes without tickers are skipped on purpose |
| Stock events (one per member + ticker + side + filing) | **21,446**: 9,783 buys, 11,663 sells |
| Tickers with Yahoo prices | 2,155 of 2,558 (**84%**). The rest are delisted or acquired (e.g. Twitter, Activision, SVB, First Republic): **survivorship bias**. 27 pure ticker renames (e.g. ANTM→ELV, SQ→XYZ, BK→BNY) are mapped so they aren't lost |
| Options trades | Excluded (152 buys, 228 sells), so some famous option bets aren't in this test |
| **Senate** | **Not included yet.** The Senate site requires accepting the legal statement above; that's your decision (see the Phase 1 summary) |

## The delay itself

| | Days from trade to public filing |
|---|---|
| Median | **28** |
| 75th percentile | 39 |
| Filed later than the 45-day legal limit | **13.2%** of events |

## The delay test

**Method, in plain words.** For every purchase I measured two windows, each as the stock's return **minus SPY's return over exactly the same days**:

- **Insider window:** close on the trade date → close on the filing date. The member earned this. We can't.
- **Our window:** buy at the **open of the first trading day after the filing**, sell at the close 20 trading days later (your maximum hold). This is all we could capture.

*Answer to the quiz from Step 0:* a trade made on 1 March and filed on 14 April can be bought at the **open of 15 April**, at the open price. The code was unit-tested on made-up prices to make sure it never uses an earlier price.

### Event averages (stock minus SPY)

| | Events | Mean | Median | % that beat SPY | Naive t |
|---|---|---|---|---|---|
| **Buys:** insider window (trade → filing) | 9,096 | **−0.56%** | −0.50% | 46.3% | −4.1 |
| **Buys:** our window, 20 days | 9,001 | −0.05% | −0.45% | 47.4% | −0.5 |
| **Buys:** our window, 20 days, after 0.2% costs | 9,001 | **−0.25%** | −0.65% | 46.3% | −2.5 |
| Buys: our window, 60 days | 8,917 | −0.14% | −1.43% | 45.8% | −0.7 |
| Sells: insider window | 10,800 | +0.89% | −0.21% | 48.1% | 0.9 |
| Sells: our window, 20 days | 10,619 | −0.11% | −0.53% | 46.9% | −1.2 |

*"Naive t" treats events as independent. They aren't (many overlap in time and in the same stocks), so these t-stats overstate certainty. The calendar-time test below handles overlap properly.*

### Calendar-time portfolio (each day, hold every open 20-day position equally; built 2019–2022, tested on 2023–2026)

| Side | Period | Return vs SPY per year | Sharpe | t-stat |
|---|---|---|---|---|
| Buys | build, 2019–2022 | −0.8% | −0.10 | −0.20 |
| Buys | **test, 2023–2026** | **−3.2%** | −0.52 | −1.04 |
| Sells | build, 2019–2022 | +0.5% | 0.07 | 0.13 |
| Sells | test, 2023–2026 | −1.5% | −0.21 | −0.42 |

### By year of filing (buys, our 20-day window)

| 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|
| −0.26% | +0.29% | −0.73% | +0.50% | −0.35% | −0.60% | +0.24% | −0.16% |

There's no consistent sign. That's what noise looks like.

### Variants tried (all counted: about 10 comparisons)

| Buys, our 20-day window | Events | Mean | Median | % beat SPY | Naive t |
|---|---|---|---|---|---|
| Amount ≥ $15,001 | 1,654 | −0.06% | −0.36% | 47.1% | −0.2 |
| Amount < $15,001 | 7,347 | −0.05% | −0.47% | 47.4% | −0.5 |
| **Filed within 15 days** | 1,791 | **+0.48%** | +0.06% | 50.4% | **2.05** |
| Filed 16–45 days | 5,835 | −0.11% | −0.52% | 47.1% | −0.8 |
| Filed late (> 45 days) | 1,375 | −0.53% | −0.80% | 44.5% | −2.3 |
| No other member bought it in the prior 90 days | 5,633 | −0.18% | −0.56% | 46.7% | −1.3 |
| 1 other member did | 1,838 | 0.00% | −0.39% | 47.6% | 0.0 |
| **2+ other members did (cluster)** | 1,530 | **+0.34%** | −0.07% | 49.4% | 1.6 |
| Committee covers the stock's sector (2025–26 only) | 422 | +0.52% | −0.52% | 46.9% | 0.8 |
| No committee link (2025–26 only) | 2,829 | +0.07% | −0.78% | 46.1% | 0.4 |

*Clusters were computed without look-ahead: only other members' filings already public on that date count. Committee links use **current** seats, so they're only tested on 2025–26 trades (the current Congress).*

**How to read this.** Three patterns make economic sense:

- fresher information beats stale (≤15 days > 16–45 > late);
- agreement between members beats a lone buyer;
- committee-relevant trades beat unrelated ones.

But with about 10 slices, one t-stat near 2 turns up by chance about 40% of the time. The medians are near zero or negative, so the typical trade still loses to SPY. And I've now *looked* at 2019–2026, so no untouched historical period is left for these variants. **Only forward paper trading can test them cleanly.**

This matches published research as I remember it. Studies of pre-2012 data (Ziobrowski et al.) found members beat the market. Later work, including Eggers & Hainmueller (2013) and Belmont et al. (2022) on the post-STOCK-Act period, found no outperformance. Check the papers rather than relying on my summary.

## Who sits on related committees (2025–26)

Members whose purchases most often fall in a sector their committee oversees (event counts, 2025–26):

| Member | Committee covering the sector | Linked buy events |
|---|---|---|
| Lisa McClain | Financial Services | 102 |
| Josh Gottheimer | Intelligence | 46 |
| Rob Bresnahan | Transportation and Infrastructure (30), Agriculture (14) | 44 |
| Gilbert Cisneros | Armed Services | 26 |
| Valerie Hoyle | Transportation and Infrastructure (22), Natural Resources (13) | 35 |
| Julie Johnson | Homeland Security | 19 |
| Thomas H. Kean | Energy and Commerce | 18 |
| Ritchie Torres | Financial Services | 17 |

*Mapping limits:* the committee→sector map ([`COMMITTEE_SECTORS`](../code/project/congress.py)) was written before looking at returns, but sector labels come from Nasdaq, which has quirks (it files Procter & Gamble under "Consumer Discretionary"). Broad committees (Appropriations, Ways and Means, Finance) are left out on purpose.

## Recent filings (purchases filed 25 Oct – 8 Dec 2026)

107 purchase events, 92 tickers, 14 members.

- **Almost all are $1,001–$15,000 positions in mega-caps** (MSFT, PG, NVDA, AVGO, AAPL…), which looks more like managed-account activity than conviction bets.
- **49 of 107 were filed more than 45 days late.** One filing on 23 Nov disclosed 52 purchases up to 306 days old, mostly stale information.
- **Clusters are mostly popular mega-caps:** 5 members bought MSFT, 4 bought PG.

Quick-filed purchases (≤15 days), the only variant with even weak support:

| Filed | Lag | Member (party) | Committee seats | Ticker | R10 | Since public vs SPY | Next earnings |
|---|---|---|---|---|---|---|---|
| 29 Nov | 5 | David J. Taylor (R) | Agriculture; Transportation | LRCX | pass | −4.2% vs −1.0% | 27 Jan |
| 21 Nov | 5 | Ed Case (D) | – | AAPL | pass | +1.8% vs 0.0% | 28 Jan |
| 18 Nov | 14 | Michael Rulli (R) | **Energy and Commerce** (covers tech) | MSFT | pass | −8.2% vs −1.8% | 27 Jan |
| 12 Nov | 7–9 | David J. Taylor (R) | Agriculture; Transportation | AVGO, GOOGL, ETN, LRCX, T | pass (IBP fails) | AVGO −12.5%, GOOGL −6.0%, ETN −9.0%, T +2.5% vs −4.7% | AVGO **today** |
| 10 Nov | 14 | Gilbert Cisneros (D) | Armed Services | MTSI, BBIO | pass | MTSI −8.5%, BBIO +12.4% vs −4.3% | – |
| 5 Nov | 13 | Maria Elvira Salazar (R) | Financial Services | PG, NVDA | pass | PG +9.1%, NVDA −31.9% vs −1.4% | PG 28 Jan |
| 5 Nov | 10 | Josh Gottheimer (D) | **Intelligence** (covers tech) | AMAT | pass | −8.5% vs −1.4% | – |
| 29 Oct | 14 | David J. Taylor (R) | Agriculture; Transportation | LRCX, T, PLD, RPM | pass | LRCX −21.0%, T +7.4%, PLD 0.0%, RPM +2.0% vs −4.9% | RPM 5 Jan |

Full list: `data/congress/scan_2026-12-09.csv` (git-ignored; rebuild with `python code/project/congress_scan.py`).

## Ideas from congressional trades

### C1 · Follow all House purchases after disclosure
- **Source:** House Clerk PTRs, 2019–2026 (this study)
- **Source date:** each filing date · **Found on:** 2026-12-09 · **Category:** congress
- **Thesis:** Members know things about upcoming policy and contracts, so their purchases should outperform, even after the delay.
- **Confidence: 1/5.** Already tested here: −0.25% vs SPY per 20-day trade after costs, and −3.2%/yr in the 2023–26 test period.
- **What would prove it wrong:** it already has, on House data from 2019 to 2026. The remaining unknown is the Senate.

### C2 · Quick-filer purchases (filed within 15 days of the trade)
- **Source:** this study · **Category:** congress
- **Thesis:** The delay destroys the information. Members who disclose fast leave some of it on the table: +0.48% vs SPY per 20-day trade, before costs.
- **Confidence: 2/5.** Logical, and it ranks consistently with the other delay buckets (late filers did worst). But it's 1 of ~10 slices, the naive t of 2.05 overstates certainty, and the median is only +0.06%. After 0.2% costs, roughly +0.28% per trade remains.
- **What would prove it wrong:** in Phase 2, the calendar-time portfolio of quick-filer buys has a t-stat below 1 in the 2023–26 test period. Or in paper trading, 30 trades fail to beat matched SPY trades.

### C3 · Multi-member clusters
- **Thesis:** When several members independently buy the same stock, it's more likely to be informed. +0.34% vs SPY.
- **Confidence: 1/5.** Not significant (t = 1.6), and recent clusters are just popular mega-caps.
- **What would prove it wrong:** cluster buys in the 2023–26 calendar-time test show no positive return vs SPY.

### C4 · Committee-linked purchases
- **Thesis:** Members trading in a sector their committee oversees have an information edge. +0.52% vs SPY (2025–26 only).
- **Confidence: 1/5.** Small (422 events), short (2 years), concentrated (one member is a quarter of the events), and based on imperfect sector labels.
- **What would prove it wrong:** with historical committee seats (a future data improvement), the gap vs unlinked trades disappears.
