"""
Improvement round 2: S6 insider purchase clusters.

Spec:  strategies/mine/S6-insider-clusters.md
Plan:  research/2026-12-18-round2-plan.md (committed before any insider data was downloaded)

  python3 -I code/project/s6_insider_clusters.py counts   data checks for plan section 6 (no returns)
  python3 -I code/project/s6_insider_clusters.py run      the 3 pre-registered runs + decision rule

Runs (3 looks), same simulator and rules as every backtest (R1-R14, $500 sleeve, 5 slots):
  R2-a  S6 V1: 2+ directors/officers buy within 30 days     (reported as "V1")
  R2-b  R2-a at 20 bps per side                             cost check
  R2-c  3+ insiders                                         neighbour check, never for selection

Educational only. Not investment advice.
"""
from __future__ import annotations

import dataclasses
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import insider  # noqa: E402
import tradesim as ts  # noqa: E402
from data import load_ohlcv_many  # noqa: E402
from earnings import history  # noqa: E402
from market_regime import label_regime  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
BUILD = ("2013-01-01", "2019-12-31")
TEST_START = "2020-01-01"
WINDOW = 30
MAX_MISSING = 0.25          # plan 3(e)
NOPX = "NOPX-"              # ticker placeholder for companies with no current ticker (counted as no price data)


# ---------------------------------------------------------------- signals

def cluster_signals(df: pd.DataFrame, min_insiders: int = 2, window: int = WINDOW) -> pd.DataFrame:
    """One row per (company, filing date D) on which >= min_insiders distinct directors/officers have
    qualifying purchases dated D-window..D that were filed by D, at least one of them filed on D."""
    df = df[df.trans_date <= df.filing_date]                       # can't report a purchase before it happens
    rows = []
    for cik, g in df.groupby("cik", sort=False):
        g = g.sort_values("filing_date")
        fd = g.filing_date.to_numpy("datetime64[D]")
        td = g.trans_date.to_numpy("datetime64[D]")
        own = g.owner_cik.to_numpy()
        key = (g.accession.astype(str) + "|" + g.trans_sk.astype(str)).to_numpy()
        val = (g.shares * g.price).to_numpy(float)
        sh = g.shares.to_numpy(float)
        issuer = g.issuer.iloc[-1]
        for D in np.unique(fd):
            w = (fd <= D) & (td >= D - np.timedelta64(window, "D"))
            if not (w & (fd == D)).any():                          # today's filing is too old to count
                continue
            n = len(set(own[w]))
            if n < min_insiders:
                continue
            _, first = np.unique(key[w], return_index=True)        # a joint filing lists one purchase per owner
            v, s = val[w][first].sum(), sh[w][first].sum()
            rows.append((pd.Timestamp(D), cik, n, v, v / s, issuer))
    return pd.DataFrame(rows, columns=["filing_date", "cik", "n_insiders", "value", "avg_price", "issuer"])


def pick_tickers(ciks, ct: pd.DataFrame, used: pd.DataFrame) -> dict:
    """CIK -> current ticker (SEC list). With several current tickers, prefer the one the company
    used most recently in its own Form 4 filings, else the first in SEC's list."""
    cur = ct.sort_values("order").groupby("cik").ticker.apply(list).to_dict()
    recent = used.sort_values("last", ascending=False).groupby("cik").symbol.apply(list).to_dict()
    out = {}
    for c in set(ciks):
        tl = cur.get(c)
        if not tl:
            continue
        out[c] = next((s for s in recent.get(c, []) if s in tl), tl[0])
    return out


def to_signals(cl: pd.DataFrame, tick: dict, cal: pd.DatetimeIndex) -> pd.DataFrame:
    """Simulator format. Signal day = the filing date, or the next trading day if it isn't one.
    Priority: more insiders, then more dollars, then A-Z."""
    s = cl.copy()
    k = cal.searchsorted(s.filing_date.values)
    s = s[k < len(cal)]
    s["signal_date"] = cal[k[k < len(cal)]]
    s["ticker"] = s.cik.map(tick).fillna(NOPX + s.cik)
    s = s.sort_values(["signal_date", "n_insiders", "value", "ticker"], ascending=[True, False, False, True])
    s["priority"] = s.groupby("signal_date").cumcount()
    return s[["signal_date", "ticker", "priority", "cik", "n_insiders", "value", "avg_price", "filing_date"]]


