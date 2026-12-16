"""
S5 · ETF pullback in an uptrend. Spec: strategies/mine/S5-etf-pullback.md (written first).

After each close, for each of 21 fixed ETFs: close > 200-day average and 2-day RSI < 10 ->
buy at the next open ($100, limit close +2%). Exit on the bounce (a close above the 5-day
average -> sell at the next open, limit close -2%), the stop, the target or day 20.
Judged with the timing benchmark (conventions section 6.6).

Run:  python3 -I code/project/s5_etf_pullback.py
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
from phase1b_feasibility import ETFS, rsi  # noqa: E402  (same universe and RSI as Phase 1b)

ROOT = pathlib.Path(__file__).resolve().parents[2]
PERIODS = {"build": ("2000-01-01", "2013-12-31"), "test": ("2014-01-01", "2026-12-31")}
BASE = ts.Config(bench_mode="timing")


def load(max_age_hours: float = 12.0):
    px = load_ohlcv(ETFS, start="1993-01-01", max_age_hours=max_age_hours)
    missing = [t for t in ETFS if t not in px["Close"] or px["Close"][t].dropna().empty]
    if missing:
        raise SystemExit(f"No price data for {missing}: re-run when the download works.")
    cal = px["Close"]["SPY"].dropna().index
    px = {f: df.reindex(cal) for f, df in px.items()}
    return px, label_regime(px["Close"]["SPY"])


def signals(close: pd.DataFrame, max_rsi: float = 10, trend: bool = True, five_day_low: bool = False,
            universe: list[str] | None = None) -> pd.DataFrame:
    c = close[universe or ETFS]
    r = rsi(c)
    cond = (c <= c.rolling(5, min_periods=5).min()) if five_day_low else (r < max_rsi)
    if trend:
        cond &= c > c.rolling(200, min_periods=200).mean()
    s = cond.fillna(False).stack()
    s = s[s]
    rows = pd.DataFrame({"signal_date": s.index.get_level_values(0), "ticker": s.index.get_level_values(1)})
    rows["rsi2"] = [round(float(r.at[d, t]), 2) for d, t in zip(rows.signal_date, rows.ticker)]
    rows["priority"] = rows["rsi2"]                         # lowest RSI first; ties A-Z (simulator)
    return rows


def bounce_flags(close: pd.DataFrame, universe: list[str] | None = None) -> pd.DataFrame:
    c = close[universe or ETFS]
    return (c > c.rolling(5, min_periods=5).mean()).fillna(False)


def main():
    px, regime = load()
    sig = signals(px["Close"])
    fl = bounce_flags(px["Close"])
    res = ts.run_variants(sig, px, PERIODS, regime, base=BASE, exit_flags=fl)
    v1 = dataclasses.replace(BASE, **ts.VARIANTS["V1"])
    extra = {
        "V1 @20bps": (sig, dataclasses.replace(v1, cost=0.002)),
        "V1 no R6-R8 pauses (diagnostic)": (sig, dataclasses.replace(v1, **ts.NO_PAUSES)),
        "V1 RSI < 5": (signals(px["Close"], 5), v1),
        "V1 RSI < 15": (signals(px["Close"], 15), v1),
        "V1 5-day low": (signals(px["Close"], five_day_low=True), v1),
        "Baseline: RSI < 10, no trend filter": (signals(px["Close"], 10, trend=False), v1),
    }
    for label, (s, cfg) in extra.items():
        for p, (a, b) in PERIODS.items():
            res[(label, p)] = ts.simulate(s, px, cfg, a, b, regime, exit_flags=fl)
    holds = []
    for p in PERIODS:
        t = res[("V1", p)].trades
        holds.append(f"| V1 {p} | {t.hold_days.mean():.1f} | {t.hold_days.median():.0f} | "
                     f"{100 * (t.exit_reason == 'strategy').mean():.0f}% |")
    extra_md = ("## V1 holding time\n\n| | mean days held | median | share of exits on the bounce |\n|---|---:|---:|---:|\n"
                + "\n".join(holds) + "\n")
    hdr = (f"Spec: [S5-etf-pullback.md](../../../strategies/mine/S5-etf-pullback.md). "
           f"Universe: {len(ETFS)} ETFs ({', '.join(ETFS)}). "
           f"Data: Yahoo adjusted daily bars to {px['Close'].index[-1].date()}. "
           f"Signals (V1): {len(sig):,} ETF-days with close > 200-day average and 2-day RSI < 10. "
           f"Benchmark for the verdict: unconditional same-length SPY trades (conventions 6.6); "
           f"matched SPY trades shown for information. "
           f"Build {PERIODS['build'][0]}..{PERIODS['build'][1]}, test {PERIODS['test'][0]}..{PERIODS['test'][1]}.")
    out = ROOT / "backtests" / "S5-etf-pullback" / pd.Timestamp.today().strftime("%Y-%m-%d")
    m = ts.write_report("S5 · ETF pullback in an uptrend", res, px, out, hdr, extra_md=extra_md)
    for k in [("V1", "build"), ("V1", "test")]:
        print(k, ts.verdict(m[k]))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
