<sub>[Backtests](README.md) · [Plan](../PLAN.md) · Specs: [strategies/mine/](../strategies/mine/README.md) · Rules: [journal/rules.md](../journal/rules.md)</sub>

# Phase 2 summary: build and backtest (2026-12-10)

**Verdict: none of the four strategies beats SPY after costs. None qualifies for paper trading under the selection rule written before testing (conventions §6.5).**

- In every test period, simply holding $500 of SPY had a higher Sharpe, and made more dollars, than the strategy's $500 sleeve.
- The two "least bad" (S1 and S2) edged SPY by **18 cents per $100 trade**. That's a t-stat of about 0.5, which is noise.
- The rule says: "If fewer than 2 qualify, the summary says so and you decide." **So this is your decision.** The options are at the end, with my recommendation.

*Educational, not financial advice.*

## The four strategies side by side (V1, test period, net of 10 bps per side)

| | S1 Congress quick filers | S2 Earnings-surprise drift | S3 Sector momentum | S4 FDA first approvals |
|---|---:|---:|---:|---:|
| Test period | 2023–2026 | 2020–2026 | 2015–2026 | 2021–2026 |
| Trades | 238 | 550 | 378 | **15** |
| Average per $100 trade | +$1.07 | +$0.82 | +$0.64 | −$3.76 |
| Matched SPY trades (same days) | +$0.88 | +$0.64 | +$0.79 | +$0.96 |
| **Excess per trade (t-stat)** | **+$0.18 (0.4)** | **+$0.18 (0.5)** | **−$0.15 (−0.8)** | **−$4.71 (−2.6)** |
| Sleeve Sharpe vs $500 SPY held | 0.82 vs **1.04** | 0.59 vs **0.74** | 0.54 vs **0.70** | −0.57 vs **0.76** |
| Sleeve profit vs $500 SPY held | +$254 vs **+$486** | +$453 vs **+$731** | +$241 vs **+$1,628** | −$56 vs **+$542** |
| Max drawdown vs SPY held | −$130 vs −$154 | −$213 vs −$191 | −$56 vs −$331 | −$72 vs −$162 |
| Win rate · avg win / avg loss | 56% · $6.65 / −$6.12 | 48% · $9.15 / −$6.86 | 56% · $3.81 / −$3.46 | 20% · n/a |
| Longest losing streak | 14 | 16 | 6 | 8 |
| Build-period excess per trade | +$0.25 (t 0.6) | −$0.14 (t −0.4) | −$0.10 (t −0.5) | −$7.70 (3 trades) |
| **§6 verdict** | Fails (b): Sharpe | Fails (b), and build < 0 | Fails (a) and (b) | Too few trades, and fails |

Each strategy's own page has the full numbers, the gross figures and the rejection tests: [S1](S1-congress-quick-filers/2026-12-09/summary.md) · [S2](S2-earnings-surprise-drift/2026-12-09/summary.md) · [S3](S3-sector-momentum/2026-12-09/summary.md) · [S4](S4-fda-first-approval/2026-12-09/summary.md).

### Did any other variant rescue one?

**No.**
- §6.5 allows a non-headline variant only if it beat SPY in *both* periods.
- None did. Every variant's sleeve Sharpe was below SPY's in every period.

| Test-period excess per trade (t) | V1 fixed exits | V2 + regime filter | V3 ATR exits | V4 ATR + filter |
|---|---:|---:|---:|---:|
| S1 | +$0.18 (0.4) | +$0.37 (0.8) | +$0.37 (0.9) | +$0.43 (1.0) |
| S2 | +$0.18 (0.5) | −$0.04 (−0.1) | −$0.00 (0.0) | −$0.11 (−0.3) |
| S3 | −$0.15 (−0.8) | −$0.21 (−1.0) | −$0.11 (−0.7) | −$0.14 (−0.8) |
| S4 | −$4.71 | −$4.57 | −$6.96 | −$6.97 |

- S1's V2–V4 look a little better per trade, but their Sharpe is still below SPY's (0.80–0.85 vs 1.04). The best t is 1.0.
- After about 50 looks at the data (next section), a t of 1 is what luck produces routinely.

