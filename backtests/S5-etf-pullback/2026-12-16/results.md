# S5 · ETF pullback in an uptrend: backtest results (generated)

*Numbers only, written by code/project/tradesim.py. Interpretation is in summary.md. Educational, not financial advice.*

Spec: [S5-etf-pullback.md](../../../strategies/mine/S5-etf-pullback.md). Universe: 21 ETFs (SPY, QQQ, IWM, DIA, MDY, XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY, XLRE, XLC, EFA, EEM, TLT, IEF, GLD). Data: Yahoo adjusted daily bars to 2026-12-14. Signals (V1): 7,426 ETF-days with close > 200-day average and 2-day RSI < 10. Benchmark for the verdict: unconditional same-length SPY trades (conventions 6.6); matched SPY trades shown for information. Build 2000-01-01..2013-12-31, test 2014-01-01..2026-12-31.

- **V1 (headline) build period: DOES NOT BEAT SPY after costs [timing benchmark, conventions 6.6]**
- **V1 (headline) test period: DOES NOT BEAT SPY after costs [timing benchmark, conventions 6.6]**

## All four variants, build and test (net of 10 bps per side unless it says gross)

| | V1 build | V1 test | V2 build | V2 test | V3 build | V3 test | V4 build | V4 test |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| trades | 941 | 1,316 | 855 | 1,262 | 1,044 | 1,492 | 954 | 1,438 |
| total net $ | 49.71 | -16.06 | 86.64 | -17.32 | 56.67 | -31.61 | 86.42 | -44.58 |
| total gross $ | 238.20 | 247.37 | 257.98 | 235.30 | 265.80 | 267.03 | 277.58 | 243.22 |
| total net % of $500 | 9.94 | -3.21 | 17.33 | -3.46 | 11.33 | -6.32 | 17.28 | -8.92 |
| avg net $ per $100 trade | 0.05 | -0.01 | 0.10 | -0.01 | 0.05 | -0.02 | 0.09 | -0.03 |
| avg gross $ per trade | 0.25 | 0.19 | 0.30 | 0.19 | 0.25 | 0.18 | 0.29 | 0.17 |
| win rate % | 64.61 | 60.87 | 65.61 | 60.46 | 62.84 | 59.58 | 63.63 | 59.18 |
| avg win $ | 1.19 | 1.10 | 1.17 | 1.09 | 1.23 | 1.17 | 1.21 | 1.16 |
| avg loss $ | -2.02 | -1.75 | -1.94 | -1.70 | -1.93 | -1.77 | -1.87 | -1.75 |
| win/loss size ratio | 0.59 | 0.63 | 0.60 | 0.64 | 0.64 | 0.66 | 0.65 | 0.66 |
| max drawdown $ | -90.31 | -154.96 | -87.05 | -159.10 | -68.80 | -129.58 | -63.16 | -133.72 |
| max drawdown % of $500 | -18.06 | -30.99 | -17.41 | -31.82 | -13.76 | -25.92 | -12.63 | -26.74 |
| longest losing streak | 10 | 8 | 10 | 7 | 11 | 11 | 11 | 11 |
| Sharpe (sleeve) | 0.11 | -0.03 | 0.20 | -0.04 | 0.14 | -0.07 | 0.22 | -0.11 |
| Sharpe x sqrt(years) | 0.40 | -0.12 | 0.73 | -0.13 | 0.51 | -0.26 | 0.81 | -0.38 |
| avg $ deployed | 95.85 | 150.54 | 87.08 | 145.66 | 85.83 | 133.25 | 78.39 | 128.68 |
| trades per year | 67 | 101 | 61 | 97 | 74 | 115 | 68 | 111 |
| matched SPY avg $ per trade | 0.09 | -0.02 | 0.12 | -0.04 | 0.05 | -0.04 | 0.09 | -0.06 |
| excess vs SPY avg $ per trade | -0.04 | 0.00 | -0.02 | 0.03 | 0.00 | 0.01 | -0.00 | 0.03 |
| excess t-stat (naive) | -0.69 | 0.11 | -0.41 | 0.61 | 0.03 | 0.36 | -0.01 | 0.73 |
| uncond. SPY same-length avg $ per trade | -0.12 | -0.00 | -0.12 | 0.00 | -0.14 | -0.04 | -0.14 | -0.04 |
| excess vs uncond. SPY avg $ per trade | 0.18 | -0.01 | 0.22 | -0.01 | 0.19 | 0.02 | 0.23 | 0.01 |
| excess vs uncond. SPY t-stat (naive) | 2.33 | -0.18 | 2.98 | -0.23 | 3.03 | 0.43 | 3.56 | 0.23 |
| SPY buy&hold $ (on $500) | 303.78 | 1,840.59 | 303.78 | 1,840.59 | 303.78 | 1,840.59 | 303.78 | 1,840.59 |
| SPY buy&hold Sharpe | 0.24 | 0.66 | 0.24 | 0.66 | 0.24 | 0.66 | 0.24 | 0.66 |
| SPY buy&hold max drawdown $ | -329.01 | -378.74 | -329.01 | -378.74 | -329.01 | -378.74 | -329.01 | -378.74 |
| exits: strategy | 903 | 1,269 | 824 | 1,220 | 860 | 1,180 | 788 | 1,132 |
| exits: stop | 33 | 37 | 29 | 32 | 158 | 249 | 145 | 244 |
| exits: stop (gap) | 5 | 6 | 2 | 6 | 26 | 57 | 21 | 56 |
| exits: end of data (still open) | – | 4 | – | 4 | – | 4 | – | 4 |
| exits: target | – | – | – | – | – | 2 | – | 2 |

