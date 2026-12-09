"""
S4 · FDA first-approval basket backtest. Spec: strategies/mine/S4-fda-first-approval.md (written first).

When a listed company gets its first-ever novel FDA approval, buy at the next open ($100),
under rules R1-R12. Events: code/project/fda_events.py (hand-made sponsor->ticker map).

Run:  python code/project/s4_fda_first_approval.py [--coverage]
Educational only. Not investment advice.
"""
from __future__ import annotations

import dataclasses
import pathlib
import sys

import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import tradesim as ts  # noqa: E402
from data import load_ohlcv_many  # noqa: E402
from earnings import report_dates  # noqa: E402
from fda_events import build  # noqa: E402
from market_regime import label_regime  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
PERIODS = {"build": ("2015-01-01", "2020-12-31"), "test": ("2021-01-01", "2026-12-31")}


def events():
    ev = build()
    ev = ev[ev.ticker.fillna("") != ""].copy()
    ev = ev.sort_values(["date", "ticker"]).drop_duplicates(["date", "ticker"])   # e.g. Mektovi + Braftovi
    return ev


def load(tickers):
    px = load_ohlcv_many(sorted(set(tickers) | {"SPY", "XBI"}), start="2014-01-01")
    cal = px["Close"]["SPY"].dropna().index
    px = {f: df.reindex(cal) for f, df in px.items()}
    spy_long = load_ohlcv_many(["SPY"], start="1993-01-01")["Close"]["SPY"]      # 200-day regime needs history
    return px, label_regime(spy_long).reindex(cal)


def to_signals(ev):
    return pd.DataFrame({"signal_date": ev.date.values, "ticker": ev.ticker.values, "priority": 0,
                         "brand": ev.brand.str[:30].values, "first_approval": ev["first"].values})


def coverage(ev, px):
    """How many events survive each step: listed -> has prices -> passes R10 on the signal day."""
    cal = px["Close"].index
    r10 = ts.r10_ok(px, ts.Config())
    rows = []
    for name, e in (("first approvals", ev[ev["first"] == 1]), ("all novel approvals (baseline)", ev)):
        i = cal.searchsorted(e.date.values)
        ok_i = i < len(cal)
        has = [ok_i[k] and t in px["Close"] and px["Close"][t].iloc[i[k]] > 0 for k, t in enumerate(e.ticker)]
        liq = [h and bool(r10[t].iloc[i[k]]) for k, (h, t) in enumerate(zip(has, e.ticker))]
        rows.append({"events": name, "mapped to a US-listed ticker": len(e), "with Yahoo prices": sum(has),
                     "pass R10 on signal day": sum(liq)})
    return pd.DataFrame(rows).set_index("events")


def main():
    ev = events()
    px, regime = load(ev.ticker)
    cov = coverage(ev, px)
    print(cov.to_string())
    if "--coverage" in sys.argv:
        return
    earn = report_dates(range(2014, 2027))
    first, allv = to_signals(ev[ev["first"] == 1]), to_signals(ev)
    res = ts.run_variants(first, px, PERIODS, regime, earn)
    v1 = dataclasses.replace(ts.Config(), **ts.VARIANTS["V1"])
    for p, (a, b) in PERIODS.items():
        res[("V1 @20bps", p)] = ts.simulate(first, px, dataclasses.replace(v1, cost=0.002), a, b, regime, earn)
        res[("V1 no R6-R8 pauses (diagnostic)", p)] = ts.simulate(first, px, dataclasses.replace(v1, **ts.NO_PAUSES), a, b, regime, earn)
        res[("V1 entry +1 day", p)] = ts.simulate(first, px, dataclasses.replace(v1, entry_delay=1), a, b, regime, earn)
        res[("Baseline: all novel approvals V1", p)] = ts.simulate(allv, px, v1, a, b, regime, earn)
    xbi = []
    for p in PERIODS:
        r = res[("V1", p)]
        if not r.trades.empty:
            t = ts.add_matched(r.trades, px, "XBI")
            xbi.append(f"| V1 {p} | {len(t)} | {t.pnl.mean():.2f} | {t.xbi_pnl.mean():.2f} | {t.excess_vs_xbi.mean():.2f} |")
    extra = ("## Matched XBI (biotech ETF) benchmark\n\n| | trades | avg net $ | matched XBI avg $ | excess vs XBI avg $ |\n"
             "|---|---:|---:|---:|---:|\n" + "\n".join(xbi) + "\n\n## Event coverage (survivorship losses)\n\n"
             + ts.to_markdown(cov) + "\n")
    hdr = (f"Spec: [S4-fda-first-approval.md](../../../strategies/mine/S4-fda-first-approval.md). "
           f"Events: openFDA novel approvals (NME NDAs + new BLAs) with the hand-made map "
           f"[fda_sponsor_tickers.csv](../../../code/project/fda_sponsor_tickers.csv). "
           f"Prices: Yahoo to {px['Close'].index[-1].date()}. R11 uses Nasdaq report dates. "
           f"Build {PERIODS['build'][0]}..{PERIODS['build'][1]}, test {PERIODS['test'][0]}..{PERIODS['test'][1]}.")
    out = ROOT / "backtests" / "S4-fda-first-approval" / pd.Timestamp.today().strftime("%Y-%m-%d")
    m = ts.write_report("S4 · FDA first-approval basket", res, px, out, hdr, extra_md=extra)
    for k in [("V1", "build"), ("V1", "test")]:
        print(k, ts.verdict(m[k]))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
