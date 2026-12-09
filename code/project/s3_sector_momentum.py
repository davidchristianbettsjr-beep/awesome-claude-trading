"""
S3 · Sector momentum backtest. Spec: strategies/mine/S3-sector-momentum.md (written first).

Every 20 trading days, after the close, rank the eligible Select Sector SPDR ETFs by their
126-day return and buy the top 3 at the next open ($100 each), under rules R1-R12.

Run:  python code/project/s3_sector_momentum.py
Educational only. Not investment advice.
"""
from __future__ import annotations

import dataclasses
import pathlib
import sys

import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import tradesim as ts  # noqa: E402
from data import load_ohlcv  # noqa: E402
from market_regime import label_regime  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "XLRE", "XLC"]
PERIODS = {"build": ("1999-01-01", "2014-12-31"), "test": ("2015-01-01", "2026-12-31")}
TOP, EVERY = 3, 20


def load():
    px = load_ohlcv(SECTORS + ["SPY"], start="1993-01-01")
    cal = px["Close"]["SPY"].dropna().index
    px = {f: df.reindex(cal) for f, df in px.items()}
    return px, label_regime(px["Close"]["SPY"])


def signals(close: pd.DataFrame, lookback: int = 126) -> pd.DataFrame:
    c = close[SECTORS]
    mom = c / c.shift(lookback) - 1
    eligible = mom.notna().sum(axis=1)
    first = eligible[eligible >= TOP].index[0]
    days = close.index[close.index.get_loc(first)::EVERY]       # fixed calendar, set before any result
    rows = []
    for d in days:
        r = mom.loc[d].dropna().sort_values(ascending=False)
        for k, (t, m) in enumerate(r.head(TOP).items()):
            rows.append({"signal_date": d, "ticker": t, "priority": k, "momentum_pct": round(100 * m, 2)})
    return pd.DataFrame(rows)


def main():
    px, regime = load()
    sig = signals(px["Close"])
    res = ts.run_variants(sig, px, PERIODS, regime)
    v1 = dataclasses.replace(ts.Config(), **ts.VARIANTS["V1"])
    for p, (a, b) in PERIODS.items():
        res[("V1 @20bps", p)] = ts.simulate(sig, px, dataclasses.replace(v1, cost=0.002), a, b, regime)
        res[("V1 no R6-R8 pauses (diagnostic)", p)] = ts.simulate(sig, px, dataclasses.replace(v1, **ts.NO_PAUSES), a, b, regime)
        for lb, lab in ((63, "3m"), (252, "12m")):
            res[(f"V1 look-back {lab}", p)] = ts.simulate(signals(px["Close"], lb), px, v1, a, b, regime)
    first = sig.signal_date.min().date()
    hdr = (f"Spec: [S3-sector-momentum.md](../../../strategies/mine/S3-sector-momentum.md). "
           f"Data: Yahoo adjusted daily bars to {px['Close'].index[-1].date()}. "
           f"First rebalance {first} (first day with 3 ETFs having 126 days of history). "
           f"Build {PERIODS['build'][0]}..{PERIODS['build'][1]}, test {PERIODS['test'][0]}..{PERIODS['test'][1]}.")
    out = ROOT / "backtests" / "S3-sector-momentum" / pd.Timestamp.today().strftime("%Y-%m-%d")
    m = ts.write_report("S3 · Sector momentum", res, px, out, hdr)
    for k in [("V1", "build"), ("V1", "test")]:
        print(k, ts.verdict(m[k]))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
