# Lessons: one post-mortem per closed trade

Newest at the top. Write one after **every** trade, win or lose.

**Judge the process, not the result.** A good decision can lose money, and a bad decision can make money. If you learn only from outcomes, you'll copy lucky mistakes and drop sound ideas after one bad break. Poker players call this mistake "resulting". The 2×2 below keeps the two apart:

| | Good outcome | Bad outcome |
|---|---|---|
| **Good decision** (rules followed, sound thesis) | Deserved win | Bad luck: keep doing it |
| **Bad decision** (rule broken, weak thesis) | Dumb luck: don't repeat it | Deserved loss: fix the process |

## Template

```
### <trade_id> · <TICKER> · <strategy> · exited <YYYY-MM-DD> · <+/-$X.XX> (<+/-X.X%>)
- Expected:            what the checklist said would happen, and by when
- What happened:       price path, news, how the trade ended (target / stop / time / strategy exit)
- Decision quality:    good/bad decision × good/bad outcome, and why
- Rules followed?      list any rule IDs broken (see journal/rules.md) and why
- Keep:                one thing
- Change:              one thing (rule changes only via the rules.md change log, never mid-trade)
```

## Reviews

Full reviews triggered by R7 (total stop) or R8 (3 losses in a row) also go here, under a `### REVIEW <date>` heading.

---

### P-0001 · XLP · S5 · exited 2026-12-21 · +$0.94 (+0.9%)
- Expected:            a bounce within a few days (median backtest hold 4 days; 61-65% winners, avg win about $1.15, avg loss about -$1.90); stop 80.05, target 100.93, time exit day 20
- What happened:       bought Wed 16 Dec 2026 at 87.01 (2-day RSI 0.6, market sideways); range while held 86.86-89.84 (-0.2% / +3.3%); ended by the bounce exit (a close above the 5-day average, sold at the next open) on Mon 21 Dec 2026 at 88.00, day 4. Same dates in SPY: +$5.83; average same-length SPY trade this run: +$4.11
- Decision quality:    good decision × good outcome: a deserved win (mechanical strategy; the code enforces the rules)
- Rules followed?      yes, R1-R14 enforced by the simulator. Rule events while open: none
- Keep:                let the exit run mechanically: Friday's bounce flag became a Monday sell limit (87.36) that filled at the 88.00 open on day 4, the backtest's median hold
- Change:              freeze each evening's issued orders and flag any later restatement: SPY's 18 Dec ex-dividend already restated past SPY comparisons, XLP (probably ex-dividend 21 Dec, the day this trade sold) will be restated next, and a dividend could also add or remove a past signal in the re-simulation (backlog M2; reporting only, no rule change)

### P-0002 · XLV · S5 · exited 2026-12-18 · +$2.17 (+2.2%)
- Expected:            a bounce within a few days (median backtest hold 4 days; 61-65% winners, avg win about $1.15, avg loss about -$1.90); stop 160.14, target 201.92, time exit day 20
- What happened:       bought Wed 16 Dec 2026 at 174.07 (2-day RSI 0.8, market sideways); range while held 173.55-179.33 (-0.3% / +3.0%); ended by the bounce exit (a close above the 5-day average, sold at the next open) on Fri 18 Dec 2026 at 178.21, day 3. Same dates in SPY: +$3.42; average same-length SPY trade this run: +$1.88
- Decision quality:    good decision × good outcome: a deserved win (mechanical strategy; the code enforces the rules)
- Rules followed?      yes, R1-R14 enforced by the simulator. Rule events while open: none
- Keep:                let the bounce exit work mechanically at the next open: it sold on day 3 as designed, and the -2% limit cushion cost nothing (filled at the 178.21 open; the limit was 174.24)
- Change:              report trades from late evenings separately from on-time ones: this order came from the 15 Dec evening and was computed after the 16 Dec open it was meant for, so a real trader could not have placed it (backlog M1; reporting only, no rule change)
