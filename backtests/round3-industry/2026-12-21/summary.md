# Improvement round 3: result

Plan, committed before any data for these ETFs was downloaded: [research/2026-12-20-round3-plan.md](../../../research/2026-12-20-round3-plan.md). Spec: [S3b-industry-rotation.md](../../../strategies/mine/S3b-industry-rotation.md). Numbers: [results.md](results.md) (V1 there = run R3-a). Code: `code/project/s3b_industry_rotation.py`. This is the first backtest under rules v2 (in journal/rules.md since 2026-12-21). Educational, not financial advice.

## Verdict: S3b rejected

S3b = every 21 trading days, buy the 3 SPDR S&P industry ETFs with the best 6-month return, and hold each for up to 60 trading days. Rules v2: $50 trades, 10 slots, 10 bps per side, −8% / +16%, time exit at the close of day 60.

| Run | Period | Trades | Net per $50 trade | SPY on the same dates | Difference | t | Sharpe (SPY) | Win rate |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **R3-a S3b V1** | test 2016 – Dec 2026 | 246 | −$0.30 | +$0.39 | **−$0.68** | −2.73 | −0.20 (0.74) | 39% |
| R3-a S3b V1 | build 2007–15 | 183 | +$0.40 | +$0.45 | −$0.05 | −0.18 | 0.24 (0.40) | 46% |
| R3-b at 20 bps per side | test | 246 | −$0.40 | +$0.39 (SPY at 10 bps) | −$0.78 | – | −0.27 (0.74) | 39% |
| R3-c 12-month look-back | test | 222 | +$0.04 | +$0.44 | −$0.40 | −1.47 | 0.03 (0.74) | 41% |
| R3-c 12-month look-back | build | 176 | +$0.33 | +$0.42 | −$0.09 | −0.34 | 0.20 (0.40) | 45% |

The pre-registered decision rule, for R3-a:

- (a) beats SPY in the test period: **no.** −$0.30 per trade against +$0.39 for SPY on the same dates, and a Sharpe of −0.20 against SPY's 0.74.
- (b) ahead of SPY in the build period too: **no** (−$0.05 per trade, t −0.18).
- (c) t ≥ 2: **no.** t = −2.73: behind SPY, not ahead.
- (d) at least 30 test trades: yes (246).

S3b is **rejected**.

**Flags.**
- "Fragile to costs" and "depends on one industry" are both set, but only because the result was already behind SPY. They add nothing:
  - at 20 bps it falls further behind (−$0.40 per trade);
  - without its best fund it is −$0.70 per trade.
- Not fragile to the look-back: the 12-month version is also behind SPY (−$0.40 per trade, t −1.47).

**Prediction.** I gave 5% to a pass, 30% to "ahead per trade but fails on t or Sharpe", and 65% to "not even ahead per trade". The result landed in the last bucket. I also gave 55% to the picks beating the universe twin (explained in lesson 1). They didn't.

**The money, test period.**
- $500 in S3b lost $73 (−15%) from Jan 2016 to Dec 2026. $500 in SPY, bought and held, made +$1,672 (+334%).
- Part of that gap is cash: S3b had only $141 invested on average (28% of the sleeve; see lesson 4).
- But it also lost money on what it did invest: −$0.30 per $50 trade, while SPY made +$0.39 on the same dates.
- Its worst drawdown was −$138 (−28% of the sleeve). R7 (−$150 total stop) never triggered: the lowest running total was −$89 in the test period and −$110 in the build period.

## What round 3 taught

1. **The industry funds, as a group, lagged SPY.**
   - The universe twin puts the same $50 into every eligible industry fund on the same dates. It trailed SPY by $0.24 per trade in 2007–15 and by $0.28 in 2016–26.
   - The plan predicted this headwind. These funds give every company in the industry the same weight, so they lean toward smaller companies, and smaller companies lagged the big ones for most of the period.
   - So the picking had to make up about $0.25 per trade before S3b could beat SPY.
2. **The picking didn't make it up. In 2016–26 it made things worse.**
   - Against the universe twin, the picks gained $0.19 per trade in 2007–15 (t 0.78), then lost $0.41 per trade in 2016–26 (t −1.77).
   - The funds that had risen most over 6 months did not keep rising over the next 3 months. The 12-month look-back lost less, but still lost.
   - In 2007–15 the rotation came close to SPY only thanks to biotech: XBI added $24 of excess over 21 trades. Without it, the rotation was −$0.20 a trade behind SPY.
   - In 2016–26 no fund helped. The best, oil and gas equipment (XES, 2 trades), added $2.16 in total.
   - Costs were not the problem this time. Before costs, the test-period trades still lost $0.20 each, while SPY made $0.39 on the same dates after costs.
3. **R10 v2 left a short menu.**
   - On a typical rebalance day only about 7 of the 18 funds were eligible, which means enough history plus the $20M a day test (plan §6):
     - every time or nearly: banks (KBE, KRE), homebuilders (XHB), retail (XRT), metals and mining (XME) and oil and gas producers (XOP);
     - often: biotech (XBI), 73% of rebalance days;
     - sometimes: insurance (KIE), 38%.
   - Semiconductors (XSD, 10% of rebalance days) and software (XSW, never) almost never passed.
   - Picking 3 of about 7 is a mild tilt, as the plan warned, so there was little room for the picking to help.
4. **The stop and the repeat picks left most of the money idle.**
   - About half the trades ended at the −8% stop: 48% in 2007–15 and 54% in 2016–26, inside the 4 to 6 in 10 the plan predicted. Only 17–21% reached the +16% target. The rest ended at day 60.
   - In 2016–26 winners averaged +$5.09 and losers −$3.80. With those sizes, S3b needs about 43% winners to break even. It had 39%.
   - 147 of the 396 test-period picks (37%) were funds already held from an earlier group. The spec skips those rather than replacing them.
   - So on average only $141 of the $500 was invested (28%), against a planned maximum of $450 (9 positions).
   - R8 (3 losses in a row) fired 34 times in 2016–26, about 3 times a year. A paper or live run would need that many full reviews.

## Honesty checks

- **The t of −2.73 is "naive".**
  - It treats every trade as independent. But the 3 funds bought on the same day, and groups held at the same time, tend to move together against SPY.
  - Counting each day's 3 trades as one would shrink it to about −1.6. Overlapping holds would shrink it further.
  - Either way the sign is clear: behind SPY, not ahead.
- **Survivorship (mild, disclosed in the spec):** funds of the series that closed are missing. They were small, so R10 would mostly have excluded them anyway.
- **Market condition:** the split by market condition at entry flips between the two periods. 2007–15 did best in up markets, 2016–26 in down markets. So it doesn't suggest a market filter, and none was tried.
- **R8 pauses:** the day-60 exit kept R8 pauses from blocking a group's entries in 2016–26 (0 entries skipped, against 3 in 2007–15), as the plan's test said it would.
- **Data:** the universe check, the download check and the eligibility counts were committed before the backtest (plan §6).
- **Prediction scale held:**
  - 20–22 trades a year and 246 test trades (18–24 a year and about 200–250 predicted);
  - a standard error of $0.25 per trade (about $0.30 predicted).

## Looks

3 looks this round (R3-a, R3-b, R3-c), for about 68 in the project.
- The universe twin, the exits by reason and the best-fund check were planned in advance and reported with R3-a.
- Nothing was tuned after seeing results, and no extra slices were run on the results.

## What next

S3b is rejected and recorded in the backlog (H8), as the plan's §3 says. The picking didn't beat the universe twin, so the planned follow-up for that case (the same rule on cap-weighted industry funds) doesn't apply. Round 3 stops here for my review.
