<sub>[Research](README.md) · [Plan](../PLAN.md) · [Phase 2 summary](../backtests/phase2-summary.md) · [TradingAgents review](2026-12-10-tradingagents-review.md)</sub>

# Phase 1b summary: a second research round (2026-12-10)

**Why this round exists:** Phase 2 found that none of S1–S4 beats SPY after costs. You chose option (a): research new ideas before any paper trading, and use your TradingAgents fork along the way.

**What's different this time: no returns were looked at.**
- In Phase 1, the event study looked at returns, and the 15-day cut-off S1 used came from it. That partly contaminated S1's backtest.
- In Phase 1b, ideas were checked only for *workability*: how often they fire, whether the data exists, and whether your rules allow them.
- So the whole price history is still unseen for the Phase 2b backtests.

*Educational, not financial advice.*

## Files

| File | What's in it |
|---|---|
| [2026-12-10-tradingagents-review.md](2026-12-10-tradingagents-review.md) | What the TradingAgents fork is, the evidence behind it, why an AI analyst can't be backtested honestly, and how it fits your rules |
| [code/project/tradingagents/](../code/project/tradingagents/README.md) | A runner that builds your fork with sync off and keeps its files out of git, plus a draft `my-rules-check` skill for the R15 checklist |
| [code/project/phase1b_feasibility.py](../code/project/phase1b_feasibility.py) | Signal counts for the ETF pullback idea (counts only, no returns) |

## Every idea in one table

Confidence uses the scale in [research/README.md](README.md): 1 = story only, 2 = plausible with weak evidence, 3 = solid published evidence.

