# S3 · Sector momentum: backtest results (generated)

*Numbers only, written by code/project/tradesim.py. Interpretation is in summary.md. Educational, not financial advice.*

Spec: [S3-sector-momentum.md](../../../strategies/mine/S3-sector-momentum.md). Data: Yahoo adjusted daily bars to 2026-12-09. First rebalance 1999-06-24 (first day with 3 ETFs having 126 days of history). Build 1999-01-01..2014-12-31, test 2015-01-01..2026-12-31.

- **V1 (headline) build period: DOES NOT BEAT SPY after costs**
- **V1 (headline) test period: DOES NOT BEAT SPY after costs**

## All four variants, build and test (net of 10 bps per side unless it says gross)

| | V1 build | V1 test | V2 build | V2 test | V3 build | V3 test | V4 build | V4 test |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| trades | 370 | 378 | 294 | 333 | 414 | 421 | 329 | 367 |
| total net $ | 44.13 | 240.50 | 101.23 | 105.90 | -38.88 | 105.80 | 44.01 | -22.37 |
| total gross $ | 118.29 | 316.65 | 160.29 | 172.78 | 43.93 | 190.29 | 109.96 | 51.06 |
| total net % of $500 | 8.83 | 48.10 | 20.25 | 21.18 | -7.78 | 21.16 | 8.80 | -4.47 |
| avg net $ per $100 trade | 0.12 | 0.64 | 0.34 | 0.32 | -0.09 | 0.25 | 0.13 | -0.06 |
| avg gross $ per trade | 0.32 | 0.84 | 0.55 | 0.52 | 0.11 | 0.45 | 0.33 | 0.14 |
| win rate % | 55.14 | 56.35 | 56.46 | 54.05 | 45.41 | 44.66 | 46.50 | 41.42 |
| avg win $ | 3.78 | 3.81 | 3.71 | 3.49 | 4.02 | 4.19 | 3.84 | 3.86 |
| avg loss $ | -4.38 | -3.46 | -4.02 | -3.41 | -3.52 | -2.93 | -3.09 | -2.84 |
| win/loss size ratio | 0.86 | 1.10 | 0.92 | 1.02 | 1.14 | 1.43 | 1.24 | 1.36 |
| max drawdown $ | -164.94 | -56.04 | -86.62 | -69.35 | -137.33 | -61.00 | -79.50 | -84.27 |
| max drawdown % of $500 | -32.99 | -11.21 | -17.32 | -13.87 | -27.47 | -12.20 | -15.90 | -16.85 |
| longest losing streak | 9 | 6 | 10 | 6 | 12 | 9 | 11 | 11 |
| Sharpe (sleeve) | 0.08 | 0.54 | 0.21 | 0.26 | -0.08 | 0.28 | 0.12 | -0.07 |
| Sharpe x sqrt(years) | 0.30 | 1.86 | 0.83 | 0.89 | -0.33 | 0.97 | 0.47 | -0.23 |
| avg $ deployed | 160.12 | 226.45 | 130.64 | 199.83 | 120.17 | 164.89 | 95.92 | 137.38 |
| trades per year | 23 | 31 | 18 | 27 | 25 | 35 | 20 | 30 |
| matched SPY avg $ per trade | 0.22 | 0.79 | 0.46 | 0.53 | -0.03 | 0.36 | 0.12 | 0.08 |
| excess vs SPY avg $ per trade | -0.10 | -0.15 | -0.12 | -0.21 | -0.07 | -0.11 | 0.02 | -0.14 |
| excess t-stat (naive) | -0.54 | -0.78 | -0.62 | -0.99 | -0.48 | -0.70 | 0.13 | -0.84 |
| SPY buy&hold $ (on $500) | 607.66 | 1,628.20 | 607.66 | 1,628.20 | 607.66 | 1,628.20 | 607.66 | 1,628.20 |
| SPY buy&hold Sharpe | 0.35 | 0.70 | 0.35 | 0.70 | 0.35 | 0.70 | 0.35 | 0.70 |
| SPY buy&hold max drawdown $ | -399.60 | -331.16 | -399.60 | -331.16 | -399.60 | -331.16 | -399.60 | -331.16 |
| exits: time | 312 | 338 | 258 | 299 | 151 | 150 | 114 | 118 |
| exits: stop | 47 | 29 | 29 | 25 | 168 | 174 | 133 | 160 |
| exits: stop (gap) | 10 | 7 | 7 | 6 | 28 | 28 | 20 | 26 |
| exits: target | 1 | 4 | – | 3 | 67 | 66 | 62 | 60 |
| exits: end of data (still open) | – | – | – | – | – | 3 | – | 3 |

## Cost stress, robustness checks and baselines (not used for selection)

