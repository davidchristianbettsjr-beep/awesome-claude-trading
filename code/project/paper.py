"""
Paper runner for the S5 practice run (journal/rules.md, "Practice paper run: S5").

Run every evening after the close (the scheduled task does this, about 19:20 New York time):

    python3 -I code/project/paper.py

How it works (one idea: the backtest code IS the paper trader):
  1. Download fresh daily bars for the 21 ETFs. If today's bar exists before 17:00 New York time,
     drop it: it may be a partial bar.
  2. Re-run tradesim.simulate() for S5 V1 from the first signal evening (15 Dec 2026) to the
     latest close, in live mode. Every decision on day t uses data up to day t's close only, so
     re-running from the start each evening gives the same past decisions plus tonight's, unless the
     data source changed past prices (a dividend recorded, a bar revised): step 3 checks for that.
  3. Sync the journal and reports from that result (backlog M1 and M2, 2026-12-22):
       journal/paper/orders-log.csv   every order frozen as issued; only a 'pending' outcome is filled in
       journal/trades.csv          closed paper trades, append-only and as filled (IDs P-0001, ...); a
                                   trade only the re-run has (its order was never issued) is not added
       journal/paper/prices-seen.csv  each bar as first seen; tonight's prices are compared with it
       journal/paper/restatements.csv every difference between the re-run and the record, with its cause:
                                   adjustment (dividend), revision (revised bar) or MISMATCH (a past
                                   decision changed: a warning every evening, the owner decides)
       journal/paper/*.csv         open positions, tonight's orders, equity vs the SPY control, dated
                                   event log, run log (with late-day flags)
       journal/checklists/         one R15 pre-trade checklist per buy order
       journal/lessons.md          a post-mortem stub per closed trade and a REVIEW draft per
                                   R7/R8 event (prepended; text written by hand is never overwritten)
       reports/week-*.md, month-*.md, dashboard.html (paper_dashboard.py); weekly and final reports
                                   split trades from on-time orders and from late ones (computed after
                                   the open they were for) and list the week's restatements
  4. Print a short summary for the evening message.

Nothing here talks to a broker. Paper only: Phase 5 stays locked.
Educational only. Not investment advice.
"""
from __future__ import annotations

import argparse
import dataclasses
import datetime as dt
import pathlib
import re
import sys
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tradesim as ts  # noqa: E402
import s5_etf_pullback as s5  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
NY = ZoneInfo("America/New_York")

START = pd.Timestamp("2026-12-15")          # first signal evening (rules.md declaration)
END = pd.Timestamp("2027-02-12")            # last evening that can produce a new entry
CONTROL_START = pd.Timestamp("2026-12-16")  # $500 of SPY bought at this open and held
STRATEGY = "S5"
STRATEGY_NAME = "S5 ETF pullback (V1)"
SPEC = "strategies/mine/S5-etf-pullback.md"
ENTRY_RULE = "close above its 200-day average AND 2-day RSI below 10 -> buy at the next open"
CFG = dataclasses.replace(s5.BASE, **ts.VARIANTS["V1"], live=True)
CAPITAL = 500.0
CONFIDENCE = 2
CONFIDENCE_WHY = ("mechanical rule, same for every trade. S5 failed its backtest after costs "
                  "(test period: -$0.01 per trade vs unconditional SPY, t = -0.18), so this is "
                  "practice, not a bet")
CLOSE_CUTOFF = dt.time(17, 0)               # before this, today's bar may be partial
# NYSE full-day holidays in the run window (early closes don't change the day count)
HOLIDAYS = ["2026-01-01", "2026-01-19", "2026-02-16", "2026-04-03", "2026-05-25", "2026-06-19", "2026-07-03",
            "2026-09-07", "2026-11-26", "2026-12-25",
            "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18", "2027-07-05"]
SESSION = pd.offsets.CustomBusinessDay(holidays=HOLIDAYS)

TRADE_COLS = ["trade_id", "mode", "entry_date", "exit_date", "ticker", "strategy", "entry_price",
              "exit_price", "shares", "dollars_in", "dollars_out", "pnl_dollars", "pnl_pct", "hold_days",
              "stop_price", "target_price", "exit_reason", "entry_reason", "confidence", "market_condition"]
EXIT_MAP = {"stop (gap)": "stop", "time (no data)": "time"}
TODO = "_(to fill in)_"

# Scheduled events from research/2026-12-09-news-earnings.md (dates as published then; check before use)
MARKET_EVENTS = [
    ("2026-12-17", "Micron, Accenture, Nike earnings"),
    ("2026-12-18", "Quarterly options and futures expiry (triple witching)"),
    ("2026-12-21", "Nasdaq-100 annual changes take effect"),
    ("2026-12-24", "Early close (13:00)"),
    ("2026-12-25", "Market closed (Christmas)"),
    ("2027-01-01", "Market closed (New Year's Day)"),
    ("2027-01-08", "Jobs report (December)"),
    ("2027-01-13", "CPI (December)"),
    ("2027-01-14", "Big banks start reporting Q4 (12-15 Jan)"),
    ("2027-01-18", "Market closed (Martin Luther King Jr. Day)"),
    ("2027-01-20", "Earnings season ramps up (19-22 Jan)"),
    ("2027-01-27", "Fed decision (26-27 Jan meeting); peak earnings week 26-29 Jan"),
    ("2027-02-02", "Mega-cap tech earnings (1-4 Feb)"),
    ("2027-02-05", "Jobs report (January)"),
    ("2027-02-11", "CPI (January)"),
    ("2027-02-15", "Market closed (Presidents' Day)"),
    ("2027-02-24", "Nvidia earnings (estimate)"),
    ("2027-03-17", "Fed decision (16-17 Mar meeting)"),
]


# ---------------------------------------------------------------- small helpers

def money(x: float) -> str:
    return f"{'+' if x > 0 else '-' if x < 0 else ''}${abs(x):,.2f}"


def pct(x: float) -> str:
    return f"{x:+.1f}%"


def day(d) -> str:
    return pd.Timestamp(d).strftime("%a %d %b %Y")


def iso(d) -> str:
    return pd.Timestamp(d).strftime("%Y-%m-%d")


def read_csv(path: pathlib.Path, **kw) -> pd.DataFrame:
    if path.exists() and path.stat().st_size > 0:
        return pd.read_csv(path, **kw)
    return pd.DataFrame()


