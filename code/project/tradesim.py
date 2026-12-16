"""
Trade-level backtest simulator for the owner's strategies.

Enforces journal/rules.md R1-R12 exactly as described in
strategies/mine/backtest-conventions.md (read that first: this file is its code).

One call to simulate() = one $500 sleeve with 5 slots, run over one period.
Inputs:
  px       dict of DataFrames "Open","High","Low","Close","Volume" (date x ticker), adjusted,
           on one trading calendar (use SPY's dates). Must include SPY for the benchmarks.
  signals  DataFrame with columns signal_date, ticker, priority (lower = first), plus any
           extra columns (copied onto the trades). signal_date = the day whose CLOSE the
           signal is computed after; entry is at the next open.
  regime   Series date -> "up"/"down"/"sideways" (market_regime.label_regime on SPY)
  earnings dict ticker -> sorted numpy datetime64 array of report dates, or None (R11 exempt)
  exit_flags  optional boolean DataFrame (date x ticker): True at a close = the strategy's own
           exit (e.g. S5's bounce). It becomes a sell limit at that close -2% for the next open
           (conventions section 2); the earliest fill is day 2.

Educational only. Not investment advice.
"""
from __future__ import annotations

import dataclasses
import math
from collections import Counter

import numpy as np
import pandas as pd


@dataclasses.dataclass(frozen=True)
class Config:
    stake: float = 100.0          # R1
    slots: int = 5                # R2
    cost: float = 0.001           # per side (10 bps): spread + slippage
    exits: str = "fixed"          # "fixed" (-8%/+16%) or "atr" (2x/4x ATR, stop capped at -8%)
    stop: float = 0.08            # R3
    target: float = 0.16          # R4
    atr_n: int = 14
    atr_stop: float = 2.0
    atr_target: float = 4.0
    hold: int = 20                # R12: time exit at the close of day 20 (day 1 = entry day)
    min_hold: int = 2             # R12: earliest day for any exit except the stop
    limit_pad: float = 0.02       # R14: buy limit = signal close x 1.02
    daily_loss: float = -20.0     # R6
    total_stop: float = -150.0    # R7
    r7_pause: int = 5             # sessions without entries while the R7 review happens
    streak: int = 3               # R8
    r8_pause: int = 1             # sessions without entries while the R8 review happens
    min_price: float = 5.0        # R10
    min_adv: float = 1e6          # R10 (shares/day, 20-day average)
    adv_days: int = 20
    blackout: int = 2             # R11: no entry if earnings on entry day or the next 2 trading days
    regime_filter: bool = False   # M1: no new entries when the regime is "down"
    entry_delay: int = 0          # robustness: shift every signal this many trading days later
    bench_mode: str = "matched"   # "matched" (section 6.1) or "timing" (section 6.6: unconditional SPY)
    live: bool = False            # paper trading: keep positions open at the end of the data and
                                  # place orders for the next session (Result.next_orders / next_exits)


# Diagnostic only (what do the R6-R8 pauses cost or save?): never a selection variant.
NO_PAUSES = dict(daily_loss=-1e12, total_stop=-1e12, streak=10**9)

VARIANTS = {
    "V1": dict(exits="fixed", regime_filter=False),
    "V2": dict(exits="fixed", regime_filter=True),
    "V3": dict(exits="atr", regime_filter=False),
    "V4": dict(exits="atr", regime_filter=True),
}


@dataclasses.dataclass
class Result:
    trades: pd.DataFrame
    daily: pd.DataFrame
    skips: Counter
    events: Counter
    start: pd.Timestamp
    end: pd.Timestamp
    cfg: Config
    log: list = dataclasses.field(default_factory=list)             # dated entries, exits, skips, rule events
    open_positions: list = dataclasses.field(default_factory=list)  # live mode: still open after the last bar
    next_orders: list = dataclasses.field(default_factory=list)     # live mode: buys for the next open
    next_exits: list = dataclasses.field(default_factory=list)      # live mode: strategy sells for the next open


def atr_pct(px: dict, n: int = 14) -> pd.DataFrame:
    h, l, c = px["High"], px["Low"], px["Close"]
    pc = c.shift(1)
    tr = np.maximum(np.maximum(h - l, (h - pc).abs()), (l - pc).abs())
    return tr.rolling(n, min_periods=n).mean() / c


