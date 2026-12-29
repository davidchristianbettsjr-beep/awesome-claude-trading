# Improvement round 4 · S6b opportunistic insider clusters: backtest results (generated)

*Numbers only, written by code/project/tradesim.py. Interpretation is in summary.md. Educational, not financial advice.*

Plan (committed before any 2006-2012 data): [2026-12-28-round4-plan.md](../../../research/2026-12-28-round4-plan.md). Spec: [S6b-opportunistic-insiders.md](../../../strategies/mine/S6b-opportunistic-insiders.md). **V1 = run R4-a (S6b).** Rules v2: $50 per trade, 10 slots, R10 = actual close > $5 and 20-day average dollar volume > $20M; -8% / +16% / day 20; 10 bps per side. Data: SEC insider data sets 2006q1..2012q4 (286,047 qualifying purchase rows); 2006-08 only as the routine look-back; Yahoo daily bars 2008-01-02..2013-06-28; R11 from 8-K Item 2.02 filings. Test period 2009-01-01..2012-12-31 (signal dates; open trades run to their exits). Dollar figures are per **$50** trade.

- **V1 (headline) test period: BEATS SPY after costs (not convincing: t = 2.11 < 3)**

## Runs (net of 10 bps per side unless it says gross)

| | V1 test | R4-b S6 V1 (v2) test |
|---|---:|---:|
| trades | 447 | 457 |
| total net $ | 313.69 | 314.46 |
| total gross $ | 359.06 | 360.84 |
| total net % of $500 | 62.74 | 62.89 |
| avg net $ per $50 trade (v2) | 0.70 | 0.69 |
| avg gross $ per trade | 0.80 | 0.79 |
| win rate % | 51.45 | 52.08 |
| avg win $ | 4.47 | 4.29 |
| avg loss $ | -3.29 | -3.23 |
| win/loss size ratio | 1.36 | 1.33 |
| max drawdown $ | -123.16 | -122.15 |
| max drawdown % of $500 | -24.63 | -24.43 |
| longest losing streak | 16 | 16 |
| Sharpe (sleeve) | 0.90 | 0.91 |
| Sharpe x sqrt(years) | 1.81 | 1.84 |
| avg $ deployed | 277.93 | 290.72 |
| trades per year | 110 | 112 |
| matched SPY avg $ per trade | 0.34 | 0.32 |
| excess vs SPY avg $ per trade | 0.37 | 0.37 |
| excess t-stat (naive) | 2.11 | 2.19 |
| SPY buy&hold $ (on $500) | 355.47 | 355.47 |
| SPY buy&hold Sharpe | 0.69 | 0.69 |
| SPY buy&hold max drawdown $ | -146.89 | -146.89 |
| exits: time | 214 | 230 |
| exits: stop | 138 | 131 |
| exits: target | 81 | 79 |
| exits: stop (gap) | 14 | 17 |

## Cost stress, robustness checks and baselines (not used for selection)

| | R4-c V1 @20bps test | R4-d routine 2 years test |
|---|---:|---:|
| trades | 447 | 404 |
| total net $ | 268.41 | 286.41 |
| total gross $ | 359.06 | 327.43 |
| total net % of $500 | 53.68 | 57.28 |
| avg net $ per $50 trade (v2) | 0.60 | 0.71 |
| avg gross $ per trade | 0.80 | 0.81 |
| win rate % | 51.01 | 52.72 |
| avg win $ | 4.40 | 4.30 |
| avg loss $ | -3.35 | -3.30 |
| win/loss size ratio | 1.31 | 1.30 |
| max drawdown $ | -126.27 | -113.88 |
| max drawdown % of $500 | -25.25 | -22.78 |
| longest losing streak | 16 | 15 |
| Sharpe (sleeve) | 0.77 | 0.86 |
| Sharpe x sqrt(years) | 1.55 | 1.72 |
| avg $ deployed | 277.93 | 255.42 |
| trades per year | 110 | 99 |
| matched SPY avg $ per trade | 0.23 | 0.29 |
| excess vs SPY avg $ per trade | 0.37 | 0.42 |
| excess t-stat (naive) | 2.11 | 2.32 |
| SPY buy&hold $ (on $500) | 353.76 | 355.47 |
| SPY buy&hold Sharpe | 0.69 | 0.69 |
| SPY buy&hold max drawdown $ | -146.74 | -146.89 |
| exits: time | 214 | 204 |
| exits: stop | 138 | 119 |
| exits: target | 81 | 68 |
| exits: stop (gap) | 14 | 13 |

