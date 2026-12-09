"""
Market condition labels: up / down / sideways.

THE RULE (set 2026-12-09, round numbers, not tuned):
    up        SPY close > its 200-day average  AND  50-day average > 200-day average
    down      SPY close < its 200-day average  AND  50-day average < 200-day average
    sideways  anything else (the signals disagree: a market that is turning or chopping)
  + CONFIRMATION: the label only changes after the new reading has held for
    5 trading days in a row (otherwise the label flips ~7 times a year around
    the 200-day average, with typical spells of 4-6 days: noise, not regimes).

Variants tried (all judged on flip frequency only, never on returns):
  v1 raw rule, no smoothing ......... 7.4 switches/yr, median spell 4-6 days
  v2 +/-2% band around 200-day avg .. 9.9 switches/yr (worse: two edges to cross)
  v3 5-day confirmation (ADOPTED) ... 2.5 switches/yr, median spells up 202 / down 34 / sideways 18 days

Computed with data up to and including day t's close only, so a label on day t
can be used for a decision made after the close of day t (no look-ahead).

Run:  python code/project/market_regime.py
Educational only. Not investment advice.
"""
from __future__ import annotations

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import numpy as np
import pandas as pd

from data import load_ohlcv

FAST, SLOW, CONFIRM_DAYS = 50, 200, 5


def label_regime(close: pd.Series, confirm: int = CONFIRM_DAYS) -> pd.Series:
    """Up / down / sideways for each day, using only data up to that day."""
    fast = close.rolling(FAST).mean()
    slow = close.rolling(SLOW).mean()
    up = (close > slow) & (fast > slow)
    down = (close < slow) & (fast < slow)
    raw = pd.Series(np.where(up, "up", np.where(down, "down", "sideways")), index=close.index)
    raw = raw.where(slow.notna())           # no label until 200 days of history exist
    if confirm <= 1:
        return raw
    same = pd.Series(True, index=raw.index)
    for k in range(1, confirm):             # looks BACK only: t, t-1, ..., t-(confirm-1)
        same &= raw.eq(raw.shift(k))
    return raw.where(same).ffill().where(raw.notna())


def history_table(close: pd.Series, lab: pd.Series) -> pd.DataFrame:
    """How often each regime occurred, and what SPY did over the NEXT 21 trading days.

    Forward returns start the day AFTER the label (t+1 close to t+22 close) so the
    label could really have been known before the return began.
    """
    fwd = close.shift(-22) / close.shift(-1) - 1
    df = pd.DataFrame({"lab": lab, "fwd": fwd}).dropna()
    daily = close.pct_change()
    rows = {}
    for r in ["up", "sideways", "down"]:
        m = df["lab"] == r
        d = daily.reindex(df.index)[m]
        rows[r] = {
            "% of days": round(100 * m.mean(), 1),
            "avg next-month SPY return %": round(100 * df.loc[m, "fwd"].mean(), 2),
            "% of next months positive": round(100 * (df.loc[m, "fwd"] > 0).mean(), 1),
            "SPY daily vol (annualised) %": round(100 * d.std() * np.sqrt(252), 1),
        }
    return pd.DataFrame(rows).T


def spells(lab: pd.Series) -> pd.DataFrame:
    """Each continuous stretch of one regime: start, end, length in days."""
    lab = lab.dropna()
    grp = (lab != lab.shift()).cumsum()
    s = lab.groupby(grp).agg(["first", "size"])
    s["start"] = lab.index.to_series().groupby(grp.values).first().values
    s["end"] = lab.index.to_series().groupby(grp.values).last().values
    return s.rename(columns={"first": "regime", "size": "days"})[["regime", "start", "end", "days"]]


SECTORS = {"XLK": "Technology", "XLF": "Financials", "XLV": "Health care", "XLE": "Energy",
           "XLI": "Industrials", "XLY": "Consumer discretionary", "XLP": "Consumer staples",
           "XLU": "Utilities", "XLB": "Materials", "XLRE": "Real estate", "XLC": "Communication"}