def r10_ok(px: dict, cfg: Config) -> pd.DataFrame:
    adv = px["Volume"].rolling(cfg.adv_days, min_periods=cfg.adv_days).mean()
    return (px["Close"] > cfg.min_price) & (adv > cfg.min_adv)


def simulate(signals: pd.DataFrame, px: dict, cfg: Config, start, end,
             regime: pd.Series | None = None, earnings: dict | None = None,
             _pre: dict | None = None, exit_flags: pd.DataFrame | None = None) -> Result:
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    cal = px["Close"].index
    n = len(cal)
    cols = {t: k for k, t in enumerate(px["Close"].columns)}
    O, H, L, C = (px[f].to_numpy(float) for f in ("Open", "High", "Low", "Close"))
    pre = _pre or {}
    R10 = (pre.get("r10") if "r10" in pre else r10_ok(px, cfg)).to_numpy(bool)
    ATR = (pre.get("atr") if "atr" in pre else atr_pct(px, cfg.atr_n)).to_numpy(float)
    reg = regime.reindex(cal).to_numpy(object) if regime is not None else np.full(n, None, object)
    X = None
    if exit_flags is not None:
        X = (exit_flags.reindex(index=cal, columns=px["Close"].columns)
             .astype("boolean").fillna(False).to_numpy(bool))

    sig = signals[(signals.signal_date >= start) & (signals.signal_date <= end)].copy()
    sig["i"] = cal.searchsorted(sig.signal_date.values) + cfg.entry_delay   # non-trading day -> next trading day
    sig = sig[sig.i < (n if cfg.live else n - 1)].sort_values(["i", "priority", "ticker"])   # live: last night's signals too
    extra = [c for c in sig.columns if c not in ("i", "signal_date", "ticker", "priority")]
    by_i = {i: g for i, g in sig.groupby("i")}

    i0 = int(cal.searchsorted(start))
    last_sig_i = int(cal.searchsorted(end, side="right")) - 1 + cfg.entry_delay

    open_pos: list[dict] = []
    pending: dict[int, list[dict]] = {}
    blocked: dict[int, str] = {}
    trades, daily = [], []
    skips, events = Counter(), Counter()
    realized = realized_g = 0.0
    prev_eq = 0.0
    r7_ref = 0.0
    streak = 0
    log: list[dict] = []
    i = i0

    def skip(why, tk=None):
        skips[why] += 1
        log.append({"date": cal[min(i, n - 1)], "kind": "skip", "ticker": tk, "detail": why})

    def event(name, tk=None):
        events[name] += 1
        log.append({"date": cal[i], "kind": "rule event", "ticker": tk, "detail": name})

    def block(i, k, why):
        for j in range(i, i + k):
            blocked.setdefault(j, why)

    for i in range(i0, n):
        d = cal[i]
        if i > last_sig_i and not open_pos and not pending:
            break
        # 1. entries at the open (orders placed last night)
        for od in pending.pop(i, []):
            c = od["col"]; o, h, l = O[i, c], H[i, c], L[i, c]
            if not (o > 0):
                skip("no price data", od["ticker"]); continue
            if o <= od["limit"]:
                fill = o
            elif l <= od["limit"]:
                fill = od["limit"]
            else:
                skip("gapped past limit", od["ticker"]); continue
            a = od["atr"]
            if cfg.exits == "atr" and a > 0:
                sp, tp = min(cfg.atr_stop * a, cfg.stop), cfg.atr_target * a
            else:
                sp, tp = cfg.stop, cfg.target
            buy = fill * (1 + cfg.cost)
            open_pos.append({**od, "entry_i": i, "fill": fill, "shares": cfg.stake / buy,
                             "shares_g": cfg.stake / fill, "stop_px": fill * (1 - sp),
                             "target_px": fill * (1 + tp), "last": fill})
            log.append({"date": d, "kind": "entry", "ticker": od["ticker"], "detail": f"bought at {fill:.4f}"})
        # 2. exits
        closed_today = []
        still = []
        for p in open_pos:
            c = p["col"]; o, h, l, cl = O[i, c], H[i, c], L[i, c], C[i, c]
            day_n = i - p["entry_i"] + 1
            px_out, why, at_open = None, None, False
            if cl > 0:
                if day_n == 1:
                    if l <= p["stop_px"]:
                        px_out, why = p["stop_px"], "stop"
                else:
                    tgt_on = day_n >= cfg.min_hold
                    # strategy exit flagged at last night's close (never the signal day: i-1 >= entry_i)
                    strat = X is not None and i - 1 >= p["entry_i"] and X[i - 1, c]
                    lim = C[i - 1, c] * (1 - cfg.limit_pad) if strat else None
                    if strat and o >= lim:
                        px_out, why, at_open = o, "strategy", True
                    elif o <= p["stop_px"]:
                        px_out, why, at_open = o, "stop (gap)", True
                    elif tgt_on and o >= p["target_px"]:
                        px_out, why, at_open = o, "target", True
                    elif l <= p["stop_px"]:                   # stop before anything else intraday (cautious)
                        px_out, why = p["stop_px"], "stop"
                    elif strat and h >= lim:
                        px_out, why = lim, "strategy"
                    elif tgt_on and h >= p["target_px"]:
                        px_out, why = p["target_px"], "target"
                if px_out is None and day_n >= cfg.hold:
                    px_out, why = cl, "time"
                p["last"] = cl
            elif day_n >= cfg.hold:                       # no bar today (halt / delisted): last known close
                px_out, why = p["last"], "time (no data)"
            if px_out is None and i == n - 1 and not cfg.live:
                px_out, why = p["last"], "end of data (still open)"
            if px_out is None:
                still.append(p); continue
            sell = px_out * (1 - cfg.cost)
            pnl = p["shares"] * sell - cfg.stake
            pnl_g = p["shares_g"] * px_out - cfg.stake
            realized += pnl; realized_g += pnl_g
            t = {"ticker": p["ticker"], "signal_date": p["signal_date"], "entry_date": cal[p["entry_i"]],
                 "exit_date": d, "entry_px": p["fill"], "exit_px": px_out, "shares": p["shares"],
                 "stop_px": p["stop_px"], "target_px": p["target_px"], "hold_days": day_n,
                 "exit_reason": why, "exit_at_open": at_open, "pnl": pnl, "pnl_gross": pnl_g,
                 "ret_pct": 100 * pnl / cfg.stake, "regime": p["regime"]}
            t.update({k: p["extra"][k] for k in extra})
            trades.append(t); closed_today.append(t)
            log.append({"date": d, "kind": "exit", "ticker": p["ticker"], "detail": f"{why} at {px_out:.4f}, P/L {pnl:+.2f}"})
            if day_n == 1:
                event("stopped out on entry day (R13 day trade in a margin account)", p["ticker"])
        open_pos = still
        # 3. mark to market at the close; rule states
        open_pnl = sum(p["shares"] * p["last"] - cfg.stake for p in open_pos)
        open_pnl_g = sum(p["shares_g"] * p["last"] - cfg.stake for p in open_pos)
        eq = realized + open_pnl
        day_pnl = eq - prev_eq
        prev_eq = eq
        daily.append({"date": d, "equity": eq, "equity_gross": realized_g + open_pnl_g,
                      "day_pnl": day_pnl, "deployed": cfg.stake * len(open_pos), "n_open": len(open_pos)})
        if day_pnl <= cfg.daily_loss:
            event("R6 daily loss limit"); block(i + 1, 1, "R6")
        if eq - r7_ref <= cfg.total_stop:
            event("R7 total stop -> review"); block(i + 1, cfg.r7_pause, "R7"); r7_ref = eq
        for t in closed_today:
            streak = streak + 1 if t["pnl"] < 0 else 0
            if streak >= cfg.streak:
                event("R8 3 losses in a row -> review"); block(i + 1, cfg.r8_pause, "R8"); streak = 0
        if X is not None:                              # strategy-exit flags tonight -> sell limits for tomorrow
            for p in open_pos:
                if X[i, p["col"]]:
                    log.append({"date": d, "kind": "exit order", "ticker": p["ticker"],
                                "detail": f"sell limit {C[i, p['col']] * (1 - cfg.limit_pad):.4f} for the next open"})
        # 4. tonight's signals -> orders for tomorrow's open
        g = by_i.get(i)
        if g is None or (i + 1 >= n and not cfg.live):
            continue
        ei = i + 1
        held = {p["ticker"] for p in open_pos}
        if ei < n:
            win_lo, win_hi = cal[ei], cal[min(ei + cfg.blackout, n - 1)]
        else:                                          # live mode: tomorrow is not in the data yet
            win_lo = cal[-1] + pd.offsets.BDay(1)
            win_hi = cal[-1] + pd.offsets.BDay(1 + cfg.blackout)
        cands, seen = [], set()
        for r in g.itertuples(index=False):
            tk = r.ticker
            if tk in seen:
                continue
            seen.add(tk)
            c = cols.get(tk)
            if c is None or not (C[i, c] > 0):
                skip("no price data", tk)
            elif tk in held:
                skip("already held (R9/no duplicates)", tk)
            elif cfg.regime_filter and reg[i] == "down":
                skip("regime filter (down market)", tk)
            elif not R10[i, c]:
                skip("R10 liquidity", tk)
            elif earnings is not None and _in_blackout(earnings.get(tk), win_lo, win_hi):
                skip("R11 earnings blackout", tk)
            elif ei in blocked:
                skip(f"paused ({blocked[ei]})", tk)
            else:
                cands.append((tk, c, r))
        free = cfg.slots - len(open_pos)
        for k, (tk, c, r) in enumerate(cands):
            if k >= free:
                skip("no free slot (R2)", tk); continue
            pending.setdefault(ei, []).append({
                "ticker": tk, "col": c, "signal_date": cal[i], "limit": C[i, c] * (1 + cfg.limit_pad),
                "atr": ATR[i, c], "regime": reg[i], "extra": {k2: getattr(r, k2) for k2 in extra}})
            log.append({"date": d, "kind": "order", "ticker": tk,
                        "detail": f"buy limit {C[i, c] * (1 + cfg.limit_pad):.4f} for the next open"})
    tr = pd.DataFrame(trades)
    dl = pd.DataFrame(daily).set_index("date") if daily else pd.DataFrame()
    res = Result(tr, dl, skips, events, start, end, cfg, log=log)
    if cfg.live:
        last = n - 1
        for p in open_pos:
            res.open_positions.append({
                "ticker": p["ticker"], "signal_date": p["signal_date"], "entry_date": cal[p["entry_i"]],
                "entry_px": p["fill"], "shares": p["shares"], "stop_px": p["stop_px"], "target_px": p["target_px"],
                "day_n": last - p["entry_i"] + 1, "last_close": p["last"], "regime": p["regime"],
                "open_pnl": p["shares"] * p["last"] - cfg.stake, **p["extra"]})
            c = p["col"]
            if X is not None and last >= p["entry_i"] and X[last, c]:
                res.next_exits.append({"ticker": p["ticker"], "limit": C[last, c] * (1 - cfg.limit_pad),
                                       "reason": "strategy exit (flag at last close)"})
        for od in pending.get(n, []):
            res.next_orders.append({"ticker": od["ticker"], "signal_date": od["signal_date"], "limit": od["limit"],
                                    "atr": od["atr"], "regime": od["regime"], **od["extra"]})
    return res