## Why they didn't beat SPY, in plain language

1. **SPY is a hard benchmark.**
   - It costs almost nothing to hold, it's always fully invested, and US stocks had a strong decade.
   - A $500 sleeve split into five $100 slots is never fully invested, because slots sit empty between trades. S1 and S2 averaged about $360–$395 invested; S3, which holds only 3 sectors, about $160–$230.
   - Each round trip costs about $0.20 per $100.
   - So a strategy needs a real edge just to break even against it.
2. **The edges these ideas are known for are small or gone.**
   - Post-earnings drift (S2) and sector momentum (S3) are famous, published effects.
   - Funds trade them automatically, and what's left for someone buying at the next open is smaller than costs and noise.
3. **The disclosure delay kills the congress idea (S1).**
   - By the time a purchase is public, the information is weeks old.
   - Entering one day later turned S1's small edge negative.
4. **"Sell the news" kills the FDA idea (S4).**
   - Approval dates are known months ahead, so the good news is already in the price.
   - On top of that, survivorship removes half the events (see below).
5. **Your rules shape the result as much as the signals do.** That's not a criticism of the rules; they're what make the risk tolerable. But it's worth seeing:
   - **R2 (5 slots):** S1 and S2 had thousands more signals than slots, so the *priority rule* chose most trades.
   - **R3 (−8% stop):** it stopped out 37% of S2's trades and 11 of S4's 15. It limits damage, but in volatile stocks it also cuts winners off early.
   - **R12 (20-day time exit):** it decided 89% of S3's trades, turning a "hold the strongest sectors" idea into a monthly round trip of costs.

## Up, down and sideways markets

**No reliable pattern.** Every apparent regime effect flips sign between the build and test periods, which is what noise looks like.

| Excess per trade by market condition at entry (V1) | Down: build → test | Sideways: build → test | Up: build → test |
|---|---|---|---|
| S1 | +$0.03 (56) → −$1.72 (11) | +$0.23 (39) → −$0.14 (15) | +$0.33 (160) → +$0.31 (212) |
| S2 | −$0.93 (30) → **+$2.15** (83) | −$0.44 (43) → −$0.68 (51) | −$0.02 (291) → −$0.10 (416) |
| S3 | −$0.01 (76) → +$0.22 (48) | −$0.16 (43) → +$0.62 (33) | −$0.11 (251) → −$0.30 (297) |
| S4 | 1 trade → 1 trade | – | 2 trades → 14 trades |

(Number of trades in brackets.)

- **S2 in down markets (+$2.15) is the kind of number to distrust.** The build period said the opposite (−$0.93).
- If we now built "S2, down markets only", we'd be choosing the rule after seeing the answer. That's exactly how backtests get overfitted.
- **The regime filter (V2: no entries in down markets)** didn't consistently help: it was better for S1, worse for S2 and S3.
- What it reliably does is **shorten the down-market losing runs**. S3's build drawdown fell from −$165 to −$87. That makes it a risk tool, not a profit tool.
- Most trades start in **up** markets (63–93%, depending on strategy and period), so down and sideways results rest on small samples in every strategy.

## Overfitting check

| | Looks at the data | Tuned on results? | Best positive t in test |
|---|---:|---|---:|
| S1 | ~23 (≈10 Phase 1 slices that picked "15 days", 4 variants, 9 checks and baselines) | Phase 1 picked the cut-off; nothing in Phase 2 | 1.3 (clusters baseline) |
| S2 | 9 | No | 0.8 (market-cap priority, a robustness check) |
| S3 | 8 | No | none (every test-period cell is negative) |
| S4 | 8 | No | none |
| **Total** | **≈ 48** | | |

- **What 48 looks means:** with that many tries, luck alone would often turn up a t of about 2 somewhere.
- **The best we found was 1.3.** These results aren't an overfitted mirage hiding a failure. They're a plain failure, honestly measured.
- **The test periods are now used up.** If we change a rule (say, the stop) and re-run S1–S4 on the same years, any improvement is contaminated by what we've already seen. A changed strategy needs **new** data, which in practice means paper trading forward.

## Data lessons

