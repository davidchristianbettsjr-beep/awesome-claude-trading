# Improvement round 2 · S6 insider purchase clusters: backtest results (generated)

*Numbers only, written by code/project/tradesim.py. Interpretation is in summary.md. Educational, not financial advice.*

Plan (committed before any insider data): [2026-12-18-round2-plan.md](../../../research/2026-12-18-round2-plan.md). Spec: [S6-insider-clusters.md](../../../strategies/mine/S6-insider-clusters.md). **V1 = run R2-a.** Data: SEC insider data sets 2013q1..2026q3 (318,292 qualifying purchase rows; last filing date 2026-09-30); Yahoo adjusted daily bars to 2026-12-18; R11 from the Nasdaq calendar. Build 2013-01-01..2019-12-31, test 2020-01-01..2026-09-30 (signal dates; open trades run to their exits). Survivorship (2+ insiders): build {'signals': 28543, 'no current ticker': 13500, 'with prices': 14378, 'avg price > $5': 20856, 'avg price > $5, no prices': 9788, 'missing share (rule e)': 0.46931338703490605}; test {'signals': 26417, 'no current ticker': 5552, 'with prices': 20633, 'avg price > $5': 18634, 'avg price > $5, no prices': 4095, 'missing share (rule e)': 0.2197595792637115}.

- **V1 (headline) build period: DOES NOT BEAT SPY after costs**
- **V1 (headline) test period: DOES NOT BEAT SPY after costs**

## Runs (net of 10 bps per side unless it says gross)

| | V1 build | V1 test |
|---|---:|---:|
| trades | 473 | 569 |
| total net $ | 237.28 | 498.09 |
| total gross $ | 332.45 | 613.00 |
| total net % of $500 | 47.46 | 99.62 |
| avg net $ per $100 trade | 0.50 | 0.88 |
| avg gross $ per trade | 0.70 | 1.08 |
| win rate % | 50.95 | 47.63 |
| avg win $ | 7.13 | 9.63 |
| avg loss $ | -6.39 | -7.08 |
| win/loss size ratio | 1.12 | 1.36 |
| max drawdown $ | -127.52 | -223.24 |
| max drawdown % of $500 | -25.50 | -44.65 |
| longest losing streak | 10 | 20 |
| Sharpe (sleeve) | 0.40 | 0.59 |
| Sharpe x sqrt(years) | 1.07 | 1.54 |
| avg $ deployed | 399.44 | 387.86 |
| trades per year | 66 | 84 |
| matched SPY avg $ per trade | 0.78 | 0.63 |
| excess vs SPY avg $ per trade | -0.28 | 0.25 |
| excess t-stat (naive) | -0.81 | 0.68 |
| SPY buy&hold $ (on $500) | 770.39 | 793.60 |
| SPY buy&hold Sharpe | 1.00 | 0.86 |
| SPY buy&hold max drawdown $ | -218.00 | -191.43 |
| exits: time | 285 | 235 |
| exits: stop | 126 | 202 |
| exits: target | 48 | 101 |
| exits: stop (gap) | 14 | 31 |

## Cost stress, robustness checks and baselines (not used for selection)

