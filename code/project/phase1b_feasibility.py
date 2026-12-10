"""
Phase 1b feasibility check for the ETF pullback idea: COUNTS ONLY, NO RETURNS.

Why no returns: Phase 1's event study looked at returns, and the 15-day cut-off
that S1 later used came from it, so S1's backtest was partly contaminated. In
Phase 1b we only check that an idea is *workable* (how often it fires, how often
signals pile up on the same day, how many pass R10), so the whole price history
stays unseen for the Phase 2b backtest.

Universe (fixed before looking at anything): long-lived, liquid US-listed ETFs.
ETFs that closed are not in it (mild survivorship bias; big index/sector ETFs
rarely close).

Candidate signal definitions (round numbers, from the published versions):
  A. close > 200-day SMA and 2-day RSI < 10        (Connors-style)
  B. close > 200-day SMA and close = lowest close of the last 5 days

Run:  python3 -I code/project/phase1b_feasibility.py
Educational only. Not investment advice.
"""
from __future__ import annotations

import sys
import pathlib

import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from data import load_ohlcv  # noqa: E402

ETFS = ["SPY", "QQQ", "IWM", "DIA", "MDY",
        "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "XLRE", "XLC",
        "EFA", "EEM", "TLT", "IEF", "GLD"]


def rsi(close: pd.DataFrame, n: int = 2) -> pd.DataFrame:
    """Wilder's RSI (smoothing factor 1/n)."""
    d = close.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn)


def main():
    px = load_ohlcv(ETFS, start="1999-01-01")
    c, v = px["Close"], px["Volume"]
    # Guard: a failed download once left MDY out silently and changed every count.
    missing = [t for t in ETFS if t not in c or c[t].dropna().empty]
    if missing:
        raise SystemExit(f"No price data for {missing}: re-run when the download works.")
    sma200 = c.rolling(200, min_periods=200).mean()
    trend = c > sma200
    sig = {
        "A: RSI(2) < 10 in uptrend": trend & (rsi(c) < 10),
        "B: 5-day low close in uptrend": trend & (c <= c.rolling(5).min()),
    }
    # R10 at the signal close: price > $5 and 20-day average volume > 1M shares
    r10 = (c > 5) & (v.rolling(20, min_periods=20).mean() > 1e6)
    first = c.apply(lambda s: s.first_valid_index())
    print("First data date per ETF:\n", first.dt.date.to_string(), "\n")
    rows = []
    for name, s in sig.items():
        s = s.fillna(False)
        # a new signal only on the first day of a run (a position would already be open)
        new = s & ~s.shift(1, fill_value=False)
        ok = new & r10.fillna(False)
        per_year = ok.groupby(ok.index.year).sum().sum(axis=1)
        same_day = ok.sum(axis=1)
        days = same_day[same_day > 0]
        rows.append({
            "definition": name,
            "signals (new runs) 2000-2026": int(new.loc["2000":].sum().sum()),
            "pass R10": int(ok.loc["2000":].sum().sum()),
            "per year, median": float(per_year.loc[2000:2026].median()),
            "per year, min": int(per_year.loc[2000:2026].min()),
            "per year, max": int(per_year.loc[2000:2026].max()),
            "days with a signal": int(len(days.loc["2000":])),
            "days with > 5 signals": int((days.loc["2000":] > 5).sum()),
            "max signals one day": int(days.loc["2000":].max()),
        })
        print(name, "- R10-passing signals per year:")
        print(per_year.loc[2000:2026].to_string(), "\n")
    print(pd.DataFrame(rows).set_index("definition").T.to_string())
    blocked = (sig["A: RSI(2) < 10 in uptrend"].fillna(False) & ~r10.fillna(False))
    print("\nR10 blocks (definition A), by ETF, 2000-2026:")
    print(blocked.loc["2000":].sum().loc[lambda s: s > 0].to_string())


if __name__ == "__main__":
    main()
