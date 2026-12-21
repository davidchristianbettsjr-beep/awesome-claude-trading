# Rules review (H5): which rules stop a strategy from beating SPY?

Asked for by me on 2026-12-19 ("Review the rules (H5)"), after improvement round 2. Backlog item: [H5](improvement-backlog.md).

**This is a review, not a rule change.** Nothing in [journal/rules.md](../journal/rules.md) changes until I decide. Any change is then written as a dated row in the change log on a flat evening (R16). The S5 practice paper run keeps the rules it started with.

**Decided 2026-12-20: D1 (b), D2 (b) and D3 (b) adopted.** See [§5](#5-decision-2026-12-20) for the exact wording and when it goes into rules.md.

*Educational, not financial advice.*

## Short answer

- About 65 looks at the data have produced no strategy that beats SPY after costs (S1–S6, rounds 1–2).
- **Three rules do most of the blocking:**
  - R12's 4-week cap on holding time;
  - R10's liquidity test counted in *shares*;
  - R1/R2's 5 slots of $100, which make results noisy and evidence slow.
- **The benchmark should stay.** "Beat SPY after costs, per trade and on Sharpe" is the honest bar. If nothing beats SPY, then holding SPY is the thing to beat. Lowering the bar would only let weaker strategies through.
- **The safety rules aren't what blocks:** R3, R6, R7, R9, R11, R13, R14 and R17–R20. Keep them.

## 1. What each rule did in the tests

| Rule | What it does | What the tests showed | Blocking? |
|---|---|---|---|
| **R12** hold 2 days to 4 weeks | Every trade ends by day 20 | Leaves only short-term effects, the weakest after costs in large stocks. Effects with the best evidence play out over 1–12 months (§2e). E5 (52-week highs) was parked because of it; S2, S3 and S6 were squeezed into 4 weeks | **Yes, the most** |
| **R10** price > $5, volume > 1M shares | Liquidity filter | Counted in shares, not dollars. Today 172 stocks that trade more than $50M a day fail it because their shares are expensive, while 21 cheap stocks trading under $10M a day pass (§2c). It also let through only 10–22% of insider clusters | **Yes** |
| **R1/R2** $100 × 5 slots | Size and diversification | 5 positions make results noisy (one stock trade swings about ±$9 per $100) and slow to judge (§2b) | **Yes, for evidence** |
| R3 −8% stop | Limits each loss | Stops ended 41% of S6's test trades (233 of 569), as Note C predicted for single stocks. It is a safety rule; a test can show its cost for longer holds | No (keep) |
| R4/R5 target ≥ +16%, gain ≥ 2× loss | Reward-to-risk | R4 allows any target *at least* +16%, so a longer-hold strategy can set a higher one. No change needed | No |
| R6/R7 daily −$20, total −$150 | Loss limits | R7 fired once in S6's test (drawdown −$223). They work as intended | No (keep) |
| R8 3 losses in a row | Review | Normal even for good strategies (Note B: 91% chance within 30 trades at a 50% win rate). Its pauses cost few signals: 37 in S5's test period, 77 in S6's | No (keep) |
| R9, R11, R13, R14 | Safety and order rules | R11 skipped only 5–7 S6 entries per period | No (keep) |
| G2 paper part (≥ 30 paper trades beating the benchmark) | Gate to live | Close to a coin flip for single stocks (§2d): it checks execution, not edge | Not blocking, but weak |

## 2. The numbers behind it

### 2a. Costs grow with how often you trade

At 10 bps per side, a $100 round trip costs $0.20. A sleeve that is always full pays:

| Average hold | Trades a year (5 slots) | Costs a year | As % of the $500 |
|---|---:|---:|---:|
| 5 days | 252 | $50 | 10.1% |
| 10 days | 126 | $25 | 5.0% |
| 20 days (R12's cap) | 63 | $13 | 2.5% |
| 3 months | 20 | $4 | 0.8% |
| 12 months | 5 | $1 | 0.2% |

In the tests: S5 made 102 trades a year (costs about 4% of the sleeve a year) and S6 made 84 (about 3.4%). SPY's long-run return is about 10% a year, so a short-hold strategy gives away a third of that before it starts.

### 2b. How long it takes to prove an edge

A useful rule: t ≈ (extra return ÷ its volatility, per year) × √years. That first ratio is called the information ratio (IR).

| Information ratio vs SPY | Years needed for t = 2 | for t = 3 |
|---|---:|---:|
| 0.25 | 64 | 144 |
| 0.5 | 16 | 36 |
| 0.75 | 7 | 16 |
| 1.0 | 4 | 9 |

Realistic edges for a small systematic trader are at the low end. So the long backtest on untouched data carries the evidence. A paper or live period can only catch big problems, such as bugs, bad data or fills unlike the backtest. More slots raise the IR a little (more independent bets), and longer histories add years.

### 2c. R10: shares vs dollars

Of 3,189 US-listed companies in the insider data with current prices (Yahoo, 20-day averages to 18 Dec 2026):

| | Count |
|---|---:|
| Pass R10 today (price > $5 and > 1M shares a day) | 909 |
| Would pass "price > $5 and > $20M a day" | 1,128 |
| Pass both | 797 |
| **Fail R10 but trade more than $50M a day** | **172** (e.g. MercadoLibre $841M, McKesson $782M, AutoZone $703M, United Rentals $663M a day) |
| **Pass R10 but trade less than $10M a day** | **21** (cheap stocks, e.g. at $5–7 a share) |

R10 exists for low costs and reliable fills, and those depend on dollars traded, not shares. S5's 21 ETFs pass either way.

### 2d. The 30-trade paper test is close to a coin flip

Chance that a strategy beats SPY over 30 paper trades, depending on its true edge per $100 trade:

| True edge per trade | −$0.50 | −$0.25 | $0 | +$0.25 | +$0.50 | +$1.00 |
|---|---:|---:|---:|---:|---:|---:|
| Single stocks (swing ±$8.80, like S6) | 38% | 44% | 50% | 56% | 62% | 73% |
| Short ETF trades (swing ±$2.20, like S5) | 11% | 27% | 50% | 73% | 89% | 99% |

A strategy with no edge passes the paper part about half the time. That's why G2 also needs the backtest. I already chose to keep G2 (Phase 1b, decision 5), and I'm not proposing to change it; this is what it can and can't show.

### 2e. Where the documented effects are

| Effect | Horizon in the research | Possible under R12 (4 weeks)? |
|---|---|---|
| Short-term reversal (Jegadeesh 1990) | 1 week to 1 month | Yes, but mostly gone in large stocks after costs |
| Post-earnings drift (Bernard & Thomas 1989) | about 60 trading days | Only the first third (S2 used 20 days) |
| Stock and industry momentum (Jegadeesh & Titman 1993; Moskowitz & Grinblatt 1999) | 3–12 months | No (S3 was squeezed into 4 weeks) |
| Trend following (Moskowitz, Ooi & Pedersen 2012; Faber 2007) | months | No |
| Insider purchases (Lakonishok & Lee 2001) | 6–12 months | Only the first month (S6) |

Published effects earn roughly half as much after publication (McLean & Pontiff 2016). Longer holds don't guarantee anything. They make the stronger, better-tested effects testable at all, at a quarter of the cost drag.

## 3. Decisions for me

**D1. Holding period (R12)**
- (a) Keep 2 trading days to 4 weeks for everything.
- **(b) Recommended:** up to **3 months (63 trading days)** for a strategy whose written spec defines its own exit. 4 weeks stays the default, and the 2-day minimum stays.
- (c) Up to 12 months (252 trading days), on the same condition.

Why (b):
- It opens the 1–3 month effects: earnings drift, 3-month momentum, monthly industry rotation, the first quarter of insider buying.
- It cuts costs from about 2.5–5% to about 0.8% of the sleeve a year.
- With 10 slots (D3), 30 paper trades take at most about 9 months.

Why not (c): a strategy that holds for a year makes about 10 trades a year even with 10 slots, so G2's 30 paper trades would take about 3 years.

Watch-outs for (b):
- Every position will sit through company news and earnings reports. R11 blocks only *entries* before earnings.
- The −8% stop (R3) will end many single-stock holds early. Keep R3 and let the tests show the cost.
- The project moves from swing trading toward position trading.

**D2. Liquidity (R10)**
- (a) Keep "price > $5 and 20-day average volume > 1M shares".
- **(b) Recommended:** "price > $5 and 20-day average **dollar** volume > **$20M** a day". It measures what R10 is for (§2c). $20M is a round number far above what a $100 order needs, and it keeps the 10 bps cost assumption realistic.

**D3. Sleeve shape (R1, R2, R19)**
- (a) Keep 5 positions of $100.
- **(b) Recommended, together with D1 (b):** **10 positions of $50.**
  - The most invested stays $500, and the planned risk is unchanged (10 × $4 = $40). R6 and R7 keep their dollar values.
  - R19's live ramp-up becomes $25 per trade for the first 2 weeks, then $50.
  - It doubles the trades for the same money, so evidence comes twice as fast, and spreading over 10 positions makes the results less noisy.
  - With 3-month holds the number of orders a year still falls compared with today. That matters because R18 means I approve every order.
- **Check first:** Robinhood must accept limit orders (R14) on fractional shares. If it doesn't, a $50 position in a stock above $50 is impossible, and today's $100 rule has the same problem above $100. This needs checking before Phase 5 either way.

**D4. Keep as they are (no decision needed unless I disagree):** the SPY benchmark and the verdict rules, G2, R3–R9, R11, R13–R18 and R20.

**Also to record on the same evening (documentation, not a rule change):** the SEC data access I approved for round 2. The contact address stays out of the repo.

## 4. If I adopt D1–D3

- **When:** on the first flat evening of the S5 practice run (it holds XLP until Monday's sell order fills), as dated rows in the change log.
- **The S5 run is unaffected:** its spec already exits by day 20, and its ETFs pass both liquidity tests. It finishes under the rules it started with.
- **Code:** the simulator gets the new limits as settings (hold cap, dollar-volume test, slots and size). The old settings stay, so earlier backtests still reproduce exactly.
- **Round 3** could then test one of these, each written down before any data and each needing untouched data:
  - S6b: insider buying by opportunistic insiders only (H7), held up to 3 months, on the untouched 2006–2012 SEC files;
  - S3b: monthly industry or sector rotation, held up to 3 months, on ETFs never used for momentum;
  - S2b: earnings drift held for about 60 days, needing earnings data not used for S2.

## 5. Decision (2026-12-20)

My answer: *"Adopt recommended rules"*. That means D1 (b), D2 (b) and D3 (b). D4 stands as written, and the SEC data use gets recorded.

**When it goes into rules.md:**
- R16 forbids rule changes during an open trade, and the S5 practice run still holds XLP (P-0001). Its bounce-exit sell order is for the open of Mon 21 Dec.
- So rules.md changes on the **first evening the S5 sleeve holds no position at the close**, probably Mon 21 Dec. Until then rules.md stays at v1.
- An entry order created that evening for the next session doesn't delay the change, because the practice run follows v1 to the end anyway.

**The S5 practice run finishes under v1** (5 slots of $100, R10 in shares, the 20-day cap), so its results stay comparable from start to end.

### Exact changes to rules.md (v2)

| Item | v1 (now) | v2 |
|---|---|---|
| Status line | **Status: FINAL v1 (2026-12-09).** … | **Status: v2 (flat-evening date).** v1 (2026-12-09) with R1, R2, R10, R12 and R19 changed by the rules review, which I adopted on 2026-12-20: see "Decisions (2026-12-20, rules review)". Change rules only through the change log at the bottom, and never while a trade is open (R16). |
| R1 Position size | $100 per trade, fractional shares allowed · *Live: $50 for the first 2 weeks (R19)* | $50 per trade, fractional shares allowed · *Live: $25 for the first 2 weeks (R19)* |
| R2 Max open positions | 5, so at most $500 deployed · *Planned risk is 5 × $8 = $40* | 10, so at most $500 deployed · *Planned risk is 10 × $4 = $40* |
| R3 Stop-loss | −8% from entry ($8 on $100) | −8% from entry ($4 on $50) |
| R10 Liquidity filter | price > $5 and 20-day average volume > 1M shares/day | price > $5 and 20-day average dollar volume > $20M a day · *Dollar volume = each day's actual close (not adjusted for later dividends) × shares traded* |
| R12 Holding period | 2 trading days to 4 weeks (20 trading days); time exit at the close of day 20 | 2 trading days to 4 weeks (20 trading days); time exit at the close of day 20. A strategy whose written spec defines its own exit may hold longer, up to 3 months (63 trading days): its spec sets the time exit, at the close of day 63 at the latest |
| R19 Live ramp-up | $50 per trade for the first 2 weeks; $100 only if live results match paper | $25 per trade for the first 2 weeks; $50 only if live results match paper |

### Also on that evening

1. A new section in rules.md, "Decisions (2026-12-20, rules review)":
   - D1–D3 as above, with a link to this review.
   - Q3's paper sleeve becomes 10 slots of $50 (still $500 per strategy).
   - R6 and R7 keep their dollar values: −$20 a day, −$150 in total.
   - G1 and G2 are unchanged. As Q3 already says, paper trading continues past 8 weeks until there are 30 paper trades. With 3-month holds that can take up to about 9 months.
   - Before Phase 5: check that Robinhood accepts limit orders (R14) on fractional shares.
   - The Step 0 notes keep their v1 dollar figures (they were written for $100 trades); their percentages still apply.
2. A line in the practice-run section: the S5 run finishes under v1.
3. Under "Data-use consents", the SEC insider data use I approved on 2026-12-18 for round 2:
   - SEC asks for a contact address in each download request.
   - I chose the address; it is not my account email.
   - It is read at run time from the `SEC_CONTACT` environment variable or from `~/.sec_contact`, outside the repo, and is never written to the repo.
4. Change-log rows, each with "Any open trades? none":

   | Rule | Old | New | Reason |
   |---|---|---|---|
   | R12 | 2 trading days to 4 weeks for every strategy | Same default; up to 3 months (63 trading days) when the strategy's written spec defines its own exit | Rules review D1 (b), my decision 2026-12-20: the 4-week cap left only short-term effects, the weakest after costs |
   | R10 | price > $5 and 20-day average volume > 1M shares | price > $5 and 20-day average dollar volume > $20M a day | Rules review D2 (b), my decision 2026-12-20: costs and fills depend on dollars traded, not shares |
   | R1, R2, R3 note, R19 | 5 × $100; live ramp-up $50, then $100 | 10 × $50 (same $500 maximum, same $40 planned risk); live ramp-up $25, then $50 | Rules review D3 (b), my decision 2026-12-20: twice the trades for the same money, less noisy results |
   | data use | SEC data not used (Phase 1b decision 3) | SEC insider data used for personal research; the contact address stays outside the repo | Round 2, approved 2026-12-18 |

5. A row in the backtest conventions' change list: backtests run from then on use v2 (10 slots of $50, R10 in dollars, up to 63 days when the spec defines its own exit). Earlier results stay as they were, under v1.
6. H5 is marked done in the backlog, and PLAN.md is updated.

### Code

Nothing changes during the practice run:
- The simulator already takes the position size, the number of slots and the holding cap as settings.
- A round 3 test can hand the simulator its own dollar-volume test for R10 without any edit to it.
- v1 stays the default, so every earlier backtest and the paper run reproduce exactly.

### What this does not change

The SPY benchmark and verdict rules, G1, G2, the −8% stop (R3), R4–R9, R11, R13–R18 and R20.