| | V1 @20bps build | V1 no R6-R8 pauses (diagnostic) build | V1 look-back 3m build | V1 look-back 12m build | V1 @20bps test | V1 no R6-R8 pauses (diagnostic) test | V1 look-back 3m test | V1 look-back 12m test |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| trades | 370 | 434 | 386 | 369 | 367 | 447 | 393 | 396 |
| total net $ | -29.88 | 106.77 | 43.09 | 8.94 | 157.88 | 196.93 | 136.44 | 295.78 |
| total gross $ | 118.29 | 193.87 | 120.45 | 82.83 | 305.61 | 286.81 | 215.39 | 375.65 |
| total net % of $500 | -5.98 | 21.35 | 8.62 | 1.79 | 31.58 | 39.39 | 27.29 | 59.16 |
| avg net $ per $100 trade | -0.08 | 0.25 | 0.11 | 0.02 | 0.43 | 0.44 | 0.35 | 0.75 |
| avg gross $ per trade | 0.32 | 0.45 | 0.31 | 0.22 | 0.83 | 0.64 | 0.55 | 0.95 |
| win rate % | 54.05 | 56.45 | 58.55 | 56.37 | 53.13 | 56.38 | 56.49 | 58.84 |
| avg win $ | 3.65 | 3.88 | 3.40 | 3.44 | 3.86 | 3.74 | 3.62 | 4.05 |
| avg loss $ | -4.47 | -4.47 | -4.54 | -4.38 | -3.46 | -3.82 | -3.90 | -3.98 |
| win/loss size ratio | 0.82 | 0.87 | 0.75 | 0.78 | 1.12 | 0.98 | 0.93 | 1.02 |
| max drawdown $ | -186.00 | -150.80 | -140.59 | -172.64 | -62.25 | -59.51 | -95.59 | -73.09 |
| max drawdown % of $500 | -37.20 | -30.16 | -28.12 | -34.53 | -12.45 | -11.90 | -19.12 | -14.62 |
| longest losing streak | 10 | 10 | 9 | 14 | 10 | 8 | 8 | 8 |
| Sharpe (sleeve) | -0.05 | 0.17 | 0.07 | 0.02 | 0.36 | 0.39 | 0.30 | 0.61 |
| Sharpe x sqrt(years) | -0.20 | 0.68 | 0.29 | 0.06 | 1.23 | 1.36 | 1.03 | 2.11 |
| avg $ deployed | 160.12 | 187.97 | 169.38 | 162.20 | 219.72 | 262.23 | 231.28 | 240.04 |
| trades per year | 23 | 27 | 24 | 23 | 30 | 37 | 32 | 33 |
| matched SPY avg $ per trade | 0.02 | 0.28 | -0.07 | -0.04 | 0.54 | 0.58 | 0.56 | 0.86 |
| excess vs SPY avg $ per trade | -0.10 | -0.03 | 0.18 | 0.06 | -0.11 | -0.14 | -0.21 | -0.12 |
| excess t-stat (naive) | -0.54 | -0.19 | 1.01 | 0.36 | -0.56 | -0.78 | -1.05 | -0.56 |
| SPY buy&hold $ (on $500) | 605.45 | 607.66 | 607.66 | 607.66 | 1,623.94 | 1,628.20 | 1,628.20 | 1,628.20 |
| SPY buy&hold Sharpe | 0.35 | 0.35 | 0.35 | 0.35 | 0.70 | 0.70 | 0.70 | 0.70 |
| SPY buy&hold max drawdown $ | -399.20 | -399.60 | -399.60 | -399.60 | -330.83 | -331.16 | -331.16 | -331.16 |
| exits: time | 312 | 366 | 322 | 322 | 327 | 389 | 342 | 348 |
| exits: stop | 47 | 56 | 53 | 41 | 30 | 38 | 37 | 33 |
| exits: stop (gap) | 10 | 10 | 7 | 4 | 6 | 13 | 5 | 8 |
| exits: target | 1 | 2 | 4 | 2 | 4 | 4 | 6 | 4 |
| exits: end of data (still open) | – | – | – | – | – | 3 | 3 | 3 |

## V1 build: by market condition at entry

| | trades | avg net $ | win rate % | matched SPY avg $ | excess avg $ |
|---|---:|---:|---:|---:|---:|
| down | 76 | -0.75 | 50.00 | -0.74 | -0.01 |
| sideways | 43 | 0.51 | 67.44 | 0.67 | -0.16 |
| up | 251 | 0.32 | 54.58 | 0.43 | -0.11 |

## V1 test: by market condition at entry

| | trades | avg net $ | win rate % | matched SPY avg $ | excess avg $ |
|---|---:|---:|---:|---:|---:|
| down | 48 | 2.59 | 70.83 | 2.37 | 0.22 |
| sideways | 33 | 1.46 | 60.61 | 0.84 | 0.62 |
| up | 297 | 0.23 | 53.54 | 0.53 | -0.30 |

## Skipped signals and rule events

| | V1 build | V1 test | V2 build | V2 test | V3 build | V3 test | V4 build | V4 test | V1 @20bps build | V1 no R6-R8 pauses (diagnostic) build | V1 look-back 3m build | V1 look-back 12m build | V1 @20bps test | V1 no R6-R8 pauses (diagnostic) test | V1 look-back 3m test | V1 look-back 12m test |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| R6 daily loss limit | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| R8 3 losses in a row -> review | 34 | 26 | 26 | 23 | 52 | 46 | 40 | 42 | 35 | 0 | 27 | 31 | 30 | 0 | 26 | 25 |
| skipped: R10 liquidity | 154 | 3 | 88 | 3 | 154 | 3 | 88 | 3 | 154 | 154 | 166 | 139 | 3 | 3 | 4 | 0 |
| skipped: gapped past limit | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 1 | 0 | 0 | 2 | 0 |
| skipped: paused (R8) | 64 | 69 | 50 | 60 | 20 | 26 | 15 | 26 | 64 | 0 | 43 | 58 | 80 | 0 | 51 | 57 |
| skipped: regime filter (down market) | 0 | 0 | 156 | 54 | 0 | 0 | 156 | 54 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| stopped out on entry day (R13 day trade in a margin account) | 0 | 0 | 0 | 0 | 3 | 6 | 2 | 6 | 0 | 0 | 2 | 1 | 0 | 0 | 0 | 3 |

