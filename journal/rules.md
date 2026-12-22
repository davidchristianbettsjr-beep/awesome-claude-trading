# My trading rules

**Status: v2 (2026-12-21).** v1 (2026-12-09) with R1, R2, R10, R12 and R19 changed by the [rules review](../research/2026-12-19-rules-review.md), which I adopted on 2026-12-20: see ["Decisions (2026-12-20, rules review)"](#decisions-2026-12-20-rules-review). Change rules only through the [change log](#rule-change-log) at the bottom, and never while a trade is open (R16).

These rules apply in **every** phase: backtest, paper and live. The backtester and the paper trader will enforce them in code, not just in prompts ("hard limits in code, not in prompts", see [claude/guardrails.md](../claude/guardrails.md)). Every rule has an ID so the journal and weekly reports can say exactly which rule was broken.

## Trading rules

| ID | Rule | Value | Notes |
|---|---|---|---|
| R1 | Position size | $50 per trade, fractional shares allowed | Live: $25 for the first 2 weeks (R19) |
| R2 | Max open positions | 10, so at most $500 deployed | $500 is capital *deployed*. Planned risk is 10 × $4 = $40 |
| R3 | Stop-loss on every trade | −8% from entry ($4 on $50) | A gap can jump past the stop: see Note A |
| R4 | Profit target | at least +16% (2× the stop), unless the strategy defines its own exit | See Note C |
| R5 | Reward-to-risk filter | potential gain ≥ 2× potential loss | |
| R6 | Daily loss limit | −$20 → no new trades that day | Counted as realised P/L today + change in open P/L today, at the close (Q2) |
| R7 | Total stop | −$150 → pause everything and review | Counted as net P/L since the start, including open trades at the close (Q2) |
| R8 | Losing streak | 3 losses in a row → pause for a full review | See Note B |
| R9 | No averaging down | never add money to a losing position | |
| R10 | Liquidity filter | price > $5 and 20-day average dollar volume > $20M a day | Dollar volume = each day's actual close (not adjusted for later dividends) × shares traded |
| R11 | Earnings blackout | no new position within 2 trading days before an earnings report, unless the strategy is about earnings | |
| R12 | Holding period | 2 trading days to 4 weeks (20 trading days); time exit at the close of day 20. A strategy whose written spec defines its own exit may hold longer, up to 3 months (63 trading days): its spec sets the time exit, at the close of day 63 at the latest | |
| R13 | Pattern-day-trader check | check before any strategy that can buy and sell on the same day | A stop hit on the entry day also counts as a day trade. Planning assumption: cash account (Q7) |
| R14 | Order type (live) | limit orders only, no market orders | |
| R15 | Pre-trade checklist | filled in before every trade, paper and live | [Template below](#pre-trade-checklist-r15) |
| R16 | Rule changes | dated, with a reason, in the change log; never during an open trade | |
| R17 | Live trading gate | only after my written approval; only through Robinhood's official agentic trading connection, in a separate account holding money I set aside; never unofficial or reverse-engineered APIs | |
| R18 | Live order approval | show me the checklist and get my approval before every order | |
| R19 | Live ramp-up | $25 per trade for the first 2 weeks; $50 only if live results match paper | |
| R20 | Secrets | no passwords or API keys in the repo, ever; environment variables only | |

### Phase gates

| ID | Gate |
|---|---|
| G1 | Paper-trade the top 2 strategies forward on live prices for 4–8 weeks |
| G2 | Pick a strategy only if it beat the benchmark in **both** the backtest and paper trading, over at least 30 trades, with a drawdown I can live with. If none qualifies, say so and propose changes |

## What these rules imply (Step 0 analysis, 2026-12-09)

**Note A: a stop limits the loss only if the price trades through it smoothly.** A stop order turns into a market order once triggered. If a stock closes at $100 and opens the next morning at $80 on bad news, the stop fills near $80: a $20 loss on a $100 position, not $8. So "$8 max loss" really means "$8 typical max loss". The simulator will model this: if a bar opens below the stop, the fill is the open.

**Note B: three losses in a row is normal, even for a good strategy.** I simulated 100,000 sequences of 30 trades:

| True win rate | Chance of at least one 3-loss streak in 30 trades |
|---|---|
| 35% | 99% |
| 40% | 98% |
| 50% | 91% |

R8 will almost certainly fire during paper trading. That is fine if the "full review" is a short, defined checklist (Q4), not an open-ended stop.

**Note C: +16% in 4 weeks is a big move for most liquid stocks.** I simulated random price paths with no edge, a −8% stop, a +16% target and a 20-day time exit:

| Kind of stock | Hits target | Hits stop | Ends on time exit |
|---|---|---|---|
| SPY-like ETF (16% yearly vol) | 0.1% | 5.0% | 94.9% |
| Typical large-cap (30% vol) | 5.7% | 28.0% | 66.3% |
| Volatile stock (55% vol) | 24.3% | 52.6% | 23.1% |

What this means:

1. For ETFs and large-caps, the time exit (R12) decides most trades. The 2:1 payoff exists on paper, but it isn't the payoff you actually get.
2. Fixed percentages quietly push the strategies toward volatile stocks, where the stop is hit about half the time.

One option is to set the stop and target by each stock's typical daily move (ATR), for example a 2×ATR stop and a 4×ATR target, never wider than −8% (Q5).

**Note D: breakeven win rate.** With a true 2:1 payoff you need to win more than 33% of trades, or about 35% after roughly 0.4% round-trip costs. Because of Note C the realised average win and average loss will differ from +16% and −8%, so we'll measure them rather than assume them.

**Note E: 30 trades is little evidence, and hard to reach in 8 weeks.** (Settled by Q3 below.)

- *Hard to reach:* with 5 slots and an average hold of about 10 trading days, you can open about 0.5 trades a day. Eight weeks of paper trading gives about 20 trades in total, shared by 2 strategies, so about 10 each.
- *Little evidence:* even at 30 trades, a measured 40% win rate has a 95% range of roughly 22%–58%, which is too wide to tell apart from the 33% breakeven.

## Decisions (2026-12-09)

These were open questions in draft v0. I adopted Claude's suggestions.

- **Q1. Values:** the numbers in the table are final.
- **Q2. Counting losses:**
  - R6 (daily) = realised P/L today + today's change in open P/L, measured at the close. If it is ≤ −$20, no new entries the next session.
  - R7 (total) = net P/L since the start, including open trades at the close. If it is ≤ −$150, pause everything.
- **Q3. Paper trading:** each of the 2 strategies gets its own fake $500 sleeve (5 slots each), judged as if it were my only strategy. "30 trades" means 30 *paper* trades per strategy. If 8 weeks isn't enough, paper trading continues rather than the bar being lowered.
- **Q4. "Full review" (R7, R8):** a written `### REVIEW <date>` entry in `lessons.md` answering four questions:
  1. Were all rules followed?
  2. Did each trade match the strategy's written rules?
  3. Is the market condition the one the strategy was built for?
  4. Is the losing streak or drawdown within what the backtest said to expect?

  If all four answers are yes, resume. If any answer is no, fix it first, and log any rule change.
- **Q5. Exits:** Phase 2 tests both the fixed −8%/+16% exits and volatility-scaled exits (2×ATR stop, 4×ATR target, stop never wider than −8%), reported as 2 variants.
- **Q6. Benchmark:** report both. (a) *Matched SPY trades*: $100 of SPY bought and sold on the same dates as each strategy trade. (b) *$500 SPY buy and hold* over the whole period.
- **Q7. Account type:** plan for a **cash account**. No margin, no shorting, no pattern-day-trader limit, but sale proceeds can be reused only after they settle (T+1). Confirm the actual account type, and check the current FINRA pattern-day-trader rule, before Phase 5.

### Data-use consents

- **2026-12-09: Senate eFD statement accepted by me for personal research.** My words: *"I accept the Senate eFD statement for personal research."* The statement (5 U.S.C. app. § 105(c)) makes it unlawful to obtain or use financial disclosure reports for any unlawful purpose, any commercial purpose other than news media, credit ratings, or soliciting money. Penalty: up to $10,000. The scraper (`code/project/senate.py`) accepts it on my behalf for this project only.
- **2026-12-18: SEC insider data used for personal research (round 2).** My choice *"Insider buying"* for improvement round 2 replaced Phase 1b decision 3.
  - SEC asks for a contact address in each download request.
  - I chose the address; it is not my account email.
  - It is read at run time from the `SEC_CONTACT` environment variable or from `~/.sec_contact`, outside the repo, and is never written to the repo.

## Decisions (2026-12-16, after Phase 1b)

My answers to the five Phase 1b questions:

1. **R5 means the target vs the stop at entry.** "Potential gain ≥ 2× potential loss" compares the trade's target with its stop when the trade is opened. It is not about the average realised win vs loss.
2. **Timing strategies** (S5) are judged against an unconditional SPY trade of the same length, plus the usual Sharpe test (conventions §6.6).
3. **S6 (insider buying) skipped.** No contact email is sent to the SEC. *(Replaced on 2026-12-18 by my choice for round 2: see Data-use consents.)*
4. **Tauric API key: later.** TradingAgents stays unused until I sign up.
5. **G2 kept as written.** A strategy must beat the benchmark in both the backtest and paper trading. An AI-agent method can't have an honest backtest, so it can't qualify; TradingAgents is a research helper only.

## Practice paper run: S5 (declared 2026-12-16, before its first signal was computed)

My choice after Phase 2b: *"Practice paper run"*.

- **What it is:** S5 V1 exactly as in [strategies/mine/S5-etf-pullback.md](../strategies/mine/S5-etf-pullback.md), on paper, in its own $500 sleeve with 5 slots (Q3).
  - The first signal evening is the close of **Tue 15 Dec 2026**, so the first possible fills are at the open of Wed 16 Dec.
  - The last evening that can produce a new entry is **Fri 12 Feb 2027**. Positions open then run to their normal exits.
- **It can never count toward G2.** S5 already failed the backtest half of G2 (it does not beat SPY after costs). However good or bad the paper results look, they don't make S5 eligible for live trading.
- **Purpose:** to practise and test the process before any strategy passes. That means the daily after-close run, the R15 checklist for every entry, the journal, post-mortems, reviews, weekly and monthly reports, and the dashboard.
- **Control:** $500 of SPY bought at the open of Wed 16 Dec 2026 and held, with the same 10 bps cost per side.
- **Rules:** R1–R16 apply exactly as in the backtest. The same code (`code/project/tradesim.py`) runs paper and backtest, through `code/project/paper.py`.
  - Fills are simulated at the official open, as in the backtest.
  - A day processed late (e.g. after a missed run) uses only data up to that evening's close, and the run log marks it as late.
- **R16 note:** S5 holds positions for about 4 days and is rarely flat, so "never change rules during an open trade" means any rule change waits for a flat evening or the end of the run.
- **Rules v2 (written 2026-12-21):** the S5 run finishes under v1, with 5 slots of $100, R10 in shares and the 20-day cap, so its results stay comparable from start to end.
- **No real money, no broker connection.** Phase 5 stays locked.

## Decisions (2026-12-20, rules review)

My answer to the [rules review](../research/2026-12-19-rules-review.md) (backlog H5): *"Adopt recommended rules"*. Written here on 2026-12-21, the first evening the S5 practice run held no position (R16).

- **D1 (b), R12:** a strategy whose written spec defines its own exit may hold up to 3 months (63 trading days). 4 weeks stays the default, and the 2-day minimum stays.
- **D2 (b), R10:** liquidity is measured in dollars: price > $5 and 20-day average dollar volume > $20M a day.
- **D3 (b), R1, R2, R19:** 10 positions of $50 instead of 5 of $100.
  - The most invested stays $500, and the planned risk stays $40 (10 × $4).
  - The live ramp-up becomes $25 per trade for the first 2 weeks, then $50.
- **Q3's paper sleeve** becomes 10 slots of $50 (still $500 per strategy).
- **R6 and R7 keep their dollar values:** −$20 a day, −$150 in total.
- **G1 and G2 are unchanged.** As Q3 already says, paper trading continues past 8 weeks until there are 30 paper trades. With 3-month holds that can take up to about 9 months.
- **Before Phase 5:** check that Robinhood accepts limit orders (R14) on fractional shares.
- **The Step 0 notes** keep their v1 dollar figures (they were written for $100 trades); their percentages still apply.
- **Not changed:** the SPY benchmark and verdict rules, G1, G2, the −8% stop (R3), R4–R9, R11, R13–R18 and R20.

## Pre-trade checklist (R15)

Copy this for every trade, paper and live. It gets saved with the trade.

```
Trade ID:              Date/time:              Mode: paper / live
Ticker:                Strategy:
Rule that triggered:   (quote the exact entry rule from strategies/mine/<strategy>.md)
Entry (limit price):   Stop:                   Target:                 Time-exit date:
Shares:                $ in:                   $ at risk (to stop):    Reward:risk:
Confidence (1-5):      Why:
What news or event could break the thesis:
Market condition:      up / down / sideways    (definition set in Phase 1)
Rule checks:  R2 slot free? | R5 >= 2:1? | R6 daily limit OK? | R7 total stop OK? | R8 not paused? |
              R9 not adding to a loser? | R10 liquid? | R11 no earnings within 2 days? | R13 PDT OK?
```

## Rule change log

| Date | Rule | Old | New | Reason | Any open trades? |
|---|---|---|---|---|---|
| 2026-12-09 | all | none | Draft v0 created from my brief | Step 0 setup | none |
| 2026-12-09 | all | Draft v0 | Final v1: values confirmed; Q2–Q7 settled as in Decisions | My review of Step 0 | none |
| 2026-12-09 | data use | Senate data not used | Senate eFD statement accepted for personal research | Include Senate trades in S1 | none |
| 2026-12-16 | R5 | "potential gain ≥ 2× potential loss" (open to two readings) | Clarified, value unchanged: the target vs the stop at entry | Phase 1b decision 1 | none |
| 2026-12-16 | Phase 3 | no paper trading | Practice paper run of S5 declared (above); it cannot count toward G2 | My choice after Phase 2b | none |
| 2026-12-21 | R12 | 2 trading days to 4 weeks for every strategy | Same default; up to 3 months (63 trading days) when the strategy's written spec defines its own exit | Rules review D1 (b), my decision 2026-12-20: the 4-week cap left only short-term effects, the weakest after costs | none |
| 2026-12-21 | R10 | price > $5 and 20-day average volume > 1M shares | price > $5 and 20-day average dollar volume > $20M a day | Rules review D2 (b), my decision 2026-12-20: costs and fills depend on dollars traded, not shares | none |
| 2026-12-21 | R1, R2, R3 note, R19 | 5 × $100; live ramp-up $50, then $100 | 10 × $50 (same $500 maximum, same $40 planned risk); live ramp-up $25, then $50 | Rules review D3 (b), my decision 2026-12-20: twice the trades for the same money, less noisy results | none |
| 2026-12-21 | data use | SEC data not used (Phase 1b decision 3) | SEC insider data used for personal research; the contact address stays outside the repo | Round 2, approved 2026-12-18 | none |
