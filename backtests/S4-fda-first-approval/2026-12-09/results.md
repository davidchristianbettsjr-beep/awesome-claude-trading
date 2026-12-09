# S4 · FDA first-approval basket: backtest results (generated)

*Numbers only, written by code/project/tradesim.py. Interpretation is in summary.md. Educational, not financial advice.*

Spec: [S4-fda-first-approval.md](../../../strategies/mine/S4-fda-first-approval.md). Events: openFDA novel approvals (NME NDAs + new BLAs) with the hand-made map [fda_sponsor_tickers.csv](../../../code/project/fda_sponsor_tickers.csv). Prices: Yahoo to 2026-12-09. R11 uses Nasdaq report dates. Build 2015-01-01..2020-12-31, test 2021-01-01..2026-12-31.

- **V1 (headline) build period: DOES NOT BEAT SPY after costs; TOO FEW TRADES TO JUDGE (< 30)**
- **V1 (headline) test period: DOES NOT BEAT SPY after costs; TOO FEW TRADES TO JUDGE (< 30)**

## All four variants, build and test (net of 10 bps per side unless it says gross)

| | V1 build | V1 test | V2 build | V2 test | V3 build | V3 test | V4 build | V4 test |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| trades | 3 | 15 | 2 | 14 | 3 | 15 | 2 | 14 |
| total net $ | -24.55 | -56.34 | -16.37 | -48.15 | -24.55 | -92.54 | -16.37 | -84.35 |
| total gross $ | -24.00 | -53.44 | -16.00 | -45.44 | -24.00 | -89.72 | -16.00 | -81.72 |
| total net % of $500 | -4.91 | -11.27 | -3.27 | -9.63 | -4.91 | -18.51 | -3.27 | -16.87 |
| avg net $ per $100 trade | -8.18 | -3.76 | -8.18 | -3.44 | -8.18 | -6.17 | -8.18 | -6.03 |
| avg gross $ per trade | -8.00 | -3.56 | -8.00 | -3.25 | -8.00 | -5.98 | -8.00 | -5.84 |
| win rate % | 0.00 | 20.00 | 0.00 | 21.43 | 0.00 | 13.33 | 0.00 | 14.29 |
| avg win $ | – | 13.07 | – | 13.07 | – | 11.88 | – | 11.88 |
| avg loss $ | -8.18 | -7.96 | -8.18 | -7.94 | -8.18 | -8.95 | -8.18 | -9.01 |
| win/loss size ratio | – | 1.64 | – | 1.65 | – | 1.33 | – | 1.32 |
| max drawdown $ | -24.55 | -72.10 | -16.43 | -63.92 | -24.55 | -92.54 | -16.43 | -84.35 |
| max drawdown % of $500 | -4.91 | -14.42 | -3.29 | -12.78 | -4.91 | -18.51 | -3.29 | -16.87 |
| longest losing streak | 3 | 8 | 2 | 7 | 3 | 8 | 2 | 7 |
| Sharpe (sleeve) | -0.71 | -0.57 | -0.58 | -0.50 | -0.71 | -0.69 | -0.58 | -0.63 |
| Sharpe x sqrt(years) | -1.73 | -1.40 | -1.41 | -1.22 | -1.73 | -1.68 | -1.41 | -1.54 |
| avg $ deployed | 0.07 | 5.97 | 0.07 | 5.97 | 0.07 | 6.57 | 0.07 | 6.57 |
| trades per year | 0 | 2 | 0 | 2 | 0 | 2 | 0 | 2 |
| matched SPY avg $ per trade | -0.49 | 0.96 | -0.50 | 1.13 | -0.49 | 0.79 | -0.50 | 0.95 |
| excess vs SPY avg $ per trade | -7.70 | -4.71 | -7.69 | -4.57 | -7.70 | -6.96 | -7.69 | -6.97 |
| excess t-stat (naive) | -184.71 | -2.62 | -111.10 | -2.37 | -184.71 | -3.69 | -111.10 | -3.44 |
| SPY buy&hold $ (on $500) | 516.20 | 541.86 | 516.20 | 541.86 | 516.20 | 541.86 | 516.20 | 541.86 |
| SPY buy&hold Sharpe | 0.67 | 0.76 | 0.67 | 0.76 | 0.67 | 0.76 | 0.67 | 0.76 |
| SPY buy&hold max drawdown $ | -304.69 | -162.00 | -304.69 | -162.00 | -304.69 | -162.00 | -304.69 | -162.00 |
| exits: stop | 3 | 10 | 2 | 9 | 3 | 10 | 2 | 9 |
| exits: stop (gap) | – | 1 | – | 1 | – | 2 | – | 2 |
| exits: target | – | 2 | – | 2 | – | – | – | – |
| exits: time | – | 2 | – | 2 | – | 3 | – | 3 |

