# Innovation signals: 2026-12-09

*Code: [`code/project/innovation.py`](../code/project/innovation.py) (openFDA, USAspending, Federal Register; all free, official, no key). Prices: Yahoo through 2026-12-08. Educational, not financial advice.*

## What each source can and can't do

| Signal | Source used | Timely? | Verdict |
|---|---|---|---|
| FDA approvals | openFDA (official) | Yes: approval date = public date | **Usable**, with a ticker-matching step (sponsor name → ticker) |
| Upcoming FDA decisions ("PDUFA dates") | Company announcements, via trackers | Yes | Usable as a *calendar*, but they're binary events (see I2) |
| Government contracts | USAspending.gov | **No.** Defense Department data is published ~90 days late; "Award Amount" is the running total on contracts that can be decades old | **Not usable as a signal.** The timely source (defense.gov daily announcements) blocks automated access |
| New rules and executive orders | Federal Register API | Yes, but final rules are the end of a long, public process | Mostly priced in. Watch-list only |
| Patents | USPTO PatentsView | Needs a (free) API key | Skipped for now |
| Big private funding rounds | No free structured source | – | Skipped. Effects on *public* stocks are indirect anyway |

**Lesson:** the hard part of alternative data isn't finding it. It's knowing *when it became public* and whether it's already in the price.

## FDA: new drugs approved since 1 Sep 2026 (new molecular entities, "Type 1")

| Approved | Sponsor | Drug | Public ticker | R10 | Since approval | SPY same period |
|---|---|---|---|---|---|---|
| 2026-12-03 | Deciphera (owned by Ono Pharma, Japan) | Velexbru (tirabrutinib) | – | – | – | – |
| 2026-11-24 | Cogent Biosciences | Ekitna (bezuclastinib), priority review | COGT | pass | −6.8% | +0.3% |
| 2026-11-23 | Genentech (Roche) | Wilserdly (giredestrant) | Roche trades OTC | – | – | – |
| 2026-11-18 | Regeneron | Livsayis (cemdisiran) | REGN | **fail** (0.91M shares/day) | +10.8% | −1.1% |
| 2026-11-18 | Sanofi | Infilbray (venglustat) | SNY | pass | +13.0% | −1.1% |
| 2026-11-17 | Nuvalent | Nelkarmi (neladalkib) | NUVL | no Yahoo prices since 2026-07-14 (acquired?) | – | – |
| 2026-11-13 | Alexion (AstraZeneca) | Klygefa (gefurulimab) | AZN | pass | +2.1% | −4.3% |
| 2026-11-09 | Bayer | Sunharbo (asundexian) | OTC | – | – | – |
| 2026-10-20 | GSK | Hibsago (bepirovirsen) | GSK | pass | +6.9% | −5.5% |
| 2026-09-25 | AbbVie | Juvmo (tavapadon) | ABBV | pass | +10.4% | −5.6% |
| 2026-09-25 | Mirum | Atebrioz (zilurgisertib) | MIRM | **fail** (0.65M) | +20.7% | −5.6% |
| 2026-09-23 | Eli Lilly | Onswik (insulin efsitora) | LLY | pass | +21.9% | −6.3% |
| 2026-09-11 | Scholar Rock | Isembyld (apitegromab) | SRRK | pass | −7.0% | −4.2% |
| 2026-09-11 | Telix | Pixclara | TLX | **fail** (0.25M) | −27.4% | −4.2% |
| 2026-09-03 | Ionis | Zanvastro (zilganersen) | IONS | pass | −52.7% | −5.1% |

*Also approved, private or non-US sponsors: ML Bio Solutions, Mandos, EMD Serono, AiCuris, Elevar, Rare Thyroid Therapeutics.*

**Reading this table honestly:** returns after approval range from −53% to +22%. An approval is almost always expected in advance, because the decision date is public. So by approval day most of the good news is already in the price, and what follows depends on the launch, the competition and the market. It's also a hand-picked, recent list, so **this is not a backtest.** A Phase 2 test would need every approval since about 2015, matched to tickers, including companies that have since been bought or delisted.

## Upcoming FDA decision dates (company-announced; trackers sometimes disagree)

| Date | Company | Drug / use | R10 | Next earnings |
|---|---|---|---|---|
| 22 Dec 2026 *(one tracker says 28 Jan 2027)* | Mineralys (MLYS) | lorundrostat, hypertension | pass | 11 Feb |
| 23 Dec 2026 | Gilead (GILD) / Arcellx | anito-cel, multiple myeloma | pass (GILD) | 9 Feb |
| 27 Dec 2026 | Praxis (PRAX) | relutrigine, rare epilepsies | **fail** (0.64M) | 18 Feb |
| 27 Dec 2026 | Viatris (VTRS) | MR-107A-02, acute pain | pass | 25 Feb |
| 21 Jan 2027 | Dyne (DYN) | z-rostudirsen | pass | 1 Mar |
| 29 Jan 2027 | Praxis (PRAX) | ulixacaltamide, essential tremor | **fail** | 18 Feb |
| by 28 Feb 2027 | Vertex (VRTX) | delayed after a major amendment | pass | 11 Feb |
| 3 Mar 2027 *(moved from 3 Dec)* | Exelixis (EXEL) | zanzalintinib | pass | 9 Feb |