def write_csv(df: pd.DataFrame, path: pathlib.Path, cols=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    if cols is not None:
        df = df.reindex(columns=cols)
    df.to_csv(path, index=False)                    # values are rounded where they are made


def md_table(rows: list[list], header: list[str], align: str | None = None) -> str:
    align = align or "l" + "r" * (len(header) - 1)
    sep = ["---:" if a == "r" else "---" for a in align]
    out = ["| " + " | ".join(header) + " |", "| " + " | ".join(sep) + " |"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def keep_section(path: pathlib.Path, heading: str) -> str | None:
    """Text written by hand under `heading` in an existing report, so regenerating keeps it."""
    if not path.exists():
        return None
    m = re.search(rf"^{re.escape(heading)}\n(.*?)(?=^## |\Z)", path.read_text(), re.S | re.M)
    if not m:
        return None
    body = m.group(1).strip()
    return None if (not body or TODO in body) else body


# ---------------------------------------------------------------- M2: the record as issued, and restatements
# The re-run uses the data source's latest prices, and those change after the fact: after each ex-dividend
# date Yahoo rescales every earlier price of that fund, and it sometimes revises a bar. So the order log and
# journal/trades.csv keep orders and fills exactly as first recorded, journal/paper/prices-seen.csv keeps
# every bar as first seen, and each evening the re-run is compared with both. Every difference goes into
# journal/paper/restatements.csv with its cause. Nothing here changes a trading decision.

SEEN_COLS = ["date", "ticker", "open", "high", "low", "close", "first_seen", "source"]
RESTATE_COLS = ["found_at", "data_through", "trade_id", "ticker", "item", "recorded", "now", "kind", "cause"]
TOL = 1e-5            # relative: two prices, or two price ratios, are the same within this. Journal prices have
                      # 4 decimals (under 2e-6 of an S5 ETF's price) and the snapshot 6; a dividend moves prices
                      # by 1e-3 or more, and the smallest revision seen so far was 2.3e-5 (XLP's open, 21 Dec 2026)
ADJ, REV, MISMATCH = "adjustment", "revision", "MISMATCH"


def same(a, b, tol: float = TOL) -> bool:
    a, b = float(a), float(b)
    return abs(a - b) <= tol * max(abs(a), abs(b), 1e-9)


def seen_ratios(px: dict, seen: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Open and close now divided by the open and close first seen, for each (date, ticker) in the snapshot."""
    if seen.empty:
        return pd.DataFrame(), pd.DataFrame()
    s = seen.assign(date=pd.to_datetime(seen.date))
    out = []
    for field, col in (("Open", "open"), ("Close", "close")):
        first = s.pivot(index="date", columns="ticker", values=col)
        out.append(px[field].reindex(index=first.index, columns=first.columns) / first)
    return out[0], out[1]


def find_rescales(qc: pd.Series, seen_close: pd.Series, newer: pd.Timestamp | None) -> list[dict]:
    """Steps in one ticker's close-now / close-first-seen ratio (dates ascending).

    A step between two sessions means the data source rescaled every earlier price at once. Just below 1
    it is a dividend, with its ex-date at the later session: Yahoo scales earlier prices by
    1 - dividend / (close the day before), so dividend = (1 - factor) x that close. Far from 1 it is a
    split. One session out of line with both neighbours is a revised bar. `newer` is the session after
    the snapshot (tonight's new bar, first seen now, so its ratio is 1); None if tonight added no bar."""
    q = qc.dropna()
    if q.empty:
        return []
    dates, v = list(q.index), [float(x) for x in q.values]
    n = len(v)
    tail = [(newer, 1.0)] if newer is not None else []
    out, rev = [], set()
    for k in range(n):
        right = v[k + 1] if k + 1 < n else (1.0 if tail else None)
        left = v[k - 1] if k > 0 else None
        if right is None:                       # last bar, nothing newer
            if not same(v[k], 1.0) and (left is None or not same(left, v[k])):
                rev.add(k)
        elif not same(v[k], right) and left is not None and same(left, right):
            rev.add(k)
    for k in sorted(rev):
        out.append({"kind": REV, "date": dates[k], "factor": v[k], "dividend": np.nan,
                    "seen": float(seen_close.get(dates[k], np.nan))})
    w = v[:]
    for k in sorted(rev, reverse=True):         # a revised bar takes its newer neighbour's level (the last
        w[k] = w[k + 1] if k + 1 < n else (1.0 if tail else w[k - 1] if k > 0 else 1.0)   # bar: its older one)
    pts = list(zip(dates, w)) + tail
    if not tail and not same(w[-1], 1.0):
        pts.append((None, 1.0))                 # rescaled up to the last bar: the ex-date is the next session
    for k in range(len(pts) - 1):
        a, b = pts[k][1], pts[k + 1][1]
        if same(a, b):
            continue
        f = a / b
        before = float(seen_close.get(pts[k][0], np.nan))
        div = (1 - f) * before if 0.85 < f < 1 else np.nan
        out.append({"kind": ADJ, "date": pts[k + 1][0], "factor": f, "dividend": div, "seen": before,
                    "last_before": pts[k][0]})
    return out


def outcome_type(s) -> str:
    """An order-log outcome without its price: 'filled', 'not needed: stop', 'pending', ..."""
    s = str(s)
    if s.startswith("filled at"):
        return "filled"
    m = re.match(r"not needed: (\w+)", s)
    return f"not needed: {m.group(1)}" if m else s


def fill_price(s) -> float | None:
    m = re.match(r"filled at ([0-9.]+)", str(s))
    return float(m.group(1)) if m else None


def resolve_order(side: str, limit: float, bar) -> str | None:
    """The outcome of an issued order from its day's prices (o, h, l), by the simulator's fill rules:
    a buy fills at the open if the open is at or below the limit, else at the limit if the low reaches it;
    a bounce-exit sell fills at the open if the open is at or above the limit, else at the limit if the high
    reaches it. None when the day's prices are not in yet."""
    if bar is None:
        return None
    o, h, l = bar
    if not (o > 0):
        return "not filled (no price data)"
    if side == "buy limit":
        return (f"filled at {o:.4f}" if o <= limit else f"filled at {limit:.4f}" if l <= limit
                else "not filled (gapped past limit)")
    return (f"filled at {o:.4f}" if o >= limit else f"filled at {limit:.4f}" if h >= limit
            else "not filled (price stayed below the limit); position kept")


def freeze_orders(view: pd.DataFrame, old: pd.DataFrame, prev_last: pd.Timestamp, stamp: str,
                  explain, bar=None) -> tuple[pd.DataFrame, list[dict]]:
    """M2. The order log as issued. A row, once written, keeps its values; only a 'pending' outcome is
    filled in, once. An order the re-run makes for an evening processed before tonight that was never
    issued is reported, not added. Returns the log to write and the differences from the re-run.
    `explain(ticker, recorded, now, dates)` -> (kind, cause) for a changed price; `bar(ticker, date)` ->
    (open, high, low) or None, used to settle an issued order the re-run no longer makes."""
    cols = ["trade_id", "placed_after_close", "for_open_of", "ticker", "side", "limit", "outcome", "first_seen"]
    diffs = []

    def key(r):
        return str(r["placed_after_close"]), str(r["ticker"]), str(r["side"])

    def diff(tid, tk, item, recorded, now, kind, cause):
        diffs.append({"trade_id": "" if pd.isna(tid) else str(tid), "ticker": tk, "item": item,
                      "recorded": recorded, "now": now, "kind": kind, "cause": cause})

    todo = {key(r): r for r in view.to_dict("records")}
    rows = []
    for o in ([] if old.empty else old.to_dict("records")):
        v = todo.pop(key(o), None)
        what = f"{o['side']} placed after the close of {o['placed_after_close']}"
        if v is None:
            note = ""
            if str(o["outcome"]) == "pending" and bar is not None:
                got = resolve_order(o["side"], float(o["limit"]), bar(o["ticker"], o["for_open_of"]))
                if got:
                    o["outcome"] = got
                    note = (f"; settled from the prices of {o['for_open_of']} by the simulator's fill rules" +
                            (": the journal now holds a position the re-run does not manage"
                             if o["side"] == "buy limit" and got.startswith("filled") else ""))
            diff(o["trade_id"], o["ticker"], what, f"limit {float(o['limit']):.4f}; {o['outcome']}", "makes no such order",
                 MISMATCH, "the re-run no longer makes this order: a signal or a position on that evening changed" + note)
            rows.append(o)
            continue
        if not same(o["limit"], v["limit"]):
            kind, cause = explain(o["ticker"], float(o["limit"]), float(v["limit"]), [o["placed_after_close"]])
            diff(o["trade_id"], o["ticker"], f"{what}: limit", f"{float(o['limit']):.4f}", f"{float(v['limit']):.4f}",
                 kind, cause)
        if str(o["outcome"]) == "pending":
            o["outcome"] = v["outcome"]                       # resolved once, the evening after it was placed
        elif outcome_type(o["outcome"]) != outcome_type(v["outcome"]):
            diff(o["trade_id"], o["ticker"], f"{what}: outcome", str(o["outcome"]), str(v["outcome"]), MISMATCH,
                 "the re-run's outcome for this order differs from the one recorded")
        rows.append(o)
    for v in todo.values():
        if pd.Timestamp(v["placed_after_close"]) <= prev_last:
            diff(v["trade_id"], v["ticker"], f"{v['side']} placed after the close of {v['placed_after_close']}",
                 "never issued", f"limit {float(v['limit']):.4f}", MISMATCH,
                 "the re-run now makes an order for an evening already processed (a signal appeared in hindsight): "
                 "not added to the log")
            continue
        rows.append({**v, "first_seen": stamp})
    return pd.DataFrame(rows, columns=cols), diffs


def order_timing(olog: pd.DataFrame) -> dict[str, dict]:
    """M1. trade_id -> {'buy': late?, 'sell': late?}: an order is late when it was first seen after the
    09:30 open it was meant for (a real trader could not have placed it). Only the sell order that filled
    counts."""
    out: dict[str, dict] = {}
    if olog is None or olog.empty:
        return out
    for r in olog.itertuples():
        tid = "" if pd.isna(r.trade_id) else str(r.trade_id)
        if not tid or pd.isna(r.first_seen):
            continue
        side = "buy" if r.side == "buy limit" else "sell"
        if side == "sell" and not str(r.outcome).startswith("filled"):
            continue
        seen = dt.datetime.strptime(str(r.first_seen)[:16], "%Y-%m-%d %H:%M").replace(tzinfo=NY)
        late = seen > dt.datetime.combine(pd.Timestamp(r.for_open_of).date(), dt.time(9, 30), NY)
        d = out.setdefault(tid, {"buy": False, "sell": False})
        d[side] = d[side] or late
    return out


def cents(x: pd.DataFrame) -> float:
    """Total P/L of trades, each rounded to the cent first (as the journal records it), so parts add up to totals."""
    return float(x.pnl.round(2).sum()) if len(x) else 0.0


def timing_label(d: dict | None) -> str:
    b, s = bool((d or {}).get("buy")), bool((d or {}).get("sell"))
    return "late buy and sell" if b and s else "late buy" if b else "late sell" if s else "on time"


class Calendar:
    """Trading days: the data's own dates, then NYSE weekdays minus HOLIDAYS beyond the data."""

    def __init__(self, cal: pd.DatetimeIndex):
        self.cal = cal

    def shift(self, d, k: int) -> pd.Timestamp:
        d = pd.Timestamp(d)
        if d in self.cal:
            j = self.cal.get_loc(d) + k
            if 0 <= j < len(self.cal):
                return self.cal[j]
            return self.cal[-1] + (j - len(self.cal) + 1) * SESSION
        return d + k * SESSION

    def next_session(self, d) -> pd.Timestamp:
        return self.shift(d, 1)


# ---------------------------------------------------------------- data and simulation

def load_market(now: dt.datetime, max_age_hours: float) -> tuple[dict, pd.Series, list[str]]:
    warnings = []
    px, regime = s5.load(max_age_hours=max_age_hours)
    last = px["Close"].index[-1]
    if last.date() >= now.date() and now.time() < CLOSE_CUTOFF:
        keep = px["Close"].index < pd.Timestamp(now.date())
        px = {f: df.loc[keep] for f, df in px.items()}
        regime = regime.loc[regime.index < pd.Timestamp(now.date())]
        warnings.append(f"dropped today's bar ({now.date()}): run before {CLOSE_CUTOFF:%H:%M} New York time, "
                        "so it may be partial")
    # newest session whose close should be in the data by now
    today = pd.Timestamp(now.date())
    is_session = today.weekday() < 5 and iso(today) not in HOLIDAYS
    expected = today if (is_session and now.time() >= CLOSE_CUTOFF) else today - SESSION
    if px["Close"].index[-1] < expected:
        warnings.append(f"data ends {iso(px['Close'].index[-1])} but the {iso(expected)} close should exist: "
                        "the data source has not updated yet; the next run will process that day (it may be late)")
    bad = [t for t in s5.ETFS if not (px["Close"][t].iloc[-1] > 0)]
    if bad:
        warnings.append(f"no close on the last bar for {', '.join(bad)}")
    return px, regime, warnings


def simulate(px, regime):
    sig = s5.signals(px["Close"])
    flags = s5.bounce_flags(px["Close"])
    res = ts.simulate(sig, px, CFG, START, END, regime, exit_flags=flags)
    return res, sig, flags


# ---------------------------------------------------------------- the runner

@dataclasses.dataclass
class Paper:
    out: pathlib.Path
    now: dt.datetime
    px: dict
    regime: pd.Series
    res: ts.Result
    warnings: list

    def __post_init__(self):
        self.j = self.out / "journal"
        self.pdir = self.j / "paper"
        self.chk = self.j / "checklists"
        self.rep = self.out / "reports"
        self.cal = self.px["Close"].index
        self.C = Calendar(self.cal)
        self.last = self.cal[-1]
        self.log = pd.DataFrame(self.res.log, columns=["date", "kind", "ticker", "detail"])
        self.log = self.log[self.log.date >= START].reset_index(drop=True)
        dl = self.res.daily
        self.daily = dl[dl.index >= START] if not dl.empty else dl
        self.spy = self._control()
        self.stamp = self.now.strftime("%Y-%m-%d %H:%M %Z")
        self.prev_last = START - pd.Timedelta(days=1)   # last bar processed by an earlier run (new_and_late_days)
        self.found: list[dict] = []          # M2: differences between the re-run and the record, tonight
        self.new_restated: list[dict] = []   # ... of which not logged before
        self.mismatches: list[dict] = []     # ... of which a decision differs (the owner decides)
        self.why: dict = {}                  # (ticker, date) -> (q_open, q_close, kind, cause)
        self.rescales: dict = {}             # ticker -> rescales found (dividends, splits, revised bars)
        self.timing: dict = {}               # M1: trade_id -> late buy / late sell
        self.journal_ids: set | None = None  # set by sync_trades

    # ---- IDs: one per buy order (an unfilled order keeps its ID; IDs are never reused)
    def assign_ids(self, new_days: list[str] | None = None):
        """IDs go only to orders from evenings processed for the first time tonight (M2). An order the
        re-run makes for an earlier evening was never issued, so it gets no ID (freeze_orders reports it)."""
        path = self.pdir / "ids.csv"
        ids = read_csv(path, parse_dates=["signal_date"])
        if ids.empty:
            ids = pd.DataFrame(columns=["trade_id", "signal_date", "ticker"])
        known = {(iso(r.signal_date), r.ticker): r.trade_id for r in ids.itertuples()}
        n = max([int(t.split("-")[1]) for t in known.values()] or [0])
        rows = []
        for r in self.log[self.log.kind == "order"].itertuples():
            k = (iso(r.date), r.ticker)
            if k not in known and (new_days is None or iso(r.date) in new_days):
                n += 1
                known[k] = f"P-{n:04d}"
                rows.append({"trade_id": known[k], "signal_date": iso(r.date), "ticker": r.ticker})
        if rows:
            ids = pd.concat([ids.assign(signal_date=ids.signal_date.map(iso)), pd.DataFrame(rows)])
            write_csv(ids, path, ["trade_id", "signal_date", "ticker"])
        self.ids = known

    def tid(self, signal_date, ticker) -> str:
        return self.ids.get((iso(signal_date), ticker), "")

    # ---- the $500 SPY control
    def _control(self) -> pd.Series:
        idx = self.daily.index if not self.daily.empty else self.cal[self.cal >= START]
        s = pd.Series(0.0, index=idx)
        if self.last >= CONTROL_START:
            c = self.px["Close"]["SPY"].loc[CONTROL_START:]
            o0 = self.px["Open"]["SPY"].loc[c.index[0]]
            sh = CAPITAL / (o0 * (1 + CFG.cost))
            v = (sh * c - CAPITAL).reindex(idx)      # marked at the close, like the sleeve (no exit cost)
            s = v.fillna(0.0).where(idx >= c.index[0], 0.0)
        return s

    # ---- orders: every buy and strategy sell ever placed, with its outcome
    def orders_log(self) -> pd.DataFrame:
        trades = self.res.trades
        rows = []
        for r in self.log[self.log.kind.isin(["order", "exit order"])].itertuples():
            for_date = self.C.next_session(r.date)
            limit = float(r.detail.split()[2])
            if r.kind == "order":
                tid = self.tid(r.date, r.ticker)
                ent = self.log[(self.log.date == for_date) & (self.log.ticker == r.ticker)]
                fill = ent[ent.kind == "entry"]
                miss = ent[(ent.kind == "skip") & ent.detail.isin(["gapped past limit", "no price data"])]
                if len(fill):
                    outcome = f"filled at {float(fill.detail.iloc[0].split()[-1]):.4f}"
                elif len(miss):
                    outcome = f"not filled ({miss.detail.iloc[0]})"
                else:
                    outcome = "pending"
                side = "buy limit"
            else:
                pos = self._position_for(r.ticker, r.date)
                tid = pos.get("trade_id", "")
                t = trades[(trades.ticker == r.ticker) & (trades.exit_date == for_date)] if len(trades) else trades
                if for_date > self.last:
                    outcome = "pending"
                elif len(t):
                    why = t.exit_reason.iloc[0]
                    outcome = (f"filled at {t.exit_px.iloc[0]:.4f}" if why == "strategy"
                               else f"not needed: {EXIT_MAP.get(why, why)} exit at {t.exit_px.iloc[0]:.4f} first")
                else:
                    outcome = "not filled (price stayed below the limit); position kept"
                side = "sell limit (bounce exit)"
            rows.append({"trade_id": tid, "placed_after_close": iso(r.date), "for_open_of": iso(for_date),
                         "ticker": r.ticker, "side": side, "limit": round(limit, 4), "outcome": outcome})
        return pd.DataFrame(rows, columns=["trade_id", "placed_after_close", "for_open_of", "ticker", "side",
                                           "limit", "outcome"])

    def freeze(self, view: pd.DataFrame) -> pd.DataFrame:
        """M2: the order log as issued (freeze_orders), with tonight's differences recorded."""
        old = read_csv(self.pdir / "orders-log.csv", dtype={"trade_id": str})
        log, diffs = freeze_orders(view, old, self.prev_last, self.stamp, self.explain, self._bar)
        for d in diffs:
            self.restate(**d)
        self.timing = order_timing(log)
        return log

    def _bar(self, ticker: str, date) -> tuple | None:
        d = pd.Timestamp(date)
        if d > self.last or d not in self.px["Open"].index:
            return None
        return tuple(float(self.px[f].at[d, ticker]) for f in ("Open", "High", "Low"))

    # ---- M2: prices as first seen, rescales found, and the cause of each difference
    def check_data(self):
        """Compare tonight's prices with the bars as first seen (journal/paper/prices-seen.csv)."""
        path = self.pdir / "prices-seen.csv"
        self.seen = read_csv(path)
        if self.seen.empty:
            if self.prev_last >= START:
                self.warnings.append("journal/paper/prices-seen.csv is missing: it starts again tonight, so earlier "
                                     "evenings' prices are taken as of tonight and their restatements can't be found")
            return
        qo, qc = seen_ratios(self.px, self.seen)
        sc = self.seen.assign(date=pd.to_datetime(self.seen.date)).pivot(index="date", columns="ticker", values="close")
        later = self.cal[self.cal > sc.index.max()]
        newer = later[0] if len(later) else None
        for t in qc.columns:
            found = find_rescales(qc[t], sc[t], newer)
            self.rescales[t] = found
            divs = [x for x in found if x["kind"] == ADJ]
            for d in qc.index:
                o, c = float(qo.at[d, t]), float(qc.at[d, t])
                if np.isnan(c) or (same(o, 1.0) and same(c, 1.0)):
                    continue
                cover = [x for x in divs if x["date"] is None or x["date"] > d]    # rescales of this date
                parts = [self._rescale_text(t, x) for x in cover]
                if not cover and not same(c, 1.0):
                    parts.append(f"the data source revised the bar of {iso(d)}")
                if not same(o, c):
                    parts.append(f"the data source revised the open of {iso(d)}")
                self.why[(t, d)] = (o, c, ADJ if cover else REV, "; ".join(parts))
            for x in found:
                if x["kind"] == ADJ:
                    d0 = x.get("last_before")
                    self.restate("", t, f"prices before {iso(x['date']) if x['date'] is not None else 'the next session'}",
                                 f"close {iso(d0)} {x['seen']:.4f}", f"{float(self.px['Close'].at[d0, t]):.4f}", ADJ,
                                 self._rescale_text(t, x))
                else:
                    now = float(self.px["Close"].at[x["date"], t])
                    self.restate("", t, f"bar of {iso(x['date'])}", f"close {x['seen']:.4f}", f"{now:.4f}", REV,
                                 f"the data source revised the bar of {iso(x['date'])}")
            for d in qo.index:                                  # opens revised on their own
                o, c = float(qo.at[d, t]), float(qc.at[d, t])
                if not np.isnan(o) and not np.isnan(c) and not same(o, c):
                    first = float(self.seen[(self.seen.ticker == t) & (pd.to_datetime(self.seen.date) == d)].open.iloc[0])
                    self.restate("", t, f"open of {iso(d)}", f"{first:.4f}", f"{float(self.px['Open'].at[d, t]):.4f}",
                                 REV, f"the data source revised the open of {iso(d)}")

    @staticmethod
    def _rescale_text(t, x) -> str:
        when = f"ex-date {iso(x['date'])}" if x["date"] is not None else "ex-date the next session"
        if not np.isnan(x.get("dividend", np.nan)):
            return f"{t} dividend of about ${x['dividend']:.3f} a share, {when}: earlier prices x{x['factor']:.6f}"
        return f"{t} earlier prices rescaled x{x['factor']:.6f} at the {when.replace('ex-date ', '')} (a split or a correction)"

    def explain(self, ticker: str, recorded: float, now: float, dates) -> tuple[str, str]:
        """Why a recorded price differs from the re-run's: it matches the data source's rescale or revision of
        that ticker on one of `dates` (adjustment or revision), or it doesn't (MISMATCH)."""
        r = now / recorded if recorded else np.nan
        for d in dates:
            w = self.why.get((ticker, pd.Timestamp(d)))
            if w is None:
                continue
            qo, qc, kind, cause = w
            if same(r, qc) or same(r, qo):
                if same(r, qo) and not same(qo, qc):
                    return REV, f"the data source revised the open of {iso(d)}"
                return kind, cause
        return MISMATCH, "not explained by a dividend rescale or a revised bar: the re-run decided differently"

    def restate(self, trade_id, ticker, item, recorded, now, kind, cause):
        self.found.append({"found_at": self.stamp, "data_through": iso(self.last), "trade_id": trade_id or "",
                           "ticker": ticker, "item": item, "recorded": str(recorded), "now": str(now), "kind": kind,
                           "cause": cause})

    def save_restatements(self):
        """Append tonight's differences not logged before; mismatches also become warnings, every evening
        they last."""
        path = self.pdir / "restatements.csv"
        old = read_csv(path, dtype=str, keep_default_na=False)
        def key(r):    # a dividend already logged is not logged again when a later one moves its prices;
            k = (r["trade_id"], r["ticker"], r["item"], r["recorded"])   # a mismatch is logged once, when found
            return k + ((r["cause"],) if r["kind"] == ADJ else (r["now"],) if r["kind"] == MISMATCH
                        else (r["now"], r["cause"]))
        have = set() if old.empty else {key(r) for r in old.to_dict("records")}
        seen_now = set()
        for r in self.found:
            k = key(r)
            if k not in have and k not in seen_now:
                self.new_restated.append(r)
                seen_now.add(k)
        self.mismatches = [r for r in self.found if r["kind"] == MISMATCH]
        for r in self.mismatches:
            self.warnings.append(f"MISMATCH {r['trade_id'] or r['ticker']}: {r['item']}: recorded {r['recorded']}, "
                                 f"re-run {r['now']} ({r['cause']}). The journal keeps what was issued; the owner decides")
        if self.new_restated or not path.exists():
            new = pd.DataFrame(self.new_restated, columns=RESTATE_COLS)
            write_csv(pd.concat([old, new]) if not old.empty else new, path, RESTATE_COLS)

    def update_seen(self):
        """Add tonight's new bars to journal/paper/prices-seen.csv, exactly as first seen. Rows are never changed."""
        path = self.pdir / "prices-seen.csv"
        have = set(pd.to_datetime(self.seen.date)) if not self.seen.empty else set()
        rows = []
        for d in self.cal[self.cal >= START]:
            if d in have:
                continue
            for t in self.px["Close"].columns:
                c = self.px["Close"].at[d, t]
                if pd.isna(c):
                    continue
                rows.append({"date": iso(d), "ticker": t, "open": round(float(self.px["Open"].at[d, t]), 6),
                             "high": round(float(self.px["High"].at[d, t]), 6),
                             "low": round(float(self.px["Low"].at[d, t]), 6), "close": round(float(c), 6),
                             "first_seen": self.stamp, "source": "run"})
        if rows:
            new = pd.DataFrame(rows, columns=SEEN_COLS)
            write_csv(pd.concat([self.seen, new]) if not self.seen.empty else new, path, SEEN_COLS)

    def _position_for(self, ticker, d) -> dict:
        """The trade (closed or open) in `ticker` that was held at the close of day d."""
        d = pd.Timestamp(d)
        tr = self.res.trades
        if len(tr):
            m = tr[(tr.ticker == ticker) & (tr.entry_date <= d) & (tr.exit_date > d)]
            if len(m):
                return {"trade_id": self.tid(m.signal_date.iloc[0], ticker)}
        for p in self.res.open_positions:
            if p["ticker"] == ticker and p["entry_date"] <= d:
                return {"trade_id": self.tid(p["signal_date"], ticker)}
        return {}

    # ---- journal/trades.csv (append-only, as filled) + comparison with the re-run (M2)
    def sync_trades(self, olog: pd.DataFrame | None = None) -> list[dict]:
        path = self.j / "trades.csv"
        old = read_csv(path, dtype={"trade_id": str})
        have = {r["trade_id"]: r for r in old.to_dict("records")} if not old.empty else {}
        bought, sold = {}, {}                         # trade_id -> buy fill / (sell date, fill) as recorded
        if olog is not None and not olog.empty:
            for r in olog.itertuples():
                p = fill_price(r.outcome)
                if p is None or pd.isna(r.trade_id) or not r.trade_id:
                    continue
                if r.side == "buy limit":
                    bought[str(r.trade_id)] = p
                else:
                    sold[str(r.trade_id)] = (r.for_open_of, p)
        tr = self.res.trades
        new = []
        if len(tr):
            tr = tr.sort_values(["exit_date", "entry_date", "ticker"])
            for t in tr.itertuples():
                tid = self.tid(t.signal_date, t.ticker)
                row = self._trade_row(t, tid)
                if tid in have:
                    self._compare_trade(have[tid], row)
                    continue
                why = self._hindsight_close(tid, row, bought, sold) if olog is not None else ""
                if why:
                    self.restate(tid, t.ticker, f"trade bought {row['entry_date']}, sold {row['exit_date']}",
                                 "not in the journal", f"P/L {money(row['pnl_dollars'])}", MISMATCH,
                                 why + ": not added to the journal")
                    continue
                e = bought.get(tid)
                if e is not None and not same(e, row["entry_price"]):
                    kind, cause = self.explain(t.ticker, e, row["entry_price"], [t.entry_date])
                    self.restate(tid, t.ticker, f"entry fill {row['entry_date']}", f"{e:.4f}",
                                 f"{row['entry_price']:.4f}", kind, cause)
                    rerun = row["pnl_dollars"]
                    row = self._as_filled(row, e)
                    if abs(rerun - row["pnl_dollars"]) > 0.011:
                        self.restate(tid, t.ticker, "P/L", money(row["pnl_dollars"]), money(rerun),
                                     kind, self._pnl_cause(t.ticker, row, kind, cause))
                new.append(row)
            closed_ids = {self.tid(t.signal_date, t.ticker) for t in tr.itertuples()}
            for tid in set(have) - closed_ids:
                if not str(tid).startswith("P-"):
                    continue
                o = have[tid]
                self.restate(tid, o["ticker"], f"trade bought {o['entry_date']}, sold {o['exit_date']}",
                             f"P/L {money(float(o['pnl_dollars']))}", "does not have it", MISMATCH,
                             "the re-run no longer has this closed trade: a past decision changed")
        if new:
            out = pd.concat([old, pd.DataFrame(new)]) if not old.empty else pd.DataFrame(new)
            write_csv(out, path, TRADE_COLS)
        elif not path.exists():
            write_csv(pd.DataFrame(columns=TRADE_COLS), path)
        self.journal_ids = set(have) | {r["trade_id"] for r in new}
        return new

    def _hindsight_close(self, tid, row, bought, sold) -> str:
        """Why a closed trade in the re-run cannot go into the journal ('' if it can)."""
        if not tid or tid not in bought:
            return "its buy order was never issued, or not filled as recorded (a signal appeared in hindsight)"
        if pd.Timestamp(row["exit_date"]) <= self.prev_last:
            return (f"it closed on {row['exit_date']}, a day already processed on an earlier evening when the "
                    "journal did not record it closing (a past decision changed)")
        if row["exit_reason"] == "strategy" and sold.get(tid, ("",))[0] != row["exit_date"]:
            return f"its bounce-exit sell for the open of {row['exit_date']} was never issued (a past decision changed)"
        return ""

    def _as_filled(self, row: dict, entry: float) -> dict:
        """A journal row at the entry price actually filled (the re-run's may be rescaled since)."""
        sh = CFG.stake / (entry * (1 + CFG.cost))
        out_ = sh * row["exit_price"] * (1 - CFG.cost)
        return {**row, "entry_price": round(entry, 4), "shares": round(sh, 6), "dollars_out": round(out_, 2),
                "pnl_dollars": round(out_ - CFG.stake, 2), "pnl_pct": round(100 * (out_ / CFG.stake - 1), 2),
                "stop_price": round(entry * (1 - CFG.stop), 4), "target_price": round(entry * (1 + CFG.target), 4)}

    def _compare_trade(self, o: dict, row: dict):
        """A closed trade as journaled vs the same trade in tonight's re-run."""
        tid, tk = row["trade_id"], row["ticker"]
        kinds = []
        for f in ("entry_date", "exit_date", "exit_reason"):
            if str(o[f]) != str(row[f]):
                self.restate(tid, tk, f.replace("_", " "), str(o[f]), str(row[f]), MISMATCH,
                             "the re-run closed this trade differently: a past decision changed")
                kinds.append(MISMATCH)
        cause_px = ""
        for f, dates in (("entry_price", [o["entry_date"]]),
                         ("exit_price", [o["exit_date"], self.C.shift(o["exit_date"], -1), o["entry_date"]])):
            rec, now = float(o[f]), float(row[f])
            if not same(rec, now):
                kind, cause = self.explain(tk, rec, now, dates)
                self.restate(tid, tk, f"{f.split('_')[0]} fill {o[f.split('_')[0] + '_date']}", f"{rec:.4f}",
                             f"{now:.4f}", kind, cause)
                kinds.append(kind)
                cause_px = cause_px or cause
        if abs(float(o["pnl_dollars"]) - row["pnl_dollars"]) > 0.011:
            kind = MISMATCH if MISMATCH in kinds else (ADJ if ADJ in kinds else REV if kinds else MISMATCH)
            self.restate(tid, tk, "P/L", money(float(o["pnl_dollars"])), money(row["pnl_dollars"]), kind,
                         self._pnl_cause(tk, o, kind, cause_px or "no price changed"))

    def _pnl_cause(self, tk, o, kind, cause) -> str:
        if kind == MISMATCH:
            return "the re-run's trade differs from the one journaled"
        ent, ext = pd.Timestamp(o["entry_date"]), pd.Timestamp(o["exit_date"])
        held = [x for x in self.rescales.get(tk, []) if x["kind"] == ADJ and x["date"] is not None
                and ent < x["date"] <= ext and not np.isnan(x.get("dividend", np.nan))]
        if held:
            sh = float(o["shares"])
            return ("held over " + "; ".join(f"the {iso(x['date'])} ex-date of a ${x['dividend']:.3f} dividend "
                                             f"(about {money(sh * x['dividend'])} on {sh:.4f} shares)" for x in held) +
                    ": the re-run's P/L includes it, the journal's is price only")
        return f"prices restated ({cause})"

    def check_positions(self, olog: pd.DataFrame):
        """M2: open positions vs the buy fills recorded, and positions the re-run no longer holds."""
        bought = {}
        for r in olog.itertuples():
            p = fill_price(r.outcome)
            if r.side == "buy limit" and p is not None and not pd.isna(r.trade_id):
                bought[str(r.trade_id)] = (p, r.ticker, r.for_open_of)
        held = set()
        for o in self.res.open_positions:
            tid = self.tid(o["signal_date"], o["ticker"])
            held.add(tid)
            if tid not in bought:
                self.restate(tid, o["ticker"], f"open position bought {iso(o['entry_date'])}", "never bought",
                             f"held at {float(o['entry_px']):.4f}", MISMATCH,
                             "the re-run holds a position whose buy order was never issued (a signal appeared in "
                             "hindsight): its exit orders and the slot it takes come from the re-run, not the journal")
                continue
            if tid in bought and not same(bought[tid][0], o["entry_px"]):
                kind, cause = self.explain(o["ticker"], bought[tid][0], float(o["entry_px"]), [o["entry_date"]])
                self.restate(tid, o["ticker"], f"entry fill {iso(o['entry_date'])} (open position)",
                             f"{bought[tid][0]:.4f}", f"{float(o['entry_px']):.4f}", kind, cause)
        closed = {self.tid(t.signal_date, t.ticker) for t in self.res.trades.itertuples()} if len(self.res.trades) else set()
        for tid, (p, tk, d) in bought.items():
            if tid not in held and tid not in closed and tid not in (self.journal_ids or set()):
                self.restate(tid, tk, f"position bought {d} at {p:.4f}", "held", "does not hold it", MISMATCH,
                             "the journal holds this position but the re-run never bought it (a past signal changed): "
                             "no stop, target or exit is being managed for it")

    def _trade_row(self, t, tid) -> dict:
        out_ = t.shares * t.exit_px * (1 - CFG.cost)
        return {
            "trade_id": tid, "mode": "paper", "entry_date": iso(t.entry_date), "exit_date": iso(t.exit_date),
            "ticker": t.ticker, "strategy": STRATEGY, "entry_price": round(t.entry_px, 4),
            "exit_price": round(t.exit_px, 4), "shares": round(t.shares, 6), "dollars_in": CFG.stake,
            "dollars_out": round(out_, 2), "pnl_dollars": round(t.pnl, 2), "pnl_pct": round(t.ret_pct, 2),
            "hold_days": int(t.hold_days), "stop_price": round(t.stop_px, 4), "target_price": round(t.target_px, 4),
            "exit_reason": EXIT_MAP.get(t.exit_reason, t.exit_reason),
            "entry_reason": f"S5 V1: close > 200-day avg and 2-day RSI {t.rsi2:.1f} < 10",
            "confidence": CONFIDENCE, "market_condition": t.regime}

    # ---- journal/paper/*.csv
    def write_state(self, orders_log: pd.DataFrame):
        p = self.pdir
        pos = []
        for o in self.res.open_positions:
            pos.append({"trade_id": self.tid(o["signal_date"], o["ticker"]), "ticker": o["ticker"],
                        "signal_date": iso(o["signal_date"]), "entry_date": iso(o["entry_date"]),
                        "entry_price": round(o["entry_px"], 4), "shares": round(o["shares"], 6),
                        "stop_price": round(o["stop_px"], 4), "target_price": round(o["target_px"], 4),
                        "day_n": o["day_n"], "time_exit_close_of": iso(self.C.shift(o["entry_date"], CFG.hold - 1)),
                        "last_close": round(o["last_close"], 4), "open_pnl": round(o["open_pnl"], 2),
                        "market_condition": o["regime"], "rsi2_at_signal": o["rsi2"]})
        write_csv(pd.DataFrame(pos), p / "positions.csv",
                  ["trade_id", "ticker", "signal_date", "entry_date", "entry_price", "shares", "stop_price",
                   "target_price", "day_n", "time_exit_close_of", "last_close", "open_pnl", "market_condition",
                   "rsi2_at_signal"])
        self.positions = pos
        write_csv(self.next_orders(), p / "orders.csv")
        write_csv(orders_log, p / "orders-log.csv")
        eq = pd.DataFrame({"date": [iso(d) for d in self.daily.index],
                           "s5_pnl": self.daily.equity.round(2).values,
                           "s5_pnl_gross": self.daily.equity_gross.round(2).values,
                           "s5_day_pnl": self.daily.day_pnl.round(2).values,
                           "deployed": self.daily.deployed.values, "n_open": self.daily.n_open.values,
                           "spy_control_pnl": self.spy.reindex(self.daily.index).round(2).values}) \
            if not self.daily.empty else pd.DataFrame()
        if not eq.empty:
            eq["s5_minus_spy"] = (eq.s5_pnl - eq.spy_control_pnl).round(2)
        write_csv(eq, p / "equity.csv")
        ev = self.log.copy()
        ev["trade_id"] = [self._event_tid(r) for r in ev.itertuples()]
        ev["date"] = ev.date.map(iso)
        write_csv(ev, p / "events.csv", ["date", "kind", "ticker", "trade_id", "detail"])
        me = p / "market-events.csv"
        if not me.exists():
            write_csv(pd.DataFrame(MARKET_EVENTS, columns=["date", "event"]), me)

    def _event_tid(self, r) -> str:
        if r.ticker is None or pd.isna(r.ticker):
            return ""
        if r.kind == "order":
            return self.tid(r.date, r.ticker)
        if r.kind == "entry" or (r.kind == "skip" and r.detail == "gapped past limit"):
            return self.tid(self.C.shift(r.date, -1), r.ticker)
        if r.kind in ("exit", "rule event"):                 # rule events with a ticker: day trade on day 1
            tr = self.res.trades
            m = tr[(tr.ticker == r.ticker) & (tr.exit_date == r.date)] if len(tr) else tr
            return self.tid(m.signal_date.iloc[0], r.ticker) if len(m) else ""
        if r.kind == "exit order":
            return self._position_for(r.ticker, r.date).get("trade_id", "")
        return ""                                            # a signal not taken has no trade ID

    def next_orders(self) -> pd.DataFrame:
        """Everything that could execute in the next session."""
        nxt = self.C.next_session(self.last)
        rows = []
        exits = {e["ticker"]: e for e in self.res.next_exits}
        for o in self.positions:
            tk, tid = o["ticker"], o["trade_id"]
            if tk in exits:
                rows.append([iso(nxt), tid, tk, "sell limit (bounce exit) at the open", exits[tk]["limit"],
                             "close above the 5-day average tonight; if the open is below the limit it can still "
                             "fill intraday"])
            rows.append([iso(nxt), tid, tk, "stop (sell)", o["stop_price"], "R3: -8% from the fill; a gap below "
                         "fills at the open"])
            rows.append([iso(nxt), tid, tk, "target (sell limit)", o["target_price"], "R4: +16% from the fill"])
            if o["day_n"] + 1 >= CFG.hold:
                rows.append([iso(nxt), tid, tk, "time exit at the close", "", "R12: day 20"])
        for o in self.res.next_orders:
            rows.append([iso(nxt), self.tid(o["signal_date"], o["ticker"]), o["ticker"], "buy limit at the open",
                         round(o["limit"], 4), f"$100; 2-day RSI {o['rsi2']:.1f}; checklist "
                         f"journal/checklists/{iso(o['signal_date'])}-{o['ticker']}.md"])
        return pd.DataFrame(rows, columns=["for_session", "trade_id", "ticker", "order", "price", "note"])

    # ---- R15 checklists
    def rule_state(self, d) -> dict:
        """R6/R7/R8 numbers as they stood at the close of day d."""
        dl = self.daily.loc[:d]
        if dl.empty:
            return {"day_pnl": 0.0, "eq": 0.0, "r7": 0.0, "streak": 0, "n_open": 0}
        ref = 0.0
        for e in dl.equity:
            if e - ref <= CFG.total_stop:
                ref = e
        streak = 0
        tr = self.res.trades
        if len(tr):
            for x in tr[tr.exit_date <= d].pnl:
                streak = streak + 1 if x < 0 else 0
                if streak >= CFG.streak:
                    streak = 0
        last = dl.iloc[-1]
        return {"day_pnl": float(last.day_pnl), "eq": float(last.equity), "r7": float(last.equity - ref),
                "streak": streak, "n_open": int(last.n_open)}

    def checklists(self) -> list[pathlib.Path]:
        made = []
        orders = self.log[self.log.kind == "order"]
        close, vol = self.px["Close"], self.px["Volume"]
        sma200 = close.rolling(200, min_periods=200).mean()
        adv = vol.rolling(CFG.adv_days, min_periods=CFG.adv_days).mean()
        rsi2 = s5.rsi(close[s5.ETFS])
        for d, g in orders.groupby("date"):
            st = self.rule_state(d)
            for k, r in enumerate(g.itertuples()):
                path = self.chk / f"{iso(d)}-{r.ticker}.md"
                if path.exists() or not self.tid(d, r.ticker):
                    continue
                tk = r.ticker
                limit = float(r.detail.split()[2])
                entry_day = self.C.next_session(d)
                texit = self.C.shift(entry_day, CFG.hold - 1)
                sh = CFG.stake / (limit * (1 + CFG.cost))
                risk = CFG.stake - sh * limit * (1 - CFG.stop) * (1 - CFG.cost)
                reward = sh * limit * (1 + CFG.target) * (1 - CFG.cost) - CFG.stake
                evs = [f"{iso(a)}: {b}" for a, b in MARKET_EVENTS
                       if entry_day <= pd.Timestamp(a) <= texit]
                late = self.now > dt.datetime.combine(entry_day.date(), dt.time(9, 30), NY)
                tid = self.tid(d, tk)
                regime = self.regime.get(d, "?")
                slots_used = st["n_open"] + k + 1
                text = f"""# R15 pre-trade checklist · {tid} · {tk} · {STRATEGY_NAME}

Generated by `code/project/paper.py` at {self.now:%Y-%m-%d %H:%M %Z}{" (**late**: after the open it was meant for)" if late else ""}.
Practice paper run: no real order, no broker. It can never count toward G2.

```
Trade ID:              {tid:<22}Date/time: after the close of {day(d)}   Mode: paper
Ticker:                {tk:<22}Strategy: {STRATEGY_NAME} ({SPEC})
Rule that triggered:   "{ENTRY_RULE}"
                       close {close.at[d, tk]:.2f} > 200-day avg {sma200.at[d, tk]:.2f}; 2-day RSI {rsi2.at[d, tk]:.1f} < 10
Entry (limit price):   buy limit {limit:.2f} at the open of {day(entry_day)} (close +2%; no fill if it never trades at or below)
Stop:                  fill -8% (= {limit * (1 - CFG.stop):.2f} if filled at the limit)
Target:                fill +16% (= {limit * (1 + CFG.target):.2f} if filled at the limit)
Strategy exit:         first close above the 5-day average -> sell limit (that close -2%) at the next open, from day 2
Time-exit date:        close of {day(texit)} (day 20) if filled
Shares:                about {sh:.4f} at the limit (fractional)
$ in:                  $100.00 (including 0.1% cost)
$ at risk (to stop):   about ${risk:.2f} (more if it gaps through the stop)
Reward:risk:           {reward / risk:.2f} : 1 to the target, after costs (the bounce exit usually comes first, smaller)
Confidence (1-5):      {CONFIDENCE}    Why: {CONFIDENCE_WHY}
What could break it:   a fall that keeps going (the stop or day 20 ends it). ETF, so no earnings report.
                       Scheduled events while it could be open: {"; ".join(evs) if evs else "none listed"}
Market condition:      {regime}    (SPY 200/50-day rule with 5-day confirmation, market_regime.py)
Rule checks:
  R2  slot free?            yes: {slots_used} of {CFG.slots} slots used once this order fills
  R5  >= 2:1?               yes: target +16% vs stop -8% at entry (2.0 : 1 before costs)
  R6  daily limit OK?       yes: day P/L at this close {money(st["day_pnl"])} (limit -$20.00)
  R7  total stop OK?        yes: {money(st["r7"])} since the start/last review (limit -$150.00)
  R8  not paused?           yes: {st["streak"]} loss(es) in a row (pause at 3)
  R9  not adding to a loser? yes: no open position in {tk}
  R10 liquid?               yes: close {close.at[d, tk]:.2f} > $5; 20-day avg volume {adv.at[d, tk] / 1e6:.1f}M > 1M shares
  R11 no earnings within 2 days? yes: ETF, no earnings report
  R13 PDT OK?               cash account: no day-trade limit; use settled cash only (T+1). A stop hit on day 1 = a day trade.
```

Owner review (optional in the practice run; it does not change the simulated fill): approve / skip, and why:
"""
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
                made.append(path)
        return made

    # ---- lessons.md: post-mortem stubs and REVIEW drafts (prepended, never overwritten)
    def lessons(self, uncond: pd.DataFrame) -> list[str]:
        path = self.j / "lessons.md"
        text = path.read_text()
        marker = "\n---\n"
        k = text.index(marker) + len(marker)
        head, body = text[:k], text[k:]
        added, blocks = [], []
        tr = uncond
        items = []
        if len(tr):
            for t in tr.itertuples():
                items.append((t.exit_date, 0, t))
        for r in self.log[self.log.kind == "rule event"].itertuples():
            if r.detail.startswith(("R7", "R8")):
                items.append((r.date, 1, r))
        for d, kind, x in sorted(items, key=lambda z: (z[0], z[1])):
            if kind == 0:
                tid = self.tid(x.signal_date, x.ticker)
                if (not tid or (self.journal_ids is not None and tid not in self.journal_ids)
                        or re.search(rf"^### {tid} ", text, re.M)):
                    continue
                blocks.append(self._postmortem(x, tid)); added.append(tid)
            else:
                h = f"### REVIEW {iso(d)} · {x.detail.split()[0]}"
                if h in text:
                    continue
                blocks.append(self._review(x)); added.append(h)
        if blocks:
            body = body.replace("*(no trades yet)*\n", "").lstrip("\n")
            text = head + "\n" + "\n".join(reversed(blocks)) + ("\n" + body if body.strip() else "")
            path.write_text(text)
        return added

    def _postmortem(self, t, tid) -> str:
        sl = slice(t.entry_date, t.exit_date)
        lo = self.px["Low"][t.ticker].loc[sl].min()
        hi = self.px["High"][t.ticker].loc[sl].max()
        why = EXIT_MAP.get(t.exit_reason, t.exit_reason)
        ending = {"strategy": "the bounce exit (a close above the 5-day average, sold at the next open)",
                  "stop": "the -8% stop", "target": "the +16% target", "time": "the day-20 time exit"}[why]
        if t.exit_reason == "stop (gap)":
            ending += ", gapping through it at the open"
        good = t.pnl > 0
        cell = "good decision × good outcome: a deserved win" if good else \
            "good decision × bad outcome: bad luck within the rules; keep following them"
        u = getattr(t, "uncond_spy_pnl", float("nan"))
        m = getattr(t, "spy_pnl", float("nan"))
        ev = self.log[(self.log.kind == "rule event") & (self.log.date >= t.entry_date) & (self.log.date <= t.exit_date)]
        evtxt = "; ".join(f"{iso(r.date)} {r.detail}" for r in ev.itertuples()) or "none"
        return f"""### {tid} · {t.ticker} · {STRATEGY} · exited {iso(t.exit_date)} · {money(t.pnl)} ({pct(t.ret_pct)})
- Expected:            a bounce within a few days (median backtest hold 4 days; 61-65% winners, avg win about $1.15, avg loss about -$1.90); stop {t.stop_px:.2f}, target {t.target_px:.2f}, time exit day 20
- What happened:       bought {day(t.entry_date)} at {t.entry_px:.2f} (2-day RSI {t.rsi2:.1f}, market {t.regime}); range while held {lo:.2f}-{hi:.2f} ({pct(100 * (lo / t.entry_px - 1))} / {pct(100 * (hi / t.entry_px - 1))}); ended by {ending} on {day(t.exit_date)} at {t.exit_px:.2f}, day {int(t.hold_days)}. Same dates in SPY: {money(m)}; average same-length SPY trade this run: {money(u)}
- Decision quality:    {cell} (mechanical strategy; the code enforces the rules)
- Rules followed?      yes, R1-R14 enforced by the simulator. Rule events while open: {evtxt}
- Keep:                {TODO}
- Change:              {TODO}
"""

    def _review(self, r) -> str:
        d = r.date
        which = r.detail.split()[0]
        tr = self.res.trades
        recent = tr[tr.exit_date <= d].tail(5) if len(tr) else tr
        lines = "\n".join(f"  - {self.tid(t.signal_date, t.ticker)} {t.ticker} exited {iso(t.exit_date)} "
                          f"{money(t.pnl)} ({EXIT_MAP.get(t.exit_reason, t.exit_reason)})" for t in recent.itertuples())
        st = self.rule_state(d)
        pause = f"{CFG.r7_pause} sessions" if which == "R7" else f"{CFG.r8_pause} session"
        return f"""### REVIEW {iso(d)} · {which} ({r.detail}) · {STRATEGY}
Triggered at the close of {day(d)}. Sleeve P/L since the start {money(st["eq"])}. New entries paused for {pause} (as in the backtest).
Recent trades:
{lines}

1. Were all rules followed? {TODO}
2. Did each trade match the strategy's written rules? {TODO}
3. Is the market condition the one the strategy was built for? (today: {self.regime.get(d, "?")}; S5 trades only ETFs above their 200-day average) {TODO}
4. Is the losing streak or drawdown within what the backtest said to expect? (backtest V1, test period 2014-2026: longest losing streak 8, max drawdown -$154.96; build period: 10 and -$90.31. Here: {"3 losses in a row" if which == "R8" else str(st["streak"]) + " loss(es) in a row"}, drawdown {money(ts._maxdd(self.daily.loc[:d].equity))}) {TODO}

Outcome: {TODO} (all four yes -> resume; any no -> fix first and log any rule change, on a flat evening)
"""

    # ---- reports
    def trades_with_bench(self) -> pd.DataFrame:
        tr = self.res.trades
        if tr.empty:
            return tr
        tr = ts.add_matched(tr, self.px, "SPY", CFG.cost, CFG.stake)
        tr = ts.add_unconditional(tr, self.px, START, self.last, "SPY", CFG.cost, CFG.stake)
        tr["trade_id"] = [self.tid(a, b) for a, b in zip(tr.signal_date, tr.ticker)]
        return tr

    def wash_sales(self, tr: pd.DataFrame) -> pd.DataFrame:
        """Losing trades followed by a new buy of the same ETF within 30 calendar days of the sale.
        (The rule also looks 30 days before the sale, but only at shares still held then; S5 never
        holds two lots of one ETF, so for S5 only re-buys matter.) Practice only, not tax advice."""
        if tr.empty:
            return tr
        buys = list(zip(tr.ticker, tr.entry_date, tr.trade_id))
        buys += [(p["ticker"], p["entry_date"], self.tid(p["signal_date"], p["ticker"])) for p in self.res.open_positions]
        rows = []
        for t in tr[tr.pnl < 0].itertuples():
            hit = [b for b in buys if b[0] == t.ticker and b[2] != t.trade_id
                   and 0 <= (pd.Timestamp(b[1]) - t.exit_date).days <= 30]
            if hit:
                rows.append({"trade_id": t.trade_id, "ticker": t.ticker, "loss": t.pnl,
                             "rebought": ", ".join(f"{b[2]} ({iso(b[1])})" for b in hit)})
        return pd.DataFrame(rows)

    def weekly(self, tr: pd.DataFrame) -> list[pathlib.Path]:
        if self.daily.empty:
            return []
        made = []
        fridays = sorted({(d + pd.offsets.Week(weekday=4)) if d.weekday() != 4 else d for d in self.daily.index})
        ws = self.wash_sales(tr)
        for fri in fridays:
            mon = fri - pd.Timedelta(days=4)
            path = self.rep / f"week-{iso(fri)}.md"
            dl = self.daily.loc[mon:fri]
            prev = self.daily.loc[:mon - pd.Timedelta(days=1)]
            eq0 = float(prev.equity.iloc[-1]) if len(prev) else 0.0
            spy0 = float(self.spy.loc[:mon - pd.Timedelta(days=1)].iloc[-1]) if len(prev) else 0.0
            eq1, spy1 = float(dl.equity.iloc[-1]), float(self.spy.loc[:fri].iloc[-1])
            wk = tr[(tr.exit_date >= mon) & (tr.exit_date <= fri)] if len(tr) else tr
            cum = tr[tr.exit_date <= fri] if len(tr) else tr
            def wr(x):
                return f"{100 * (x.pnl > 0).mean():.0f}% ({int((x.pnl > 0).sum())} of {len(x)})" if len(x) else "n/a"

            def pl(x):
                return f"{money(cents(x))} ({len(x)} trade{'' if len(x) == 1 else 's'})"
            wk_on, wk_late = self._split(wk)
            cum_on, cum_late = self._split(cum)
            rows = [["S5 sleeve P/L (closed + open, at the close)", money(eq1 - eq0), money(eq1)],
                    ["Closed trades", len(wk), len(cum)],
                    ["Realized P/L (closed trades)", money(cents(wk)), money(cents(cum))],
                    ["… from on-time orders", pl(wk_on), pl(cum_on)],
                    ["… from orders computed after the open (late evenings)", pl(wk_late), pl(cum_late)],
                    ["Win rate", wr(wk), wr(cum)],
                    ["SPY control ($500 held from 16 Dec)", money(spy1 - spy0), money(spy1)],
                    ["S5 minus SPY control", money((eq1 - eq0) - (spy1 - spy0)), money(eq1 - spy1)]]
            parts = [f"# Week ending {day(fri)} · S5 practice paper run",
                     f"\n> Practice run of {STRATEGY_NAME}: it can **never count toward G2** (journal/rules.md). "
                     f"Generated by `code/project/paper.py` from `journal/trades.csv` and `journal/paper/`, "
                     f"data through {day(self.last)}. Sessions this week in the run: {len(dl)}.",
                     "\n## Summary\n", md_table(rows, ["", "This week", "Since the start (15 Dec)"])]
            parts.append("\n## Trades closed this week\n")
            if len(wk):
                parts.append(md_table([[t.trade_id, t.ticker, iso(t.entry_date), iso(t.exit_date), int(t.hold_days),
                                        EXIT_MAP.get(t.exit_reason, t.exit_reason),
                                        timing_label(self.timing.get(t.trade_id)), money(t.pnl), money(t.spy_pnl),
                                        money(t.uncond_spy_pnl)] for t in wk.itertuples()],
                                      ["ID", "Ticker", "Entry", "Exit", "Days", "Exit reason", "Orders", "P/L",
                                       "SPY same dates", "Avg SPY same length"], "llllrllrrr"))
                b, w = wk.loc[wk.pnl.idxmax()], wk.loc[wk.pnl.idxmin()]
                parts.append(f"\nBest: {b.trade_id} {b.ticker} {money(b.pnl)}. Worst: {w.trade_id} {w.ticker} {money(w.pnl)}.")
                notes = self._restated_pnl(wk)
                if notes:
                    parts.append("\nP/L here comes from the re-run, which counts dividends once the data source records "
                                 "them (as the SPY control does). journal/trades.csv keeps the fills as made:")
                    parts += notes
            else:
                parts.append("None.")
            opn = self._open_at(fri)
            parts.append("\n## Open at the week's last close\n")
            parts.append(md_table(opn, ["ID", "Ticker", "Entry", "Entry price", "Close", "Open P/L"], "lllrrr")
                         if opn else "None.")
            evs = self.log[(self.log.kind == "rule event") & (self.log.date >= mon) & (self.log.date <= fri)]
            late = self._late_days(mon, fri)
            parts.append("\n## Rules broken (by rule ID)\n")
            parts.append("- **None.** The simulator enforces R1–R14 on every order; nothing is decided by hand.")
            parts.append("- Rule events (pauses, which are the rules working): " +
                         ("; ".join(f"{iso(r.date)} {r.detail}" for r in evs.itertuples()) if len(evs) else "none") + ".")
            parts.append("- Process: " + (f"{len(late)} evening(s) processed late ({', '.join(late)}): the orders "
                                          "were computed after the open they were meant for." if late
                                          else "every evening this week was processed before the next open."))
            sk = self.log[(self.log.kind == "skip") & (self.log.date >= mon) & (self.log.date <= fri)]
            if len(sk):
                parts.append("- Signals not taken: " + "; ".join(f"{k} ×{v}" for k, v in sk.detail.value_counts().items()) + ".")
            parts.append("\n## Restatements (journal/paper/restatements.csv)\n")
            parts += self._restated_week(mon, fri)
            parts.append("\n## Compared with SPY\n")
            if len(cum):
                parts.append(f"- Per closed trade so far ({len(cum)}): S5 average {money(cum.pnl.mean())}; SPY on the "
                             f"same dates {money(cum.spy_pnl.mean())}; average SPY trade of the same length "
                             f"(the timing benchmark, conventions 6.6) {money(cum.uncond_spy_pnl.mean())}.")
                parts.append(f"- On-time orders only ({len(cum_on)}): " +
                             (f"S5 average {money(cum_on.pnl.mean())}; SPY on the same dates {money(cum_on.spy_pnl.mean())}."
                              if len(cum_on) else "none yet.") +
                             (f" The other {len(cum_late)} came from evenings processed after the open they were for: "
                              "a real trader could not have placed those orders." if len(cum_late) else ""))
            parts.append(f"- $500 SPY control since 16 Dec: {money(spy1)} vs S5 {money(eq1)}.")
            parts.append("- With so few trades this says almost nothing about skill: a t-stat needs dozens of trades, "
                         "and S5's backtest already said it has no edge after costs.")
            wsw = ws[ws.trade_id.isin(set(wk.trade_id))] if len(ws) and len(wk) else pd.DataFrame()
            parts.append("\n## Taxes (practice lesson)\n")
            parts.append(f"- All {len(wk)} trade(s) closed this week would be **short-term** (held under a year): "
                         f"taxed as ordinary income in a taxable account. Net this week: "
                         f"{money(cents(wk))}.")
            parts.append(f"- Would-be **wash sales** this week: {len(wsw)}" +
                         (" (" + "; ".join(f"{r.trade_id} {r.ticker} loss {money(r.loss)} rebought {r.rebought}"
                                           for r in wsw.itertuples()) + ")" if len(wsw) else "") +
                         ". In a taxable account a loss is disallowed (added to the new shares' cost basis, so deferred) "
                         "if you buy the same security again within 30 days. S5 trades the same 21 ETFs again and "
                         "again, so this would be common. Practice only; not tax advice.")
            parts.append("\n## What to change\n")
            parts.append(keep_section(path, "## What to change") or
                         f"{TODO} (rule changes only through the rules.md change log, on a flat evening)")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("\n".join(parts) + "\n")
            made.append(path)
        return made

    def _open_at(self, d) -> list[list]:
        d = pd.Timestamp(d)
        out = []
        c = self.px["Close"]
        dd = c.index[c.index <= d][-1]
        tr = self.res.trades
        if len(tr):
            for t in tr[(tr.entry_date <= dd) & (tr.exit_date > dd)].itertuples():
                v = t.shares * c.at[dd, t.ticker] - CFG.stake
                out.append([self.tid(t.signal_date, t.ticker), t.ticker, iso(t.entry_date), f"{t.entry_px:.2f}",
                            f"{c.at[dd, t.ticker]:.2f}", money(v)])
        for p in self.res.open_positions:
            if p["entry_date"] <= dd:
                v = p["shares"] * c.at[dd, p["ticker"]] - CFG.stake
                out.append([self.tid(p["signal_date"], p["ticker"]), p["ticker"], iso(p["entry_date"]),
                            f"{p['entry_px']:.2f}", f"{c.at[dd, p['ticker']]:.2f}", money(v)])
        return out

    def _late_days(self, a, b) -> list[str]:
        runs = read_csv(self.pdir / "runs.csv")
        out = [x for x in getattr(self, "late_now", []) if a <= pd.Timestamp(x) <= b]
        if runs.empty or "late_days" not in runs:
            return sorted(set(out))
        for s in runs.late_days.dropna():
            out += [x for x in str(s).split(";") if x and a <= pd.Timestamp(x) <= b]
        return sorted(set(out))

    def _split(self, x: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
        """M1: trades from on-time orders, and trades with a buy or sell order computed after its open."""
        if not len(x):
            return x, x
        late = x.trade_id.map(lambda t: timing_label(self.timing.get(t)) != "on time")
        return x[~late], x[late]

    def _restatements(self) -> pd.DataFrame:
        return read_csv(self.pdir / "restatements.csv", dtype=str, keep_default_na=False)

    def _restated_pnl(self, wk: pd.DataFrame) -> list[str]:
        """Footnotes for trades whose journal P/L (as filled) differs from the re-run's."""
        j = read_csv(self.j / "trades.csv", dtype={"trade_id": str})
        if j.empty or not len(wk):
            return []
        rs = self._restatements()
        out = []
        for t in wk.itertuples():
            m = j[j.trade_id == t.trade_id]
            if m.empty or abs(float(m.pnl_dollars.iloc[0]) - t.pnl) <= 0.011:
                continue
            c = rs[(rs.trade_id == t.trade_id) & (rs.item == "P/L")] if not rs.empty else rs
            why = c.cause.iloc[-1] if len(c) else "see journal/paper/restatements.csv"
            out.append(f"- {t.trade_id} {t.ticker}: {money(float(m.pnl_dollars.iloc[0]))} as filled; "
                       f"{money(t.pnl)} here ({why}).")
        return out

    def _restated_week(self, mon, fri) -> list[str]:
        rs = self._restatements()
        if rs.empty:
            return ["None."]
        d = pd.to_datetime(rs.data_through)
        w = rs[(d >= mon) & (d <= fri)]
        if w.empty:
            return ["None."]
        out = []
        mis = w[w.kind == MISMATCH]
        for r in mis.itertuples():
            out.append(f"- **MISMATCH** {r.trade_id or r.ticker} · {r.item}: recorded {r.recorded}, re-run {r.now}. "
                       f"{r.cause[:1].upper() + r.cause[1:]}. The journal keeps what was issued; the owner decides.")
        trades = w[(w.kind != MISMATCH) & (w.trade_id != "")]
        for r in trades.itertuples():
            out.append(f"- {r.trade_id} {r.ticker} · {r.item}: {r.recorded} → {r.now} ({r.kind}: {r.cause}).")
        tick = w[(w.kind != MISMATCH) & (w.trade_id == "")]
        if len(tick):
            divs = tick[tick.item.str.startswith("prices before")]
            for when, g in divs.groupby(divs.item.str.replace("prices before ", "", regex=False)):
                out.append(f"- The data source recorded dividends (ex-date {when}) for {', '.join(sorted(g.ticker))} "
                           "and rescaled their earlier prices. No order or trade changed because of it.")
            other = tick[~tick.item.str.startswith("prices before")]
            for r in other.itertuples():
                out.append(f"- {r.ticker} · {r.item}: {r.recorded} → {r.now} ({r.cause}).")
        out.append("\nThe journal keeps orders and fills as first recorded; these lines say how the re-run's view "
                   "of them has changed since, and why.")
        return out

    def monthly(self, tr: pd.DataFrame) -> list[pathlib.Path]:
        if self.daily.empty:
            return []
        made = []
        for mth in sorted({d.strftime("%Y-%m") for d in self.daily.index}):
            path = self.rep / f"month-{mth}.md"
            a = pd.Timestamp(mth + "-01"); b = a + pd.offsets.MonthEnd(0)
            dl = self.daily.loc[a:b]
            prev = self.daily.loc[:a - pd.Timedelta(days=1)]
            eq0 = float(prev.equity.iloc[-1]) if len(prev) else 0.0
            spy0 = float(self.spy.loc[:a - pd.Timedelta(days=1)].iloc[-1]) if len(prev) else 0.0
            eq1, spy1 = float(dl.equity.iloc[-1]), float(self.spy.loc[:b].iloc[-1])
            mt = tr[(tr.exit_date >= a) & (tr.exit_date <= b)] if len(tr) else tr
            parts = [f"# {a:%B %Y} · S5 practice paper run",
                     f"\n> Practice run: can never count toward G2. Generated by `code/project/paper.py`; data through "
                     f"{day(self.last)}. Sessions this month in the run: {len(dl)}.",
                     "\n## Results\n",
                     md_table([["S5 sleeve P/L (closed + open)", money(eq1 - eq0), money(eq1)],
                               ["SPY control ($500)", money(spy1 - spy0), money(spy1)],
                               ["Closed trades", len(mt), len(tr[tr.exit_date <= b]) if len(tr) else 0],
                               ["Max drawdown of the sleeve so far", "", money(ts._maxdd(self.daily.loc[:b].equity))]],
                              ["", "This month", "Since the start"])]

            def grp(col, label):
                if not len(mt):
                    return f"\n### By {label}\n\nNo closed trades yet."
                g = mt.groupby(col).agg(n=("pnl", "size"), win=("pnl", lambda x: 100 * (x > 0).mean()),
                                        tot=("pnl", "sum"), avg=("pnl", "mean"))
                return f"\n### By {label}\n\n" + md_table(
                    [[k, int(r.n), f"{r.win:.0f}%", money(r.tot), money(r.avg)] for k, r in g.iterrows()],
                    [label.capitalize(), "Trades", "Win rate", "Total", "Average"])
            mt = mt.assign(exit=mt.exit_reason.map(lambda x: EXIT_MAP.get(x, x)), confidence=CONFIDENCE) if len(mt) else mt
            parts.append("\n## Patterns (what actually wins)\n")
            parts.append("Tiny samples: read these as a diary, not as evidence.")
            for col, label in (("ticker", "ticker"), ("regime", "market condition"), ("exit", "exit reason"),
                               ("confidence", "confidence")):
                parts.append(grp(col, label))
            parts.append("\n## Lessons this month\n")
            les = (self.j / "lessons.md").read_text()
            ids = set(mt.trade_id) if len(mt) else set()
            kc = []
            for tid in sorted(ids):
                m = re.search(rf"^### {tid} .*?(?=^### |\Z)", les, re.S | re.M)
                if m:
                    keep = re.search(r"^- Keep:\s+(.*)$", m.group(0), re.M)
                    chg = re.search(r"^- Change:\s+(.*)$", m.group(0), re.M)
                    kc.append([tid, keep.group(1) if keep else "", chg.group(1) if chg else ""])
            parts.append(md_table(kc, ["Trade", "Keep", "Change"], "lll") if kc else "No post-mortems yet.")
            revs = re.findall(rf"^### REVIEW ({mth}-\d\d).*$", les, re.M)
            parts.append(f"\nReviews this month: {len(revs)}" + (f" ({', '.join(revs)})" if revs else "") + ".")
            parts.append("\n## Proposed rule changes\n")
            parts.append(keep_section(path, "## Proposed rule changes") or
                         f"{TODO} (if adopted: dated row in the journal/rules.md change log, on a flat evening)")
            path.write_text("\n".join(parts) + "\n")
            made.append(path)
        return made

    def final_report(self, tr: pd.DataFrame) -> pathlib.Path | None:
        done = self.last >= END and not self.res.open_positions and not self.res.next_orders
        if not done:
            return None
        res = dataclasses.replace(self.res, daily=self.daily, end=self.last)
        m = ts.metrics(res, self.px, CAPITAL)
        rows = [[k, ts._fmt(v)] for k, v in m.items()]
        path = self.rep / "paper-S5-practice-final.md"
        txt = f"""# S5 practice paper run · final report

Run: first signal evening {day(START)}, last entry evening {day(END)}, last exit {day(self.last)}.
It can never count toward G2 (journal/rules.md). {len(tr)} closed trades.

{md_table(rows, ["Metric", "Value"])}

Verdict string from the backtest code (for practice only): {ts.verdict(m)}

## On-time and late orders

Orders computed after the open they were meant for (evenings processed late) could not have been placed by a real
trader, so the on-time trades are the fair record of the process.

{self._timing_table(tr)}

## What the practice taught
{keep_section(path, "## What the practice taught") or TODO}
"""
        path.write_text(txt)
        return path

    def _timing_table(self, tr: pd.DataFrame) -> str:
        on, late = self._split(tr)
        rows = []
        for label, x in (("On time", on), ("Late (buy or sell computed after the open)", late), ("All", tr)):
            n = len(x)
            rows.append([label, n, money(cents(x)), money(x.pnl.mean()) if n else "n/a",
                         f"{100 * (x.pnl > 0).mean():.0f}%" if n else "n/a",
                         money(x.spy_pnl.mean()) if n and "spy_pnl" in x else "n/a"])
        return md_table(rows, ["Orders", "Trades", "Total P/L", "Average", "Win rate", "SPY same dates (average)"])

    # ---- run log
    def log_run(self, new_days, late_days, n_new_trades, files) -> None:
        path = self.pdir / "runs.csv"
        runs = read_csv(path)
        row = pd.DataFrame([{"processed_at": self.now.strftime("%Y-%m-%d %H:%M %Z"), "last_bar": iso(self.last),
                             "new_days": ";".join(new_days), "late_days": ";".join(late_days),
                             "open_positions": len(self.res.open_positions), "orders_next": len(self.res.next_orders),
                             "trades_closed_new": n_new_trades, "files": len(files),
                             "warnings": " | ".join(self.warnings)}])
        write_csv(pd.concat([runs, row]) if not runs.empty else row, path)

    def new_and_late_days(self) -> tuple[list[str], list[str]]:
        runs = read_csv(self.pdir / "runs.csv")
        prev = pd.Timestamp(runs.last_bar.max()) if not runs.empty else START - pd.Timedelta(days=1)
        self.prev_last = prev
        new = [d for d in self.cal if d > prev and d >= START]
        late = [d for d in new if self.now > dt.datetime.combine(self.C.next_session(d).date(), dt.time(9, 30), NY)]
        return [iso(d) for d in new], [iso(d) for d in late]


def summary(pp: Paper, new_trades, checklists, lesson_items, new_days, late_days) -> str:
    st = pp.rule_state(pp.last) if not pp.daily.empty else {"eq": 0, "day_pnl": 0, "r7": 0, "streak": 0}
    nxt = pp.C.next_session(pp.last)
    lines = [f"S5 practice paper run · data through {day(pp.last)} · processed {pp.now:%Y-%m-%d %H:%M %Z}",
             f"New evenings processed: {', '.join(new_days) or 'none'}" +
             (f" · LATE: {', '.join(late_days)}" if late_days else ""),
             f"Sleeve P/L {money(st['eq'])} (today {money(st['day_pnl'])}) · SPY control "
             f"{money(float(pp.spy.iloc[-1])) if len(pp.spy) else '$0.00'} · R7 measure {money(st['r7'])} · "
             f"losses in a row {st['streak']}"]
    if new_trades:
        lines.append("Closed: " + "; ".join(f"{t['trade_id']} {t['ticker']} {money(t['pnl_dollars'])} ({t['exit_reason']})"
                                           for t in new_trades))
    lines.append(f"Open ({len(pp.positions)}): " + ("; ".join(
        f"{p['trade_id']} {p['ticker']} day {p['day_n']} {money(p['open_pnl'])} stop {p['stop_price']:.2f} "
        f"target {p['target_price']:.2f} time exit {p['time_exit_close_of']}" for p in pp.positions) or "none"))
    no = pp.next_orders()
    acts = no[~no.order.str.startswith(("stop", "target"))]
    lines.append(f"Orders for {day(nxt)}: " + ("; ".join(f"{r.trade_id} {r.order} {r.ticker} {r.price}"
                                                        for r in acts.itertuples()) or "no new buys or sells"))
    if checklists:
        lines.append("Checklists: " + ", ".join(str(p.relative_to(pp.out)) for p in checklists))
    if lesson_items:
        lines.append("lessons.md: added " + ", ".join(lesson_items) + " (Keep/Change and REVIEW answers to fill in)")
    told = [r for r in pp.new_restated if r["kind"] != MISMATCH]
    if told:
        bits, divs = [], {}
        for r in told:
            if r["trade_id"] and "limit" in r["item"]:
                continue                                 # order limits: in the CSV and the weekly report
            if r["trade_id"]:
                bits.append(f"{r['trade_id']} {r['ticker']} {r['item']} {r['recorded']} -> {r['now']}" +
                            (f" ({r['cause']})" if r["item"] == "P/L" else ""))
            elif r["item"].startswith("prices before "):
                divs.setdefault(r["item"][len("prices before "):], []).append(r["ticker"])
            else:
                bits.append(f"{r['ticker']} {r['item']} {r['recorded']} -> {r['now']} ({r['cause']})")
        bits += [f"dividends recorded for {', '.join(sorted(v))} (ex-date {k}): earlier prices rescaled"
                 for k, v in sorted(divs.items())]
        lines.append("Restated by the data source, no decision changed (journal kept as filled; "
                     "journal/paper/restatements.csv): " + "; ".join(bits))
    if pp.warnings:
        lines.append("WARNINGS: " + " | ".join(pp.warnings))
    if pp.last >= END and not pp.res.open_positions and not pp.res.next_orders:
        lines.append(f"RUN COMPLETE: no entries after {day(END)} and no open positions. Final report written: "
                     "reports/paper-S5-practice-final.md")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--out", default=str(ROOT), help="root folder for journal/ and reports/ (default: the repo)")
    ap.add_argument("--now", help="pretend it is this New York time, e.g. 2026-12-16T19:20 (testing)")
    ap.add_argument("--max-age-hours", type=float, default=0.25, help="reuse downloaded data younger than this")
    a = ap.parse_args(argv)
    now = (dt.datetime.fromisoformat(a.now).replace(tzinfo=NY) if a.now else dt.datetime.now(NY))
    out = pathlib.Path(a.out)
    px, regime, warnings = load_market(now, a.max_age_hours)
    if a.now:                                        # testing: forget bars after the pretend date
        keep = px["Close"].index <= pd.Timestamp(now.date())
        if now.time() < CLOSE_CUTOFF:
            keep &= px["Close"].index < pd.Timestamp(now.date())
        px = {f: df.loc[keep] for f, df in px.items()}
        regime = regime.loc[px["Close"].index]
    lastbar = px["Close"].index[-1]                  # trading days the data skips entirely (e.g. a day the
    if lastbar >= START:                             # source has volume but no prices for)
        gone = [iso(d) for d in pd.date_range(START, lastbar, freq=SESSION) if d not in px["Close"].index]
        if gone:
            warnings.append(f"trading day(s) missing from the data: {', '.join(gone)}. No signals or fills can be "
                            "simulated for them until the data source fills them in")
    if px["Close"].index[-1] < START:
        print(f"Nothing to do: data ends {iso(px['Close'].index[-1])}, before the first signal evening {iso(START)}.")
        if warnings:
            print("WARNINGS: " + " | ".join(warnings))
        return 0
    res, _, _ = simulate(px, regime)
    pp = Paper(out, now, px, regime, res, warnings)
    pp.pdir.mkdir(parents=True, exist_ok=True)
    new_days, late_days = pp.new_and_late_days()
    pp.late_now = late_days
    pp.check_data()                                  # M2: tonight's prices vs the bars as first seen
    pp.assign_ids(new_days)
    olog = pp.freeze(pp.orders_log())                # M2: the order log as issued
    new_trades = pp.sync_trades(olog)
    pp.check_positions(olog)
    pp.save_restatements()
    pp.write_state(olog)
    files = pp.checklists()
    tr = pp.trades_with_bench()
    lesson_items = pp.lessons(tr)
    files += pp.weekly(tr) + pp.monthly(tr)
    fin = pp.final_report(tr)
    if fin:
        files.append(fin)
    pp.update_seen()
    try:
        import paper_dashboard
        files.append(paper_dashboard.build(pp, tr))
    except ImportError:
        pp.warnings.append("paper_dashboard.py missing: dashboard not rebuilt")
    pp.log_run(new_days, late_days, len(new_trades), files)
    print(summary(pp, new_trades, [f for f in files if "checklists" in str(f)], lesson_items, new_days, late_days))
    return 0


if __name__ == "__main__":
    sys.exit(main())
