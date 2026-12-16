# research/

Trade ideas, dated. One file per scan: `YYYY-MM-DD-<topic>.md`, e.g. `2026-12-10-congress-trades.md`.

The repo's existing `/backtest` command also writes strategy specs here as `<short-name>-spec.md`.

[improvement-backlog.md](improvement-backlog.md): how Claude improves the strategies (hypotheses, evidence, test rounds, looks counted).

## Idea template

```
### <TICKER or theme>: <one-line thesis>
- Source:               link + publisher
- Source date:          when the information became PUBLIC (not when the event happened)
- Found on:             date we read it
- Category:             news/earnings · congress · innovation · market condition
- Thesis:               why the price should move, and who is on the other side of the trade
- Catalyst date/window:
- Confidence (1-5):     score + one-line reason
- What would prove it wrong: a specific, checkable event or price level
- Liquidity (R10):      price, 20-day average volume
- Next earnings (R11):
```

**Why "source date" matters:** it is how we avoid look-ahead bias. Say a senator buys a stock on 1 March and the filing appears on 14 April. A backtest may act on that trade only from 15 April, because nobody could know about it earlier.

## Confidence scale

| Score | Meaning |
|---|---|
| 1 | Interesting story, no evidence |
| 2 | Plausible, weak or one-off evidence |
| 3 | Clear catalyst, mixed historical evidence |
| 4 | Clear catalyst, plus evidence that this kind of effect has existed |
| 5 | All of 4, plus it fits the current market condition. Use rarely |

Phase 4 will check whether higher-confidence trades actually did better. If they didn't, the scale needs fixing.
