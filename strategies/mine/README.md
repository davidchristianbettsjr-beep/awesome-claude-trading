<sub>[Strategies](../README.md)</sub>

# My strategies

The rest of `strategies/` is the course's library of 44 published strategies. My own strategies live in this folder so the two don't get mixed up.

**Rule: write the spec before writing any code.** Changing a spec after seeing backtest results counts as a new variant and goes in that spec's "Variants tried" list. This is how we keep count of how many things we tried, which is the main defence against overfitting.

## Index

| # | Strategy | Status | Spec | Backtest |
|---|---|---|---|---|
| | *(none yet: Phase 2)* | | | |
| B | SPY benchmark, same $100 per trade | | | |

## Spec template

```
# <Strategy name>

- Idea in one sentence:
- Why it might work / who loses to us:
- Universe:            which stocks/ETFs, and whether the list has survivorship bias
- Data needed:         each item, plus WHEN it becomes known (e.g. "Senate PTR: on the filing date")
- Entry:               exact condition, checked after the close; fill at next day's open, limit price = ...
- Exit:                target / stop / time / strategy exit; which one wins if two trigger the same day
- Stop:                (R3)
- Sizing:              $100 per trade (R1), max 5 open (R2)
- Market conditions it should work in:
- What result would make me reject it (decided BEFORE testing):
- Parameters, and why they are round numbers:
- Variants tried:      every one, with date
```
