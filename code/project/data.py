"""
Data helpers for my research project (built alongside the course's qtlib.py).

load_ohlcv(): daily Open/High/Low/Close/Volume from Yahoo Finance, split- and
dividend-adjusted, cached on disk under data/ (git-ignored) so repeated runs
are fast and don't hammer Yahoo.

Why OHLCV and not just Close (what qtlib loads)?
  * stops and targets need the day's High and Low to know if they were touched
  * a gap through a stop fills at the Open, not at the stop price
  * the liquidity rule (R10) needs Volume

Educational only. Not investment advice.
"""
from __future__ import annotations

import hashlib
import pathlib
import time

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[2]
CACHE = ROOT / "data" / "cache"
FIELDS = ["Open", "High", "Low", "Close", "Volume"]


def _cache_path(key: str) -> pathlib.Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    return CACHE / f"{hashlib.md5(key.encode()).hexdigest()[:16]}.pkl"


def load_ohlcv(tickers, start="2000-01-01", end=None, max_age_hours=12.0,
               allow_missing=False) -> dict[str, pd.DataFrame]:
    """Return {field: DataFrame[date x ticker]} for Open, High, Low, Close, Volume.

    Prices are adjusted (auto_adjust=True), so Open/High/Low/Close are all on the
    same split/dividend-adjusted basis. Volume is shares traded (unadjusted by Yahoo).
    """
    tickers = sorted(set(tickers))
    key = f"{','.join(tickers)}|{start}|{end}"
    path = _cache_path(key)
    if path.exists() and (time.time() - path.stat().st_mtime) < max_age_hours * 3600:
        return pd.read_pickle(path)

    import yfinance as yf
    raw = yf.download(tickers, start=start, end=end, auto_adjust=True, progress=False,
                      group_by="column", threads=True)
    if raw.empty:
        raise SystemExit("No data downloaded. Check tickers / internet.")
    out = {}
    for f in FIELDS:
        df = raw[f] if isinstance(raw.columns, pd.MultiIndex) else raw[[f]].rename(columns={f: tickers[0]})
        out[f] = df.reindex(columns=tickers).sort_index()
    out["Close"] = out["Close"].dropna(how="all")
    for f in FIELDS:
        out[f] = out[f].reindex(out["Close"].index)
    missing = [t for t in tickers if out["Close"][t].isna().all()]
    if allow_missing and len(missing) > 0.5 * len(tickers):
        raise RuntimeError(f"{len(missing)}/{len(tickers)} tickers empty: probably rate-limited")
    if missing and not allow_missing:
        # Delisted/renamed tickers, or a failed request. Don't cache, so a temporary
        # failure isn't remembered; the caller decides what to do with empty columns.
        print(f"  [data] no prices for: {', '.join(missing[:20])}{' ...' if len(missing) > 20 else ''}")
    else:
        pd.to_pickle(out, path)
    return out


def load_ohlcv_many(tickers, start="2000-01-01", end=None, chunk=80, pause=3.0,
                    max_age_days: float = 3.0, adjusted: bool = True) -> dict[str, pd.DataFrame]:
    """Same as load_ohlcv, for hundreds/thousands of tickers.

    Downloads in polite batches but caches PER TICKER (data/cache/ticker/<T>_<start>.pkl),
    so adding tickers later only downloads the new ones. Tickers Yahoo has no data
    for (delisted/renamed) are cached as empty, so they aren't re-requested every run.
    A batch that comes back mostly empty is treated as rate-limiting and retried.
    adjusted=False gives Yahoo's actual prices (split-adjusted, not dividend-adjusted), cached apart.
    """
    tdir = CACHE / "ticker"
    tdir.mkdir(parents=True, exist_ok=True)
    tickers = sorted(set(tickers))

    def tpath(t):
        return tdir / f"{t}_{start}_{end}{'' if adjusted else '_raw'}.pkl"

    todo = [t for t in tickers if not tpath(t).exists()
            or time.time() - tpath(t).stat().st_mtime > max_age_days * 86400]
    for i in range(0, len(todo), chunk):
        batch = todo[i:i + chunk]
        for attempt in range(4):
            try:
                got = _download(batch, start, end, adjusted)
                empty = [t for t in batch if got["Close"][t].isna().all()]
                if len(empty) > 0.5 * len(batch) and len(batch) >= 10:
                    raise RuntimeError(f"{len(empty)}/{len(batch)} empty: probably rate-limited")
                for t in batch:
                    pd.to_pickle({f: got[f][t] for f in FIELDS}, tpath(t))
                break
            except (RuntimeError, SystemExit) as exc:
                print(f"  [data] batch {i // chunk + 1}: {exc}; waiting {30 * (attempt + 1)}s", flush=True)
                time.sleep(30 * (attempt + 1))
        else:
            print(f"  [data] batch {i // chunk + 1} skipped after 4 attempts", flush=True)
        if i + chunk < len(todo):
            time.sleep(pause)
    cols = {f: {} for f in FIELDS}
    for t in tickers:
        if tpath(t).exists():
            d = pd.read_pickle(tpath(t))
            for f in FIELDS:
                cols[f][t] = d[f]
    out = {f: pd.DataFrame(cols[f]).sort_index() for f in FIELDS}
    idx = out["Close"].dropna(how="all").index
    return {f: out[f].reindex(idx) for f in FIELDS}


def _download(tickers, start, end, adjusted: bool = True) -> dict[str, pd.DataFrame]:
    import yfinance as yf
    raw = yf.download(tickers, start=start, end=end, auto_adjust=adjusted, progress=False,
                      group_by="column", threads=True)
    out = {}
    for f in FIELDS:
        if raw.empty:
            out[f] = pd.DataFrame(columns=tickers)
        else:
            df = raw[f] if isinstance(raw.columns, pd.MultiIndex) else raw[[f]].rename(columns={f: tickers[0]})
            out[f] = df.reindex(columns=tickers).sort_index()
    return out


def load_close(tickers, start="2000-01-01", end=None) -> pd.DataFrame:
    return load_ohlcv(tickers, start, end)["Close"]
