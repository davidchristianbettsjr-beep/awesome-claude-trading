# Improvement round 3 · S3b industry rotation: backtest results (generated)

*Numbers only, written by code/project/tradesim.py. Interpretation is in summary.md. Educational, not financial advice.*

Plan (committed before any data for these ETFs): [2026-12-20-round3-plan.md](../../../research/2026-12-20-round3-plan.md). Spec: [S3b-industry-rotation.md](../../../strategies/mine/S3b-industry-rotation.md). **V1 = run R3-a.** Rules v2: $50 per trade, 10 slots, R10 = actual close > $5 and 20-day average dollar volume > $20M; time exit at the close of day 60. Universe: 18 SPDR S&P industry ETFs. Data: Yahoo daily bars to 2026-12-21. Rebalance every 21 trading days from 2007-01-03. Build 2007-01-01..2015-12-31, test 2016-01-01..2026-12-21 (signal dates; open trades run to their exits). Dollar figures are per **$50** trade.

- **V1 (headline) build period: DOES NOT BEAT SPY after costs**
- **V1 (headline) test period: DOES NOT BEAT SPY after costs**

## Runs (net of 10 bps per side unless it says gross)

| | V1 build | V1 test |
|---|---:|---:|
| trades | 183 | 246 |
| total net $ | 74.07 | -72.79 |
| total gross $ | 92.54 | -48.31 |
| total net % of $500 | 14.81 | -14.56 |
| avg net $ per $50 trade (v2) | 0.40 | -0.30 |
| avg gross $ per trade | 0.51 | -0.20 |
| win rate % | 45.90 | 39.43 |
| avg win $ | 5.30 | 5.09 |
| avg loss $ | -3.75 | -3.80 |
| win/loss size ratio | 1.41 | 1.34 |
| max drawdown $ | -125.62 | -138.18 |
| max drawdown % of $500 | -25.12 | -27.64 |
| longest losing streak | 10 | 10 |
| Sharpe (sleeve) | 0.24 | -0.20 |
| Sharpe x sqrt(years) | 0.72 | -0.66 |
| avg $ deployed | 127.77 | 140.68 |
| trades per year | 20 | 22 |
| matched SPY avg $ per trade | 0.45 | 0.39 |
| excess vs SPY avg $ per trade | -0.05 | -0.68 |
| excess t-stat (naive) | -0.18 | -2.73 |
| SPY buy&hold $ (on $500) | 362.09 | 1,671.92 |
| SPY buy&hold Sharpe | 0.40 | 0.74 |
| SPY buy&hold max drawdown $ | -307.21 | -334.00 |
| exits: stop | 78 | 109 |
| exits: time | 58 | 68 |
| exits: target | 38 | 43 |
| exits: stop (gap) | 9 | 23 |
| exits: end of data (still open) | – | 3 |

## Cost stress, robustness checks and baselines (not used for selection)

