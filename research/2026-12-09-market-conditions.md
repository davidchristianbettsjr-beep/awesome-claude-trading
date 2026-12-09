# Market conditions: 2026-12-09

*Data: Yahoo Finance daily closes through 2026-12-08. Code: [`code/project/market_regime.py`](../code/project/market_regime.py). Educational, not financial advice.*

## The definition (used in every phase from now on)

| Label | Rule (SPY, daily close) |
|---|---|
| **up** | price above its 200-day average **and** 50-day average above 200-day average |
| **down** | price below its 200-day average **and** 50-day average below 200-day average |
| **sideways** | anything else: the two signals disagree (the market is turning or chopping) |

**Confirmation:** the label changes only after the new reading has held for **5 trading days in a row**. Only past data is used, so the label on day *t* is known at the close of day *t*.

**Why the confirmation?** Without it, SPY crosses its 200-day average back and forth and the label flips about 7 times a year, with typical spells of 4–6 days. That's noise, not regimes. I tried 3 versions and judged them **only on how often they flip, never on returns**, so the choice can't be tuned to make a strategy look good:

| Variant | Switches per year | Median spell (up / down / sideways) | Verdict |
|---|---|---|---|
| v1 raw rule | 7.4 | 5.5 / 6 / 4 days | too jumpy |
| v2 ±2% band around the 200-day average | 9.9 | 6 / 4 / 3 days | worse: a band has two edges to cross |
| **v3 5-day confirmation** | **2.5** | **202 / 34 / 18.5 days** | **adopted** |

The trade-off: a new regime is recognised up to 5 days late.

## Today

| Reading | Value | Meaning |
|---|---|---|
| **Label** | **SIDEWAYS** since 2026-11-25 | Mixed signals |
| SPY vs 200-day average | −1.2% (724.36 vs 732.84) | Price just below the long-term trend… |
| 50-day vs 200-day average | +2.6% | …but the medium-term average is still above it |
| SPY from 52-week high | −7.0% | A pullback, not yet a 10% "correction" |
| SPY returns | 1m −1.5% · 3m −4.8% · 12m +6.8% | |
| VIX | 21.8 (1-year median 17.4; 5-year 90th percentile 26.9) | Elevated fear, not panic |
| Nasdaq-100 (QQQ) | −5.1% vs 200-day avg, 3m −9.2%, sideways | Tech is weakest |
| Small caps (IWM) | −3.1% vs 200-day avg, 3m −6.7%, **down** | |
| Equal-weight vs cap-weight S&P (RSP/SPY), 3m | +6.9% | The *average* stock is doing better than the giants: the damage is concentrated in mega-cap tech |

### Sectors (sorted by 3-month return)

| ETF | Sector | 1m | 3m | 12m | vs 200d avg | Label |
|---|---|---|---|---|---|---|
| XLV | Health care | +0.2% | **+11.5%** | +22.8% | +14.6% | up |
| XLP | Consumer staples | +2.1% | **+11.5%** | +20.4% | +8.8% | up |
| XLY | Consumer discretionary | −0.3% | +4.4% | −1.3% | +1.8% | up |
| XLU | Utilities | +1.4% | +2.6% | +3.8% | −0.4% | down |
| XLRE | Real estate | +0.2% | +2.4% | +11.3% | +2.2% | sideways |
| XLC | Communication | +6.7% | +1.2% | −3.4% | +0.5% | sideways |
| XLB | Materials | −1.6% | 0.0% | +18.1% | +0.5% | up |
| XLF | Financials | −1.4% | −0.9% | +6.7% | +4.4% | up |
| XLI | Industrials | +2.5% | −2.7% | +9.1% | −3.2% | down |
| XLE | Energy | +1.7% | −3.5% | +40.3% | +4.9% | up |
| XLK | Technology | −3.2% | **−15.0%** | +9.4% | −7.3% | sideways |

8 of 11 sectors are still above their 200-day average. This looks like a **rotation out of tech into defensive sectors**, not a broad collapse.

### What's behind it (news)

