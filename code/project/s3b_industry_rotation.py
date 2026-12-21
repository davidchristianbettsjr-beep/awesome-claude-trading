"""
S3b · Industry rotation with 3-month holds: improvement round 3.

Spec: strategies/mine/S3b-industry-rotation.md. Plan: research/2026-12-20-round3-plan.md.
Both were committed before any data for these ETFs was downloaded.

Every 21 trading days from the first trading day of 2007, after the close: rank the eligible
SPDR S&P industry ETFs by their 126-day return and buy the top 3 at the next open, $50 each,
if at least 6 are eligible. Each position keeps the -8% stop and the +16% target, with a time
exit at the close of day 60. Rules v2: 10 slots; R10 = actual close > $5 and 20-day average
dollar volume > $20M.

Commands (run with python3 -I):
  universe  names-only check against today's Nasdaq symbol directory
  counts    the data checks for plan section 6: dates and eligible counts, no returns
  run       the round 3 backtest; it refuses until journal/rules.md says v2

Educational only. Not investment advice.
"""
from __future__ import annotations

import dataclasses
import json
import math
import pathlib
import re
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tradesim as ts  # noqa: E402
from data import CACHE, load_ohlcv  # noqa: E402
from market_regime import label_regime  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "round3"
EARLY, LATE = (2005, 2006), (2011,)
UNIVERSE = {t: EARLY for t in ("KBE", "KCE", "KIE", "KRE", "XBI", "XES", "XHB", "XME", "XOP", "XPH", "XRT", "XSD")}
UNIVERSE.update({t: LATE for t in ("XAR", "XHE", "XHS", "XSW", "XTL", "XTN")})
EXTRA: dict = {}        # other funds of the series found by the directory check (plan section 6), launch year unknown

CAL_START = "2007-01-01"
EVERY, TOP, MIN_ELIGIBLE, LOOKBACK, LOOKBACK_12M, HOLD = 21, 3, 6, 126, 252, 60
MIN_PRICE, MIN_DOLLAR_VOL, ADV_DAYS = 5.0, 20e6, 20
BUILD = ("2007-01-01", "2015-12-31")
TEST_START = "2016-01-01"
PX_START = "2005-11-01"
V2 = dataclasses.replace(ts.Config(), stake=50.0, slots=10, hold=HOLD, **ts.VARIANTS["V1"])


def tickers() -> list[str]:
    return sorted(set(UNIVERSE) | set(EXTRA))


def rules_v2(text: str | None = None) -> bool:
    """True once journal/rules.md says v2. The plan makes the backtest wait for it."""
    if text is None:
        text = (ROOT / "journal" / "rules.md").read_text()
    return re.search(r"^\*\*Status: v2\b", text, re.M) is not None


# ---------------------------------------------------------------- universe check (names only)

def fetch_directory(raw: pathlib.Path = RAW / "raw") -> pathlib.Path:
    import requests
    raw.mkdir(parents=True, exist_ok=True)
    for f in ("nasdaqlisted.txt", "otherlisted.txt"):
        r = requests.get(f"https://www.nasdaqtrader.com/dynamic/SymDir/{f}", timeout=60,
                         headers={"User-Agent": "Mozilla/5.0 (personal research script)"})
        r.raise_for_status()
        (raw / f).write_bytes(r.content)
    return raw


def directory_check(raw: pathlib.Path) -> dict:
    """Is each fund listed today as an ETF with 'SPDR S&P' in its name? Which other
    'SPDR S&P' ETFs are listed (so the spec's rule can be applied to them by name)?"""
    from round1_validation import listed_etfs
    names = listed_etfs(raw).set_index("Symbol")["Security Name"]
    found = {t: names.get(t) for t in sorted(UNIVERSE)}
    spdr_sp = names.str.contains(r"\bSPDR S&P\b", regex=True)
    return {"found": found,
            "missing": [t for t, n in found.items() if n is None],
            "not_spdr_sp": [t for t, n in found.items() if n is not None and "SPDR S&P" not in n],
            "other_spdr_sp": names[spdr_sp & ~names.index.isin(list(UNIVERSE))].sort_index().to_dict()}


# ---------------------------------------------------------------- prices

