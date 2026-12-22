<sub>[My strategies](README.md)</sub>

# Backtest conventions (shared by S1–S5 and B)

**Written 2026-12-09, before any Phase 2 backtest was run.** These are the decisions every strategy spec refers to. Changing one after seeing results is a new variant: it goes in the change list at the bottom with the date.

*Educational, not financial advice.*

**Rules v2 from 2026-12-21** (see the change list): 10 slots of $50, R10 in dollars, and holds up to 63 days when a spec defines its own exit. The text below describes v1, which every earlier result uses.

## 1. Timing: no look-ahead

- Every signal is computed **after the close** of its signal day, from data that was public by then.
- For a filing or announcement, the signal day is the day it became public (filing date, approval date, report date). It is assumed public by that evening, never earlier.
- Orders go in that night. Entries fill at the **next trading day's open**.
- Day 1 of a trade is the entry day. The time exit (R12) is at the **close of day 20**.

## 2. Fills, costs and order types

| Item | Rule |
|---|---|
| Entry order (R14) | Buy limit at the signal-day close **+2%**. If the next open is at or below the limit, fill at the open. If it opens above the limit but trades down to it that day, fill at the limit. Otherwise no fill: the signal is skipped and counted as "gapped past limit". |
| Size (R1) | $100 per trade, fractional shares. |
| Costs | **10 bps (0.10%) per side**, charged on every fill: buys at price × 1.001, sells at price × 0.999. This stands in for spread plus slippage (the broker charges no commission). Every result is also re-run at **20 bps per side** as a stress test. |
| Stop (R3) | −8% from the entry fill, active from day 1. If a day opens at or below the stop, the exit fills at the open (a gap, Note A). Otherwise, if the day's low touches the stop, it fills at the stop. |
| Target (R4) | +16% from the entry fill, checked from day 2 (R12 minimum hold). If a day opens at or above the target, it fills at the open; otherwise, if the high touches it, at the target. |
| Stop and target on the same day | Assume the **stop** came first (the cautious choice: daily bars don't show the order). |
| Time exit (R12) | Close of day 20. |
| Strategy exits | Only where a spec defines one, from day 2. An exit decided at a close (e.g. S5's bounce) is a **sell limit at that close −2%** for the next open. It fills at the open if the open is at or above the limit, at the limit if the day's high reaches it, and otherwise not at all, so the position stays open with its stop, target and time exit. The earliest fill is day 2. *(Added 2026-12-16 for S5, before any S5 result.)* |
| Prices | Yahoo daily bars, split- and dividend-adjusted, so profits include dividends. |

**ATR exit variant (Q5).** ATR = the average of the last 14 daily true ranges at the signal-day close, as a percentage of that close. The stop sits 2 × ATR below the entry fill, but never more than 8% below. The target sits 4 × ATR above the entry fill. R5 (gain ≥ 2× loss) holds automatically. The target can be below +16%: that's allowed because Q5 made this exit the strategy's own (R4's "unless").

*Phase 5 note, not a backtest issue:* R14 bans market orders, but a stop becomes a market order when triggered. Before live trading we must decide between a stop-limit (which might not fill in a gap) and an alert you act on.

## 3. How each rule is simulated

Each strategy is its own **$500 sleeve with 5 slots** (Q3). The build period and the test period are run as **separate fresh sleeves**: nothing carries over, not even the R7 reference point.

| Rule | In the simulator |
|---|---|
| R2 (max 5 open) | Free slots = 5 − positions held at the signal-day close. When there are more signals than free slots, the spec's **priority rule** decides. The rest are skipped and counted. |
| Duplicates, R9 | Never open a ticker that is already held. Never add to a position. |
| R6 (daily −$20) | At each close: realised P/L today + change in open P/L today. If it is ≤ −$20, there are no new entries at the next open. |
| R7 (total −$150) | At each close: net P/L (realised + open) since the start, or since the last R7 review. If it is ≤ −$150, a "review" is assumed to take **5 sessions** with no new entries, then the reference point resets. Open trades keep their stops and targets. |
| R8 (3 losses in a row) | After the 3rd consecutive losing trade (net P/L < $0, ordered by exit), a review is assumed to take **1 session** with no new entries. The streak then resets. |
| R10 (liquidity) | At the signal-day close: close > $5 **and** the 20-day average volume > 1,000,000 shares. |
| R11 (earnings blackout) | Skip the entry if the stock reports earnings on the entry day or either of the next 2 trading days. It uses historical report dates from the Nasdaq calendar. Exempt: S2 (earnings-based) and ETFs (no earnings). *Caveat:* report dates are usually announced 2–4 weeks ahead, so using the actual date is very close to what was known, but not perfectly. |
| R12 | Time exit as above. Minimum hold of 2 days for every exit except the stop. Stops hit on day 1 are counted (in a margin account they would be day trades, R13). |
| R13 | Cash account (Q7). The simulator reports same-day stop-outs. Settlement (T+1) is not modelled: a slot freed today is reused at the next open. |
| Regime filter (M1) | Variant only: no new entries when SPY's regime at the signal-day close is **down** (the 50/200-day rule with 5-day confirmation from Phase 1). |

Every skipped signal is counted by reason: no slot, R6, R7, R8, R10, R11, regime, gapped past limit, no price data.

## 4. The four variants (decided in advance, all reported)

| Variant | Exits | Regime filter |
|---|---|---|
| **V1 (main, the headline)** | fixed −8% / +16% | off |
| V2 | fixed −8% / +16% | on |
| V3 | ATR 2× / 4× (stop cap −8%) | off |
| V4 | ATR 2× / 4× (stop cap −8%) | on |

That's 4 variants × 4 strategies = **16 tests**. With that many, a t-stat around 2 shows up by luck alone, so the bar for "convincing" is **t ≥ 3**.

## 5. What gets reported

For the build period and the test period separately, net of costs (with gross alongside):

- **Trade counts:** number of trades, and exits by reason (stop, target, time, strategy).
- **Profit:** total net P/L in $ and as % of the $500 sleeve; average P/L per trade in $ and %. On a $100 trade, $1 = 1%.
- **Win rate and payoff:** win rate; average win vs average loss in $, and their ratio.
- **Risk:** max drawdown of the sleeve (marked to market daily) in $ and % of $500; longest losing streak in trades.
- **Sharpe:** daily sleeve P/L ÷ $500, annualised with √252.
- **Capital use:** average $ deployed.
- **Rule events:** how often R6, R7 and R8 fired, and skipped signals by reason.
- **Benchmarks:** matched SPY and $500 SPY buy-and-hold (see [B-spy-benchmark.md](B-spy-benchmark.md)).
- **By market condition:** trades, average $ and win rate by up/down/sideways regime at entry, next to matched SPY in the same regime.
- **Cost stress:** net results at 20 bps per side.

**About the t-stat:** the t-stat on per-trade excess over SPY is the "naive" one (mean ÷ (sd ÷ √n)). Trades that overlap in time move together, so the true uncertainty is larger than it shows. The sleeve's Sharpe × √years is reported as a second check.

## 6. Verdict rules (decided now, applied to the test period)

1. **"Beats SPY after costs"** requires both of these for the main variant (V1), net at 10 bps:
   - (a) average P/L per trade > matched-SPY average P/L per trade, **and**
   - (b) sleeve Sharpe > the Sharpe of $500 SPY buy-and-hold over the same dates.

   If either fails, the summary says plainly that it does not beat SPY.
2. **"Convincing"** additionally requires t ≥ 3 on the per-trade excess.
3. **Fewer than 30 test-period trades** means "too few trades to judge", whatever the numbers say.
4. **Reported separately, not part of the verdict:** whether the sleeve made more dollars than $500 of SPY bought and held. Usually it won't, because 5 × $100 slots are rarely all in use.
5. **Choosing the top 2 for paper trading:**
   - Eligible: strategies whose V1 beats SPY in the test period **and** had positive excess per trade in the build period.
   - They are ranked by the test-period t-stat.
   - A non-headline variant can be proposed only if it beat SPY in **both** periods, and it is flagged as chosen after seeing results.
   - If fewer than 2 qualify, the summary says so and you decide.
6. **Timing strategies** *(added 2026-12-16, before any S5 result; owner's decision 2 in Phase 1b)*. Some strategies' edge is *when* to own broad ETFs rather than *which* ones (S5). For them:
   - (a) compares each trade with an **unconditional SPY trade of the same length**. That is the average P/L of $100 of SPY bought at the open of every trading day in the same period and sold after the same number of sessions (at the open if the trade exited at an open, otherwise at the close), with the same costs.
   - The t-stat in 2. uses each trade's P/L minus that benchmark.
   - (b), the Sharpe vs $500 SPY buy-and-hold, is unchanged.
   - Matched SPY trades are still reported, for information. They would cancel most of a timing edge, because SPY dips and bounces on the same days.

## 7. Overfitting flags (per strategy)

- **Variant count:** every variant tried, including choices made by looking at data before Phase 2 (e.g. S1's 15-day cut-off came from Phase 1 slicing).
- **Decay:** flagged if the test-period excess per trade is less than half the build-period excess.
- **Robustness:** one neighbour check per key parameter, run on V1 only. It shows whether the chosen number was lucky, and it is **not** used for selection. The checks are listed in each spec.

## Change list

| Date | Change | Why | Seen results first? |
|---|---|---|---|
| 2026-12-09 | Conventions v1 written | Phase 2 start | No |
| 2026-12-16 | §2: how a strategy exit decided at a close fills; §6.6: timing strategies judged against an unconditional same-length SPY trade | S5 needs a strategy exit; owner's decision 2 (Phase 1b) | No S5 result seen; S1–S4 results seen, but these changes don't apply to them |
| 2026-12-16 | Simulator gets a paper ("live") mode for `paper.py`: positions stay open at the end of the data, and tonight's orders are returned. Backtests are unchanged: old and new code give identical trades, equity, skips and rule events on all 16 S3 and S5 runs | Practice paper run of S5 | Not a rule change |
| 2026-12-21 | Rules v2 for backtests run from today: 10 slots of $50 (R1, R2, Q3); R10 in dollars (actual close × shares traded, 20-day average > $20M); up to 63 days when the spec defines its own exit (R12). Earlier results stay as they were, under v1. The simulator keeps v1 as its default, so they reproduce exactly | I adopted rules review D1–D3 on 2026-12-20; written on the first flat evening of the S5 run (R16) | Yes: S1–S6 results led to the rules review (H5). These are rule changes, not a strategy variant; each strategy tested under them is written down first |