- **AI and tech sell-off since late October.** On 5 Nov, tech had its biggest sell-off since Covid, on fears the AI data-centre boom is ending early ([Fortune, 2026-11-05](https://fortune.com/2026/11/05/tech-stocks-are-suffering-the-biggest-selloff-since-covid-as-investors-see-premature-end-to-ai-datacenter-boom/)). On 4 Dec, tech slid again on doubts about OpenAI's revenue, together with Nvidia news ([Dow Jones via Morningstar, 2026-12-04](https://www.morningstar.com/news/dow-jones/202612047932/tech-slides-on-openai-revenue-doubts-tech-roundup)). One report put the value erased at a record $2.3 trillion ([Bloomberg Government](https://news.bgov.com/insurance/chip-stocks-sink-as-traders-rotate-into-old-economy-stocks)).
- **Fed decision today (9 Dec, 2pm ET)**, with new projections. Next meetings: 26–27 Jan and 16–17 Mar 2027 ([Federal Reserve calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm)). Fed days move the whole market, which is one more reason to avoid entries right before them.

## What history says about each label (SPY, 1993–2026)

| Label | % of days | Avg SPY return, next month | % of next months positive | SPY volatility (annualised) |
|---|---|---|---|---|
| up | 72.8% | +1.05% | 67.8% | 14.2% |
| sideways | 9.3% | +1.53% | 65.4% | 24.6% |
| down | 17.9% | +0.27% | 56.1% | 28.6% |

*Next-month returns start the day after the label, so the label was known first.*

How to read this:

1. **Volatility roughly doubles outside "up" markets** (14% → 25–29%). For our rules, that is the biggest practical effect: from Note C in [rules.md](../journal/rules.md), a fixed −8% stop gets hit far more often when volatility doubles. This is also why the volatility-scaled exits (Q5) matter.
2. **"Sideways" has the best average next month, but it's a small, noisy sample.** These spells are often the rebound right after a sell-off. It's not something to trade on by itself.
3. **"Down" months are weaker but still positive on average.** A regime filter mainly reduces pain (volatility, drawdowns), not necessarily total return. That matches the course's [trend-filter page](../strategies/multi-asset/trend-filter-asset-allocation.md).
4. Only ~27% of history is "down" or "sideways", so when we split backtests by regime in Phase 2, those buckets will hold few trades. Treat per-regime results as rough.

## Ideas from market conditions

### M1 · Market-regime filter as an overlay on every strategy
- **Source:** this analysis; the course's [trend-filter page](../strategies/multi-asset/trend-filter-asset-allocation.md) and Faber's 2007 10-month moving-average rule
- **Source date:** 2026-12-09 · **Found on:** 2026-12-09 · **Category:** market condition
- **Thesis:** Volatility doubles in down markets and average returns shrink. Skipping *new* long entries when the label is "down" should cut losses and stop-outs, at the cost of missing some rebounds.
- **Confidence: 3/5.** Good long-run evidence that trend filters reduce drawdowns, weak evidence that they raise returns.
- **What would prove it wrong:** in Phase 2, strategies with the filter show no lower drawdown, or a much lower net profit, than without it on the later test period.

### M2 · Defensive-sector leadership continues while tech is weak
- **Source:** sector table above; news links above
- **Source date:** 2026-12-08 close · **Found on:** 2026-12-09 · **Category:** market condition
- **Thesis:** Money is rotating out of AI and mega-cap tech into health care and staples (both +11.5% in 3 months, both labelled "up"). Sector momentum, from the course's [industry momentum page](../strategies/equities/industry-momentum.md), says recent sector winners tend to keep winning for a few months.
- **Confidence: 2/5.** Sector momentum has evidence, but rotations driven by one theme (AI) can reverse fast. Fed day is today.
- **What would prove it wrong:** XLK gets back above its 200-day average and XLV/XLP start lagging SPY for a month. Or SPY's label turns "up" again with tech leading.
- **Liquidity (R10):** XLV and XLP trade millions of shares a day at prices far above $5. ETFs have no earnings dates (R11 doesn't apply).

*Not an idea, just a note:* the opposite trade, "buy beaten-down tech for a bounce", is a falling-knife bet. It belongs in a mean-reversion strategy with its own tested rules, not in an ad-hoc pick.
