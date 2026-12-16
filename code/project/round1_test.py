"""
Improvement round 1, step 2: test H1 (S5 with 2-day RSI < 5) on the validation ETFs.

Plan, written and committed before this ran: research/2026-12-16-round1-plan.md.
Three runs (3 looks), 1 Jan 2014 to the latest data, same simulator and rules as S5:
  R1-a  S5 V1 as it is (RSI < 10)      reference
  R1-b  H1: RSI < 5                    the hypothesis
  R1-c  H1 at 20 bps per side          cost check
The decision rule (a)/(b)/(c) from the plan is applied at the end, exactly as written.

Run:  python3 -I code/project/round1_test.py
Educational only. Not investment advice.
"""
from __future__ import annotations

import dataclasses
import json
import pathlib
import sys

import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tradesim as ts  # noqa: E402
import s5_etf_pullback as s5  # noqa: E402
from data import load_ohlcv  # noqa: E402
from market_regime import label_regime  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
PERIOD = ("2014-01-01", "2026-12-31")


def main():
    v = json.loads((ROOT / "research" / "2026-12-16-round1-validation-etfs.json").read_text())
    uni = [r["ticker"] for r in v["chosen"]]
    px = load_ohlcv(uni + ["SPY"], start="2011-01-01")
    missing = [t for t in uni + ["SPY"] if t not in px["Close"] or px["Close"][t].dropna().empty]
    if missing:
        raise SystemExit(f"No price data for {missing}: re-run when the download works.")
    cal = px["Close"]["SPY"].dropna().index
    px = {f: df.reindex(cal) for f, df in px.items()}
    regime = label_regime(px["Close"]["SPY"])
    flags = s5.bounce_flags(px["Close"], universe=uni)
    v1 = dataclasses.replace(s5.BASE, **ts.VARIANTS["V1"])
    runs = {
        "R1-a S5 V1 (RSI < 10)": (s5.signals(px["Close"], 10, universe=uni), v1),
        "R1-b H1 (RSI < 5)": (s5.signals(px["Close"], 5, universe=uni), v1),
        "R1-c H1 (RSI < 5) @20bps": (s5.signals(px["Close"], 5, universe=uni), dataclasses.replace(v1, cost=0.002)),
    }
    res = {(k, "test"): ts.simulate(s, px, cfg, *PERIOD, regime, exit_flags=flags) for k, (s, cfg) in runs.items()}
    hdr = (f"Plan (committed before this run): [2026-12-16-round1-plan.md](../../../research/2026-12-16-round1-plan.md). "
           f"Validation universe: {len(uni)} ETFs ({', '.join(uni)}), chosen by `round1_validation.py` without strategy returns. "
           f"Data: Yahoo adjusted daily bars to {px['Close'].index[-1].date()}. Period {PERIOD[0]}..{PERIOD[1]}. "
           f"Benchmark for the verdict: unconditional same-length SPY trades (conventions 6.6).")
    out = ROOT / "backtests" / "round1-validation" / pd.Timestamp.today().strftime("%Y-%m-%d")
    m = ts.write_report("Improvement round 1 · H1 on the validation ETFs", res, px, out, hdr, main_keys=list(res))

    a, b, c = (m[(k, "test")] for k in runs)
    ex = "excess vs uncond. SPY avg $ per trade"
    tt = "excess vs uncond. SPY t-stat (naive)"
    rule_a = (b["avg net $ per $100 trade"] > b["uncond. SPY same-length avg $ per trade"]
              and b["Sharpe (sleeve)"] > b["SPY buy&hold Sharpe"])
    rule_b = b[ex] > a[ex]
    rule_c = b[tt] >= 2
    sharpe_only = (not rule_a and b["avg net $ per $100 trade"] > b["uncond. SPY same-length avg $ per trade"]
                   and rule_b and rule_c)
    for k, mm in zip(runs, (a, b, c)):
        print(f"{k}: trades {mm['trades']}, net/trade {mm.get('avg net $ per $100 trade', float('nan')):+.3f}, "
              f"gross/trade {mm.get('avg gross $ per trade', float('nan')):+.3f}, "
              f"uncond SPY {mm.get('uncond. SPY same-length avg $ per trade', float('nan')):+.3f}, "
              f"excess {mm.get(ex, float('nan')):+.3f} (t {mm.get(tt, float('nan')):.2f}), "
              f"Sharpe {mm.get('Sharpe (sleeve)', float('nan')):.2f} vs SPY {mm['SPY buy&hold Sharpe']:.2f}, "
              f"win {mm.get('win rate %', float('nan')):.1f}%  -> {ts.verdict(mm)}")
    print(f"(a) beats SPY: {rule_a} · (b) beats S5 V1: {rule_b} · (c) t >= 2: {rule_c}")
    print("DECISION:", "PASS" if (rule_a and rule_b and rule_c) else
          "FAILS ONLY ON SHARPE (evidence for H2)" if sharpe_only else "REJECTED")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