| ID | Idea | Evidence | Conf. | Fits your rules? | Data and survivorship | Next step |
|---|---|---|---|---|---|---|
| E1 | **ETF pullback in an uptrend.** Buy a liquid ETF that is above its 200-day average after a sharp 1–3 day dip (2-day RSI < 10). Sell when it bounces back above its 5-day average | Practitioner (Connors). The one independent out-of-sample test had 12 SPY and 24 XLK trades, mostly in 2007, before costs: "mixed" ([CXO Advisory](https://www.cxoadvisory.com/technical-trading/out-of-sample-tests-of-bullish-regime-2-day-rsi-signals)) | 2 | Mostly. ETFs are exempt from R11; holds are typically 2–10 days. **Two questions for you** (R5, and the SPY test), below | Yahoo prices, ready. A fixed list of 21 long-lived ETFs: mild survivorship bias (ETFs that closed are missing) | **Phase 2b as S5** |
| E2 | **Insider purchase clusters.** Buy when several of a company's own officers or directors buy shares on the open market | Peer-reviewed. Purchases carry information; sales mostly don't (Lakonishok & Lee 2001). "Opportunistic" insider buys earned 82 bps a month in 1986–2007 ([Cohen, Malloy & Pomorski 2012](https://www.nber.org/papers/w16454)). **Disclosed within 2 business days**, which fixes S1's 45-day-delay problem | 2 | Mostly. **R10 conflict:** the effect is strongest in small companies, which R10 excludes | SEC Form 4 data (free) needs a contact email in the request header: **your approval**. Tauric has only 12 months. Delisted prices are needed to avoid survivorship bias | **Phase 2b as S6**, if you approve the data access |
| E3 | **AI second opinion (TradingAgents).** Let the agent review each signal | One 3-month, 3-stock test with no costs. AI news signals work next-day, in small stocks, and are fading as AI use spreads | 1 | Can't be backtested honestly (the model remembers the past), so it **can't pass G2** as written | Forward only | Use as a helper (U1, U2). If at all, a pre-registered forward experiment on S6 in Phase 3 (U4) |
| E4 | Short-term reversal, single stocks ([library page](../strategies/equities/short-term-reversal.md)) | Jegadeesh (1990), Lehmann (1990). Mostly gone in large stocks; costs are heavy | 1 | Holding period fits; costs don't | Needs delisted prices | Park. Revisit if Tauric data fixes survivorship |
| E5 | 52-week-high momentum ([library page](../strategies/equities/52-week-high.md)) | George & Hwang (2004) | 1 | **No.** The effect plays out over 6–12 months; R12 caps holds at 4 weeks | Survivorship | Park: doesn't fit R12 |
| E6 | Turn of the month in SPY ([library page](../strategies/equities/turn-of-the-month.md)) | Long history, weaker lately | – | Yes. But SPY on the same days *is* the trade, so its per-trade edge over SPY is exactly zero by construction. And about 12 trades a year means 30 paper trades takes 2½ years | Fine | **Drop.** It can't beat the benchmark we chose, even in principle |

**Lesson from E6 (worth remembering):** before testing an idea, check that it *can* beat your benchmark even in principle. E1 has a milder version of the same problem (question 2 below).

## E1 feasibility: counts only (2000–2026, 21 ETFs)

Signal = close above the 200-day average **and** 2-day RSI below 10 (the published rule). Counted on the first day of each run.

*Data note:* the first count silently missed one ETF (MDY) after a failed download. The script now refuses to run unless all 21 have data, and these are the complete numbers.

| | Count |
|---|---:|
| Signals passing R10, per year (median) | **157** (min 8, max 252) |
| Days with at least one signal | 1,665 |
| Days with more than 5 signals at once | 147 |
| Most signals on one day | 17 |
| Signals blocked by R10 | 458 of 4,312, mostly in 2000–2005, when many ETFs traded under 1M shares a day |

What this tells us:
- **Plenty of trades.** At roughly 50–120 trades a year after slots and holding time, 30 paper trades would take about 3–7 months.
- **Signals cluster.** On market-wide dips, many ETFs fire at once and 5 slots can't take them all. So the priority rule matters again: I'd propose the lowest RSI first.
- **R10's share-volume rule** blocked IEF, a Treasury ETF, every year from 2003 to 2014. In 2012 it was trading about $65M a day, but in fewer than 1M shares. This adds weight to the R10 question from Phase 2.
- A neighbour definition (close at its lowest of the last 5 days) fires about 2.5× as often. It's kept only as a robustness check.

## Proposed Phase 2b (for your approval)

**S5: ETF pullback in an uptrend.** Data ready. Outline only; the full spec comes after your answers:
- Universe: the 21 ETFs in the feasibility script, fixed now.
- Entry: next open, limit order, after a signal close.
- Exits: the bounce exit (close above its 5-day average, from day 2), the −8% stop, the +16% target, and the day-20 time exit.
- Build 2000–2013, test 2014–2026.
- Robustness: RSI < 5 and < 15; the 5-day-low definition.

**S6: insider purchase clusters.** Only if you approve the data access (question 3). Outline:
- Signal: 2 or more insiders buy on the open market within 30 days.
- Entry: after the filing date, not the trade date.
- R10 applies.

**TradingAgents:** U1 (devil's advocate on the S5/S6 specs) and U3 (a coverage check of Tauric's data) need a key (question 4).

## Decisions for you

1. **R5 and E1.**
   - E1 meets R5 *as written*: the +16% target is still 2× the −8% stop.
   - But its real wins will be small and frequent: a bounce exit after a few days, maybe +1–3%.
   - If you meant R5 as "my average win must be at least twice my average loss", E1 breaks its spirit. Which did you mean?
2. **How to judge a timing strategy against SPY.**
   - Your verdict rule §6(a) compares each trade with SPY held over the same days. That's fair for *picking* stocks or sectors.
   - For *timing* (buying dips), it mostly cancels the edge out, because SPY dips and bounces on the same days.
   - My suggestion for S5 only: compare with a $100 SPY trade of the same length started on *every* day (an "unconditional" SPY trade), and keep §6(b), the Sharpe test, unchanged.
   - Either way, it must be decided and written into the conventions' change list **before** any S5 return is computed.
3. **SEC data for S6.**
   - The SEC requires automated requests to carry a contact email in the request header.
   - I haven't sent yours. I will only with your OK, and it can be any address you choose, even a dedicated one.
   - Without it, S6 waits.
4. **A Tauric key for TradingAgents.**
   - Sign up at tauric.ai, which shows the pricing; it isn't published.
   - Then I'll open the secure form to store the key as an environment secret: never in the repo (R20), and never visible to me.
   - One key covers both the AI model and the data.
5. **G2 and AI agents.**
   - Keep G2 as written, so the agent stays a helper and can never be "the strategy" (my recommendation).
   - Or add a dated rule allowing an agent-based method to qualify on forward results alone, with a higher bar (e.g. 60 paper trades).

Phase 2's rule observations (R7 counting from the start, R8 with batch exits, R10 share volume) are still waiting for your first monthly review.

## Your decisions (2026-12-16)

R5 = target vs stop at entry · timing strategies judged against an unconditional same-length SPY trade · S6 skipped · Tauric key later · G2 kept. Recorded in [journal/rules.md](../journal/rules.md). **S5 goes to Phase 2b:** [spec](../strategies/mine/S5-etf-pullback.md).

## Looks at the data in this round

- **Zero looks at returns.**
- Signal counts for two E1 definitions; the published one (RSI < 10) was chosen as primary because it's published, not because of any result.
- Literature and documentation checks for everything else.
