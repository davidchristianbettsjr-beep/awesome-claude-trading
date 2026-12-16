"""
Paper runner for the S5 practice run (journal/rules.md, "Practice paper run: S5").

Run every evening after the close (the scheduled task does this, about 19:20 New York time):

    python3 -I code/project/paper.py

How it works (one idea: the backtest code IS the paper trader):
  1. Download fresh daily bars for the 21 ETFs. If today's bar exists before 17:00 New York time,
     drop it: it may be a partial bar.
  2. Re-run tradesim.simulate() for S5 V1 from the first signal evening (15 Dec 2026) to the
     latest close, in live mode. Every decision on day t uses data up to day t's close only, so
     re-running from the start each evening gives the same past decisions plus tonight's.
  3. Sync the journal and reports from that result:
       journal/trades.csv          closed paper trades, append-only (IDs P-0001, P-0002, ...)
       journal/paper/*.csv         open positions, tonight's orders, order log, equity vs the SPY
                                   control, dated event log, run log (with late-day flags)
       journal/checklists/         one R15 pre-trade checklist per buy order
       journal/lessons.md          a post-mortem stub per closed trade and a REVIEW draft per
                                   R7/R8 event (prepended; text written by hand is never overwritten)
       reports/week-*.md, month-*.md, dashboard.html (paper_dashboard.py)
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

    # ---- IDs: one per buy order (an unfilled order keeps its ID; IDs are never reused)
    def assign_ids(self):
        path = self.pdir / "ids.csv"
        ids = read_csv(path, parse_dates=["signal_date"])
        if ids.empty:
            ids = pd.DataFrame(columns=["trade_id", "signal_date", "ticker"])
        known = {(iso(r.signal_date), r.ticker): r.trade_id for r in ids.itertuples()}
        n = max([int(t.split("-")[1]) for t in known.values()] or [0])
        rows = []
        for r in self.log[self.log.kind == "order"].itertuples():
            k = (iso(r.date), r.ticker)
            if k not in known:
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
        df = pd.DataFrame(rows, columns=["trade_id", "placed_after_close", "for_open_of", "ticker", "side",
                                         "limit", "outcome"])
        old = read_csv(self.pdir / "orders-log.csv")
        first = {}
        if not old.empty and "first_seen" in old:
            first = {(a, b, c): f for a, b, c, f in zip(old.placed_after_close, old.ticker, old.side, old.first_seen)}
        stamp = self.now.strftime("%Y-%m-%d %H:%M %Z")
        df["first_seen"] = [first.get((a, b, c), stamp) for a, b, c in zip(df.placed_after_close, df.ticker, df.side)]
        return df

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

    # ---- journal/trades.csv (append-only) + consistency check
    def sync_trades(self) -> list[dict]:
        path = self.j / "trades.csv"
        old = read_csv(path, dtype={"trade_id": str})
        have = set(old.trade_id) if not old.empty else set()
        tr = self.res.trades
        new = []
        if len(tr):
            tr = tr.sort_values(["exit_date", "entry_date", "ticker"])
            for t in tr.itertuples():
                tid = self.tid(t.signal_date, t.ticker)
                row = self._trade_row(t, tid)
                if tid in have:
                    o = old[old.trade_id == tid].iloc[0]
                    if (o.exit_date != row["exit_date"] or abs(float(o.pnl_dollars) - row["pnl_dollars"]) > 0.011):
                        self.warnings.append(
                            f"{tid} {t.ticker}: re-run gives exit {row['exit_date']} P/L {row['pnl_dollars']:+.2f}, "
                            f"journal has {o.exit_date} {float(o.pnl_dollars):+.2f} (data revised?). Journal kept as is.")
                    continue
                new.append(row)
            closed_ids = {self.tid(t.signal_date, t.ticker) for t in tr.itertuples()}
            for tid in have - closed_ids:
                if not str(tid).startswith("P-"):
                    continue
                self.warnings.append(f"{tid} is in journal/trades.csv but not closed in today's re-run (data revised?)")
        if new:
            out = pd.concat([old, pd.DataFrame(new)]) if not old.empty else pd.DataFrame(new)
            write_csv(out, path, TRADE_COLS)
        elif not path.exists():
            write_csv(pd.DataFrame(columns=TRADE_COLS), path)
        return new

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
                if path.exists():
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
                if re.search(rf"^### {tid} ", text, re.M):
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
            rows = [["S5 sleeve P/L (closed + open, at the close)", money(eq1 - eq0), money(eq1)],
                    ["Closed trades", len(wk), len(cum)],
                    ["Realized P/L (closed trades)", money(wk.pnl.sum()) if len(wk) else "$0.00",
                     money(cum.pnl.sum()) if len(cum) else "$0.00"],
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
                                        EXIT_MAP.get(t.exit_reason, t.exit_reason), money(t.pnl), money(t.spy_pnl),
                                        money(t.uncond_spy_pnl)] for t in wk.itertuples()],
                                      ["ID", "Ticker", "Entry", "Exit", "Days", "Exit reason", "P/L",
                                       "SPY same dates", "Avg SPY same length"], "llllrlrrr"))
                b, w = wk.loc[wk.pnl.idxmax()], wk.loc[wk.pnl.idxmin()]
                parts.append(f"\nBest: {b.trade_id} {b.ticker} {money(b.pnl)}. Worst: {w.trade_id} {w.ticker} {money(w.pnl)}.")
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
            parts.append("\n## Compared with SPY\n")
            if len(cum):
                parts.append(f"- Per closed trade so far ({len(cum)}): S5 average {money(cum.pnl.mean())}; SPY on the "
                             f"same dates {money(cum.spy_pnl.mean())}; average SPY trade of the same length "
                             f"(the timing benchmark, conventions 6.6) {money(cum.uncond_spy_pnl.mean())}.")
            parts.append(f"- $500 SPY control since 16 Dec: {money(spy1)} vs S5 {money(eq1)}.")
            parts.append("- With so few trades this says almost nothing about skill: a t-stat needs dozens of trades, "
                         "and S5's backtest already said it has no edge after costs.")
            wsw = ws[ws.trade_id.isin(set(wk.trade_id))] if len(ws) and len(wk) else pd.DataFrame()
            parts.append("\n## Taxes (practice lesson)\n")
            parts.append(f"- All {len(wk)} trade(s) closed this week would be **short-term** (held under a year): "
                         f"taxed as ordinary income in a taxable account. Net this week: "
                         f"{money(wk.pnl.sum()) if len(wk) else '$0.00'}.")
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

## What the practice taught
{keep_section(path, "## What the practice taught") or TODO}
"""
        path.write_text(txt)
        return path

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
    pp.assign_ids()
    olog = pp.orders_log()
    new_trades = pp.sync_trades()
    pp.write_state(olog)
    files = pp.checklists()
    tr = pp.trades_with_bench()
    lesson_items = pp.lessons(tr)
    files += pp.weekly(tr) + pp.monthly(tr)
    fin = pp.final_report(tr)
    if fin:
        files.append(fin)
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
