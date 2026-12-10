# S2 · Earnings-surprise drift: backtest results (generated)

*Numbers only, written by code/project/tradesim.py. Interpretation is in summary.md. Educational, not financial advice.*

Spec: [S2-earnings-surprise-drift.md](../../../strategies/mine/S2-earnings-surprise-drift.md). Events: Nasdaq earnings calendar history (117,104 reports with |forecast| >= $0.10; 26,262 pass surprise >= 10% and a positive two-day reaction). Tickers with Yahoo prices: 4,255 of 4,255 (the rest delisted: survivorship bias). Prices to 2026-12-09. Build 2014-01-01..2019-12-31, test 2020-01-01..2026-12-31.

- **V1 (headline) build period: DOES NOT BEAT SPY after costs**
- **V1 (headline) test period: DOES NOT BEAT SPY after costs**

## All four variants, build and test (net of 10 bps per side unless it says gross)

| | V1 build | V1 test | V2 build | V2 test | V3 build | V3 test | V4 build | V4 test |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| trades | 364 | 550 | 342 | 480 | 425 | 610 | 397 | 537 |
| total net $ | 154.20 | 453.42 | 63.02 | 258.20 | 54.46 | 366.30 | 6.59 | 254.64 |
| total gross $ | 227.38 | 564.44 | 131.61 | 354.82 | 139.66 | 489.16 | 86.08 | 362.66 |
| total net % of $500 | 30.84 | 90.68 | 12.60 | 51.64 | 10.89 | 73.26 | 1.32 | 50.93 |
| avg net $ per $100 trade | 0.42 | 0.82 | 0.18 | 0.54 | 0.13 | 0.60 | 0.02 | 0.47 |
| avg gross $ per trade | 0.62 | 1.03 | 0.38 | 0.74 | 0.33 | 0.80 | 0.22 | 0.68 |
| win rate % | 50.82 | 48.00 | 50.58 | 47.08 | 46.35 | 41.64 | 45.59 | 41.90 |
| avg win $ | 6.18 | 9.15 | 5.74 | 8.99 | 6.45 | 10.48 | 6.31 | 10.23 |
| avg loss $ | -5.53 | -6.86 | -5.50 | -6.98 | -5.33 | -6.45 | -5.26 | -6.56 |
| win/loss size ratio | 1.12 | 1.33 | 1.04 | 1.29 | 1.21 | 1.63 | 1.20 | 1.56 |
| max drawdown $ | -108.66 | -213.05 | -113.79 | -297.76 | -137.58 | -204.60 | -158.90 | -264.85 |
| max drawdown % of $500 | -21.73 | -42.61 | -22.76 | -59.55 | -27.52 | -40.92 | -31.78 | -52.97 |
| longest losing streak | 8 | 16 | 8 | 16 | 10 | 20 | 10 | 20 |
| Sharpe (sleeve) | 0.34 | 0.59 | 0.15 | 0.38 | 0.12 | 0.43 | 0.02 | 0.34 |
| Sharpe x sqrt(years) | 0.84 | 1.56 | 0.37 | 0.99 | 0.30 | 1.14 | 0.04 | 0.89 |
| avg $ deployed | 382.30 | 394.27 | 361.11 | 340.08 | 376.62 | 393.75 | 351.98 | 338.88 |
| trades per year | 60 | 79 | 56 | 69 | 70 | 88 | 66 | 77 |
| matched SPY avg $ per trade | 0.56 | 0.64 | 0.22 | 0.58 | 0.40 | 0.60 | 0.19 | 0.58 |
| excess vs SPY avg $ per trade | -0.14 | 0.18 | -0.03 | -0.04 | -0.28 | -0.00 | -0.17 | -0.11 |
| excess t-stat (naive) | -0.42 | 0.51 | -0.10 | -0.10 | -0.91 | -0.00 | -0.55 | -0.28 |
| SPY buy&hold $ (on $500) | 482.16 | 730.56 | 482.16 | 730.56 | 482.16 | 730.56 | 482.16 | 730.56 |
| SPY buy&hold Sharpe | 0.89 | 0.74 | 0.89 | 0.74 | 0.89 | 0.74 | 0.89 | 0.74 |
| SPY buy&hold max drawdown $ | -168.54 | -191.43 | -168.54 | -191.43 | -168.54 | -191.43 | -168.54 | -191.43 |
| exits: time | 252 | 255 | 240 | 217 | 201 | 205 | 186 | 175 |
| exits: stop | 80 | 175 | 74 | 159 | 164 | 261 | 155 | 229 |
| exits: target | 22 | 85 | 18 | 71 | 45 | 105 | 41 | 94 |
| exits: stop (gap) | 10 | 31 | 10 | 29 | 15 | 35 | 15 | 35 |
| exits: end of data (still open) | – | 4 | – | 4 | – | 4 | – | 4 |