def raw_close(tks: list[str], start: str = PX_START, max_age_hours: float = 12.0) -> pd.DataFrame:
    """Actual closes (split-adjusted, not dividend-adjusted) for R10's dollar volume. Cached."""
    path = CACHE / f"s3b_raw_close_{start}.pkl"
    if path.exists() and time.time() - path.stat().st_mtime < max_age_hours * 3600:
        df = pd.read_pickle(path)
        if set(tks) <= set(df.columns):
            return df[sorted(tks)]
    import yfinance as yf
    raw = yf.download(sorted(tks), start=start, auto_adjust=False, progress=False, group_by="column", threads=True)
    df = raw["Close"]
    if not isinstance(df, pd.DataFrame):
        df = df.to_frame(sorted(tks)[0])
    df = df.reindex(columns=sorted(tks)).sort_index()
    CACHE.mkdir(parents=True, exist_ok=True)
    pd.to_pickle(df, path)
    return df


def download_check(px: dict, rc: pd.DataFrame, launch: dict, max_gap: int = 5) -> None:
    """Plan section 1: stop unless SPY has every day and every fund starts in its launch year
    with no gap longer than max_gap trading days (round 1's download once came back empty)."""
    problems = []
    if px["Close"]["SPY"].isna().any():
        problems.append("SPY has missing days")
    for t, years in launch.items():
        c = px["Close"][t] if t in px["Close"] else pd.Series(dtype=float)
        first = c.first_valid_index()
        if first is None:
            problems.append(f"{t}: no prices")
            continue
        if years and first.year not in years:
            problems.append(f"{t}: first price {first.date()}, expected in {'/'.join(map(str, years))}")
        miss = c.loc[first:].isna()
        runs = miss.groupby((~miss).cumsum()).sum()
        if len(runs) and runs.max() > max_gap:
            problems.append(f"{t}: a gap of {int(runs.max())} trading days")
        r = rc[t].loc[first:] if t in rc else pd.Series(dtype=float)
        if r.isna().sum() > max_gap:
            problems.append(f"{t}: {int(r.isna().sum())} missing actual closes")
    if problems:
        raise SystemExit("Download check failed:\n  " + "\n  ".join(problems))


def prices(tks: list[str] | None = None, start: str = PX_START):
    tks = sorted(tks or tickers())
    px = load_ohlcv(tks + ["SPY"], start=start)
    cal = px["Close"]["SPY"].dropna().index
    px = {f: df.reindex(cal) for f, df in px.items()}
    rc = raw_close(tks, start).reindex(cal)
    download_check(px, rc, {t: UNIVERSE.get(t) for t in tks})
    return px, rc


# ---------------------------------------------------------------- the rule