def earnings_by_ticker(tick: dict, used: pd.DataFrame, hist: pd.DataFrame) -> dict:
    """R11 report dates per price ticker: Nasdaq dates under every symbol the company used in its
    Form 4 filings (within a year of the first/last use), plus all dates under its current ticker
    if that ticker never appears in its filings."""
    by_t = {t: g.date.to_numpy("datetime64[D]") for t, g in hist.groupby("ticker")}
    use = {c: g for c, g in used.groupby("cik")}
    year = np.timedelta64(365, "D")
    out = {}
    for c, t in tick.items():
        parts, seen = [], set()
        g = use.get(c)
        if g is not None:
            for r in g.itertuples(index=False):
                d = by_t.get(r.symbol)
                seen.add(r.symbol)
                if d is not None:
                    lo, hi = np.datetime64(r.first, "D") - year, np.datetime64(r.last, "D") + year
                    parts.append(d[(d >= lo) & (d <= hi)])
        if t not in seen and t in by_t:
            parts.append(by_t[t])
        out[t] = np.unique(np.concatenate(parts)) if parts else np.array([], dtype="datetime64[D]")
    return out


# ---------------------------------------------------------------- data

def load_all():
    pur = insider.purchases()
    used = insider.symbols()
    ct = insider.company_tickers()
    test_end = pur.filing_date.max().normalize()
    cl2 = cluster_signals(pur, 2)
    cl3 = cluster_signals(pur, 3)
    tick = pick_tickers(cl2.cik, ct, used)
    return pur, used, ct, test_end, cl2, cl3, tick


def prices(tick: dict):
    px = load_ohlcv_many(sorted(set(tick.values()) | {"SPY"}), start="2012-06-01")
    cal = px["Close"]["SPY"].dropna().index
    return {f: df.reindex(cal) for f, df in px.items()}


def priced(sig: pd.DataFrame, px: dict) -> pd.Series:
    C = px["Close"]
    ok = []
    for t, d in zip(sig.ticker, sig.signal_date):
        ok.append(t in C.columns and d in C.index and C.at[d, t] > 0)
    return pd.Series(ok, index=sig.index)


def coverage(sig: pd.DataFrame, px: dict, a, b) -> dict:
    s = sig[(sig.signal_date >= pd.Timestamp(a)) & (sig.signal_date <= pd.Timestamp(b))]
    p = priced(s, px)
    over5 = s.avg_price > 5
    return {"signals": len(s), "no current ticker": int(s.ticker.str.startswith(NOPX).sum()),
            "with prices": int(p.sum()), "avg price > $5": int(over5.sum()),
            "avg price > $5, no prices": int((over5 & ~p).sum()),
            "missing share (rule e)": float((over5 & ~p).sum() / over5.sum()) if over5.sum() else float("nan")}


# ---------------------------------------------------------------- commands

def cmd_counts():
    pur, used, ct, test_end, cl2, cl3, tick = load_all()
    n = insider.counts()
    print(f"quarters: {len(n)} ({min(n)}..{max(n)}); last filing date in the data: {test_end.date()}")
    tot = pd.DataFrame(n).T.sum()
    print("totals over all quarters:", tot.astype(int).to_dict())
    print(f"qualifying purchase rows: {len(pur):,}; companies: {pur.cik.nunique():,}; insiders: {pur.owner_cik.nunique():,}")
    print(f"cluster signals (2+): {len(cl2):,} on {cl2.cik.nunique():,} companies; (3+): {len(cl3):,}")
    print(f"companies with a current ticker: {len(tick):,} of {cl2.cik.nunique():,}")
    px = prices(tick)
    cal = px["Close"].index
    s2, s3 = to_signals(cl2, tick, cal), to_signals(cl3, tick, cal)
    for lab, s in (("2+", s2), ("3+", s3)):
        print(f"\n{lab} insiders, by period:")
        for p, (a, b) in {"build": BUILD, "test": (TEST_START, test_end)}.items():
            print(f"  {p}: {coverage(s, px, a, b)}")
    r10 = ts.r10_ok(px, ts.Config())
    s2 = s2[s2.signal_date >= pd.Timestamp(BUILD[0])]
    p = priced(s2, px)
    s2 = s2.assign(priced=p, r10=[bool(r10.at[d, t]) if ok else False
                                  for t, d, ok in zip(s2.ticker, s2.signal_date, p)])
    yr = s2.groupby(s2.signal_date.dt.year).agg(signals=("ticker", "size"), priced=("priced", "sum"), pass_r10=("r10", "sum"))
    print("\n2+ insiders by year (counts only):\n" + yr.to_string())
    print("\ninsiders per signal (2+):", s2.n_insiders.clip(upper=6).value_counts().sort_index().to_dict(), "(6 = 6 or more)")


