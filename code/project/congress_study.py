"""
Phase 1 delay test: do House members' stock trades still carry a signal AFTER
the disclosure delay?  (A first look, not the Phase 2 strategy backtest.)

For every House stock purchase (and, as a contrast, every sale):
  insider window : close on the trade date      -> close on the filing date
                   (what the member earned; we can't capture it)
  our window     : OPEN of the first trading day after the filing date
                   -> CLOSE 20 trading days later (and 60, for reference)
All returns are ABNORMAL: stock return minus SPY over exactly the same days.

Two ways to measure:
  1. event average  : mean abnormal return per event, with a naive t-stat
                      (overstates certainty, because events overlap in time)
  2. calendar-time  : every day, equal-weight all open 20-day positions,
                      take the daily abnormal return series, and compute
                      Sharpe and t-stat from it (handles overlap properly)

Run:  python code/project/congress_study.py
Educational only. Not investment advice.
"""
from __future__ import annotations

import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import numpy as np
import pandas as pd

from congress import OUT
from data import load_ohlcv_many

HOLD = 20
# Pure ticker RENAMES: Yahoo keeps the whole price history under the new symbol, so an
# old filing's ticker finds nothing. Used for price lookups only. Mergers where the old
# and new histories belong to different companies (e.g. RTN, LLL) are deliberately NOT here.
RENAMES = {"ANTM": "ELV", "UTX": "RTX", "SQ": "XYZ", "BK": "BNY", "GPS": "GAP", "FLT": "CPAY",
           "PKI": "RVTY", "HFC": "DINO", "HHC": "HHH", "TPX": "SGI", "CTL": "LUMN", "HRS": "LHX",
           "BLL": "BALL", "JEC": "J", "WLTW": "WTW", "NLOK": "GEN", "IIVI": "COHR", "SNE": "SONY",
           "CREE": "WOLF", "RDS-A": "SHEL", "RDS-B": "SHEL", "BHI": "BKR", "ETP": "ET", "TMK": "GL",
           "CTRP": "TCOM", "FB": "META", "DISCA": "WBD"}
COST = 0.002          # round trip: 10 bps in + 10 bps out (qtlib default), on liquid stocks


def load_events(path=OUT / "house_trades.csv") -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["filing_date", "tx_date", "notification_date"])
    df = df[(df.asset_type == "ST") & df.tx_type.isin(["buy", "sell", "sell_partial"])]
    df["side"] = np.where(df.tx_type == "buy", "buy", "sell")
    df = df[df.ticker.str.fullmatch(r"[A-Z][A-Z\-]{0,5}")]          # plain US tickers
    df = df[(df.lag_days >= 0) & (df.lag_days <= 400)]               # drop obvious date typos
    # one event per member + ticker + side + filing (several lots in one report = one decision)
    ev = (df.groupby(["member", "state", "district", "ticker", "side", "filing_date"], as_index=False)
            .agg(tx_date=("tx_date", "min"), amount_min=("amount_min", "sum"), lots=("doc_id", "size")))
    ev["lag_days"] = (ev.filing_date - ev.tx_date).dt.days
    ev["px_ticker"] = ev.ticker.map(lambda t: RENAMES.get(t, t))
    return ev


def _pos(index: pd.DatetimeIndex, day: pd.Timestamp, after: bool) -> int:
    """Index position of the first trading day >= day (after=False) or > day (after=True)."""
    return int(index.searchsorted(day, side="right" if after else "left"))


def event_returns(ev: pd.DataFrame, px: dict) -> pd.DataFrame:
    close, open_ = px["Close"], px["Open"]
    spy_c, spy_o = close["SPY"], open_["SPY"]
    idx = close.index
    out = []
    for e in ev.itertuples():
        if e.px_ticker not in close or close[e.px_ticker].isna().all():
            out.append(None); continue
        c, o = close[e.px_ticker], open_[e.px_ticker]
        i_tx = _pos(idx, e.tx_date, after=False)          # trade date (or next trading day)
        i_fd = _pos(idx, e.filing_date, after=False)      # filing date (or next trading day)
        i_in = _pos(idx, e.filing_date, after=True)       # first trading day AFTER filing: our entry (open)
        r = {"i_in": i_in}
        if i_fd < len(idx) and i_tx < len(idx) and not np.isnan(c.iloc[i_tx]) and not np.isnan(c.iloc[i_fd]):
            r["insider"] = (c.iloc[i_fd] / c.iloc[i_tx] - 1) - (spy_c.iloc[i_fd] / spy_c.iloc[i_tx] - 1)
        for h in (HOLD, 60):
            j = i_in + h - 1
            if j < len(idx) and not np.isnan(o.iloc[i_in]) and not np.isnan(c.iloc[j]):
                r[f"ours_{h}"] = (c.iloc[j] / o.iloc[i_in] - 1) - (spy_c.iloc[j] / spy_o.iloc[i_in] - 1)
                r[f"raw_{h}"] = c.iloc[j] / o.iloc[i_in] - 1
        out.append(r)
    res = pd.DataFrame([x or {} for x in out], index=ev.index)
    return ev.join(res)


