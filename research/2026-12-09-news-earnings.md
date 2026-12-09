# News and earnings catalysts: 2026-12-09 → early March 2027

*Earnings data: Nasdaq's public earnings calendar (filled only ~8 weeks ahead) plus Yahoo for later dates. Code: [`code/project/earnings.py`](../code/project/earnings.py). News: web search, 2026-12-09. Claims from news are attributed, not verified. Educational, not financial advice.*

## Event calendar (things that move the whole market)

| Date | Event | Source |
|---|---|---|
| **Wed 9 Dec**, 2:00pm ET | Fed rate decision + new projections, press conference 2:30pm | [Federal Reserve calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |
| Wed 9 Dec, after close | Broadcom (AVGO) and Adobe (ADBE) earnings | Nasdaq calendar |
| Thu 10 Dec, 8:30am | November CPI | [Reuters week-ahead via BusinessDay](https://businessday.co.za/world/americas/2026-12-06-wall-st-week-ahead-fed-rate-decision-puts-stock-markets-shaky-recovery-to-the-test) |
| Thu 10 Dec | Costco (COST) earnings | Nasdaq calendar |
| Fri 11 Dec, after close | Nasdaq-100 annual reconstitution announced; changes take effect before the open on Mon 21 Dec | [Stocktwits week-ahead](https://stocktwits.com/news-articles/markets/equity/what-to-expect-markets-this-week-dec-6-2026/cN5fQw7R9tE) |
| Mon 14 Dec | Oracle (ORCL) earnings | Nasdaq calendar |
| Thu 17 Dec | Micron (MU), Accenture, Nike, Cintas earnings | Nasdaq calendar |
| Fri 8 Jan 2027 | December jobs report | BLS 2027 schedule (via search) |
| Wed 13 Jan | December CPI | BLS CPI schedule (via search) |
| 12–15 Jan | Big banks start Q4 earnings: JPM, BAC, WFC, C, BNY, USB, PNC; also Delta | Nasdaq calendar |
| 19–22 Jan | TSMC, Netflix, J&J, Goldman, Morgan Stanley, BlackRock, Schwab, 3M | Nasdaq calendar |
| 26–29 Jan | Peak week (353 companies): Microsoft, Meta, Tesla, Apple (28th), Exxon, Chevron, P&G, UnitedHealth, Intel, IBM, Boeing, RTX, Northrop, GD… | Nasdaq calendar, Yahoo |
| 26–27 Jan | Fed meeting | Federal Reserve |
| 1–4 Feb | Palantir, Disney, AMD (2nd), Alphabet (3rd), Eli Lilly (3rd), Amazon (4th) | Nasdaq calendar, Yahoo |
| Fri 5 Feb | January jobs report | [BLS Feb 2027 schedule](https://www.bls.gov/schedule/2027/02_sched_list.htm) |
| Thu 11 Feb | January CPI | [BLS Feb 2027 schedule](https://www.bls.gov/schedule/2027/02_sched_list.htm) |
| Wed 24 Feb | Nvidia (NVDA), Salesforce | Yahoo (estimate) |
| 16–17 Mar | Fed meeting | Federal Reserve |

**Dates more than a few weeks out are often estimates** based on last year's date. Re-check any date that matters a week before trading (rule R11).

## What the news says right now (attributed, not verified)

- **The market's big question is AI spending.** Broadcom reports today, and this week's preview coverage treats its AI-chip forecast as the clearest test of AI demand. Options price a move of about ±10% ([Motley Fool preview](https://fool.com/investing/2026/12/02/what-to-watch-when-broadcom-reports-on-dec-9), [Morningstar](https://www.morningstar.com/stocks/what-watch-broadcom-earnings-ai-jitters-pressure-shares)). Micron is reported +127% year to date but −34% in the past month ([24/7 Wall St](https://247wallst.com/investing/2026/11/30/broadcom-vs-micron-which-ai-chip-stock-is-the-smarter-bet-into-2027/)).
- **The Fed may be tightening, not easing.** Reuters' week-ahead column says rate futures expect a quarter-point *increase*, and that November payrolls unexpectedly fell ([BusinessDay/Reuters](https://businessday.co.za/world/americas/2026-12-06-wall-st-week-ahead-fed-rate-decision-puts-stock-markets-shaky-recovery-to-the-test)). Other search results describe cuts, but those looked like older articles. **I can't confirm the expectation; the decision itself comes out at 2pm ET today.**
- These fit the [market-conditions](2026-12-09-market-conditions.md) picture: tech is falling, defensives are leading, VIX is elevated and SPY is "sideways".

## Ideas from news and earnings

### N1 · Post-earnings drift on the AI-capex reports (AVGO, ORCL, MU)
- **Source:** Nasdaq earnings calendar; previews linked above
- **Source date:** reports on 9, 14 and 17 Dec 2026 · **Found on:** 2026-12-09 · **Category:** news/earnings
- **Thesis:** The market is very uncertain about AI demand, so these reports could move the stocks a lot. After a big surprise, prices tend to keep drifting the same way for weeks, because investors under-react. This is post-earnings drift; see the course's [PEAD page](../strategies/equities/post-earnings-drift.md). Rule R11 bans entering *before* the reports, so the trade is: wait for the reaction, then enter at the next day's open only if the stock gapped up strongly and closed near its high.
- **Confidence: 2/5.** Drift is well documented but much weaker in large, heavily followed stocks today. And in a falling sector, good news can get sold anyway.
- **What would prove it wrong:** the reaction-day gain fully reverses within 5 trading days, or the drift test in Phase 2 shows no edge for stocks over $50B in market cap.
- **Phase 2:** becomes the "news-catalyst momentum" strategy: a rule-based earnings-reaction entry, tested on years of earnings dates, not just these three.

### N2 · Earnings-announcement premium during Q4 reporting season
- **Source:** Nasdaq calendar (353 companies report the week of 26 Jan); the course's [earnings-announcement-premium page](../strategies/equities/earnings-announcement-premium.md)
- **Source date:** calendar as of 2026-12-09 · **Found on:** 2026-12-09 · **Category:** news/earnings
- **Thesis:** On average, stocks have earned higher returns in the days around scheduled earnings. The usual explanation is that holders demand extra pay for carrying the announcement risk. Hold a basket of liquid stocks from about a week before their report through the report.
- **Confidence: 2/5.** The effect is documented on average across thousands of stocks. With $100 positions and 5 slots, we'd hold only a handful of stocks, so the result would be mostly luck. It also breaks the spirit of R11, so it may only run as a strategy that is explicitly about earnings.
- **What would prove it wrong:** in Phase 2, the average return of liquid stocks from 5 days before to 1 day after earnings, minus SPY over the same days, is not positive after costs on the later test period.

### N3 · Nasdaq-100 additions (index-inclusion effect)
- **Source:** [Stocktwits week-ahead](https://stocktwits.com/news-articles/markets/equity/what-to-expect-markets-this-week-dec-6-2026/cN5fQw7R9tE): reconstitution announced 11 Dec, effective 21 Dec
- **Source date:** 2026-12-06 · **Found on:** 2026-12-09 · **Category:** news
- **Thesis:** Index funds must buy new members by the effective date. Buy additions at the open after the announcement, and sell at the close before the change takes effect.
- **Confidence: 1/5.** For S&P 500 additions, research shows the inclusion pop has shrunk to almost nothing, because traders front-run it (Greenwood & Sammon, *The Disappearing Index Effect*). Nasdaq-100 additions are less studied, but there's no reason to expect a different result. It's also a one-off event, impossible to evaluate on 30 trades. Listed only to show *why* we pass.
- **What would prove it wrong:** already mostly proven wrong. Skip unless a Phase 2 test across many past reconstitutions shows otherwise.