def _in_blackout(dates, lo, hi) -> bool:
    if dates is None or len(dates) == 0:
        return False
    k = np.searchsorted(dates, np.datetime64(lo))
    return k < len(dates) and dates[k] <= np.datetime64(hi)


# ---------------------------------------------------------------- benchmarks and metrics

def add_matched(trades: pd.DataFrame, px: dict, bench: str = "SPY", cost: float = 0.001,
                stake: float = 100.0) -> pd.DataFrame:
    """Twin $100 trade in `bench` on the same dates (B-spy-benchmark.md (a))."""
    if trades.empty:
        return trades
    O, C = px["Open"][bench], px["Close"][bench]
    buy = O.reindex(trades.entry_date).to_numpy() * (1 + cost)
    sell = np.where(trades.exit_at_open, O.reindex(trades.exit_date).to_numpy(),
                    C.reindex(trades.exit_date).to_numpy()) * (1 - cost)
    col = bench.lower()
    trades = trades.copy()
    trades[f"{col}_pnl"] = stake * (sell / buy - 1)
    trades[f"excess_vs_{col}"] = trades["pnl"] - trades[f"{col}_pnl"]
    return trades


def add_unconditional(trades: pd.DataFrame, px: dict, start, end, bench: str = "SPY",
                      cost: float = 0.001, stake: float = 100.0) -> pd.DataFrame:
    """Conventions section 6.6 (timing strategies): for each trade, the average P/L of a $100
    `bench` trade of the same length started at the open of EVERY trading day in [start, end].
    Length m = sessions from entry day to exit day; the twin sells at the open m sessions later if
    the trade exited at an open, otherwise at that day's close. Same costs as the trade."""
    if trades.empty:
        return trades
    cal = px["Close"].index
    O = px["Open"][bench].to_numpy(float)
    C = px["Close"][bench].to_numpy(float)
    i0 = int(cal.searchsorted(pd.Timestamp(start)))
    i1 = int(cal.searchsorted(pd.Timestamp(end), side="right")) - 1
    ei = cal.get_indexer(trades.entry_date)
    xi = cal.get_indexer(trades.exit_date)
    m = xi - ei
    at_open = trades.exit_at_open.to_numpy(bool)
    cache: dict = {}

    def avg(k: int, opn: bool) -> float:
        if (k, opn) not in cache:
            d = np.arange(i0, min(i1, len(cal) - 1 - k) + 1)
            out = (O[d + k] if opn else C[d + k]) / O[d] - 1
            cache[(k, opn)] = float(np.nanmean(out)) if len(d) else float("nan")
        return cache[(k, opn)]

    u = np.array([avg(int(k), bool(o)) for k, o in zip(m, at_open)])
    trades = trades.copy()
    col = bench.lower()
    trades[f"uncond_{col}_pnl"] = stake * ((1 + u) * (1 - cost) / (1 + cost) - 1)
    trades[f"excess_vs_uncond_{col}"] = trades["pnl"] - trades[f"uncond_{col}_pnl"]
    return trades