| | R3-b V1 @20bps build | R3-b V1 @20bps test | R3-c 12-month look-back build | R3-c 12-month look-back test |
|---|---:|---:|---:|---:|
| trades | 183 | 246 | 176 | 222 |
| total net $ | 55.64 | -97.22 | 58.55 | 9.89 |
| total gross $ | 92.54 | -48.31 | 76.28 | 32.13 |
| total net % of $500 | 11.13 | -19.44 | 11.71 | 1.98 |
| avg net $ per $50 trade (v2) | 0.30 | -0.40 | 0.33 | 0.04 |
| avg gross $ per trade | 0.51 | -0.20 | 0.43 | 0.14 |
| win rate % | 45.36 | 39.43 | 44.89 | 40.99 |
| avg win $ | 5.26 | 4.98 | 5.45 | 5.45 |
| avg loss $ | -3.81 | -3.90 | -3.84 | -3.71 |
| win/loss size ratio | 1.38 | 1.28 | 1.42 | 1.47 |
| max drawdown $ | -129.85 | -151.31 | -128.91 | -91.43 |
| max drawdown % of $500 | -25.97 | -30.26 | -25.78 | -18.29 |
| longest losing streak | 10 | 10 | 14 | 10 |
| Sharpe (sleeve) | 0.18 | -0.27 | 0.20 | 0.03 |
| Sharpe x sqrt(years) | 0.54 | -0.89 | 0.60 | 0.09 |
| avg $ deployed | 127.77 | 140.68 | 116.43 | 130.75 |
| trades per year | 20 | 22 | 19 | 20 |
| matched SPY avg $ per trade | 0.35 | 0.28 | 0.42 | 0.44 |
| excess vs SPY avg $ per trade | -0.05 | -0.68 | -0.09 | -0.40 |
| excess t-stat (naive) | -0.18 | -2.73 | -0.34 | -1.47 |
| SPY buy&hold $ (on $500) | 360.37 | 1,667.58 | 362.09 | 1,671.92 |
| SPY buy&hold Sharpe | 0.40 | 0.74 | 0.40 | 0.74 |
| SPY buy&hold max drawdown $ | -306.91 | -333.67 | -307.21 | -334.00 |
| exits: stop | 78 | 109 | 77 | 96 |
| exits: time | 58 | 68 | 48 | 66 |
| exits: target | 38 | 43 | 41 | 43 |
| exits: stop (gap) | 9 | 23 | 10 | 15 |
| exits: end of data (still open) | – | 3 | – | 2 |

## V1 build: by market condition at entry

| | trades | avg net $ | win rate % | matched SPY avg $ | excess avg $ |
|---|---:|---:|---:|---:|---:|
| down | 53 | -1.11 | 26.42 | -0.92 | -0.19 |
| sideways | 20 | -0.73 | 35.00 | 0.36 | -1.09 |
| up | 110 | 1.34 | 57.27 | 1.13 | 0.21 |

## V1 test: by market condition at entry

| | trades | avg net $ | win rate % | matched SPY avg $ | excess avg $ |
|---|---:|---:|---:|---:|---:|
| down | 35 | 1.74 | 54.29 | 1.36 | 0.39 |
| sideways | 26 | -0.70 | 30.77 | 0.03 | -0.73 |
| up | 185 | -0.63 | 37.84 | 0.25 | -0.88 |

## Skipped signals and rule events

| | V1 build | V1 test | R3-b V1 @20bps build | R3-b V1 @20bps test | R3-c 12-month look-back build | R3-c 12-month look-back test |
|---|---:|---:|---:|---:|---:|---:|
| R8 3 losses in a row -> review | 21 | 34 | 21 | 34 | 20 | 28 |
| skipped: already held (R9/no duplicates) | 114 | 147 | 114 | 147 | 122 | 171 |
| skipped: gapped past limit | 0 | 3 | 0 | 3 | 0 | 3 |
| skipped: paused (R8) | 3 | 0 | 3 | 0 | 2 | 0 |
| stopped out on entry day (R13 day trade in a margin account) | 3 | 0 | 3 | 0 | 1 | 0 |

## Diagnostics on V1's own trades (reported, not part of the verdict)

Universe twin: each trade vs the average same-dates trade in every ETF eligible on its signal day.

| | build | test |
|---|---:|---:|
| trades | 183 | 246 |
| avg net $ | 0.40 | -0.30 |
| universe twin avg $ | 0.22 | 0.11 |
| excess vs universe avg $ | 0.19 | -0.41 |
| excess vs universe t | 0.78 | -1.77 |
| matched SPY avg $ | 0.45 | 0.39 |
| universe twin minus SPY avg $ | -0.24 | -0.28 |
| best ETF (by total excess vs SPY) | XBI | XES |
| its total excess $ | 24.02 | 2.16 |
| excess vs SPY per trade without it | -0.20 | -0.70 |
| trades without it | 162 | 244 |

Eligible ETFs per rebalance day (6-month look-back): median 7, min 1, max 11; days with fewer than 6: 8 of 240.