Sources: [BioPharmaWatch Dec 2026 calendar](https://www.biopharmawatch.com/blog/fda-calendar-december-2026), [BioPharmaWatch 2027](https://www.biopharmawatch.com/blog/pdufa-dates-2027), [BioCentury: January calendar](https://www.biocentury.com/article/657981/at-least-six-pdufa-dates-on-fda-s-january-calendar), [RTTNews FDA calendar](https://www.rttnews.com/CorpInfo/FDACalendar.aspx?PageNum=4). The FDA doesn't publish these dates; companies do. Confirm each with the company's own press release before acting.

**Other dated events:** J.P. Morgan Healthcare Conference, **11–14 Jan 2027**, San Francisco ([Foley Hoag](https://foleyhoag.com/healthcare-week-2026/), [BioPharma Dive](https://www.biopharmadive.com/news/top-biotech-pharma-medical-conferences-2027/832075/)). Biotech deal and guidance news clusters around it.

## Policy: significant final rules and executive orders (last ~45 days)

| Published | What | Who it touches | Note |
|---|---|---|---|
| 2026-12-02 | [DEA: special registrations for telemedicine](https://www.federalregister.gov/documents/2026/12/02/2026-24421/special-registrations-for-telemedicine-and-limited-state-telemedicine-registrations) | Telehealth prescribers of controlled substances | Direction for individual stocks unclear |
| 2026-11-23 | [Labor: employee vs independent-contractor status](https://www.federalregister.gov/documents/2026/11/23/2026-23777/employee-or-independent-contractor-status-under-the-fair-labor-standards-act-family-and-medical) | Gig-economy platforms | Proposed months ago, so likely priced in |
| 2026-11-02 | [Labor: pharmacy-benefit-manager fee disclosure](https://www.federalregister.gov/documents/2026/11/02/2026-22306/improving-transparency-into-pharmacy-benefit-manager-fee-disclosure) | PBM owners (CVS, Cigna, UnitedHealth) | Margin pressure over years, not weeks |
| 2026-11-30 | [NHTSA SAFE Vehicles Rule III (correction)](https://www.federalregister.gov/documents/2026/11/30/2026-24227/the-safer-affordable-fuel-efficient-safe-vehicles-rule-iii-for-model-years-2022-to-2031-passenger) | Automakers | Correction only |
| 2026-10-28 | [Executive order: decreasing housing costs](https://www.federalregister.gov/documents/2026/10/28/2026-22051/decreasing-housing-costs-for-the-american-people) | Homebuilders, building materials | Orders set direction; effects depend on follow-up rules |

## Ideas from innovation signals

### I1 · "First approval" innovation basket (Phase 2 candidate)
- **Source:** openFDA new-molecular-entity approvals (table above)
- **Source date:** each approval date · **Found on:** 2026-12-09 · **Category:** innovation
- **Thesis:** When a company gets a genuinely new drug approved (Type 1), the market may under-estimate how fast sales ramp up, especially for smaller companies analysts follow less. Rule: buy the sponsor's stock at the open the day after approval, if it passes R10, R11 and the regime filter; hold up to 4 weeks with the normal stops.
- **Confidence: 2/5.** The story is plausible, but approvals are expected in advance, and the recent examples are all over the place (−53% to +22%).
- **What would prove it wrong:** in Phase 2, approval-day+1 entries since 2015 show no average return above SPY (or above the biotech ETF XBI) over 20 trading days after costs, on the later test period.
- **Known problems:** matching sponsor names to tickers is messy (subsidiaries, foreign parents, acquired companies), and Yahoo lacks prices for delisted companies. Both bias the test, so we'll measure and report how many events we lose.

### I2 · Holding through binary FDA decisions: rejected for our rules
- **Source:** decision-date calendar above
- **Category:** innovation · **Confidence: 1/5** *for us*
- **Why we pass:** a decision can move a small biotech 30–70% overnight in either direction. A −8% stop can't protect against a gap (Note A in [rules.md](../journal/rules.md)): one bad night could cost $40–70 of the $150 total-stop budget. The only version compatible with your rules is I1: enter *after* the decision.
- **What would change my mind:** none needed. This is a risk-rule conflict, not a forecast.

### I3 · Policy rules as trade triggers: watch-list only
- **Confidence: 1/5.** Final rules are announced months ahead as proposals, so markets price them gradually. No systematic strategy proposed. Policy items will be noted in the checklist's "what could break the thesis" field when relevant.
