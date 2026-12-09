# Phase 1 summary: research (2026-12-09)

*Educational, not financial advice. Market data through the close of 2026-12-08.*

## Files

| File | What's in it |
|---|---|
| [2026-12-09-market-conditions.md](2026-12-09-market-conditions.md) | The up/down/sideways definition used from now on; today's reading; sectors |
| [2026-12-09-congress-trades.md](2026-12-09-congress-trades.md) | 21,446 House stock trades (2019–2026), the delay test, committee links, recent filings |
| [2026-12-09-news-earnings.md](2026-12-09-news-earnings.md) | Event calendar to March 2027, AI-spending news, earnings ideas |
| [2026-12-09-innovation.md](2026-12-09-innovation.md) | FDA approvals and decision dates, contracts (dead end), policy rules |

## Market right now

**Sideways** since 25 Nov: SPY is 1.2% below its 200-day average and 7% off its high, with VIX at 21.8. Tech is −15% in 3 months on AI-spending doubts, while health care and staples are +11.5%. The Fed decides today (9 Dec, 2pm ET), CPI comes tomorrow, and Broadcom reports tonight.

## Every idea in one table

| ID | Idea | Confidence | R10 liquidity | R11 earnings | Next step |
|---|---|---|---|---|---|
| M1 | Regime filter: no new longs in "down" markets | 3 | n/a | n/a | **Test as an add-on to every strategy** |
| M2 | Defensive sectors keep leading while tech is weak | 2 | XLV, XLP pass | ETFs exempt | **Phase 2 as S3** (general sector momentum) |
| N1 | Drift after big earnings surprises (AVGO, ORCL, MU now) | 2 | all pass | enter *after* the report only | **Phase 2 as S2** (all liquid stocks, many years) |
| N2 | Earnings-announcement premium | 2 | – | conflicts with R11 | Park: only as an explicitly earnings-based strategy |
| N3 | Nasdaq-100 additions | 1 | – | – | Drop: effect has largely disappeared |
| I1 | "First approval" innovation basket | 2 | most pass | – | Optional S4 (hard data: sponsor→ticker matching) |
| I2 | Hold through FDA decisions | 1 | – | – | Drop: gap risk breaks the −8% stop |
| I3 | Trade new federal rules | 1 | – | – | Drop: already priced in |
| C1 | Follow all House purchases | 1 | – | – | Tested: **doesn't beat SPY** (−0.25%/trade after costs) |
| C2 | Quick-filer purchases (≤15 days) | 2 | most pass | check per trade | **Phase 2 as S1** |
| C3 | Multi-member clusters | 1 | – | – | Report alongside S1, not as its own strategy |
| C4 | Committee-linked purchases | 1 | – | – | Needs historical committee seats first |

## What Phase 1 taught us (the lessons matter more than the ideas)

1. **"When did this become public?" is the most important question in research.** Congressional trades lose their value somewhere in the 28-day median delay. Defense contract data appears 90 days late. FDA approvals are scheduled in public. Each of these "signals" looks great if you accidentally use the trade or event date instead of the public date.
2. **Most news is already in the price by the time you can act.** That's why most ideas here scored 1–2. A 3 needs both a plausible reason and evidence that the effect survived after it became widely known.
3. **A negative result is a result.** Following House members doesn't beat SPY after the delay. That saves real money compared with finding out live.
4. **Slicing data makes things up.** After ~10 slices of the congressional data, the best slice has t ≈ 2. That's roughly what chance produces. The only clean test left is forward paper trading.

## Proposed Phase 2 strategies (please approve or change)

Each one gets a plain-English spec in `strategies/mine/` **before** any code. It's then backtested with your rules (R1–R12), next-day-open fills, costs, a build period and a later test period chosen in advance, and results in % and $ per $100 trade, split by market regime.

| | Strategy | From | Data | Build / test periods |
|---|---|---|---|---|
| **S1** | **Congress quick filers:** buy House purchases filed within 15 days, at the next open, if R10/R11 pass. Hold up to 20 days. "All purchases" reported alongside as the baseline | C2 (+C1, C3) | House PTRs 2019–2026 (+ Senate if you approve) | 2019–2022 / 2023–2026 |
| **S2** | **Earnings-surprise drift:** after a report with EPS surprise ≥ +10% and a positive two-day price reaction, buy at the next open. Hold up to 20 days | N1 | Nasdaq earnings history (dates, estimates, actuals, surprise; confirmed available) | about 2015–2020 / 2021–2026 (confirm history depth first) |
| **S3** | **Sector momentum:** every 4 weeks, hold the 3 sector ETFs with the best 6-month return. ETFs have no earnings and no survivorship problem | M2 | 11 sector ETFs back to 1999 | 1999–2014 / 2015–2026 |
| S4 *(optional)* | **First-approval innovation basket:** buy a company's stock the day after its first new drug is approved | I1 | openFDA 2015–2026 + manual sponsor→ticker map | 2015–2020 / 2021–2026 |
| **B** | **SPY benchmark:** (a) $100 of SPY on the same dates as each trade; (b) $500 buy-and-hold | – | Yahoo | same periods as each strategy |

**Variants decided in advance (and counted):** each strategy runs with fixed −8%/+16% exits and with 2×/4×ATR exits (Q5), each with and without the regime filter (M1). That's 4 variants per strategy, all reported, and because there are several, the bar for "real" is a t-stat of 3, not 2 (per [the checklist](../backtesting/checklist.md)).

**My expectation, stated now so it can be checked later:** S3 is the most likely to survive (sector momentum is well documented and clean to test). S1 is the least likely. Several may fail to beat SPY after costs, and the backtest summary will say so in its first line.

## Decisions for you

1. **Approve the Phase 2 list:** S1, S2, S3 plus the benchmark, and S4 yes or no.
2. **Senate data (optional):** the Senate's disclosure site requires every user to accept the statement quoted in the congress file (no commercial use, credit ratings or fundraising; up to $10,000 penalty). If you want Senate trades included, reply *"I accept the Senate eFD statement for personal research"*, and the scraper will accept it on your behalf from then on. Otherwise S1 uses House data only.
3. **Nothing needed now, a note for the first monthly review:** R10 uses share volume, which rejects very liquid high-priced stocks (Regeneron trades ~$1B a day but fails). Switching to a dollar-volume minimum would be a rule change, made through the change log.