def cmd_run():
    pur, used, ct, test_end, cl2, cl3, tick = load_all()
    px = prices(tick)
    cal = px["Close"].index
    periods = {"build": BUILD, "test": (TEST_START, test_end.strftime("%Y-%m-%d"))}
    regime = label_regime(load_ohlcv_many(["SPY"], start="1993-01-01")["Close"]["SPY"]).reindex(cal)
    earn = earnings_by_ticker(tick, used, history(range(2012, 2027)))
    s2, s3 = to_signals(cl2, tick, cal), to_signals(cl3, tick, cal)
    v1 = dataclasses.replace(ts.Config(), **ts.VARIANTS["V1"])
    pre = {"r10": ts.r10_ok(px, v1), "atr": ts.atr_pct(px, v1.atr_n)}
    runs = {"V1": (s2, v1),
            "R2-b V1 @20bps": (s2, dataclasses.replace(v1, cost=0.002)),
            "R2-c 3+ insiders": (s3, v1)}
    res = {(k, p): ts.simulate(s, px, cfg, a, b, regime, earn, _pre=pre)
           for k, (s, cfg) in runs.items() for p, (a, b) in periods.items()}

    cov = {p: coverage(s2, px, a, b) for p, (a, b) in periods.items()}
    hdr = (f"Plan (committed before any insider data): [2026-12-18-round2-plan.md](../../../research/2026-12-18-round2-plan.md). "
           f"Spec: [S6-insider-clusters.md](../../../strategies/mine/S6-insider-clusters.md). **V1 = run R2-a.** "
           f"Data: SEC insider data sets {min(insider.counts())}..{max(insider.counts())} "
           f"({len(pur):,} qualifying purchase rows; last filing date {test_end.date()}); Yahoo adjusted daily bars to "
           f"{cal[-1].date()}; R11 from the Nasdaq calendar. Build {periods['build'][0]}..{periods['build'][1]}, "
           f"test {periods['test'][0]}..{periods['test'][1]} (signal dates; open trades run to their exits). "
           f"Survivorship (2+ insiders): build {cov['build']}; test {cov['test']}.")
    out = ROOT / "backtests" / "round2-insider" / pd.Timestamp.now(tz="America/New_York").strftime("%Y-%m-%d")
    m = ts.write_report("Improvement round 2 · S6 insider purchase clusters", res, px, out, hdr,
                        main_keys=[("V1", "build"), ("V1", "test")])

    A, B = m[("V1", "test")], m[("V1", "build")]
    ex, tt = "excess vs SPY avg $ per trade", "excess t-stat (naive)"
    rule_a = (A.get("avg net $ per $100 trade", -1e9) > A.get("matched SPY avg $ per trade", 1e9)
              and A.get("Sharpe (sleeve)", -1e9) > A["SPY buy&hold Sharpe"])
    rule_b = B.get(ex, -1e9) > 0
    rule_c = A.get(tt, -1e9) >= 2
    rule_d = A["trades"] >= 30
    rule_e = cov["test"]["missing share (rule e)"] <= MAX_MISSING
    # R2-b flag: S6 at 20 bps vs the SPY twin at 10 bps (plan clarification: SPY's real spread is ~1 cent)
    rb = res[("R2-b V1 @20bps", "test")]
    rb_tr = ts.add_matched(rb.trades, px, "SPY", 0.001, v1.stake) if not rb.trades.empty else rb.trades
    flag_cost = (not rb_tr.empty) and rb_tr.pnl.mean() <= rb_tr.spy_pnl.mean()
    C3 = m[("R2-c 3+ insiders", "test")]
    flag_size = np.sign(C3.get(ex, 0.0)) != np.sign(A.get(ex, 0.0))
    for k in res:
        mm = m[k]
        print(f"{k[0]:18s} {k[1]:5s}: trades {mm['trades']:4d}, net/trade {mm.get('avg net $ per $100 trade', float('nan')):+.3f}, "
              f"matched SPY {mm.get('matched SPY avg $ per trade', float('nan')):+.3f}, excess {mm.get(ex, float('nan')):+.3f} "
              f"(t {mm.get(tt, float('nan')):.2f}), Sharpe {mm.get('Sharpe (sleeve)', float('nan')):.2f} vs SPY "
              f"{mm['SPY buy&hold Sharpe']:.2f}, win {mm.get('win rate %', float('nan')):.1f}%")
    if not rb_tr.empty:
        print(f"R2-b test vs SPY twin at 10 bps: net/trade {rb_tr.pnl.mean():+.3f} vs {rb_tr.spy_pnl.mean():+.3f}")
    print(f"(a) beats SPY: {rule_a} · (b) build excess > 0: {rule_b} · (c) t >= 2: {rule_c} · "
          f"(d) >= 30 trades: {rule_d} · (e) missing <= 25%: {rule_e} ({cov['test']['missing share (rule e)']:.1%})")
    print(f"flags: fragile to costs: {flag_cost} · fragile to the cluster size: {flag_size}")
    passed = rule_a and rule_b and rule_c and rule_d
    sharpe_only = (not rule_a and A.get(ex, -1e9) > 0 and rule_c and rule_b and rule_d)
    print("DECISION:", ("PASS" if rule_e else "PASS BUT NOT CONFIRMED (survivorship)") if passed else
          "PER-TRADE EDGE, FAILS ONLY ON SHARPE (rules question, H5)" if sharpe_only else "REJECTED")
    print(f"wrote {out}")


if __name__ == "__main__":
    {"counts": cmd_counts, "run": cmd_run}.get((sys.argv[1:] or ["?"])[0], lambda: print(__doc__))()