def main():
    tick = ["SPY", "RSP", "QQQ", "IWM", "^VIX"] + list(SECTORS)
    px = load_ohlcv(tick, start="1993-01-01")
    close = px["Close"]
    spy = close["SPY"].dropna()
    lab = label_regime(spy)

    print("\n=== Regime history, SPY 1993-today (rule: price vs 200d avg + 50d vs 200d avg)")
    print(history_table(spy, lab).to_string())
    sp = spells(lab)
    print("\nMedian spell length (trading days):", sp.groupby("regime")["days"].median().to_dict())
    print("Number of regime switches per year:", round(len(sp) / (len(lab.dropna()) / 252), 1))

    last = spy.index[-1]
    s50, s200 = spy.rolling(FAST).mean().iloc[-1], spy.rolling(SLOW).mean().iloc[-1]
    print(f"\n=== Today ({last.date()})")
    print(f"SPY {spy.iloc[-1]:.2f} | 50d avg {s50:.2f} | 200d avg {s200:.2f} | "
          f"price vs 200d {100*(spy.iloc[-1]/s200-1):+.1f}% | 50d vs 200d {100*(s50/s200-1):+.1f}%")
    print(f"Label: {lab.iloc[-1].upper()}  (current spell began {sp.iloc[-1]['start'].date()}, {sp.iloc[-1]['days']} days)")
    print(f"SPY drawdown from 52-week high: {100*(spy.iloc[-1]/spy.iloc[-252:].max()-1):+.1f}%")
    print(f"SPY return: 1m {100*(spy.iloc[-1]/spy.iloc[-22]-1):+.1f}% | 3m {100*(spy.iloc[-1]/spy.iloc[-64]-1):+.1f}% | 12m {100*(spy.iloc[-1]/spy.iloc[-253]-1):+.1f}%")
    vix = close["^VIX"].dropna()
    print(f"VIX {vix.iloc[-1]:.1f} (1-year median {vix.iloc[-252:].median():.1f}, 5-year 90th pct {vix.iloc[-1260:].quantile(.9):.1f})")
    rsp_spy = (close["RSP"] / close["SPY"]).dropna()
    print(f"Breadth: equal-weight vs cap-weight S&P (RSP/SPY) 3m change {100*(rsp_spy.iloc[-1]/rsp_spy.iloc[-64]-1):+.1f}%  (negative = fewer stocks leading)")
    for t in ["QQQ", "IWM"]:
        c = close[t].dropna()
        print(f"{t}: vs 200d avg {100*(c.iloc[-1]/c.rolling(200).mean().iloc[-1]-1):+.1f}% | 3m {100*(c.iloc[-1]/c.iloc[-64]-1):+.1f}% | label {label_regime(c).iloc[-1]}")

    print("\n=== Sectors (sorted by 3-month return)")
    rows = []
    for t, name in SECTORS.items():
        c = close[t].dropna()
        rows.append({"ETF": t, "sector": name,
                     "1m %": round(100 * (c.iloc[-1] / c.iloc[-22] - 1), 1),
                     "3m %": round(100 * (c.iloc[-1] / c.iloc[-64] - 1), 1),
                     "12m %": round(100 * (c.iloc[-1] / c.iloc[-253] - 1), 1),
                     "vs 200d %": round(100 * (c.iloc[-1] / c.rolling(200).mean().iloc[-1] - 1), 1),
                     "label": label_regime(c).iloc[-1]})
    sec = pd.DataFrame(rows).sort_values("3m %", ascending=False)
    print(sec.to_string(index=False))
    above = (sec["vs 200d %"] > 0).sum()
    print(f"\nSectors above their 200-day average: {above} of {len(sec)}")

    print("\n=== Last 8 regime spells")
    print(sp.tail(8).assign(start=lambda d: d.start.dt.date, end=lambda d: d.end.dt.date).to_string(index=False))


if __name__ == "__main__":
    main()