## Cost stress, robustness checks and baselines (not used for selection)

| | V1 @20bps build | V1 @20bps test | V1 no R6-R8 pauses (diagnostic) build | V1 no R6-R8 pauses (diagnostic) test | V1 RSI < 5 build | V1 RSI < 5 test | V1 RSI < 15 build | V1 RSI < 15 test | V1 5-day low build | V1 5-day low test | Baseline: RSI < 10, no trend filter build | Baseline: RSI < 10, no trend filter test |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| trades | 933 | 1,305 | 957 | 1,333 | 523 | 774 | 1,248 | 1,702 | 1,763 | 2,294 | 1,467 | 1,711 |
| total net $ | -143.59 | -277.32 | 94.93 | 7.40 | 102.21 | 39.34 | 9.34 | -55.73 | -57.74 | -100.93 | 240.09 | -24.48 |
| total gross $ | 229.78 | 244.61 | 286.71 | 274.28 | 207.12 | 194.38 | 259.21 | 284.90 | 295.10 | 358.13 | 534.26 | 318.01 |
| total net % of $500 | -28.72 | -55.46 | 18.99 | 1.48 | 20.44 | 7.87 | 1.87 | -11.15 | -11.55 | -20.19 | 48.02 | -4.90 |
| avg net $ per $100 trade | -0.15 | -0.21 | 0.10 | 0.01 | 0.20 | 0.05 | 0.01 | -0.03 | -0.03 | -0.04 | 0.16 | -0.01 |
| avg gross $ per trade | 0.25 | 0.19 | 0.30 | 0.21 | 0.40 | 0.25 | 0.21 | 0.17 | 0.17 | 0.16 | 0.36 | 0.19 |
| win rate % | 57.56 | 54.02 | 64.89 | 61.29 | 66.35 | 62.14 | 62.10 | 59.11 | 59.90 | 59.63 | 64.28 | 59.85 |
| avg win $ | 1.11 | 1.03 | 1.24 | 1.12 | 1.36 | 1.14 | 1.20 | 1.07 | 1.16 | 1.00 | 1.78 | 1.27 |
| avg loss $ | -1.87 | -1.68 | -2.02 | -1.76 | -2.10 | -1.73 | -1.95 | -1.63 | -1.81 | -1.58 | -2.75 | -1.93 |
| win/loss size ratio | 0.59 | 0.62 | 0.62 | 0.64 | 0.65 | 0.66 | 0.62 | 0.66 | 0.64 | 0.63 | 0.65 | 0.66 |
| max drawdown $ | -184.00 | -304.66 | -86.35 | -148.68 | -55.32 | -89.53 | -103.69 | -158.94 | -130.95 | -188.40 | -144.03 | -259.84 |
| max drawdown % of $500 | -36.80 | -60.93 | -17.27 | -29.74 | -11.06 | -17.91 | -20.74 | -31.79 | -26.19 | -37.68 | -28.81 | -51.97 |
| longest losing streak | 10 | 11 | 10 | 8 | 8 | 12 | 13 | 9 | 15 | 15 | 12 | 10 |
| Sharpe (sleeve) | -0.31 | -0.56 | 0.20 | 0.01 | 0.29 | 0.10 | 0.02 | -0.10 | -0.09 | -0.16 | 0.28 | -0.04 |
| Sharpe x sqrt(years) | -1.15 | -2.02 | 0.74 | 0.05 | 1.07 | 0.36 | 0.07 | -0.36 | -0.36 | -0.59 | 1.04 | -0.14 |
| avg $ deployed | 95.00 | 149.59 | 97.10 | 152.16 | 52.74 | 86.86 | 128.26 | 196.62 | 170.64 | 252.72 | 147.03 | 201.75 |
| trades per year | 66 | 100 | 68 | 103 | 37 | 59 | 89 | 131 | 126 | 177 | 104 | 132 |
| matched SPY avg $ per trade | -0.12 | -0.22 | 0.12 | 0.02 | 0.10 | 0.02 | 0.01 | -0.01 | -0.05 | 0.00 | 0.09 | -0.03 |
| excess vs SPY avg $ per trade | -0.03 | 0.00 | -0.02 | -0.01 | 0.10 | 0.03 | -0.00 | -0.02 | 0.01 | -0.05 | 0.07 | 0.01 |
| excess t-stat (naive) | -0.60 | 0.06 | -0.45 | -0.30 | 1.44 | 0.52 | -0.04 | -0.61 | 0.30 | -1.46 | 1.26 | 0.29 |
| uncond. SPY same-length avg $ per trade | -0.32 | -0.20 | -0.12 | -0.00 | -0.12 | -0.01 | -0.12 | 0.00 | -0.13 | -0.01 | -0.12 | 0.00 |
| excess vs uncond. SPY avg $ per trade | 0.17 | -0.01 | 0.22 | 0.01 | 0.32 | 0.06 | 0.13 | -0.03 | 0.09 | -0.04 | 0.29 | -0.02 |
| excess vs uncond. SPY t-stat (naive) | 2.22 | -0.19 | 2.88 | 0.12 | 2.99 | 0.73 | 1.98 | -0.64 | 1.75 | -0.83 | 3.27 | -0.31 |
| SPY buy&hold $ (on $500) | 302.17 | 1,835.92 | 303.78 | 1,840.59 | 303.78 | 1,840.59 | 303.78 | 1,840.59 | 303.78 | 1,840.59 | 303.78 | 1,840.59 |
| SPY buy&hold Sharpe | 0.24 | 0.66 | 0.24 | 0.66 | 0.24 | 0.66 | 0.24 | 0.66 | 0.24 | 0.66 | 0.24 | 0.66 |
| SPY buy&hold max drawdown $ | -328.68 | -378.36 | -329.01 | -378.74 | -329.01 | -378.74 | -329.01 | -378.74 | -329.01 | -378.74 | -329.01 | -378.74 |
| exits: strategy | 895 | 1,258 | 919 | 1,285 | 501 | 747 | 1,201 | 1,649 | 1,698 | 2,233 | 1,363 | 1,643 |
| exits: stop | 33 | 37 | 33 | 38 | 19 | 21 | 41 | 37 | 57 | 46 | 81 | 45 |
| exits: stop (gap) | 5 | 6 | 5 | 6 | 3 | 2 | 6 | 11 | 8 | 10 | 23 | 18 |
| exits: end of data (still open) | – | 4 | – | 4 | – | 4 | – | 5 | – | 5 | – | 5 |