1. **Survivorship bias is not a footnote.**
   - **S4** lost half its events because the acquired biotechs vanished from Yahoo, and the acquired ones are probably the winners.
   - **S2's** earnings calendar lists mostly survivors, so Twitter, SVB, First Republic, Celgene and others are missing. That tilts the results in S2's favour, and it still failed.
   - **S1** is missing prices for 14% of tickers.
   - A free dataset that includes delisted companies would fix this. None was found in Phase 2.
2. **Check what a field means on the date you use it.** openFDA lists a drug's *current* owner, so every approval had to be mapped by hand to the company that held it on approval day.
3. **Clean data before seeing returns.** S2 had placeholder earnings (Jumia "999.00") that would have topped the priority queue. The cleaning rule was written into the spec *before* any S2 return was computed.

## Rule observations for your first monthly review (not changes)

R16 says rule changes go through the change log, never in a rush. These are observations to discuss, not proposals to adopt today:

| Rule | What the backtests showed | Question for you |
|---|---|---|
| **R7** total stop −$150 | It counts from the **start**. S1 (build) fell −$185 from its peak, and S2 (test) fell −$213, but R7 never fired because earlier profits cushioned it. | Did you mean "−$150 from the start" (as decided in Q2) or "−$150 from the best point reached"? The second is stricter. |
| **R8** 3 losses in a row | Fired 28× (S1 build) and 50× (S2 test). For S3, three positions closing on the same day counted as "3 in a row", which skipped a whole month. | Should same-day exits count as one loss? |
| **R10** volume > 1M shares | Share volume isn't comparable across prices or decades. It blocked sector ETFs in 1999–2005 and most small biotechs. | Would dollar volume (e.g. > $20M a day) express your intent better? |
| **R3** −8% stop | Stopped out 37% of S2's trades and 73% of S4's; 3 S4 trades stopped on day 1. ATR-based exits (V3/V4) didn't help. | Fine as a safety rule. It mainly means volatile-stock strategies are a poor fit for your rules. |

## Decision for you: what happens in Phase 3?

Phase 3 was meant to paper-trade "the top 2". By the rules we wrote in advance, there is no top 2.

**(a) Skip paper trading for now; start Phase 1b, a new research round.**
- Look for ideas that fit your rules better (2-day to 4-week holds, liquid names, a −8% stop).
- Candidates from the course library: [short-term reversal](../strategies/equities/short-term-reversal.md), [52-week-high momentum](../strategies/equities/52-week-high.md) and [turn of the month](../strategies/equities/turn-of-the-month.md).
- Honest expectation: they're published too, so the odds are similar to S2 and S3.
- Every new idea would go through specs, then backtest, then this same verdict.

**(b) "Process rehearsal" paper trading of S2 V1 and S1 V1, with an SPY control.**
- The purpose is to practise the machinery, not to find a winner:
  - the daily after-close run and the pre-trade checklist (R15);
  - the trade journal, weekly reports, dashboard and tax ledger;
  - limit orders, and handling R6–R8 pauses live.
- **Rehearsal trades can never count toward G2**, because both strategies already failed the backtest half of G2. We would write that into `rules.md` *before* starting, so a lucky few weeks can't tempt us.
- Pace: S2 makes about 79 trades a year and S1 about 60, so 8 weeks gives roughly 12 and 9 trades. That's enough to practise on, and far too few to judge.
- S1 also needs House and Senate filings checked every day.

**(c) Both, scaled down (my recommendation).**
- Rehearse with **S2 V1 only**, plus the SPY control. S2 has the most trades and the simplest data, and it gets the paper-trading tools built and debugged.
- **At the same time, run Phase 1b.**
- If a Phase 1b idea passes its backtest, it moves into the already-working paper setup. Nothing from the rehearsal carries over toward G2.

**(d) Accept the benchmark.** This is a legitimate outcome, not a failure:
- Every test said a low-cost index fund beat these strategies.
- Many professional researchers end their projects here.
- You could keep learning through options (a)–(c) without committing more than SPY to the idea.

Whatever you choose: **no live trading**. Phase 5 stays locked until G2 is passed and you approve in writing (R17).
