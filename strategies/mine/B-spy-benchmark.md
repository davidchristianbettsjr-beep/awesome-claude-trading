<sub>[My strategies](README.md)</sub>

# B · SPY benchmark

**Spec v1, written 2026-12-09, before any backtest.** Decided in Q6 ([rules.md](../../journal/rules.md#decisions-2026-12-09)).

*Educational, not financial advice.*

The question every strategy must answer: **would I have done better just buying SPY?** There are two versions, because they answer two different questions.

## (a) Matched SPY: "did picking *this* stock beat the market over the same days?"

- For every strategy trade, a twin trade of **$100 of SPY**:
  - bought at SPY's open on the strategy trade's entry day;
  - sold on its exit day, at the open if the strategy trade exited at the open (a gap), otherwise at the close.
- **Same costs:** 10 bps per side.
- **Per-trade excess** = strategy trade P/L − twin SPY P/L. Its average and t-stat are the main test of skill.
- Shown for the strategy's own regime breakdown too, because a strategy can look good just from being in the market during up periods.

## (b) $500 SPY buy-and-hold: "would my $500 have been better off doing nothing clever?"

- Buy **$500 of SPY** at the open of the first trading day of each period (build or test), hold it, and sell at the last close.
- One round trip of costs.
- Reported: total $, % return, Sharpe and max drawdown, on the same daily basis as the strategy sleeves.
- **Expect this to win on total dollars** for most strategies. A sleeve with 5 × $100 slots is rarely fully invested, and SPY rose strongly over most of 1999–2026. That's why the *verdict* (conventions §6) compares Sharpe, which doesn't punish idle cash, while the dollar comparison is shown separately and plainly.

## Extra for S4

**Matched XBI** (biotech ETF), same mechanics as (a).