## Cost stress, robustness checks and baselines (not used for selection)

| | V1 @20bps build | V1 @20bps test | V1 no R6-R8 pauses (diagnostic) build | V1 no R6-R8 pauses (diagnostic) test | V1 surprise >= 5% build | V1 surprise >= 5% test | V1 surprise >= 20% build | V1 surprise >= 20% test | V1 priority by market cap build | V1 priority by market cap test |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| trades | 364 | 552 | 366 | 567 | 391 | 564 | 319 | 517 | 356 | 521 |
| total net $ | 81.16 | 341.78 | 117.60 | 359.88 | 161.78 | 475.22 | 118.42 | 398.38 | 233.72 | 453.49 |
| total gross $ | 227.38 | 564.39 | 191.11 | 474.12 | 240.39 | 589.08 | 182.52 | 502.68 | 305.46 | 558.70 |
| total net % of $500 | 16.23 | 68.36 | 23.52 | 71.98 | 32.36 | 95.04 | 23.68 | 79.68 | 46.74 | 90.70 |
| avg net $ per $100 trade | 0.22 | 0.62 | 0.32 | 0.63 | 0.41 | 0.84 | 0.37 | 0.77 | 0.66 | 0.87 |
| avg gross $ per trade | 0.62 | 1.02 | 0.52 | 0.84 | 0.61 | 1.04 | 0.57 | 0.97 | 0.86 | 1.07 |
| win rate % | 50.27 | 47.28 | 50.82 | 47.27 | 51.41 | 47.87 | 47.96 | 47.20 | 54.78 | 49.71 |
| avg win $ | 6.04 | 9.11 | 6.10 | 9.12 | 6.09 | 8.99 | 7.00 | 9.64 | 5.51 | 8.35 |
| avg loss $ | -5.66 | -7.00 | -5.65 | -6.97 | -5.59 | -6.64 | -5.74 | -7.16 | -5.22 | -6.52 |
| win/loss size ratio | 1.07 | 1.30 | 1.08 | 1.31 | 1.09 | 1.35 | 1.22 | 1.35 | 1.06 | 1.28 |
| max drawdown $ | -112.77 | -234.15 | -133.59 | -241.99 | -136.18 | -220.49 | -129.33 | -257.21 | -136.79 | -211.03 |
| max drawdown % of $500 | -22.55 | -46.83 | -26.72 | -48.40 | -27.24 | -44.10 | -25.87 | -51.44 | -27.36 | -42.21 |
| longest losing streak | 8 | 16 | 17 | 17 | 8 | 9 | 10 | 13 | 16 | 13 |
| Sharpe (sleeve) | 0.18 | 0.44 | 0.25 | 0.47 | 0.34 | 0.62 | 0.28 | 0.54 | 0.53 | 0.66 |
| Sharpe x sqrt(years) | 0.44 | 1.16 | 0.63 | 1.23 | 0.84 | 1.63 | 0.68 | 1.43 | 1.30 | 1.73 |
| avg $ deployed | 382.30 | 394.50 | 384.98 | 400.52 | 413.64 | 416.51 | 314.69 | 357.00 | 384.79 | 402.35 |
| trades per year | 60 | 79 | 60 | 81 | 64 | 81 | 52 | 74 | 58 | 75 |
| matched SPY avg $ per trade | 0.36 | 0.44 | 0.55 | 0.62 | 0.51 | 0.72 | 0.57 | 0.56 | 0.59 | 0.59 |
| excess vs SPY avg $ per trade | -0.14 | 0.17 | -0.23 | 0.02 | -0.10 | 0.13 | -0.19 | 0.21 | 0.07 | 0.28 |
| excess t-stat (naive) | -0.42 | 0.49 | -0.68 | 0.05 | -0.29 | 0.36 | -0.50 | 0.55 | 0.23 | 0.79 |
| SPY buy&hold $ (on $500) | 480.19 | 728.10 | 482.16 | 730.56 | 482.16 | 730.56 | 482.16 | 730.56 | 482.16 | 730.56 |
| SPY buy&hold Sharpe | 0.89 | 0.74 | 0.89 | 0.74 | 0.89 | 0.74 | 0.89 | 0.74 | 0.89 | 0.74 |
| SPY buy&hold max drawdown $ | -168.37 | -191.24 | -168.54 | -191.43 | -168.54 | -191.43 | -168.54 | -191.43 | -168.54 | -191.43 |
| exits: time | 252 | 253 | 252 | 256 | 272 | 269 | 199 | 223 | 266 | 271 |
| exits: stop | 80 | 177 | 82 | 188 | 84 | 178 | 86 | 178 | 67 | 147 |
| exits: target | 22 | 86 | 22 | 89 | 24 | 90 | 28 | 84 | 17 | 69 |
| exits: stop (gap) | 10 | 32 | 10 | 31 | 11 | 23 | 6 | 30 | 6 | 29 |
| exits: end of data (still open) | – | 4 | – | 3 | – | 4 | – | 2 | – | 5 |

