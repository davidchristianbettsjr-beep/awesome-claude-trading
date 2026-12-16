# Improvement round 1 · H1 on the validation ETFs: backtest results (generated)

*Numbers only, written by code/project/tradesim.py. Interpretation is in summary.md. Educational, not financial advice.*

Plan (committed before this run): [2026-12-16-round1-plan.md](../../../research/2026-12-16-round1-plan.md). Validation universe: 30 ETFs (GDX, FXI, EWZ, EWJ, DXJ, EWW, IBB, EWY, SHY, EZU, FXE, EPI, EMB, IGSB, SMH, DBC, FXY, EWH, EWT, DVY, EWC, PFF, BKLN, EWA, FLOT, IGIB, BIL, EWU, DEM, EEMV), chosen by `round1_validation.py` without strategy returns. Data: Yahoo adjusted daily bars to 2026-12-14. Period 2014-01-01..2026-12-31. Benchmark for the verdict: unconditional same-length SPY trades (conventions 6.6).


## Runs (net of 10 bps per side unless it says gross)

| | R1-a S5 V1 (RSI < 10) test | R1-b H1 (RSI < 5) test | R1-c H1 (RSI < 5) @20bps test |
|---|---:|---:|---:|
| trades | 1,347 | 779 | 773 |
| total net $ | -155.46 | -142.52 | -298.69 |
| total gross $ | 113.90 | 13.15 | 9.94 |
| total net % of $500 | -31.09 | -28.50 | -59.74 |
| avg net $ per $100 trade | -0.12 | -0.18 | -0.39 |
| avg gross $ per trade | 0.08 | 0.02 | 0.01 |
| win rate % | 49.37 | 50.58 | 43.21 |
| avg win $ | 1.30 | 1.35 | 1.33 |
| avg loss $ | -1.49 | -1.75 | -1.69 |
| win/loss size ratio | 0.87 | 0.77 | 0.79 |
| max drawdown $ | -236.71 | -161.84 | -305.35 |
| max drawdown % of $500 | -47.34 | -32.37 | -61.07 |
| longest losing streak | 16 | 10 | 18 |
| Sharpe (sleeve) | -0.31 | -0.36 | -0.77 |
| Sharpe x sqrt(years) | -1.10 | -1.30 | -2.75 |
| avg $ deployed | 154.93 | 90.91 | 90.57 |
| trades per year | 104 | 60 | 59 |
| matched SPY avg $ per trade | -0.08 | -0.07 | -0.28 |
| excess vs SPY avg $ per trade | -0.03 | -0.11 | -0.11 |
| excess t-stat (naive) | -0.59 | -1.49 | -1.52 |
| uncond. SPY same-length avg $ per trade | -0.00 | 0.00 | -0.20 |
| excess vs uncond. SPY avg $ per trade | -0.12 | -0.19 | -0.19 |
| excess vs uncond. SPY t-stat (naive) | -1.74 | -1.99 | -2.08 |
| SPY buy&hold $ (on $500) | 1,840.59 | 1,840.59 | 1,835.92 |
| SPY buy&hold Sharpe | 0.66 | 0.66 | 0.66 |
| SPY buy&hold max drawdown $ | -378.74 | -378.74 | -378.36 |
| exits: strategy | 1,295 | 740 | 735 |
| exits: stop (gap) | 26 | 15 | 14 |
| exits: stop | 25 | 24 | 24 |
| exits: end of data (still open) | 1 | – | – |

## Skipped signals and rule events

| | R1-a S5 V1 (RSI < 10) test | R1-b H1 (RSI < 5) test | R1-c H1 (RSI < 5) @20bps test |
|---|---:|---:|---:|
| R6 daily loss limit | 1 | 1 | 1 |
| R7 total stop -> review | 1 | 1 | 2 |
| R8 3 losses in a row -> review | 118 | 67 | 87 |
| skipped: R10 liquidity | 1,164 | 489 | 489 |
| skipped: already held (R9/no duplicates) | 1,254 | 564 | 561 |
| skipped: gapped past limit | 14 | 6 | 8 |
| skipped: no free slot (R2) | 912 | 263 | 259 |
| skipped: paused (R7) | 1 | 0 | 10 |
| skipped: paused (R8) | 109 | 35 | 36 |