def buy_and_hold(px: dict, start, end, bench="SPY", capital=500.0, cost=0.001) -> pd.Series:
    """Daily P/L path of $capital of `bench` bought at the first open >= start, held to end."""
    c = px["Close"][bench].loc[pd.Timestamp(start):pd.Timestamp(end)].dropna()
    o0 = px["Open"][bench].loc[c.index[0]]
    sh = capital / (o0 * (1 + cost))
    val = sh * c
    val.iloc[-1] = sh * c.iloc[-1] * (1 - cost)
    return val - capital


def _sharpe(day_pnl: pd.Series, capital=500.0) -> float:
    r = day_pnl / capital
    s = r.std()
    return float(r.mean() / s * math.sqrt(252)) if s and s > 0 else float("nan")


def _maxdd(eq: pd.Series) -> float:
    e = pd.concat([pd.Series([0.0]), eq.reset_index(drop=True)])
    return float((e - e.cummax()).min())


def _longest_losing(pnl: pd.Series) -> int:
    best = cur = 0
    for x in pnl:
        cur = cur + 1 if x < 0 else 0
        best = max(best, cur)
    return best


def metrics(res: Result, px: dict, capital: float = 500.0, bench: str = "SPY") -> dict:
    tr, dl = res.trades, res.daily
    end_bh = min(res.end, px["Close"].index[-1])
    bh = buy_and_hold(px, res.start, end_bh, bench, capital, res.cfg.cost)
    out = {"trades": len(tr)}
    if tr.empty:
        out.update({"SPY buy&hold $": bh.iloc[-1], "SPY buy&hold Sharpe": _sharpe(bh.diff().fillna(bh.iloc[0]), capital)})
        return out
    tr = add_matched(tr, px, bench, res.cfg.cost, res.cfg.stake)
    timing = res.cfg.bench_mode == "timing"
    if timing:
        tr = add_unconditional(tr, px, res.start, end_bh, bench, res.cfg.cost, res.cfg.stake)
    years = len(dl) / 252
    wins, losses = tr.pnl[tr.pnl > 0], tr.pnl[tr.pnl <= 0]
    ex = tr[f"excess_vs_{bench.lower()}"]
    sh = _sharpe(dl.day_pnl, capital)
    out.update({
        "total net $": tr.pnl.sum(), "total gross $": tr.pnl_gross.sum(),
        "total net % of $500": 100 * tr.pnl.sum() / capital,
        "avg net $ per $100 trade": tr.pnl.mean(), "avg gross $ per trade": tr.pnl_gross.mean(),
        "win rate %": 100 * (tr.pnl > 0).mean(),
        "avg win $": wins.mean() if len(wins) else float("nan"),
        "avg loss $": losses.mean() if len(losses) else float("nan"),
        "win/loss size ratio": (wins.mean() / -losses.mean()) if len(wins) and len(losses) and losses.mean() < 0 else float("nan"),
        "max drawdown $": _maxdd(dl.equity), "max drawdown % of $500": 100 * _maxdd(dl.equity) / capital,
        "longest losing streak": _longest_losing(tr.sort_values("exit_date").pnl),
        "Sharpe (sleeve)": sh, "Sharpe x sqrt(years)": sh * math.sqrt(years) if years > 0 else float("nan"),
        "avg $ deployed": dl.deployed.mean(), "trades per year": len(tr) / years if years else float("nan"),
        "matched SPY avg $ per trade": tr[f"{bench.lower()}_pnl"].mean(),
        "excess vs SPY avg $ per trade": ex.mean(),
        "excess t-stat (naive)": ex.mean() / (ex.std() / math.sqrt(len(ex))) if len(ex) > 1 and ex.std() > 0 else float("nan"),
    })
    if timing:
        ux = tr[f"excess_vs_uncond_{bench.lower()}"]
        out.update({
            "uncond. SPY same-length avg $ per trade": tr[f"uncond_{bench.lower()}_pnl"].mean(),
            "excess vs uncond. SPY avg $ per trade": ux.mean(),
            "excess vs uncond. SPY t-stat (naive)": ux.mean() / (ux.std() / math.sqrt(len(ux))) if len(ux) > 1 and ux.std() > 0 else float("nan"),
        })
    out.update({
        "SPY buy&hold $ (on $500)": bh.iloc[-1],
        "SPY buy&hold Sharpe": _sharpe(bh.diff().fillna(bh.iloc[0]), capital),
        "SPY buy&hold max drawdown $": _maxdd(bh),
    })
    for k, v in tr.exit_reason.value_counts().items():
        out[f"exits: {k}"] = int(v)
    return out