## V1 build: by market condition at entry

| | trades | avg net $ | win rate % | matched SPY avg $ | excess avg $ |
|---|---:|---:|---:|---:|---:|
| down | 30 | 3.04 | 66.67 | 3.97 | -0.93 |
| sideways | 43 | -1.33 | 44.19 | -0.90 | -0.44 |
| up | 291 | 0.41 | 50.17 | 0.43 | -0.02 |

## V1 test: by market condition at entry

| | trades | avg net $ | win rate % | matched SPY avg $ | excess avg $ |
|---|---:|---:|---:|---:|---:|
| down | 83 | 2.80 | 51.81 | 0.64 | 2.15 |
| sideways | 51 | 0.53 | 43.14 | 1.20 | -0.68 |
| up | 416 | 0.47 | 47.84 | 0.57 | -0.10 |

## Skipped signals and rule events

| | V1 build | V1 test | V2 build | V2 test | V3 build | V3 test | V4 build | V4 test | V1 @20bps build | V1 @20bps test | V1 no R6-R8 pauses (diagnostic) build | V1 no R6-R8 pauses (diagnostic) test | V1 surprise >= 5% build | V1 surprise >= 5% test | V1 surprise >= 20% build | V1 surprise >= 20% test | V1 priority by market cap build | V1 priority by market cap test |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| R6 daily loss limit | 1 | 10 | 1 | 7 | 1 | 18 | 0 | 10 | 1 | 10 | 0 | 0 | 1 | 10 | 0 | 11 | 3 | 7 |
| R8 3 losses in a row -> review | 23 | 50 | 25 | 43 | 39 | 66 | 39 | 60 | 23 | 53 | 0 | 0 | 34 | 54 | 25 | 49 | 22 | 44 |
| skipped: R10 liquidity | 5,740 | 11,573 | 5,405 | 9,538 | 5,740 | 11,573 | 5,405 | 9,538 | 5,740 | 11,573 | 5,740 | 11,573 | 7,919 | 14,352 | 3,419 | 7,750 | 5,740 | 11,573 |
| skipped: gapped past limit | 5 | 15 | 5 | 14 | 4 | 9 | 4 | 8 | 5 | 15 | 4 | 12 | 5 | 13 | 4 | 12 | 4 | 11 |
| skipped: no free slot (R2) | 2,386 | 5,140 | 2,173 | 4,220 | 2,265 | 4,950 | 2,074 | 4,088 | 2,386 | 5,118 | 2,413 | 5,296 | 3,708 | 7,109 | 1,075 | 3,007 | 2,403 | 5,237 |
| skipped: no price data | 8 | 4 | 8 | 4 | 8 | 4 | 8 | 4 | 8 | 4 | 8 | 4 | 9 | 6 | 7 | 2 | 8 | 4 |
| skipped: paused (R6) | 0 | 18 | 0 | 15 | 2 | 85 | 0 | 52 | 0 | 18 | 0 | 0 | 0 | 42 | 0 | 42 | 5 | 4 |
| skipped: paused (R8) | 28 | 152 | 27 | 155 | 87 | 221 | 72 | 199 | 28 | 172 | 0 | 0 | 97 | 198 | 23 | 78 | 15 | 102 |
| skipped: regime filter (down market) | 0 | 0 | 571 | 3,026 | 0 | 0 | 571 | 3,026 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| stopped out on entry day (R13 day trade in a margin account) | 2 | 19 | 1 | 20 | 6 | 20 | 5 | 20 | 2 | 19 | 2 | 22 | 2 | 18 | 4 | 13 | 3 | 13 |