## V1 test: by market condition at entry

| | trades | avg net $ | win rate % | matched SPY avg $ | excess avg $ |
|---|---:|---:|---:|---:|---:|
| down | 157 | 0.52 | 43.31 | 0.41 | 0.11 |
| sideways | 46 | 1.85 | 65.22 | 0.71 | 1.14 |
| up | 244 | 0.60 | 54.10 | 0.22 | 0.38 |

## Skipped signals and rule events

| | V1 test | R4-b S6 V1 (v2) test | R4-c V1 @20bps test | R4-d routine 2 years test |
|---|---:|---:|---:|---:|
| R6 daily loss limit | 5 | 6 | 5 | 5 |
| R8 3 losses in a row -> review | 42 | 41 | 43 | 42 |
| skipped: R10 liquidity | 5,843 | 6,798 | 5,843 | 4,895 |
| skipped: R11 earnings blackout | 5 | 8 | 5 | 5 |
| skipped: already held (R9/no duplicates) | 184 | 192 | 184 | 172 |
| skipped: gapped past limit | 14 | 14 | 14 | 13 |
| skipped: no free slot (R2) | 137 | 164 | 137 | 121 |
| skipped: no price data | 12,419 | 13,753 | 12,419 | 10,584 |
| skipped: paused (R6) | 14 | 16 | 14 | 22 |
| skipped: paused (R8) | 58 | 54 | 58 | 33 |
| stopped out on entry day (R13 day trade in a margin account) | 15 | 14 | 15 | 13 |

## Diagnostics on V1's (R4-a's) own trades (reported, not part of the verdict)

| | value |
|---|---:|
| trades | 447 |
| exits by reason | {'time': 214, 'stop': 138, 'target': 81, 'stop (gap)': 14} |
| also made by R4-b (same stock, same entry day) | 394 |
| excess per trade, 2010-2012 signals only | 0.39 |
| trades from 2010-2012 signals | 319 |
| company with the most excess | EQT (CIK 33213) |
| its total excess $ | 17.38 |
| excess per trade without it | 0.34 |
| trades without it | 435 |

By signal year:

| | trades | net_per_trade | spy_per_trade | excess_per_trade | excess t |
|---|---:|---:|---:|---:|---:|
| 2009 | 128 | 0.80 | 0.48 | 0.32 | 0.86 |
| 2010 | 98 | 1.06 | 0.46 | 0.60 | 1.69 |
| 2011 | 128 | 0.10 | -0.10 | 0.20 | 0.66 |
| 2012 | 93 | 1.01 | 0.60 | 0.41 | 1.17 |


Rule (e) coverage, test period: {'S6b': {'signals': 19125, 'no current ticker': 12131, 'with prices': 6705, 'avg price > $5': 11332, 'avg price > $5, no prices': 6537, 'missing share (rule e)': 0.5768619837627956}, 'S6': {'signals': 21460, 'no current ticker': 13394, 'with prices': 7706, 'avg price > $5': 13018, 'avg price > $5, no prices': 7479, 'missing share (rule e)': 0.5745122138577354}, 'S6b-2y': {'signals': 16253, 'no current ticker': 10324, 'with prices': 5668, 'avg price > $5': 9440, 'avg price > $5, no prices': 5435, 'missing share (rule e)': 0.5757415254237288}}

R11: 209 of 209 stocks traded by R4-a or R4-b had 8-K Item 2.02 dates; without dates: none.