## V1 build: by market condition at entry

| | trades | avg net $ | win rate % | matched SPY avg $ | excess avg $ | uncond. SPY avg $ | excess vs uncond. SPY $ |
|---|---:|---:|---:|---:|---:|---:|---:|
| down | 89 | -0.42 | 55.06 | -0.27 | -0.14 | -0.12 | -0.29 |
| sideways | 72 | 0.33 | 72.22 | 0.03 | 0.30 | -0.13 | 0.46 |
| up | 780 | 0.08 | 65.00 | 0.13 | -0.05 | -0.12 | 0.20 |

## V1 test: by market condition at entry

| | trades | avg net $ | win rate % | matched SPY avg $ | excess avg $ | uncond. SPY avg $ | excess vs uncond. SPY $ |
|---|---:|---:|---:|---:|---:|---:|---:|
| down | 54 | 0.02 | 70.37 | 0.52 | -0.50 | -0.04 | 0.07 |
| sideways | 83 | -0.13 | 55.42 | -0.09 | -0.04 | 0.01 | -0.13 |
| up | 1,179 | -0.01 | 60.81 | -0.04 | 0.03 | -0.00 | -0.01 |

## Skipped signals and rule events

| | V1 build | V1 test | V2 build | V2 test | V3 build | V3 test | V4 build | V4 test | V1 @20bps build | V1 @20bps test | V1 no R6-R8 pauses (diagnostic) build | V1 no R6-R8 pauses (diagnostic) test | V1 RSI < 5 build | V1 RSI < 5 test | V1 RSI < 15 build | V1 RSI < 15 test | V1 5-day low build | V1 5-day low test | Baseline: RSI < 10, no trend filter build | Baseline: RSI < 10, no trend filter test |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| R6 daily loss limit | 3 | 1 | 2 | 1 | 0 | 0 | 0 | 0 | 3 | 1 | 0 | 0 | 1 | 1 | 2 | 2 | 3 | 3 | 9 | 5 |
| R7 total stop -> review | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 |
| R8 3 losses in a row -> review | 47 | 83 | 42 | 79 | 60 | 110 | 54 | 106 | 71 | 104 | 0 | 0 | 27 | 44 | 77 | 116 | 115 | 143 | 87 | 113 |
| skipped: R10 liquidity | 656 | 115 | 494 | 112 | 656 | 116 | 494 | 113 | 656 | 115 | 656 | 115 | 302 | 55 | 1,020 | 177 | 1,679 | 291 | 1,576 | 172 |
| skipped: already held (R9/no duplicates) | 807 | 1,280 | 744 | 1,242 | 715 | 1,106 | 657 | 1,068 | 800 | 1,275 | 815 | 1,291 | 347 | 576 | 1,256 | 1,930 | 1,954 | 2,781 | 1,539 | 2,161 |
| skipped: gapped past limit | 7 | 4 | 7 | 4 | 7 | 3 | 7 | 3 | 7 | 4 | 3 | 3 | 0 | 2 | 7 | 7 | 7 | 6 | 11 | 12 |
| skipped: no free slot (R2) | 870 | 1,139 | 870 | 1,136 | 729 | 876 | 729 | 873 | 845 | 1,126 | 884 | 1,149 | 282 | 356 | 1,541 | 2,077 | 2,788 | 3,992 | 1,814 | 2,625 |
| skipped: paused (R6) | 12 | 0 | 12 | 0 | 0 | 0 | 0 | 0 | 12 | 0 | 0 | 0 | 0 | 0 | 12 | 1 | 13 | 4 | 96 | 57 |
| skipped: paused (R7) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 7 | 0 | 26 |
| skipped: paused (R8) | 22 | 37 | 22 | 35 | 164 | 298 | 163 | 295 | 52 | 60 | 0 | 0 | 6 | 17 | 58 | 142 | 214 | 300 | 117 | 165 |
| skipped: regime filter (down market) | 0 | 0 | 311 | 100 | 0 | 0 | 311 | 101 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| stopped out on entry day (R13 day trade in a margin account) | 1 | 0 | 1 | 0 | 21 | 13 | 20 | 13 | 1 | 0 | 1 | 0 | 1 | 0 | 2 | 0 | 4 | 0 | 7 | 0 |

## V1 holding time

| | mean days held | median | share of exits on the bounce |
|---|---:|---:|---:|
| V1 build | 4.6 | 4 | 96% |
| V1 test | 4.7 | 4 | 96% |
