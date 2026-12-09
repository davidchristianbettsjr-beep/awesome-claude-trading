"""
Scan RECENT House stock purchases for trade ideas (Phase 1).

For each purchase filed in the last `days` days:
  member, amount, disclosure delay, committee seats, whether a committee covers
  the stock's sector, how many OTHER members bought the same stock recently
  (a "cluster"), liquidity rule R10, next earnings date (rule R11), and how the
  stock has done vs SPY since the filing became public.

Run:  python code/project/congress_scan.py [days=45]
Educational only. Not investment advice.
"""
from __future__ import annotations

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import pandas as pd

from congress import OUT, attach_committees, committee_related, committees, sector_info, COMMITTEE_SECTORS
from congress_study import load_events
from data import load_ohlcv_many

ROOT = pathlib.Path(__file__).resolve().parents[2]


def scan(days: int = 45, cluster_days: int = 90) -> pd.DataFrame:
    ev = load_events()
    today = pd.Timestamp.today().normalize()
    buys = ev[ev.side == "buy"]
    recent = buys[buys.filing_date >= today - pd.Timedelta(days=days)].copy()

    # cluster: distinct members buying the same ticker (filed within cluster_days)
    window = buys[buys.filing_date >= today - pd.Timedelta(days=cluster_days)]
    n_members = window.groupby("ticker")["member"].nunique()
    recent["members_buying_90d"] = recent.ticker.map(n_members).fillna(1).astype(int)

    # committees (current seats; matched on state + district + last name)
    recent["last"] = recent.member.str.split().str[-1]
    recent = attach_committees(recent, committees())

    # sectors (Nasdaq screener, current listings)
    si = sector_info().set_index("ticker")
    recent["sector"] = recent.ticker.map(si["sector"]).fillna("")
    recent["industry"] = recent.ticker.map(si["industry"]).fillna("")
    recent["market_cap_B"] = (recent.ticker.map(si["market_cap"]) / 1e9).round(1)
    recent["committee_link"] = [committee_related(c, s, i) for c, s, i in
                                zip(recent.committees, recent.sector, recent.industry)]
    names = {k: v[0] for k, v in COMMITTEE_SECTORS.items()}
    recent["relevant_seats"] = recent.committees.fillna("").map(
        lambda s: "; ".join(sorted({names[c] for c in s.split(",") if c in names})))

    # prices: liquidity (R10) and move since the filing became public
    px = load_ohlcv_many(sorted(set(recent.ticker)) + ["SPY"], start="2018-12-01")
    c, o, v = px["Close"], px["Open"], px["Volume"]
    spy_c, spy_o = c["SPY"], o["SPY"]
    rows = []
    for e in recent.itertuples():
        r = {}
        if e.ticker in c and c[e.ticker].notna().any():
            cc = c[e.ticker].dropna()
            r["price"] = round(cc.iloc[-1], 2)
            r["avg_vol_M"] = round(v[e.ticker].reindex(cc.index).iloc[-20:].mean() / 1e6, 2)
            r["R10"] = "pass" if (r["price"] > 5 and r["avg_vol_M"] > 1) else "fail"
            i = c.index.searchsorted(e.filing_date, side="right")        # first day after filing
            if i < len(c.index) and pd.notna(o[e.ticker].iloc[i]):
                r["since_public_%"] = round(100 * (cc.iloc[-1] / o[e.ticker].iloc[i] - 1), 1)
                r["SPY_same_%"] = round(100 * (spy_c.iloc[-1] / spy_o.iloc[i] - 1), 1)
        else:
            r["R10"] = "no data"
        rows.append(r)
    recent = recent.join(pd.DataFrame(rows, index=recent.index))

    # next earnings (R11) from the Nasdaq calendar already downloaded for Phase 1
    cal_path = ROOT / "data" / "earnings" / "calendar_2026-12-09_2027-03-09.csv"
    if cal_path.exists():
        cal = pd.read_csv(cal_path, parse_dates=["date"]).sort_values("date").drop_duplicates("ticker")
        recent["next_earnings"] = recent.ticker.map(cal.set_index("ticker")["date"]).dt.date
    cols = ["filing_date", "tx_date", "lag_days", "member", "party", "ticker", "amount_min", "lots",
            "members_buying_90d", "sector", "industry", "market_cap_B", "relevant_seats", "committee_link",
            "price", "avg_vol_M", "R10", "since_public_%", "SPY_same_%", "next_earnings"]
    out = recent[[c for c in cols if c in recent]].sort_values(["members_buying_90d", "amount_min"], ascending=False)
    out.to_csv(OUT / f"scan_{today.date()}.csv", index=False)
    return out


if __name__ == "__main__":
    days = int(sys.argv[1]) if len(sys.argv) > 1 else 45
    pd.set_option("display.width", 260); pd.set_option("display.max_colwidth", 40); pd.set_option("display.max_rows", 200)
    df = scan(days)
    print(f"House stock purchases filed in the last {days} days: {len(df)} events, {df.ticker.nunique()} tickers, "
          f"{df.member.nunique()} members")
    print(df.to_string(index=False))