def verdict(m: dict) -> str:
    """Conventions section 6, for one (strategy V1, test period) metrics dict."""
    if m.get("trades", 0) == 0:
        return "NO TRADES"
    timing = "excess vs uncond. SPY avg $ per trade" in m        # section 6.6
    ex = m["excess vs uncond. SPY avg $ per trade"] if timing else m["excess vs SPY avg $ per trade"]
    tst = m["excess vs uncond. SPY t-stat (naive)"] if timing else m["excess t-stat (naive)"]
    beats = ex > 0 and m["Sharpe (sleeve)"] > m["SPY buy&hold Sharpe"]
    txt = "BEATS SPY after costs" if beats else "DOES NOT BEAT SPY after costs"
    if timing:
        txt += " [timing benchmark, conventions 6.6]"
    if beats and tst >= 3:
        txt += " (convincing: t >= 3)"
    elif beats:
        txt += f" (not convincing: t = {tst:.2f} < 3)"
    if m["trades"] < 30:
        txt += "; TOO FEW TRADES TO JUDGE (< 30)"
    return txt


def regime_table(res: Result, px: dict) -> pd.DataFrame:
    tr = add_matched(res.trades, px, "SPY", res.cfg.cost, res.cfg.stake)
    if tr.empty:
        return pd.DataFrame()
    timing = res.cfg.bench_mode == "timing"
    if timing:
        tr = add_unconditional(tr, px, res.start, min(res.end, px["Close"].index[-1]), "SPY", res.cfg.cost, res.cfg.stake)
    g = tr.assign(regime=tr.regime.fillna("unlabelled")).groupby("regime")
    df = pd.DataFrame({"trades": g.size(), "avg net $": g.pnl.mean(), "win rate %": 100 * g.pnl.apply(lambda s: (s > 0).mean()),
                       "matched SPY avg $": g.spy_pnl.mean(), "excess avg $": g.excess_vs_spy.mean()})
    if timing:
        df["uncond. SPY avg $"] = g.uncond_spy_pnl.mean()
        df["excess vs uncond. SPY $"] = g.excess_vs_uncond_spy.mean()
    return df.round(2)


