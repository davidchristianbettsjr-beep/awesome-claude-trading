"""
Improvement round 4: S6b opportunistic insider purchase clusters (hypothesis H7).

Spec:  strategies/mine/S6b-opportunistic-insiders.md
Plan:  research/2026-12-28-round4-plan.md (committed before any 2006-2012 data was downloaded)

  python3 -I code/project/s6b_opportunistic.py download   SEC files 2006q1..2012q4, prices, 8-K filing index
  python3 -I code/project/s6b_opportunistic.py counts     download checks + plan section 6 (counts only, no returns)
  python3 -I code/project/s6b_opportunistic.py run        the 4 pre-registered runs + decision rule

Runs (4 looks). Rules v2: $50 per trade, 10 slots, R10 = actual close > $5 and 20-day average dollar
volume > $20M; -8% / +16% / day 20; 10 bps per side. Signals 2009-01-01..2012-12-31, one sleeve per run.
  R4-a  S6b V1: routine buyers dropped (same month in each of the 3 previous years), 2+ opportunistic
        directors/officers within 30 days, most dollars first                (reported as "V1")
  R4-b  S6 V1 under rules v2: all director/officer purchases, more insiders first    reference
  R4-c  R4-a at 20 bps per side (SPY twin at 10 bps)                                 cost check
  R4-d  R4-a with routine = the same month in each of the 2 previous years          neighbour check

Educational only. Not investment advice.
"""
from __future__ import annotations

import dataclasses
import json
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import insider  # noqa: E402
import s6_insider_clusters as s6  # noqa: E402
import tradesim as ts  # noqa: E402
from data import load_ohlcv_many  # noqa: E402
from market_regime import label_regime  # noqa: E402
from s3b_industry_rotation import rules_v2, tstat  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
FIRST_Q, LAST_Q = "2006q1", "2012q4"           # SEC files: 2006-08 is look-back only
TEST = ("2009-01-01", "2012-12-31")             # signal dates
WINDOW = 30
YEARS = 3                                       # routine: same month in each of the 3 previous years
YEARS_NEIGHBOUR = 2                             # R4-d
PX_START, PX_END = "2008-01-01", "2013-07-01"   # 20-day history before 2009; exits of the last trades
MIN_PRICE, MIN_DOLLAR_VOL, ADV_DAYS = 5.0, 20e6, 20
MAX_MISSING = 0.25                              # plan 3(e)
R11_MIN_COVER = 0.90                            # plan section 1, download checks
V2 = dataclasses.replace(ts.Config(), stake=50.0, slots=10, **ts.VARIANTS["V1"])   # R10 v2 comes in via _pre
RUNS = {"V1": "R4-a S6b V1", "R4-b S6 V1 (v2)": "R4-b", "R4-c V1 @20bps": "R4-c", "R4-d routine 2 years": "R4-d"}


# ---------------------------------------------------------------- routine buyers and signals

def clean(pur: pd.DataFrame) -> pd.DataFrame:
    """The purchases every rule uses: a purchase can't be reported before it happens (as in S6)."""
    return pur[pur.trans_date <= pur.filing_date]


def routine_from(pur: pd.DataFrame, years: int = YEARS) -> pd.Series:
    """For each purchase row: the date from which its insider counts as a routine buyer of that company
    for the purchase's transaction year (NaT = not routine that year).

    Routine in year Y = there is a calendar month with a qualifying purchase of the company's shares in
    each of the `years` previous years. Only purchases already filed count, so for one month the date is
    the latest of those first filings; over months it is the earliest such date."""
    p = pur[["owner_cik", "cik", "trans_date", "filing_date"]].copy()
    p["y"], p["m"] = p.trans_date.dt.year, p.trans_date.dt.month
    first = p.groupby(["owner_cik", "cik", "y", "m"]).filing_date.min()
    cand = None
    for k in range(1, years + 1):
        f = first.rename(f"f{k}").reset_index()
        f["y"] = f["y"] + k                       # a purchase in year Y-k counts towards year Y
        cand = f if cand is None else cand.merge(f, on=["owner_cik", "cik", "y", "m"])
    out = pd.Series(pd.NaT, index=pur.index, dtype="datetime64[ns]")
    if cand is None or cand.empty:
        return out
    cand["ready"] = cand[[f"f{k}" for k in range(1, years + 1)]].max(axis=1)
    rf = cand.groupby(["owner_cik", "cik", "y"]).ready.min()
    idx = pd.MultiIndex.from_arrays([p.owner_cik, p.cik, p.y])
    out[:] = rf.reindex(idx).to_numpy()
    return out


