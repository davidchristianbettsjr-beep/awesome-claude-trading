"""
Earnings calendar helpers.

  calendar(start, end)   all US companies scheduled to report between two dates
                         (Nasdaq's public calendar; dates far ahead are often
                         *estimates* based on last year's date, so re-check
                         them a week before trading)
  next_earnings(ticker)  next report date for one stock, from Yahoo (for rule R11)
  in_blackout(...)       R11: True if an earnings report falls within the next
                         2 trading days (no new position allowed)

Educational only. Not investment advice.
"""
from __future__ import annotations

import json
import pathlib
import time

import numpy as np
import pandas as pd
import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
CACHE = ROOT / "data" / "earnings"
HDR = {"User-Agent": "Mozilla/5.0 (personal research script)", "Accept": "application/json"}


def _money(s):
    try:
        return float(str(s).replace("$", "").replace(",", "").replace("(", "-").replace(")", ""))
    except ValueError:
        return np.nan


def calendar(start, end, max_age_hours: float = 24) -> pd.DataFrame:
    """One row per company per report date. Past dates are cached forever (they don't change);
    future dates are refreshed after `max_age_hours` because they move."""
    CACHE.mkdir(parents=True, exist_ok=True)
    rows = []
    today = pd.Timestamp.today().normalize()
    for d in pd.bdate_range(start, end):
        p = CACHE / f"{d.date()}.json"
        fresh_enough = p.exists() and (d < today - pd.Timedelta(days=7)
                                       or time.time() - p.stat().st_mtime < max_age_hours * 3600)
        if fresh_enough:
            data = json.loads(p.read_text())
        else:
            data = None
            for attempt in range(4):
                try:
                    r = requests.get("https://api.nasdaq.com/api/calendar/earnings",
                                     params={"date": str(d.date())}, headers=HDR, timeout=30)
                    data = ((r.json() or {}).get("data") or {}).get("rows") or []
                    break
                except (requests.RequestException, ValueError):
                    time.sleep(5 * (attempt + 1))
            if data is None:
                print(f"  [earnings] {d.date()} failed, skipped", flush=True)
                continue
            p.write_text(json.dumps(data))
            time.sleep(0.5)
        for x in data:
            rows.append({"date": d, "ticker": x.get("symbol"), "name": x.get("name"),
                         "time": (x.get("time") or "").replace("time-", ""),
                         "market_cap": _money(x.get("marketCap")),
                         "eps_forecast": _money(x.get("epsForecast")),
                         "eps_actual": _money(x.get("eps")),                  # history only
                         "surprise_pct": pd.to_numeric(x.get("surprise"), errors="coerce"),
                         "n_estimates": pd.to_numeric(x.get("noOfEsts"), errors="coerce"),
                         "last_year_date": x.get("lastYearRptDt"),
                         "fiscal_quarter": x.get("fiscalQuarterEnding")})
    return pd.DataFrame(rows)


def next_earnings(ticker: str):
    """Next scheduled earnings date (Timestamp) or None, from Yahoo."""
    import yfinance as yf
    try:
        cal = yf.Ticker(ticker).calendar or {}
        dates = cal.get("Earnings Date") or []
        future = [pd.Timestamp(x) for x in dates if pd.Timestamp(x) >= pd.Timestamp.today().normalize()]
        return min(future) if future else None
    except Exception:
        return None


def in_blackout(entry_day, earnings_day, days: int = 2) -> bool:
    """R11: no NEW position if earnings fall on the entry day or within the next `days` trading days."""
    if earnings_day is None or pd.isna(earnings_day):
        return False
    window = pd.bdate_range(pd.Timestamp(entry_day), periods=days + 1)
    return pd.Timestamp(earnings_day).normalize() in set(window.normalize())


def history(years=None) -> pd.DataFrame:
    """All downloaded history files (data/earnings/history_YYYY.csv), tickers in Yahoo style."""
    files = sorted(CACHE.glob("history_*.csv"))
    if years is not None:
        files = [f for f in files if int(f.stem.split("_")[1]) in set(years)]
    if not files:
        return pd.DataFrame()
    df = pd.concat([pd.read_csv(f, parse_dates=["date"]) for f in files], ignore_index=True)
    df["ticker"] = df["ticker"].astype(str).str.strip().str.upper().str.replace(r"[./]", "-", regex=True)
    return df.drop_duplicates(["date", "ticker"])


def report_dates(years) -> dict:
    """{ticker: sorted numpy datetime64 array} of report dates, for tradesim's R11 check.

    Raises if any requested year has not been downloaded: R11 must never be silently skipped.
    """
    have = {int(f.stem.split("_")[1]) for f in CACHE.glob("history_*.csv")}
    missing = sorted(set(years) - have)
    if missing:
        raise RuntimeError(f"earnings history missing for {missing}: R11 can't be applied yet")
    h = history(years)
    return {t: np.sort(g["date"].values.astype("datetime64[D]")) for t, g in h.groupby("ticker")}