def calendar_time(ev: pd.DataFrame, px: dict, side: str = "buy") -> pd.Series:
    """Daily abnormal return of an equal-weight portfolio of all open positions.

    Entry: close of the first trading day after filing (one day later than the
    event study's open entry: slightly conservative). Exit: 20 trading days later.
    """
    close = px["Close"]; idx = close.index
    rets = close.pct_change()
    spy = rets["SPY"]
    held = pd.DataFrame(0.0, index=idx, columns=sorted(set(ev.px_ticker) & set(close.columns)))
    for e in ev[(ev.side == side) & ev.i_in.notna()].itertuples():
        if e.px_ticker not in held:
            continue
        a = int(e.i_in) + 1                      # first return earned: day after the entry close
        held.iloc[a: a + HOLD, held.columns.get_loc(e.px_ticker)] += 1.0
    n = held.sum(axis=1)
    port = (held * rets[held.columns].fillna(0.0)).sum(axis=1) / n.replace(0, np.nan)
    return (port - spy).where(n > 0).dropna()


def summarize(x: pd.Series) -> dict:
    x = x.dropna()
    if len(x) < 5:
        return {"n": len(x)}
    t = x.mean() / (x.std() / math.sqrt(len(x)))
    return {"n": len(x), "mean %": round(100 * x.mean(), 2), "median %": round(100 * x.median(), 2),
            "% beat SPY": round(100 * (x > 0).mean(), 1), "naive t": round(t, 2)}


def main():
    ev = load_events()
    print(f"House stock-trade events 2019-2026: {len(ev)}  (buys {int((ev.side=='buy').sum())}, sells {int((ev.side=='sell').sum())})")
    lag = ev.lag_days
    print(f"Disclosure lag: median {lag.median():.0f} days | 75th pct {lag.quantile(.75):.0f} | "
          f"filed later than the 45-day legal limit: {100*(lag>45).mean():.1f}%")

    tickers = sorted(set(ev.px_ticker)) + ["SPY"]
    px = load_ohlcv_many(tickers, start="2018-12-01")
    have = {t for t in tickers if t in px["Close"] and px["Close"][t].notna().any()}
    print(f"Tickers with Yahoo prices: {len(have)-1} of {len(tickers)-1} "
          f"({100*(len(have)-1)/(len(tickers)-1):.0f}%) - the rest are delisted/renamed (survivorship bias)")

    ev = event_returns(ev, px)
    ev.to_csv(OUT / "house_events_with_returns.csv", index=False)

    print("\n=== Event averages (abnormal = stock minus SPY, same days)")
    rows = {}
    for side in ("buy", "sell"):
        s = ev[ev.side == side]
        rows[f"{side}: insider window (trade->filing)"] = summarize(s["insider"])
        rows[f"{side}: OUR window, 20d after filing"] = summarize(s[f"ours_{HOLD}"])
        rows[f"{side}: OUR window, 20d, net of 0.2% cost"] = summarize(s[f"ours_{HOLD}"] - COST)
        rows[f"{side}: OUR window, 60d after filing"] = summarize(s["ours_60"])
    print(pd.DataFrame(rows).T.to_string())

    b = ev[ev.side == "buy"].copy()
    print("\n=== Buys, our 20-day window, by year of filing")
    print(pd.DataFrame({y: summarize(g[f"ours_{HOLD}"]) for y, g in b.groupby(b.filing_date.dt.year)}).T.to_string())

    print("\n=== Buys, our 20-day window, by size and by delay")
    groups = {
        "amount >= $15,001": b[b.amount_min >= 15001], "amount < $15,001": b[b.amount_min < 15001],
        "filed within 15 days": b[b.lag_days <= 15], "filed 16-45 days": b[(b.lag_days > 15) & (b.lag_days <= 45)],
        "filed late (> 45 days)": b[b.lag_days > 45],
    }
    print(pd.DataFrame({k: summarize(g[f"ours_{HOLD}"]) for k, g in groups.items()}).T.to_string())

    split = pd.Timestamp("2023-01-01")
    print(f"\n=== Calendar-time portfolio (handles overlap). Build period < {split.date()} <= test period")
    for side in ("buy", "sell"):
        ct = calendar_time(ev, px, side)
        for name, part in (("build 2019-2022", ct[ct.index < split]), ("test 2023-2026", ct[ct.index >= split])):
            yrs = len(part) / 252
            sh = part.mean() / part.std() * math.sqrt(252) if part.std() > 0 else float("nan")
            print(f"  {side:4s} {name}: abnormal return {100*part.mean()*252:+.1f}%/yr | Sharpe {sh:.2f} | "
                  f"t-stat {sh*math.sqrt(yrs):.2f} | days {len(part)}")


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    main()