def cluster_signals(df: pd.DataFrame, min_insiders: int = 2, window: int = WINDOW,
                    routine: pd.Series | None = None) -> pd.DataFrame:
    """S6's cluster rule (s6_insider_clusters.cluster_signals), counting only purchases whose insider is
    not a routine buyer on the evaluation day D. routine = routine_from(...) aligned with df; None = S6."""
    df = df.assign(_rf=routine if routine is not None else pd.NaT)
    df = df[df.trans_date <= df.filing_date]
    rows = []
    for cik, g in df.groupby("cik", sort=False):
        g = g.sort_values("filing_date")
        fd = g.filing_date.to_numpy("datetime64[D]")
        td = g.trans_date.to_numpy("datetime64[D]")
        rf = pd.to_datetime(g._rf).to_numpy("datetime64[D]")
        own = g.owner_cik.to_numpy()
        key = (g.accession.astype(str) + "|" + g.trans_sk.astype(str)).to_numpy()
        val = (g.shares * g.price).to_numpy(float)
        sh = g.shares.to_numpy(float)
        issuer = g.issuer.iloc[-1]
        for D in np.unique(fd):
            w = (fd <= D) & (td >= D - np.timedelta64(window, "D")) & ~(rf <= D)   # NaT compares False
            if not (w & (fd == D)).any():          # nothing opportunistic filed today
                continue
            n = len(set(own[w]))
            if n < min_insiders:
                continue
            _, first = np.unique(key[w], return_index=True)
            v, s = val[w][first].sum(), sh[w][first].sum()
            rows.append((pd.Timestamp(D), cik, n, v, v / s, issuer))
    return pd.DataFrame(rows, columns=["filing_date", "cik", "n_insiders", "value", "avg_price", "issuer"])


def to_signals(cl: pd.DataFrame, tick: dict, cal: pd.DatetimeIndex, by: str = "value") -> pd.DataFrame:
    """Simulator format. by='value': most dollars first, then more insiders, then A-Z (S6b).
    by='insiders': S6's order (more insiders, then more dollars, then A-Z)."""
    if by == "insiders":
        return s6.to_signals(cl, tick, cal)
    s = cl.copy()
    k = cal.searchsorted(s.filing_date.values)
    s = s[k < len(cal)]
    s["signal_date"] = cal[k[k < len(cal)]]
    s["ticker"] = s.cik.map(tick).fillna(s6.NOPX + s.cik)
    s = s.sort_values(["signal_date", "value", "n_insiders", "ticker"], ascending=[True, False, False, True])
    s["priority"] = s.groupby("signal_date").cumcount()
    return s[["signal_date", "ticker", "priority", "cik", "n_insiders", "value", "avg_price", "filing_date"]]


# ---------------------------------------------------------------- rules v2 and R11

def r10_v2(close_raw: pd.DataFrame, volume: pd.DataFrame) -> pd.DataFrame:
    """R10 v2: actual close > $5 and 20-day average dollar volume > $20M (all 20 days must have data)."""
    dv = (close_raw * volume).rolling(ADV_DAYS, min_periods=ADV_DAYS).mean()
    return ((close_raw > MIN_PRICE) & (dv > MIN_DOLLAR_VOL)).fillna(False).astype(bool)


def earnings_by_ticker(tick: dict, rdates: dict) -> dict:
    """{price ticker: report dates} from each company's 8-K Item 2.02 dates (matched by CIK)."""
    out: dict = {}
    for c, t in tick.items():
        d = rdates.get(str(c))
        if d is not None and len(d):
            out[t] = np.unique(np.concatenate([out[t], d])) if t in out else d
    return out