def run_variants(signals, px, periods: dict, regime, earnings=None, base: Config = Config(),
                 variants=VARIANTS, exit_flags: pd.DataFrame | None = None) -> dict:
    """{(variant, period): Result} for every variant and period, sharing precomputed R10/ATR."""
    pre = {"r10": r10_ok(px, base), "atr": atr_pct(px, base.atr_n)}
    out = {}
    for v, kw in variants.items():
        cfg = dataclasses.replace(base, **kw)
        for pname, (a, b) in periods.items():
            out[(v, pname)] = simulate(signals, px, cfg, a, b, regime, earnings, _pre=pre, exit_flags=exit_flags)
    return out


def _fmt(x) -> str:
    if isinstance(x, (int, np.integer)):
        return f"{x:,}"
    if isinstance(x, float):
        return "–" if math.isnan(x) else f"{x:,.2f}"
    return str(x)


def metrics_table(results: dict, px: dict) -> pd.DataFrame:
    cols = {f"{v} {p}": metrics(r, px) for (v, p), r in results.items()}
    df = pd.DataFrame(cols)
    order = [k for k in next(iter(cols.values())).keys()]
    rest = [k for k in df.index if k not in order]
    return df.loc[order + sorted(rest)]


_COUNT_ROWS = ("trades", "exits", "longest", "skipped", "R6", "R7", "R8", "stopped")


