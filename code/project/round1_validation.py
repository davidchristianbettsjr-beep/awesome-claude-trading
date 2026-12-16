"""
Improvement round 1, step 1: choose the VALIDATION ETF list by a fixed rule, before any test.

The rule (written before running it; see research/2026-12-16-round1-plan.md):
  1. Start from every ETF in the public Nasdaq symbol directories (nasdaqlisted.txt, otherlisted.txt:
     ETF flag = Y, not a test issue). These list ETFs trading TODAY (survivorship: see the plan).
  2. Drop leveraged, inverse and volatility products and ETNs (by issuer and name), and S5's 21 ETFs.
  3. Keep ETFs that already traded on 30 Dec 2011, so there is a 200-day average before 2014.
  4. Rank by average daily dollar volume in 2013, a liquidity measure known when the test period
     (2014 onward) begins.
  5. Walk down that ranking. Skip any ETF whose daily returns move almost in lockstep
     (correlation > 0.95, 2024-2025) with one of S5's 21 or with an ETF already chosen: a near-copy
     (e.g. VOO vs SPY) adds no new information. Stop at 30.
No strategy returns are computed here: only launch dates, volume and co-movement.

Run:  python3 -I code/project/round1_validation.py data/round1/raw
Educational only. Not investment advice.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys
import time

import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from data import _download  # noqa: E402
from phase1b_feasibility import ETFS  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "round1"
N = 30
MAX_CORR = 0.95
LAUNCHED_BY = pd.Timestamp("2011-12-30")
ISSUERS_OUT = re.compile(r"^(ProShares|Direxion|MicroSectors|GraniteShares \d|Leverage Shares|Tradr|T-Rex|Defiance Daily|"
                         r"Volatility Shares|iPath|VelocityShares|Credit Suisse X-Links|ETRACS|UBS AG)", re.I)
NAMES_OUT = re.compile(r"(\b\d(\.\d+)?x\b|\bdaily\b|\bleveraged\b|\binverse\b|\bbear\b|\bbull\b|\bvix\b|"
                       r"\bvolatility\b|\betn\b|exchange traded note)", re.I)


def listed_etfs(raw: pathlib.Path) -> pd.DataFrame:
    a = pd.read_csv(raw / "nasdaqlisted.txt", sep="|", dtype=str)
    a = a[(a["ETF"] == "Y") & (a["Test Issue"] == "N")][["Symbol", "Security Name"]]
    b = pd.read_csv(raw / "otherlisted.txt", sep="|", dtype=str)
    b = b[(b["ETF"] == "Y") & (b["Test Issue"] == "N")][["ACT Symbol", "Security Name"]]
    b.columns = ["Symbol", "Security Name"]
    df = pd.concat([a, b]).dropna()
    df = df[df.Symbol.str.fullmatch(r"[A-Z]{1,5}")]
    return df.drop_duplicates("Symbol").reset_index(drop=True)


def batched(tickers, start, end, chunk=80, pause=2.0) -> dict:
    """Download in batches; SPY rides along in every batch as a rate-limit canary."""
    got = {f: [] for f in ("Close", "Volume")}
    for i in range(0, len(tickers), chunk):
        batch = sorted(set(tickers[i:i + chunk]) | {"SPY"})
        for attempt in range(5):
            d = _download(batch, start, end)
            if d["Close"]["SPY"].notna().sum() > 10:
                break
            print(f"  batch {i // chunk + 1}: canary empty (rate-limited?), waiting {30 * (attempt + 1)}s", flush=True)
            time.sleep(30 * (attempt + 1))
        else:
            raise SystemExit(f"batch {i // chunk + 1} failed 5 times")
        for f in got:
            got[f].append(d[f].drop(columns=["SPY"], errors="ignore"))
        print(f"  batch {i // chunk + 1}/{(len(tickers) + chunk - 1) // chunk}", flush=True)
        time.sleep(pause)
    return {f: pd.concat(v, axis=1) for f, v in got.items()}


def main(raw_dir: str):
    raw = pathlib.Path(raw_dir)
    etfs = listed_etfs(raw)
    n_all = len(etfs)
    out_mask = etfs["Security Name"].str.contains(ISSUERS_OUT) | etfs["Security Name"].str.contains(NAMES_OUT)
    dropped_kind = etfs[out_mask]
    etfs = etfs[~out_mask & ~etfs.Symbol.isin(ETFS)]
    print(f"{n_all} ETFs listed; {len(dropped_kind)} leveraged/inverse/volatility/ETN dropped; "
          f"{len(etfs)} candidates", flush=True)

    cache = OUT / "stageA.pkl"
    if cache.exists():
        a = pd.read_pickle(cache)
    else:
        a = batched(list(etfs.Symbol), "2011-12-01", "2014-01-01")
        pd.to_pickle(a, cache)
    close, vol = a["Close"], a["Volume"]
    launched = close.loc[:LAUNCHED_BY].notna().any()
    dv = (close * vol).loc["2013-01-01":"2013-12-31"].mean()
    stats = pd.DataFrame({"launched_by_2011": launched, "dollar_vol_2013": dv}).dropna()
    stats = stats[stats.launched_by_2011 & (stats.dollar_vol_2013 > 0)].sort_values("dollar_vol_2013", ascending=False)
    print(f"{len(stats)} traded on 30 Dec 2011 with 2013 volume", flush=True)

    top = list(stats.index[:120])
    cache_b = OUT / "stageB.pkl"
    if cache_b.exists():
        b = pd.read_pickle(cache_b)
    else:
        b = batched(top + ETFS, "2024-01-01", "2026-01-01")
        b["Close"] = pd.concat([b["Close"], _download(["SPY"], "2024-01-01", "2026-01-01")["Close"]], axis=1)
        pd.to_pickle(b, cache_b)
    ret = b["Close"].pct_change(fill_method=None).iloc[1:]
    chosen, skipped = [], []
    for t in top:
        if t not in ret or ret[t].count() < 250:
            skipped.append((t, "no 2024-2025 data")); continue
        ref = [x for x in ETFS + chosen if x in ret]
        c = ret[ref].corrwith(ret[t])
        if c.max() > MAX_CORR:
            skipped.append((t, f"near-copy of {c.idxmax()} (correlation {c.max():.3f})")); continue
        chosen.append(t)
        if len(chosen) == N:
            break
    names = etfs.set_index("Symbol")["Security Name"]
    rows = [{"rank_2013_dollar_volume": int(stats.index.get_loc(t)) + 1, "ticker": t, "name": names.get(t, ""),
             "dollar_vol_2013_musd": round(stats.at[t, "dollar_vol_2013"] / 1e6, 1)} for t in chosen]
    res = {"rule": __doc__.split("The rule")[1].split("No strategy")[0].strip(),
           "candidates": len(etfs), "launched_by_2011": len(stats), "chosen": rows,
           "skipped": [{"ticker": t, "why": w, "name": names.get(t, "")} for t, w in skipped]}
    (OUT / "validation.json").write_text(json.dumps(res, indent=1))
    print(pd.DataFrame(rows).to_string(index=False))
    print("\nskipped on the way down:")
    for t, w in skipped:
        print(f"  {t:6s} {names.get(t, '')[:50]:50s} {w}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "data" / "round1" / "raw"))