def r11_blocked(sig: pd.DataFrame, cal: pd.DatetimeIndex, earn: dict, blackout: int = 2) -> pd.Series:
    """The simulator's R11 test for each signal (entry at the next session; report date on the entry day
    or within the next `blackout` sessions). Counts only; used for plan section 6."""
    out = []
    for t, d in zip(sig.ticker, sig.signal_date):
        i = cal.searchsorted(d)
        if i + 1 >= len(cal):
            out.append(False)
            continue
        out.append(ts._in_blackout(earn.get(t), cal[i + 1], cal[min(i + 1 + blackout, len(cal) - 1)]))
    return pd.Series(out, index=sig.index)


# ---------------------------------------------------------------- data

def load_all() -> dict:
    pur = clean(insider.purchases(FIRST_Q, LAST_Q))
    used = insider.symbols(FIRST_Q, LAST_Q)
    ct = insider.company_tickers()
    rf3, rf2 = routine_from(pur, YEARS), routine_from(pur, YEARS_NEIGHBOUR)
    cl = {"S6b": cluster_signals(pur, 2, WINDOW, rf3),
          "S6": s6.cluster_signals(pur, 2),
          "S6b-2y": cluster_signals(pur, 2, WINDOW, rf2)}
    ciks = set().union(*(set(c.cik) for c in cl.values()))
    tick = s6.pick_tickers(ciks, ct, used)
    return {"pur": pur, "rf3": rf3, "rf2": rf2, "cl": cl, "tick": tick}


def prices(tick: dict) -> tuple[dict, dict]:
    tk = sorted(set(tick.values()) | {"SPY"})
    px = load_ohlcv_many(tk, start=PX_START, end=PX_END)
    raw = load_ohlcv_many(tk, start=PX_START, end=PX_END, adjusted=False)
    cal = px["Close"]["SPY"].dropna().index
    px = {f: df.reindex(cal) for f, df in px.items()}
    raw = {f: df.reindex(index=cal, columns=px["Close"].columns) for f, df in raw.items()}
    return px, raw


def signal_sets(d: dict, cal: pd.DatetimeIndex) -> dict:
    return {"S6b": to_signals(d["cl"]["S6b"], d["tick"], cal, "value"),
            "S6": to_signals(d["cl"]["S6"], d["tick"], cal, "insiders"),
            "S6b-2y": to_signals(d["cl"]["S6b-2y"], d["tick"], cal, "value")}


def in_test(s: pd.DataFrame) -> pd.DataFrame:
    return s[(s.signal_date >= pd.Timestamp(TEST[0])) & (s.signal_date <= pd.Timestamp(TEST[1]))]


def r10_flags(s: pd.DataFrame, px: dict, r10: pd.DataFrame) -> pd.Series:
    p = s6.priced(s, px)
    return pd.Series([bool(r10.at[d, t]) if ok else False for t, d, ok in zip(s.ticker, s.signal_date, p)],
                     index=s.index)


def r11_companies(sets: dict, px: dict, r10: pd.DataFrame, tick: dict) -> list[str]:
    """CIKs with at least one R10-passing signal in the test period, in any run's signal set."""
    out = set()
    for s in sets.values():
        t = in_test(s)
        out |= set(t.cik[r10_flags(t, px, r10)])
    return sorted(out & set(tick))


def report_dates() -> dict:
    return insider.results_dates(insider.filings_8k([]))


# ---------------------------------------------------------------- commands

def cmd_download():
    insider.download(FIRST_Q, LAST_Q, tickers=False)        # keep round 2's company_tickers.json
    d = load_all()
    px, raw = prices(d["tick"])
    r10 = r10_v2(raw["Close"], raw["Volume"])
    ciks = r11_companies(signal_sets(d, px["Close"].index), px, r10, d["tick"])
    print(f"8-K filing index for {len(ciks):,} companies with an R10-passing signal in {TEST[0]}..{TEST[1]}", flush=True)
    insider.filings_8k(ciks)