## Cost stress, robustness checks and baselines (not used for selection)

| | V1 @20bps build | V1 no R6-R8 pauses (diagnostic) build | V1 entry +1 day build | Baseline: all novel approvals V1 build | V1 @20bps test | V1 no R6-R8 pauses (diagnostic) test | V1 entry +1 day test | Baseline: all novel approvals V1 test |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| trades | 3 | 3 | 4 | 76 | 15 | 15 | 19 | 110 |
| total net $ | -25.10 | -24.55 | 0.01 | 38.44 | -59.22 | -56.34 | -92.99 | -26.95 |
| total gross $ | -24.00 | -24.00 | 0.81 | 53.73 | -53.44 | -53.44 | -89.38 | -4.98 |
| total net % of $500 | -5.02 | -4.91 | 0.00 | 7.69 | -11.84 | -11.27 | -18.60 | -5.39 |
| avg net $ per $100 trade | -8.37 | -8.18 | 0.00 | 0.51 | -3.95 | -3.76 | -4.89 | -0.24 |
| avg gross $ per trade | -8.00 | -8.00 | 0.20 | 0.71 | -3.56 | -3.56 | -4.70 | -0.05 |
| win rate % | 0.00 | 0.00 | 50.00 | 51.32 | 20.00 | 20.00 | 21.05 | 44.55 |
| avg win $ | – | – | 8.19 | 5.66 | 12.85 | 13.07 | 12.47 | 6.93 |
| avg loss $ | -8.37 | -8.18 | -8.18 | -4.93 | -8.15 | -7.96 | -9.53 | -6.01 |
| win/loss size ratio | – | – | 1.00 | 1.15 | 1.58 | 1.64 | 1.31 | 1.15 |
| max drawdown $ | -25.10 | -24.55 | -25.33 | -60.73 | -74.76 | -72.10 | -92.99 | -108.50 |
| max drawdown % of $500 | -5.02 | -4.91 | -5.07 | -12.15 | -14.95 | -14.42 | -18.60 | -21.70 |
| longest losing streak | 3 | 3 | 1 | 6 | 8 | 8 | 4 | 6 |
| Sharpe (sleeve) | -0.71 | -0.71 | 0.00 | 0.25 | -0.60 | -0.57 | -0.65 | -0.12 |
| Sharpe x sqrt(years) | -1.74 | -1.73 | 0.00 | 0.61 | -1.46 | -1.40 | -1.58 | -0.30 |
| avg $ deployed | 0.07 | 0.07 | 3.51 | 83.85 | 5.97 | 5.97 | 7.24 | 109.05 |
| trades per year | 0 | 0 | 0 | 12 | 2 | 2 | 3 | 18 |
| matched SPY avg $ per trade | -0.68 | -0.49 | 1.62 | 0.65 | 0.76 | 0.96 | 0.19 | 0.47 |
| excess vs SPY avg $ per trade | -7.68 | -7.70 | -1.62 | -0.15 | -4.70 | -4.71 | -5.09 | -0.71 |
| excess t-stat (naive) | -184.71 | -184.71 | -0.36 | -0.22 | -2.62 | -2.62 | -2.37 | -0.99 |
| SPY buy&hold $ (on $500) | 514.17 | 516.20 | 516.20 | 516.20 | 539.78 | 541.86 | 541.86 | 541.86 |
| SPY buy&hold Sharpe | 0.67 | 0.67 | 0.67 | 0.67 | 0.76 | 0.76 | 0.76 | 0.76 |
| SPY buy&hold max drawdown $ | -304.38 | -304.69 | -304.69 | -304.69 | -161.83 | -162.00 | -162.00 | -162.00 |
| exits: stop | 3 | 3 | 2 | 12 | 10 | 10 | 12 | 24 |
| exits: end of data (still open) | – | – | – | – | – | – | – | 2 |
| exits: stop (gap) | – | – | – | 2 | 1 | 1 | 3 | 8 |
| exits: target | – | – | 1 | 2 | 2 | 2 | 3 | 8 |
| exits: time | – | – | 1 | 60 | 2 | 2 | 1 | 68 |