| | R2-b V1 @20bps build | R2-b V1 @20bps test | R2-c 3+ insiders build | R2-c 3+ insiders test |
|---|---:|---:|---:|---:|
| trades | 474 | 570 | 387 | 446 |
| total net $ | 125.19 | 368.04 | 414.56 | 408.94 |
| total gross $ | 315.67 | 597.97 | 492.87 | 499.05 |
| total net % of $500 | 25.04 | 73.61 | 82.91 | 81.79 |
| avg net $ per $100 trade | 0.26 | 0.65 | 1.07 | 0.92 |
| avg gross $ per trade | 0.67 | 1.05 | 1.27 | 1.12 |
| win rate % | 50.00 | 46.84 | 52.45 | 48.21 |
| avg win $ | 7.03 | 9.52 | 7.35 | 9.29 |
| avg loss $ | -6.51 | -7.18 | -5.85 | -6.88 |
| win/loss size ratio | 1.08 | 1.33 | 1.26 | 1.35 |
| max drawdown $ | -157.51 | -251.28 | -104.26 | -193.67 |
| max drawdown % of $500 | -31.50 | -50.26 | -20.85 | -38.73 |
| longest losing streak | 10 | 20 | 7 | 14 |
| Sharpe (sleeve) | 0.21 | 0.44 | 0.80 | 0.59 |
| Sharpe x sqrt(years) | 0.56 | 1.14 | 2.13 | 1.54 |
| avg $ deployed | 399.55 | 387.62 | 331.89 | 316.66 |
| trades per year | 67 | 84 | 54 | 65 |
| matched SPY avg $ per trade | 0.57 | 0.43 | 0.77 | 0.53 |
| excess vs SPY avg $ per trade | -0.31 | 0.21 | 0.30 | 0.39 |
| excess t-stat (naive) | -0.90 | 0.59 | 0.81 | 0.92 |
| SPY buy&hold $ (on $500) | 767.85 | 791.01 | 770.39 | 793.60 |
| SPY buy&hold Sharpe | 1.00 | 0.86 | 1.00 | 0.86 |
| SPY buy&hold max drawdown $ | -217.78 | -191.24 | -218.00 | -191.43 |
| exits: time | 284 | 235 | 244 | 205 |
| exits: stop | 128 | 203 | 90 | 143 |
| exits: target | 48 | 101 | 42 | 74 |
| exits: stop (gap) | 14 | 31 | 11 | 24 |

## V1 build: by market condition at entry

| | trades | avg net $ | win rate % | matched SPY avg $ | excess avg $ |
|---|---:|---:|---:|---:|---:|
| down | 40 | 4.78 | 70.00 | 2.65 | 2.14 |
| sideways | 39 | -0.90 | 35.90 | -0.94 | 0.04 |
| up | 394 | 0.21 | 50.51 | 0.76 | -0.55 |

## V1 test: by market condition at entry

| | trades | avg net $ | win rate % | matched SPY avg $ | excess avg $ |
|---|---:|---:|---:|---:|---:|
| down | 107 | 1.17 | 46.73 | 0.81 | 0.36 |
| sideways | 77 | 2.84 | 53.25 | 2.17 | 0.67 |
| up | 385 | 0.40 | 46.75 | 0.27 | 0.13 |

## Skipped signals and rule events

| | V1 build | V1 test | R2-b V1 @20bps build | R2-b V1 @20bps test | R2-c 3+ insiders build | R2-c 3+ insiders test |
|---|---:|---:|---:|---:|---:|---:|
| R6 daily loss limit | 3 | 12 | 3 | 14 | 2 | 11 |
| R7 total stop -> review | 0 | 1 | 0 | 1 | 0 | 1 |
| R8 3 losses in a row -> review | 38 | 58 | 41 | 59 | 26 | 42 |
| skipped: R10 liquidity | 12,227 | 17,725 | 12,227 | 17,725 | 6,488 | 9,424 |
| skipped: R11 earnings blackout | 7 | 5 | 7 | 5 | 7 | 4 |
| skipped: already held (R9/no duplicates) | 393 | 350 | 393 | 351 | 278 | 284 |
| skipped: gapped past limit | 11 | 41 | 11 | 41 | 10 | 46 |
| skipped: no free slot (R2) | 1,198 | 1,713 | 1,196 | 1,708 | 440 | 573 |
| skipped: no price data | 14,163 | 5,783 | 14,163 | 5,783 | 7,652 | 3,226 |
| skipped: paused (R6) | 2 | 92 | 2 | 94 | 0 | 56 |
| skipped: paused (R7) | 0 | 58 | 0 | 58 | 0 | 39 |
| skipped: paused (R8) | 66 | 77 | 67 | 78 | 31 | 44 |
| stopped out on entry day (R13 day trade in a margin account) | 7 | 23 | 7 | 23 | 4 | 14 |