def download_checks(px: dict, n: dict, rdates: dict, ciks: list) -> list[str]:
    """Plan section 1. Returns the list of problems (empty = all passed)."""
    problems = []
    want = [f"{y}q{q}" for y in range(2006, 2013) for q in range(1, 5)]
    missing = [q for q in want if q not in n]
    if missing:
        problems.append(f"SEC quarterly files missing: {missing}")
    f4 = pd.Series({q: n[q]["form4"] for q in want if q in n})
    low = f4[f4 < 0.5 * f4.median()]
    if len(low):
        problems.append(f"quarters with fewer than half the median number of Form 4s: {low.to_dict()}")
    spy = px["Close"]["SPY"].dropna()
    per_year = spy.groupby(spy.index.year).size().reindex(range(2008, 2013), fill_value=0)
    if (spy.index[0] > pd.Timestamp("2008-01-03") or spy.index[-1] < pd.Timestamp("2013-06-28")
            or not per_year.between(248, 254).all()):
        problems.append(f"SPY does not have every trading day from 2008 to mid-2013 (days per year: {per_year.to_dict()})")
    lo, hi = np.datetime64(TEST[0]), np.datetime64(TEST[1])
    covered = [c for c in ciks if ((rdates.get(c, np.array([], "datetime64[D]")) >= lo)
                                   & (rdates.get(c, np.array([], "datetime64[D]")) <= hi)).any()]
    share = len(covered) / len(ciks) if ciks else float("nan")
    if not ciks or share < R11_MIN_COVER:
        problems.append(f"R11 coverage {share:.1%} of {len(ciks)} companies (needs {R11_MIN_COVER:.0%})")
    return problems


def cmd_counts():
    d = load_all()
    pur, tick = d["pur"], d["tick"]
    n = insider.counts(FIRST_Q, LAST_Q)
    px, raw = prices(tick)
    cal = px["Close"].index
    r10 = r10_v2(raw["Close"], raw["Volume"])
    sets = signal_sets(d, cal)
    rdates = report_dates()
    ciks = r11_companies(sets, px, r10, tick)
    problems = download_checks(px, n, rdates, ciks)
    print("DOWNLOAD CHECKS:", "passed" if not problems else "FAILED\n  " + "\n  ".join(problems))

    tot = pd.DataFrame(n).T
    print(f"\nquarters: {len(n)} ({min(n)}..{max(n)}); last filing date in the data: {pur.filing_date.max().date()}")
    print("totals:", tot.sum().astype(int).to_dict())
    print("original Form 4s per quarter: min", int(tot.form4.min()), "median", int(tot.form4.median()), "max", int(tot.form4.max()))
    y = pur.groupby(pur.trans_date.dt.year).agg(purchases=("cik", "size"), insiders=("owner_cik", "nunique"),
                                                companies=("cik", "nunique"))
    print("\nqualifying purchases by transaction year (rows):\n" + y.loc[2005:2012].to_string())

    for lab, rf in (("3 years", d["rf3"]), ("2 years", d["rf2"])):
        p = pur.assign(y=pur.trans_date.dt.year, routine=rf.notna())
        p = p[p.y.between(2009, 2012)]
        pairs = p.groupby(["owner_cik", "cik", "y"]).routine.first().groupby(level="y").agg(["size", "sum"])
        rows = p.groupby("y").routine.agg(["size", "sum"])
        print(f"\nroutine buyers ({lab}), 2009-2012:")
        print(pd.DataFrame({"insider-company pairs buying": pairs["size"], "of them routine": pairs["sum"],
                            "purchases": rows["size"], "by routine buyers": rows["sum"],
                            "share": (rows["sum"] / rows["size"]).round(3)}).to_string())
    p = pur.assign(y=pur.trans_date.dt.year, routine=d["rf3"].notna())
    p = p[p.y.between(2009, 2012) & p.routine]
    top = p.groupby(["cik", "issuer"]).agg(routine_purchases=("owner_cik", "size"), routine_insiders=("owner_cik", "nunique"),
                                           median_dollars=("price", lambda s: float((p.loc[s.index, "shares"] * s).median())))
    print("\ncompanies with the most routine purchases (3 years), 2009-2012:\n" +
          top.sort_values("routine_purchases", ascending=False).head(15).round(0).to_string())

    for lab, s in sets.items():
        t = in_test(s)
        p = s6.priced(t, px)
        f10 = r10_flags(t, px, r10)
        earn = earnings_by_ticker(tick, rdates)
        f11 = r11_blocked(t[f10], cal, earn)
        cov = s6.coverage(s, px, *TEST)
        yr = t.assign(priced=p, r10=f10).groupby(t.signal_date.dt.year).agg(
            signals=("ticker", "size"), priced=("priced", "sum"), pass_r10=("r10", "sum"))
        print(f"\n{lab}: signals all years {len(s):,}; test period {len(t):,} on {t.cik.nunique():,} companies")
        print(f"  rule (e) coverage: {cov}")
        print(f"  R10-passing signals blocked by R11: {int(f11.sum())} of {int(f10.sum())}")
        print("  by year:\n" + yr.to_string())
    lo, hi = np.datetime64(TEST[0]), np.datetime64(TEST[1])
    have = sum(1 for c in ciks if ((rdates.get(c, np.array([], "datetime64[D]")) >= lo)
                                   & (rdates.get(c, np.array([], "datetime64[D]")) <= hi)).any())
    per = [int(((rdates[c] >= lo) & (rdates[c] <= hi)).sum()) for c in ciks if c in rdates]
    print(f"\nR11: {have} of {len(ciks)} companies with an R10-passing test signal have 8-K Item 2.02 dates in the test "
          f"period; report dates per company (event and filing dates, 4 years): median {np.median(per) if per else float('nan'):.0f}")