def to_markdown(df: pd.DataFrame) -> str:
    head = "| | " + " | ".join(map(str, df.columns)) + " |\n|---|" + "---:|" * len(df.columns) + "\n"
    def cell(i, v):
        if str(i).startswith(_COUNT_ROWS) and isinstance(v, (float, np.floating)) and not math.isnan(v):
            return f"{int(v):,}"
        return _fmt(v)
    return head + "\n".join("| " + str(i) + " | " + " | ".join(cell(i, v) for v in row) + " |"
                            for i, row in zip(df.index, df.itertuples(index=False)))


def skips_table(results: dict) -> pd.DataFrame:
    rows = {}
    for (v, p), r in results.items():
        rows[f"{v} {p}"] = {**{f"skipped: {k}": n for k, n in r.skips.items()}, **dict(r.events)}
    return pd.DataFrame(rows).fillna(0).astype(int).sort_index()


# ---------------------------------------------------------------- report files

def write_report(name: str, results: dict, px: dict, out_dir, header_md: str = "",
                 main_keys: list | None = None, extra_md: str = "") -> dict:
    """Write results.md (numbers only), trades.csv and equity.csv. Returns the metrics dict.

    results: {(label, period): Result}. Keys whose label is V1..V4 go in the main table;
    any other label (cost stress, robustness, baselines) goes in a second table.
    """
    import pathlib
    out = pathlib.Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    if main_keys is not None:                    # explicit runs (e.g. an improvement round)
        main = {k: results[k] for k in main_keys}
        other = {k: r for k, r in results.items() if k not in main}
    else:
        main = {k: r for k, r in results.items() if k[0] in VARIANTS}
        other = {k: r for k, r in results.items() if k[0] not in VARIANTS}
    m_main = metrics_table(main, px)
    lines = [f"# {name}: backtest results (generated)", "",
             "*Numbers only, written by code/project/tradesim.py. Interpretation is in summary.md. "
             "Educational, not financial advice.*", "", header_md, ""]
    for p in ("build", "test"):
        if ("V1", p) in main:
            mm = metrics(main[("V1", p)], px)
            lines.append(f"- **V1 (headline) {p} period: {verdict(mm)}**")
    title = "Runs" if main_keys is not None else "All four variants, build and test"
    lines += ["", f"## {title} (net of 10 bps per side unless it says gross)", "",
              to_markdown(m_main), ""]
    if other:
        lines += ["## Cost stress, robustness checks and baselines (not used for selection)", "",
                  to_markdown(metrics_table(other, px)), ""]
    for p in ("build", "test"):
        if ("V1", p) in main:
            rt = regime_table(main[("V1", p)], px)
            if not rt.empty:
                lines += [f"## V1 {p}: by market condition at entry", "", to_markdown(rt), ""]
    lines += ["## Skipped signals and rule events", "", to_markdown(skips_table(results)), "", extra_md]
    (out / "results.md").write_text("\n".join(lines))
    trs, eqs = [], {}
    for (v, p), r in results.items():
        if not r.trades.empty:
            tr = add_matched(r.trades, px, "SPY", r.cfg.cost, r.cfg.stake)
            if r.cfg.bench_mode == "timing":
                tr = add_unconditional(tr, px, r.start, min(r.end, px["Close"].index[-1]), "SPY", r.cfg.cost, r.cfg.stake)
            trs.append(tr.assign(variant=v, period=p))
        if not r.daily.empty:
            eqs[f"{v} {p}"] = r.daily.equity
    if trs:
        t = pd.concat(trs)
        num = t.select_dtypes("number").columns
        t[num] = t[num].round(4)
        t.to_csv(out / "trades.csv", index=False)
    if eqs:
        pd.DataFrame(eqs).round(2).to_csv(out / "equity.csv")
    return {k: metrics(r, px) for k, r in results.items()}
