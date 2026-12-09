"""
S2 · Earnings-surprise drift backtest. Spec: strategies/mine/S2-earnings-surprise-drift.md (written first).

After a report with EPS surprise >= +10% (|forecast| >= $0.10) and a positive two-day reaction
(close E-1 -> close E+1), buy at the open of E+2 ($100), under rules R1-R12 (R11 exempt).

Run:  python code/project/s2_earnings_drift.py [--inspect]
      --inspect prints event counts and the top-ranked events WITHOUT computing any returns
      (used to check data quality before the backtest).
Educational only. Not investment advice.
"""
from __future__ import annotations

import dataclasses
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import tradesim as ts  # noqa: E402
from data import load_ohlcv_many  # noqa: E402
from earnings import history  # noqa: E402
from market_regime import label_regime  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
PERIODS = {"build": ("2014-01-01", "2019-12-31"), "test": ("2020-01-01", "2026-12-31")}
MIN_FC = 0.10


def reports() -> pd.DataFrame:
    h = history()
    h = h[h.ticker.str.fullmatch(r"[A-Z][A-Z\-]{0,5}") & h.eps_forecast.notna() & h.eps_actual.notna()]
    h = h[h.eps_forecast.abs() >= MIN_FC]
    # Data cleaning (spec change list, decided before any returns): Nasdaq leaves its own surprise field empty
    # on rows with placeholder/unit-error actuals (e.g. JMIA 999.00, CNQ 368.52); drop those rows.
    h = h[h.surprise_pct.notna()].copy()
    h["surprise_pct_calc"] = 100 * (h.eps_actual - h.eps_forecast) / h.eps_forecast.abs()
    return h


def signals(h: pd.DataFrame, close: pd.DataFrame, min_surprise: float = 10.0, priority: str = "surprise") -> pd.DataFrame:
    """Event at report date E -> signal at the close of E+1 if the two-day reaction is positive."""
    cal = close.index
    h = h[h.surprise_pct_calc >= min_surprise]
    h = h[h.ticker.isin(close.columns)]
    iE = cal.searchsorted(h.date.values)                       # E, or the next trading day if E wasn't one
    ok = (iE >= 1) & (iE + 1 < len(cal))
    h, iE = h[ok].copy(), iE[ok]
    C = close.to_numpy(float)
    col = close.columns.get_indexer(h.ticker)
    before, after = C[iE - 1, col], C[iE + 1, col]
    h["reaction_pct"] = 100 * (after / before - 1)
    h["signal_date"] = cal[iE + 1]
    h = h[np.isfinite(h.reaction_pct) & (h.reaction_pct > 0)]
    keys = ["signal_date", "surprise_pct_calc", "market_cap", "ticker"] if priority == "surprise" \
        else ["signal_date", "market_cap", "surprise_pct_calc", "ticker"]
    h = h.sort_values(keys, ascending=[True, False, False, True])
    h["priority"] = h.groupby("signal_date").cumcount()
    out = h[["signal_date", "ticker", "priority", "surprise_pct_calc", "reaction_pct", "market_cap"]]
    return out.rename(columns={"surprise_pct_calc": "surprise_pct"}).round({"surprise_pct": 1, "reaction_pct": 2})


def load(h):
    px = load_ohlcv_many(sorted(set(h.ticker) | {"SPY"}), start="2013-10-01")
    cal = px["Close"]["SPY"].dropna().index
    px = {f: df.reindex(cal) for f, df in px.items()}
    regime = label_regime(load_ohlcv_many(["SPY"], start="1993-01-01")["Close"]["SPY"]).reindex(cal)
    return px, regime


def inspect(h, px):
    s = signals(h, px["Close"])
    print("reports with usable forecast, by year:\n", h.groupby(h.date.dt.year).size().to_string())
    print("S2 signals by year:\n", s.groupby(s.signal_date.dt.year).size().to_string())
    print("largest surprises (top of the priority queue):")
    print(h.nlargest(25, "surprise_pct_calc")[["date", "ticker", "name", "eps_forecast", "eps_actual",
                                                "surprise_pct_calc", "surprise_pct", "n_estimates"]].to_string())


def main():
    h = reports()
    px, regime = load(h)
    if "--inspect" in sys.argv:
        return inspect(h, px)
    close = px["Close"]
    sig = signals(h, close)
    res = ts.run_variants(sig, px, PERIODS, regime, earnings=None)          # R11 exempt: earnings-based
    v1 = dataclasses.replace(ts.Config(), **ts.VARIANTS["V1"])
    runs = {
        "V1 @20bps": (sig, dataclasses.replace(v1, cost=0.002)),
        "V1 no R6-R8 pauses (diagnostic)": (sig, dataclasses.replace(v1, **ts.NO_PAUSES)),
        "V1 surprise >= 5%": (signals(h, close, 5.0), v1),
        "V1 surprise >= 20%": (signals(h, close, 20.0), v1),
        "V1 priority by market cap": (signals(h, close, 10.0, "market_cap"), v1),
    }
    for label, (s, cfg) in runs.items():
        for p, (a, b) in PERIODS.items():
            res[(label, p)] = ts.simulate(s, px, cfg, a, b, regime, None)
    n_t = h.ticker.nunique()
    n_px = int(px["Close"].notna().any().sum()) - 1
    hdr = (f"Spec: [S2-earnings-surprise-drift.md](../../../strategies/mine/S2-earnings-surprise-drift.md). "
           f"Events: Nasdaq earnings calendar history ({len(h):,} reports with |forecast| >= ${MIN_FC:.2f}; "
           f"{len(sig):,} pass surprise >= 10% and a positive two-day reaction). "
           f"Tickers with Yahoo prices: {n_px:,} of {n_t:,} (the rest delisted: survivorship bias). "
           f"Prices to {close.index[-1].date()}. "
           f"Build {PERIODS['build'][0]}..{PERIODS['build'][1]}, test {PERIODS['test'][0]}..{PERIODS['test'][1]}.")
    out = ROOT / "backtests" / "S2-earnings-surprise-drift" / pd.Timestamp.today().strftime("%Y-%m-%d")
    m = ts.write_report("S2 · Earnings-surprise drift", res, px, out, hdr)
    for k in [("V1", "build"), ("V1", "test")]:
        print(k, ts.verdict(m[k]))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