def diagnostics(tr: pd.DataFrame, ref: pd.DataFrame) -> tuple[dict, pd.DataFrame]:
    """Plan section 2, reported with R4-a (the same trades, not a new look)."""
    by_year = tr.groupby(tr.signal_date.dt.year).agg(
        trades=("pnl", "size"), net_per_trade=("pnl", "mean"), spy_per_trade=("spy_pnl", "mean"),
        excess_per_trade=("excess_vs_spy", "mean"))
    by_year["excess t"] = [tstat(tr.loc[tr.signal_date.dt.year == y, "excess_vs_spy"]) for y in by_year.index]
    best, best_sum, rest_mean, rest_n = (s6_without_best(tr) if len(tr) else (None, float("nan"), float("nan"), 0))
    late = tr[tr.signal_date >= pd.Timestamp("2010-01-01")]
    both = (tr.merge(ref[["ticker", "entry_date"]].drop_duplicates(), on=["ticker", "entry_date"], how="inner")
            if len(ref) else ref)
    out = {"trades": len(tr), "exits by reason": tr.exit_reason.value_counts().to_dict(),
           "also made by R4-b (same stock, same entry day)": len(both),
           "excess per trade, 2010-2012 signals only": float(late.excess_vs_spy.mean()) if len(late) else float("nan"),
           "trades from 2010-2012 signals": len(late),
           "company with the most excess": best, "its total excess $": best_sum,
           "excess per trade without it": rest_mean, "trades without it": rest_n}
    return out, by_year


def s6_without_best(tr: pd.DataFrame):
    by = tr.groupby("cik").excess_vs_spy.sum()
    best = by.idxmax()
    rest = tr.loc[tr.cik != best, "excess_vs_spy"]
    name = tr.loc[tr.cik == best, "ticker"].iloc[0]
    return f"{name} (CIK {best})", float(by.max()), float(rest.mean()), int(len(rest))


