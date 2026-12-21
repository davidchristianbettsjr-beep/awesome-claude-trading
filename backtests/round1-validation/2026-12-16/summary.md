# Improvement round 1: result

Plan, committed before the run: [research/2026-12-16-round1-plan.md](../../../research/2026-12-16-round1-plan.md). Numbers: [results.md](results.md). Code: `code/project/round1_validation.py` (the list), `code/project/round1_test.py` (the test). Educational, not financial advice.

## Verdict: H1 rejected

On 30 ETFs that S5 had never been tested on, 2014 to Dec 2026, with the same rules and costs:

| Run | Trades | Before costs, per trade | After costs, per trade | vs average same-length SPY trade | t | Win rate | Sharpe (SPY 0.66) |
|---|---:|---:|---:|---:|---:|---:|---:|
| R1-a S5 as it is (RSI < 10) | 1,347 | +$0.09 | −$0.12 | −$0.12 | −1.7 | 49% | −0.31 |
| **R1-b H1 (RSI < 5)** | 779 | +$0.02 | −$0.18 | −$0.19 | −2.0 | 51% | −0.36 |
| R1-c H1 at 20 bps per side | 773 | +$0.01 | −$0.39 | −$0.19 | −2.1 | 43% | −0.77 |

The pre-registered decision rule:

- (a) beats SPY: **no**;
- (b) beats today's S5: **no**;
- (c) t ≥ 2: **no**.

H1 is **rejected**. The prediction was a 10% chance of passing everything.

## What round 1 taught (used for the next round)

1. **The "stricter entry = bigger edge" pattern was noise.**
   - On the original 21 ETFs, profit per trade before costs rose steadily as the entry got stricter.
   - On new ETFs it went the other way. Stock funds only: +$0.16 per trade at RSI < 10, but +$0.06 at RSI < 5.
   - A neat-looking pattern in data you've already studied is not evidence. This is why the loop tests on untouched data.
2. **S5's small bounce does carry over to stock ETFs, and costs eat it.**
   - On the 19 stock funds: +$0.16 per trade before costs, close to the +$0.19 on the original 21; 59% winners.
   - After 10 bps per side it is −$0.05.
3. **On bond and cash-like funds, the bounce idea fails outright.**
   - Before costs: −$0.03 per trade; 27% winners.
   - Their dips are too small to pay the costs.
   - Any future pullback strategy should be limited to volatile equity ETFs. That idea comes from this data, so it would need yet another untouched test (H4).
4. **S5's bounce is mostly the market's own bounce.**
   - Compare each S5 trade with SPY held on exactly the same days, both after costs. S5 is about level:
     - +$0.005 per trade on the original 21 (2014–26);
     - −$0.035 on the original 21 (2000–13);
     - −$0.03 on the new ETFs.
   - S5 buys when markets dip, and SPY bounces on those same days. The pick of ETF adds nothing.
5. **That settles H2 without a test.**
   - Under H2, idle cash sits in SPY, so each S5 trade means selling $100 of SPY, holding the ETF and buying SPY back.
   - Against just holding SPY, each swap costs about the same-day difference (about $0) plus two extra SPY trades and SPY's own costs: about **−$0.40 per trade**.
   - At about 100 trades a year, that is roughly −$40 a year on $500. H2 is rejected by arithmetic; no look was spent.

**Where S5 stands:** no parameter tweak fixes it. Its edge before costs is the market's short-term bounce. That bounce is smaller than the costs, and SPY gets it anyway. The only lever left is real costs (H3), which needs real fills.

## Biases and limits

- **Survivorship:** the ETF list comes from today's listings. ETFs that closed after 2013 are missing, which probably flatters dip-buying.
- **Shared history:** the 30 ETFs are new to S5, but they share 2014–2026 with S5's original test period.
- **Data gap (found 2026-12-20, while preparing round 3).**
  - The 2011–13 download used to rank ETFs by 2013 dollar volume came back empty for many funds that did trade then. Examples: IVV, VOO, VWO, VEA, HYG, LQD, TIP, SLV, USO, IJH, IJR, IYR, XBI, XOP, KRE. Each batch checked only SPY as a canary.
  - So the 30 ETFs are the most traded of the 321 funds whose download worked, not of every fund listed in 2011.
  - They were still chosen without any strategy returns, so the test stays out of sample, and H1's rejection stands. The list just isn't exactly what the rule describes.
  - Not re-run: a re-test on a corrected list would be new looks and needs my decision. From round 3 on, every download is checked ticker by ticker.
- **The per-ETF breakdown above is diagnosis only.** Picking the best ETFs from it would be fitting to the data. For example, SMH, IBB and EWT did best, and EWW and FXI worst.

## Looks

This round used 3 looks; the project total is now about 62. H2 was decided without a look.