## V1 build: by market condition at entry

| | trades | avg net $ | win rate % | matched SPY avg $ | excess avg $ |
|---|---:|---:|---:|---:|---:|
| down | 1 | -8.18 | 0.00 | -0.46 | -7.72 |
| up | 2 | -8.18 | 0.00 | -0.50 | -7.69 |

## V1 test: by market condition at entry

| | trades | avg net $ | win rate % | matched SPY avg $ | excess avg $ |
|---|---:|---:|---:|---:|---:|
| down | 1 | -8.18 | 0.00 | -1.47 | -6.71 |
| up | 14 | -3.44 | 21.43 | 1.13 | -4.57 |

## Skipped signals and rule events

| | V1 build | V1 test | V2 build | V2 test | V3 build | V3 test | V4 build | V4 test | V1 @20bps build | V1 no R6-R8 pauses (diagnostic) build | V1 entry +1 day build | Baseline: all novel approvals V1 build | V1 @20bps test | V1 no R6-R8 pauses (diagnostic) test | V1 entry +1 day test | Baseline: all novel approvals V1 test |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| R6 daily loss limit | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| R8 3 losses in a row -> review | 1 | 2 | 0 | 2 | 1 | 3 | 0 | 3 | 1 | 0 | 0 | 6 | 2 | 0 | 3 | 11 |
| skipped: R10 liquidity | 16 | 25 | 14 | 22 | 16 | 25 | 14 | 22 | 16 | 16 | 16 | 28 | 25 | 25 | 24 | 51 |
| skipped: R11 earnings blackout | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 7 | 0 | 0 | 0 | 4 |
| skipped: already held (R9/no duplicates) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 0 | 0 | 0 | 3 |
| skipped: gapped past limit | 2 | 3 | 2 | 3 | 2 | 3 | 2 | 3 | 2 | 2 | 0 | 8 | 3 | 3 | 0 | 10 |
| skipped: no price data | 39 | 24 | 39 | 24 | 39 | 24 | 39 | 24 | 39 | 39 | 39 | 63 | 24 | 24 | 24 | 33 |
| skipped: paused (R8) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| skipped: regime filter (down market) | 0 | 0 | 3 | 4 | 0 | 0 | 3 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| stopped out on entry day (R13 day trade in a margin account) | 2 | 3 | 1 | 2 | 2 | 3 | 1 | 2 | 2 | 2 | 0 | 2 | 3 | 3 | 4 | 2 |

## Matched XBI (biotech ETF) benchmark

| | trades | avg net $ | matched XBI avg $ | excess vs XBI avg $ |
|---|---:|---:|---:|---:|
| V1 build | 3 | -8.18 | -2.13 | -6.05 |
| V1 test | 15 | -3.76 | 1.35 | -5.10 |

## Event coverage (survivorship losses)

| | mapped to a US-listed ticker | with Yahoo prices | pass R10 on signal day |
|---|---:|---:|---:|
| first approvals | 127 | 64 | 23 |
| all novel approvals (baseline) | 400 | 304 | 225 |