def cmd_run():
    if not rules_v2():
        raise SystemExit("journal/rules.md does not say v2: round 4 runs under rules v2 only.")
    d = load_all()
    tick = d["tick"]
    n = insider.counts(FIRST_Q, LAST_Q)
    px, raw = prices(tick)
    cal = px["Close"].index
    r10 = r10_v2(raw["Close"], raw["Volume"]).reindex(columns=px["Close"].columns).fillna(False)
    sets = signal_sets(d, cal)
    rdates = report_dates()
    ciks = r11_companies(sets, px, r10, tick)
    problems = download_checks(px, n, rdates, ciks)
    if problems:
        raise SystemExit("Download checks failed; the round stops for the owner (plan section 1):\n  " + "\n  ".join(problems))
    earn = earnings_by_ticker(tick, rdates)
    regime = label_regime(load_ohlcv_many(["SPY"], start="1993-01-01")["Close"]["SPY"]).reindex(cal)
    pre = {"r10": r10, "atr": ts.atr_pct(px, V2.atr_n)}
    runs = {"V1": (sets["S6b"], V2),
            "R4-b S6 V1 (v2)": (sets["S6"], V2),
            "R4-c V1 @20bps": (sets["S6b"], dataclasses.replace(V2, cost=0.002)),
            "R4-d routine 2 years": (sets["S6b-2y"], V2)}
    res = {(k, "test"): ts.simulate(s, px, cfg, TEST[0], TEST[1], regime, earn, _pre=pre)
           for k, (s, cfg) in runs.items()}

    tr_a = ts.add_matched(res[("V1", "test")].trades, px, "SPY", V2.cost, V2.stake)
    tr_b = res[("R4-b S6 V1 (v2)", "test")].trades
    diag, by_year = diagnostics(tr_a, tr_b) if not tr_a.empty else ({}, pd.DataFrame())
    cov = {k: s6.coverage(s, px, *TEST) for k, s in sets.items()}
    traded = set(tr_a.get("ticker", [])) | set(tr_b.get("ticker", []))
    no_dates = sorted(t for t in traded if t not in earn)
    lines = ["## Diagnostics on V1's (R4-a's) own trades (reported, not part of the verdict)", "",
             "| | value |", "|---|---:|"]
    lines += [f"| {k} | {ts._fmt(v) if not isinstance(v, (str, dict)) else v} |" for k, v in diag.items()]
    if not by_year.empty:
        lines += ["", "By signal year:", "", ts.to_markdown(by_year.round(3)), ""]
    lines += ["", f"Rule (e) coverage, test period: {cov}", "",
              f"R11: {len(traded) - len(no_dates)} of {len(traded)} stocks traded by R4-a or R4-b had 8-K Item 2.02 "
              f"dates; without dates: {', '.join(no_dates) or 'none'}.", ""]
    hdr = (f"Plan (committed before any 2006-2012 data): [2026-12-28-round4-plan.md](../../../research/2026-12-28-round4-plan.md). "
           f"Spec: [S6b-opportunistic-insiders.md](../../../strategies/mine/S6b-opportunistic-insiders.md). **V1 = run R4-a (S6b).** "
           f"Rules v2: $50 per trade, 10 slots, R10 = actual close > $5 and 20-day average dollar volume > $20M; "
           f"-8% / +16% / day 20; 10 bps per side. Data: SEC insider data sets {min(n)}..{max(n)} "
           f"({len(d['pur']):,} qualifying purchase rows); 2006-08 only as the routine look-back; Yahoo daily bars "
           f"{cal[0].date()}..{cal[-1].date()}; R11 from 8-K Item 2.02 filings. Test period {TEST[0]}..{TEST[1]} "
           f"(signal dates; open trades run to their exits). Dollar figures are per **$50** trade.")
    out = ROOT / "backtests" / "round4-opportunistic" / pd.Timestamp.now(tz="America/New_York").strftime("%Y-%m-%d")
    m = ts.write_report("Improvement round 4 · S6b opportunistic insider clusters", res, px, out, hdr,
                        main_keys=[("V1", "test"), ("R4-b S6 V1 (v2)", "test")], extra_md="\n".join(lines))
    md = out / "results.md"
    md.write_text(md.read_text().replace("per $100 trade", "per $50 trade (v2)"))

    A, B = m[("V1", "test")], m[("R4-b S6 V1 (v2)", "test")]
    ex, tt, net = "excess vs SPY avg $ per trade", "excess t-stat (naive)", "avg net $ per $100 trade"
    rule_a = (A.get(net, -1e9) > A.get("matched SPY avg $ per trade", 1e9)
              and A.get("Sharpe (sleeve)", -1e9) > A["SPY buy&hold Sharpe"])
    rule_b = A.get(ex, -1e9) > B.get(ex, 1e9)
    rule_c = A.get(tt, -1e9) >= 2
    rule_d = A["trades"] >= 30
    rule_e = cov["S6b"]["missing share (rule e)"] <= MAX_MISSING
    rc = res[("R4-c V1 @20bps", "test")]
    rc_tr = ts.add_matched(rc.trades, px, "SPY", 0.001, V2.stake) if not rc.trades.empty else rc.trades
    flag_cost = (not rc_tr.empty) and rc_tr.pnl.mean() <= rc_tr.spy_pnl.mean()
    flag_def = np.sign(m[("R4-d routine 2 years", "test")].get(ex, 0.0)) != np.sign(A.get(ex, 0.0))
    flag_2009 = not (diag.get("excess per trade, 2010-2012 signals only", float("nan")) > 0)
    flag_one = not (diag.get("excess per trade without it", float("nan")) > 0)
    for k in res:
        mm = m[k]
        print(f"{k[0]:22s}: trades {mm['trades']:4d}, net/trade {mm.get(net, float('nan')):+.3f}, "
              f"matched SPY {mm.get('matched SPY avg $ per trade', float('nan')):+.3f}, excess {mm.get(ex, float('nan')):+.3f} "
              f"(t {mm.get(tt, float('nan')):.2f}), Sharpe {mm.get('Sharpe (sleeve)', float('nan')):.2f} vs SPY "
              f"{mm['SPY buy&hold Sharpe']:.2f}, win {mm.get('win rate %', float('nan')):.1f}%")
    if not rc_tr.empty:
        print(f"R4-c vs SPY twin at 10 bps: net/trade {rc_tr.pnl.mean():+.3f} vs {rc_tr.spy_pnl.mean():+.3f}")
    print(json.dumps(diag, indent=1, default=str))
    print(by_year.to_string())
    print(f"(a) beats SPY: {rule_a} · (b) beats S6 (R4-b): {rule_b} · (c) t >= 2: {rule_c} · "
          f"(d) >= 30 trades: {rule_d} · (e) missing <= 25%: {rule_e} ({cov['S6b']['missing share (rule e)']:.1%})")
    print(f"flags: fragile to costs: {flag_cost} · fragile to the routine definition: {flag_def} · "
          f"depends on 2009: {flag_2009} · depends on one company: {flag_one}")
    passed = rule_a and rule_b and rule_c and rule_d
    sharpe_only = (not rule_a and A.get(ex, -1e9) > 0 and rule_b and rule_c and rule_d)
    beats_spy_not_s6 = (rule_a and rule_c and rule_d and not rule_b)
    decision = (("PASS" if rule_e else "PASS, NOT CONFIRMED (survivorship)") if passed else
                "PER-TRADE EDGE, FAILS ONLY ON SHARPE (rules question)" if sharpe_only else
                "REJECTED: BEATS SPY BUT NOT S6 (the filter doesn't help)" if beats_spy_not_s6 else "REJECTED")
    print("DECISION:", decision)
    (out / "decision.json").write_text(json.dumps({
        "rule_a": bool(rule_a), "rule_b": bool(rule_b), "rule_c": bool(rule_c), "rule_d": bool(rule_d),
        "rule_e": bool(rule_e), "missing_share": cov["S6b"]["missing share (rule e)"],
        "flag_cost": bool(flag_cost), "flag_routine_definition": bool(flag_def), "flag_2009": bool(flag_2009),
        "flag_one_company": bool(flag_one), "decision": decision}, indent=1))
    print(f"wrote {out}")


if __name__ == "__main__":
    {"download": cmd_download, "counts": cmd_counts, "run": cmd_run}.get(
        (sys.argv[1:] or ["?"])[0], lambda: print(__doc__))()
