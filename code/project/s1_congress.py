"""
S1 · Congress quick filers backtest. Spec: strategies/mine/S1-congress-quick-filers.md (written first).

Buy (at the next open, $100) stocks that a member of Congress bought and disclosed within 15 days,
under rules R1-R12. House PTRs (congress.py) + Senate PTRs (senate.py), 2019-2026.

Run:  python code/project/s1_congress.py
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
from congress_study import RENAMES  # noqa: E402
from data import load_ohlcv_many  # noqa: E402
from earnings import report_dates  # noqa: E402
from market_regime import label_regime  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
CONG = ROOT / "data" / "congress"
PERIODS = {"build": ("2019-01-01", "2022-12-31"), "test": ("2023-01-01", "2026-12-31")}
QUICK = 15


def purchases() -> pd.DataFrame:
    """One event per chamber + member + ticker + filing date (spec: lag measured from the LATEST lot)."""
    cols = ["chamber", "member", "ticker", "asset_type", "tx_type", "tx_date", "filing_date", "amount_min"]
    parts = []
    for f in ("house_trades.csv", "senate_trades.csv"):
        p = CONG / f
        if p.exists():
            parts.append(pd.read_csv(p, parse_dates=["filing_date", "tx_date"])[cols])
    df = pd.concat(parts, ignore_index=True)
    df = df[(df.asset_type == "ST") & (df.tx_type == "buy")]
    df = df[df.ticker.astype(str).str.fullmatch(r"[A-Z][A-Z\-]{0,5}")]
    df["lag"] = (df.filing_date - df.tx_date).dt.days
    df = df[(df.lag >= 0) & (df.lag <= 400)]                               # drop obvious date typos
    ev = (df.groupby(["chamber", "member", "ticker", "filing_date"], as_index=False)
            .agg(tx_date=("tx_date", "max"), amount_min=("amount_min", "sum"), lots=("lag", "size")))
    ev["lag_days"] = (ev.filing_date - ev.tx_date).dt.days
    ev["px_ticker"] = ev.ticker.map(lambda t: RENAMES.get(t, t))
    return ev


def clusters(ev: pd.DataFrame, window: int = 30) -> pd.DataFrame:
    """Purchases filed when 2+ distinct members have filed buys of the same ticker within `window` days."""
    keep = []
    for t, g in ev.sort_values("filing_date").groupby("px_ticker"):
        d, m = g.filing_date.values, g.member.values
        for k in range(len(g)):
            lo = d[k] - np.timedelta64(window, "D")
            if len(set(m[(d >= lo) & (d <= d[k])])) >= 2:
                keep.append(g.index[k])
    return ev.loc[keep]


def to_signals(ev: pd.DataFrame) -> pd.DataFrame:
    """Priority within a day: more distinct members on that ticker that day, then larger amount, then A-Z."""
    g = (ev.groupby(["filing_date", "px_ticker"], as_index=False)
           .agg(n_members=("member", "nunique"), amount=("amount_min", "sum"),
                chambers=("chamber", lambda s: "+".join(sorted(set(s)))), min_lag=("lag_days", "min")))
    g = g.sort_values(["filing_date", "n_members", "amount", "px_ticker"], ascending=[True, False, False, True])
    g["priority"] = g.groupby("filing_date").cumcount()
    return g.rename(columns={"filing_date": "signal_date", "px_ticker": "ticker"})


def main():
    ev = purchases()
    print(ev.groupby("chamber").size().to_string(), "\nquick (<=15d):", (ev.lag_days <= QUICK).sum())
    px = load_ohlcv_many(sorted(set(ev.px_ticker) | {"SPY"}), start="2018-12-01")
    cal = px["Close"]["SPY"].dropna().index
    px = {f: df.reindex(cal) for f, df in px.items()}
    regime = label_regime(load_ohlcv_many(["SPY"], start="1993-01-01")["Close"]["SPY"]).reindex(cal)
    earn = report_dates(range(2018, 2027))
    quick = to_signals(ev[ev.lag_days <= QUICK])
    res = ts.run_variants(quick, px, PERIODS, regime, earn)
    v1 = dataclasses.replace(ts.Config(), **ts.VARIANTS["V1"])
    runs = {
        "V1 @20bps": (quick, dataclasses.replace(v1, cost=0.002)),
        "V1 no R6-R8 pauses (diagnostic)": (quick, dataclasses.replace(v1, **ts.NO_PAUSES)),
        "V1 lag <= 10d": (to_signals(ev[ev.lag_days <= 10]), v1),
        "V1 lag <= 30d": (to_signals(ev[ev.lag_days <= 30]), v1),
        "V1 entry +1 day": (quick, dataclasses.replace(v1, entry_delay=1)),
        "Senate only, quick, V1": (to_signals(ev[(ev.lag_days <= QUICK) & (ev.chamber == "Senate")]), v1),
        "House only, quick, V1": (to_signals(ev[(ev.lag_days <= QUICK) & (ev.chamber == "House")]), v1),
        "Baseline: all purchases V1": (to_signals(ev), v1),
        "Baseline: clusters (2+ members/30d) V1": (to_signals(clusters(ev)), v1),
    }
    for label, (sig, cfg) in runs.items():
        for p, (a, b) in PERIODS.items():
            res[(label, p)] = ts.simulate(sig, px, cfg, a, b, regime, earn)
    n_tk = ev.px_ticker.nunique()
    n_px = sum(1 for t in set(ev.px_ticker) if t in px["Close"] and px["Close"][t].notna().any())
    hdr = (f"Spec: [S1-congress-quick-filers.md](../../../strategies/mine/S1-congress-quick-filers.md). "
           f"Events: {len(ev):,} purchase events ({', '.join(f'{k} {v:,}' for k, v in ev.chamber.value_counts().items())}); "
           f"{(ev.lag_days <= QUICK).sum():,} filed within {QUICK} days. Tickers with Yahoo prices: {n_px:,} of {n_tk:,} "
           f"(the rest are delisted/merged: survivorship bias). Prices to {cal[-1].date()}. "
           f"Build {PERIODS['build'][0]}..{PERIODS['build'][1]}, test {PERIODS['test'][0]}..{PERIODS['test'][1]}.")
    out = ROOT / "backtests" / "S1-congress-quick-filers" / pd.Timestamp.today().strftime("%Y-%m-%d")
    m = ts.write_report("S1 · Congress quick filers", res, px, out, hdr)
    for k in [("V1", "build"), ("V1", "test")]:
        print(k, ts.verdict(m[k]))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
