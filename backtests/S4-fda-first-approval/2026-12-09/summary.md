<sub>[Backtests](../../README.md) · Spec: [S4-fda-first-approval.md](../../../strategies/mine/S4-fda-first-approval.md) · Numbers: [results.md](results.md) · Ticker map: [fda_sponsor_tickers.csv](../../../code/project/fda_sponsor_tickers.csv)</sub>

# S4 · FDA first-approval basket: backtest summary (2026-12-09)

**Verdict: S4 fails on both counts decided in advance.**

1. **Too rare.** Only 18 trades in 12 years (3 build, 15 test), short of the 30 required. Paper trading it to 30 trades would take a decade.
2. **It loses money.** −$3.76 per trade in the test period, while SPY made +$0.96 over the same days.

Do not paper trade it.

*Educational, not financial advice.*

## Where the events went (this is the main finding)

| Step | First approvals | All novel approvals (baseline) |
|---|---:|---:|
| Novel FDA approvals 2015–2026 (openFDA type 1; counts match the FDA's yearly lists) | 577 total | 577 total |
| Won by a company listed on a US exchange at the time | 127 | 400 |
| Still have Yahoo price history (not acquired or delisted since) | **64** | 304 |
| Pass R10 (price > $5, 20-day volume > 1M shares) on the signal day | **23** | 225 |
| Traded after R11, limits and slots (V1) | **18** | 186 |

- **Half the first-approval companies have since been acquired**, and with them their price history. This is survivorship bias at its starkest.
- The acquired ones are probably the *successes* (bought at a premium), so what's left skews towards the disappointments.
- R10 then removes most of the rest: small biotechs rarely trade a million shares a day.

## Headline numbers (V1)

| | Build 2015–2020 | Test 2021–2026 |
|---|---:|---:|
| Trades | 3 | 15 |
| Average per $100 trade, net | −$8.18 | −$3.76 |
| Same days in SPY / in XBI (biotech ETF) | −$0.49 / −$2.13 | +$0.96 / +$1.35 |
| Win rate | 0% | 20% |
| Exits | 3 stops | 10 stops (3 on the entry day), 1 gap stop, 2 targets, 2 time |
| Sharpe: sleeve vs SPY buy-and-hold | −0.71 vs 0.67 | −0.57 vs 0.76 |

(The build-period "t-stat −185" in results.md is meaningless: three trades that all lost almost exactly 8.18% have near-zero spread. With 3 trades, no statistic means anything.)

## What this means, in plain language

1. **"Sell the news" dominates.**
   - Approval dates are public months ahead, so the good news is in the price before the decision.
   - After approval, the stock more often drifts down than up: 11 of 15 test trades hit the −8% stop, three of them on the very first day.
2. **Biotech volatility and a −8% stop don't mix.** A first-approval biotech can move 8% in an hour. Most trades never got the chance to work. That's Note C of your rules, seen live.
3. **The big-company baseline is flat.**
   - All novel approvals by listed sponsors (mostly big pharma, where one approval barely moves the stock) came out at about SPY: +$0.51 build and −$0.24 test per trade, t < 1.
   - Nothing there either.

## Overfitting check

Nothing to overfit: no parameters beyond the shared rules. 4 variants + 1 stress + 1 diagnostic + 1 robustness + 1 baseline. Entering one day later didn't help (−$4.89 in the test period).

## About the ticker map

- openFDA lists a drug's *current* owner, not who won the approval. For example, Rubraca shows "pharmaand", but Clovis (CLVS) won it in 2016.
- So every approval was mapped by hand to the company that held it on approval day. That's [fda_sponsor_tickers.csv](../../../code/project/fda_sponsor_tickers.csv), 321 rows with a note on each. It was written **before** any returns were computed.
- An automatic check flagged one mistake (Insmed had an earlier approval in 2005), which was fixed before the run. A few rows are marked UNCERTAIN.
- Worth a skim if you want to check my work, but it can't rescue the result: even a perfect map can't add back the companies Yahoo has no prices for.