def rebalance_days(cal: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """The first trading day of 2007, then every 21 trading days (fixed in advance)."""
    return cal[cal >= pd.Timestamp(CAL_START)][::EVERY]


def eligibility(px: dict, rc: pd.DataFrame, lookback: int = LOOKBACK):
    """(eligible, r10): enough history for the look-back AND R10 v2 at that close. No returns used."""
    tks = [t for t in px["Close"].columns if t != "SPY"]
    c = px["Close"][tks]
    hist = c.notna() & c.shift(lookback).notna()
    dollar_vol = (rc[tks] * px["Volume"][tks]).rolling(ADV_DAYS, min_periods=ADV_DAYS).mean()
    r10 = (rc[tks] > MIN_PRICE) & (dollar_vol > MIN_DOLLAR_VOL)
    return hist & r10, r10


def r10_mask(px: dict, rc: pd.DataFrame) -> pd.DataFrame:
    """R10 v2 for the simulator, on all of px's columns (SPY is never traded: False)."""
    _, r10 = eligibility(px, rc)
    return r10.reindex(columns=px["Close"].columns).fillna(False).astype(bool)


def signals(px: dict, rc: pd.DataFrame, lookback: int = LOOKBACK):
    """(signals, days): the top 3 eligible ETFs by look-back return on each rebalance day with
    at least 6 eligible. Ties go alphabetically. days = eligible count per rebalance day."""
    elig, _ = eligibility(px, rc, lookback)
    c = px["Close"][elig.columns]
    mom = c / c.shift(lookback) - 1
    rows, days = [], []
    for d in rebalance_days(px["Close"].index):
        ok = elig.loc[d]
        names = sorted(ok.index[ok.to_numpy(bool)])
        days.append({"date": d, "eligible": len(names)})
        if len(names) < MIN_ELIGIBLE:
            continue
        r = pd.DataFrame({"ticker": names, "mom": mom.loc[d, names].to_numpy(float)})
        r = r.sort_values(["mom", "ticker"], ascending=[False, True]).head(TOP)
        for k, row in enumerate(r.itertuples(index=False)):
            rows.append({"signal_date": d, "ticker": row.ticker, "priority": k,
                         "momentum_pct": round(100 * row.mom, 2), "n_eligible": len(names),
                         "eligible": ",".join(names)})
    cols = ["signal_date", "ticker", "priority", "momentum_pct", "n_eligible", "eligible"]
    return pd.DataFrame(rows, columns=cols), pd.DataFrame(days)


# ---------------------------------------------------------------- diagnostics

def universe_twin(trades: pd.DataFrame, px: dict, cost: float, stake: float) -> pd.DataFrame:
    """Each trade vs the average same-dates trade in every ETF eligible on its signal day
    (bought at the entry open, sold like the matched SPY twin, same costs)."""
    tr = trades.copy()
    if tr.empty:
        return tr.assign(universe_pnl=[], excess_vs_universe=[])
    O, C = px["Open"], px["Close"]
    vals = []
    for t in tr.itertuples(index=False):
        names = t.eligible.split(",")
        buy = O.loc[t.entry_date, names].to_numpy(float) * (1 + cost)
        sell = (O if t.exit_at_open else C).loc[t.exit_date, names].to_numpy(float) * (1 - cost)
        vals.append(float(np.nanmean(stake * (sell / buy - 1))))
    tr["universe_pnl"] = vals
    tr["excess_vs_universe"] = tr["pnl"] - tr["universe_pnl"]
    return tr


def tstat(x: pd.Series) -> float:
    x = pd.Series(x).dropna()
    return float(x.mean() / (x.std() / math.sqrt(len(x)))) if len(x) > 1 and x.std() > 0 else float("nan")


def without_best(trades: pd.DataFrame, col: str = "excess_vs_spy"):
    """(ticker, its total excess, mean excess per trade without it, trades left)."""
    by = trades.groupby("ticker")[col].sum()
    best = by.idxmax()
    rest = trades.loc[trades.ticker != best, col]
    return best, float(by.max()), float(rest.mean()), int(len(rest))


# ---------------------------------------------------------------- commands

def cmd_universe():
    raw = fetch_directory()
    chk = directory_check(raw)
    for t, n in chk["found"].items():
        print(f"  {t:5s} {n or 'NOT LISTED'}")
    print("missing:", chk["missing"] or "none", "| name without 'SPDR S&P':", chk["not_spdr_sp"] or "none")
    print(f"other listed ETFs with 'SPDR S&P' in the name ({len(chk['other_spdr_sp'])}):")
    for t, n in chk["other_spdr_sp"].items():
        print(f"  {t:5s} {n}")
    RAW.mkdir(parents=True, exist_ok=True)
    (RAW / "universe_check.json").write_text(json.dumps(chk, indent=1))


def cmd_counts():
    """Plan section 6: dates and eligible counts only. No return is computed here."""
    px, rc = prices()
    cal = px["Close"].index
    days = rebalance_days(cal)
    e6, r10 = eligibility(px, rc, LOOKBACK)
    e12, _ = eligibility(px, rc, LOOKBACK_12M)
    n6, n12 = e6.loc[days].sum(axis=1), e12.loc[days].sum(axis=1)
    funds = []
    for t in e6.columns:
        c = px["Close"][t]
        first_r10 = r10[t].idxmax() if r10[t].any() else None
        first_e = e6[t].idxmax() if e6[t].any() else None
        funds.append({"ticker": t, "first price": c.first_valid_index().date(),
                      "first R10 pass": first_r10.date() if first_r10 is not None else None,
                      "first eligible (6m)": first_e.date() if first_e is not None else None,
                      "share of rebalance days eligible": round(float(e6.loc[days, t].mean()), 3),
                      "passes R10 on the last day": bool(r10[t].iloc[-1])})
    f = pd.DataFrame(funds).set_index("ticker")
    yr = pd.DataFrame({"rebalance days": n6.groupby(n6.index.year).size(),
                       "eligible min": n6.groupby(n6.index.year).min(),
                       "eligible median": n6.groupby(n6.index.year).median(),
                       "eligible max": n6.groupby(n6.index.year).max(),
                       "days with < 6 (6m)": (n6 < MIN_ELIGIBLE).groupby(n6.index.year).sum(),
                       "days with < 6 (12m)": (n12 < MIN_ELIGIBLE).groupby(n12.index.year).sum()})
    per = {}
    for p, (a, b) in {"build": BUILD, "test": (TEST_START, str(cal[-1].date()))}.items():
        m = (days >= pd.Timestamp(a)) & (days <= pd.Timestamp(b))
        per[p] = {"rebalance days": int(m.sum()), "with >= 6 eligible (6m)": int((n6[m] >= MIN_ELIGIBLE).sum()),
                  "with >= 6 eligible (12m)": int((n12[m] >= MIN_ELIGIBLE).sum())}
    pd.set_option("display.width", 200)
    print(f"Prices {cal[0].date()}..{cal[-1].date()}; {len(e6.columns)} funds; first rebalance {days[0].date()}")
    print(f.to_string())
    print(yr.to_string())
    print(json.dumps(per, indent=1))
    RAW.mkdir(parents=True, exist_ok=True)
    (RAW / "counts.json").write_text(json.dumps({"funds": f.astype(str).reset_index().to_dict("records"),
                                                 "by_year": yr.reset_index().astype(float).to_dict("records"),
                                                 "periods": per, "last_day": str(cal[-1].date())}, indent=1))


def cmd_run():
    if not rules_v2():
        raise SystemExit("journal/rules.md does not say v2 yet: round 3 waits for it (plan, 'When it runs').")
    px, rc = prices()
    cal = px["Close"].index
    regime = label_regime(load_ohlcv(["SPY"], start="1993-01-01")["Close"]["SPY"]).reindex(cal)
    periods = {"build": BUILD, "test": (TEST_START, cal[-1].strftime("%Y-%m-%d"))}
    s6m, days6 = signals(px, rc, LOOKBACK)
    s12m, _ = signals(px, rc, LOOKBACK_12M)
    pre = {"r10": r10_mask(px, rc), "atr": ts.atr_pct(px, V2.atr_n)}
    runs = {"V1": (s6m, V2), "R3-b V1 @20bps": (s6m, dataclasses.replace(V2, cost=0.002)),
            "R3-c 12-month look-back": (s12m, V2)}
    res = {(k, p): ts.simulate(s, px, cfg, a, b, regime, None, _pre=pre)
           for k, (s, cfg) in runs.items() for p, (a, b) in periods.items()}

    # diagnostics on R3-a's own trades (not new looks)
    diag, twin = {}, {}
    for p in periods:
        tr = ts.add_matched(res[("V1", p)].trades, px, "SPY", V2.cost, V2.stake)
        tr = universe_twin(tr, px, V2.cost, V2.stake)
        twin[p] = tr
        if tr.empty:
            continue
        best, best_sum, rest_mean, rest_n = without_best(tr)
        diag[p] = {"trades": len(tr), "avg net $": tr.pnl.mean(), "universe twin avg $": tr.universe_pnl.mean(),
                   "excess vs universe avg $": tr.excess_vs_universe.mean(),
                   "excess vs universe t": tstat(tr.excess_vs_universe),
                   "matched SPY avg $": tr.spy_pnl.mean(), "universe twin minus SPY avg $": (tr.universe_pnl - tr.spy_pnl).mean(),
                   "best ETF (by total excess vs SPY)": best, "its total excess $": best_sum,
                   "excess vs SPY per trade without it": rest_mean, "trades without it": rest_n}
    dtab = pd.DataFrame(diag)
    lines = ["## Diagnostics on V1's own trades (reported, not part of the verdict)", "",
             "Universe twin: each trade vs the average same-dates trade in every ETF eligible on its signal day.", "",
             "| | " + " | ".join(dtab.columns) + " |", "|---|" + "---:|" * len(dtab.columns)]
    for i, row in dtab.iterrows():
        lines.append(f"| {i} | " + " | ".join(ts._fmt(v) if not isinstance(v, str) else v for v in row) + " |")
    ok6 = days6.set_index("date").eligible
    lines += ["", f"Eligible ETFs per rebalance day (6-month look-back): median {ok6.median():.0f}, "
              f"min {ok6.min()}, max {ok6.max()}; days with fewer than 6: {(ok6 < MIN_ELIGIBLE).sum()} of {len(ok6)}.", ""]
    hdr = (f"Plan (committed before any data for these ETFs): [2026-12-20-round3-plan.md](../../../research/2026-12-20-round3-plan.md). "
           f"Spec: [S3b-industry-rotation.md](../../../strategies/mine/S3b-industry-rotation.md). **V1 = run R3-a.** "
           f"Rules v2: $50 per trade, 10 slots, R10 = actual close > $5 and 20-day average dollar volume > $20M; "
           f"time exit at the close of day 60. Universe: {len(tickers())} SPDR S&P industry ETFs. "
           f"Data: Yahoo daily bars to {cal[-1].date()}. Rebalance every {EVERY} trading days from {rebalance_days(cal)[0].date()}. "
           f"Build {periods['build'][0]}..{periods['build'][1]}, test {periods['test'][0]}..{periods['test'][1]} "
           f"(signal dates; open trades run to their exits). Dollar figures are per **$50** trade.")
    out = ROOT / "backtests" / "round3-industry" / pd.Timestamp.now(tz="America/New_York").strftime("%Y-%m-%d")
    m = ts.write_report("Improvement round 3 · S3b industry rotation", res, px, out, hdr,
                        main_keys=[("V1", "build"), ("V1", "test")], extra_md="\n".join(lines))
    md = out / "results.md"
    md.write_text(md.read_text().replace("per $100 trade", "per $50 trade (v2)"))
    pd.concat([t.assign(period=p) for p, t in twin.items() if not t.empty]).round(4).to_csv(out / "trades_with_twins.csv", index=False)

    A, B = m[("V1", "test")], m[("V1", "build")]
    ex, tt, net = "excess vs SPY avg $ per trade", "excess t-stat (naive)", "avg net $ per $100 trade"
    rule_a = (A.get(net, -1e9) > A.get("matched SPY avg $ per trade", 1e9)
              and A.get("Sharpe (sleeve)", -1e9) > A["SPY buy&hold Sharpe"])
    rule_b = B.get(ex, -1e9) > 0
    rule_c = A.get(tt, -1e9) >= 2
    rule_d = A["trades"] >= 30
    rb = res[("R3-b V1 @20bps", "test")]
    rb_tr = ts.add_matched(rb.trades, px, "SPY", 0.001, V2.stake) if not rb.trades.empty else rb.trades
    flag_cost = (not rb_tr.empty) and rb_tr.pnl.mean() <= rb_tr.spy_pnl.mean()
    flag_lookback = np.sign(m[("R3-c 12-month look-back", "test")].get(ex, 0.0)) != np.sign(A.get(ex, 0.0))
    flag_one = diag.get("test", {}).get("excess vs SPY per trade without it", 0.0) <= 0
    picking = diag.get("test", {}).get("excess vs universe t", float("nan")) >= 2
    for k in res:
        mm = m[k]
        print(f"{k[0]:24s} {k[1]:5s}: trades {mm['trades']:4d}, net/trade {mm.get(net, float('nan')):+.3f}, "
              f"matched SPY {mm.get('matched SPY avg $ per trade', float('nan')):+.3f}, excess {mm.get(ex, float('nan')):+.3f} "
              f"(t {mm.get(tt, float('nan')):.2f}), Sharpe {mm.get('Sharpe (sleeve)', float('nan')):.2f} vs SPY "
              f"{mm['SPY buy&hold Sharpe']:.2f}, win {mm.get('win rate %', float('nan')):.1f}%")
    if not rb_tr.empty:
        print(f"R3-b test vs SPY twin at 10 bps: net/trade {rb_tr.pnl.mean():+.3f} vs {rb_tr.spy_pnl.mean():+.3f}")
    print(dtab.to_string())
    print(f"(a) beats SPY: {rule_a} · (b) build excess > 0: {rule_b} · (c) t >= 2: {rule_c} · (d) >= 30 trades: {rule_d}")
    print(f"flags: fragile to costs: {flag_cost} · fragile to the look-back: {flag_lookback} · "
          f"depends on one industry: {flag_one} · picking beats the universe twin (t >= 2): {picking}")
    passed = rule_a and rule_b and rule_c and rule_d
    sharpe_only = (not rule_a and A.get(ex, -1e9) > 0 and rule_b and rule_c and rule_d)
    decision = ("PASS" if passed else
                "PER-TRADE EDGE, FAILS ONLY ON SHARPE (rules question)" if sharpe_only else
                "REJECTED; PICKING BEATS THE UNIVERSE TWIN (backlog idea)" if picking else "REJECTED")
    print("DECISION:", decision)
    (out / "decision.json").write_text(json.dumps({
        "rule_a": bool(rule_a), "rule_b": bool(rule_b), "rule_c": bool(rule_c), "rule_d": bool(rule_d),
        "flag_cost": bool(flag_cost), "flag_lookback": bool(flag_lookback), "flag_one_industry": bool(flag_one),
        "picking_beats_universe": bool(picking), "decision": decision}, indent=1))
    print(f"wrote {out}")


if __name__ == "__main__":
    {"universe": cmd_universe, "counts": cmd_counts, "run": cmd_run}.get((sys.argv[1:] or ["?"])[0], lambda: print(__doc__))()
