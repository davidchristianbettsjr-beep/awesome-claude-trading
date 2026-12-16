"""
Unit tests for tradesim.py: one hand-built price path per rule, so a rule bug shows up here
and not in the results. Run:  python -m pytest code/project/test_tradesim.py -q
"""
from __future__ import annotations

import pathlib
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import tradesim as ts  # noqa: E402

N = 60
CAL = pd.bdate_range("2020-01-01", periods=N)


def flat(tickers=("AAA",), price=100.0, vol=2e6):
    """Every ticker flat at `price` (O=H=L=C), plus SPY flat at 300."""
    px = {}
    for f in ("Open", "High", "Low", "Close"):
        df = pd.DataFrame(price, index=CAL, columns=list(tickers))
        df["SPY"] = 300.0
        px[f] = df
    px["Volume"] = pd.DataFrame(vol, index=CAL, columns=list(tickers) + ["SPY"])
    return px


def bar(px, t, i, o=None, h=None, l=None, c=None):
    for f, v in (("Open", o), ("High", h), ("Low", l), ("Close", c)):
        if v is not None:
            px[f].iloc[i, px[f].columns.get_loc(t)] = v


def sig(rows):
    return pd.DataFrame([{"signal_date": CAL[i], "ticker": t, "priority": p} for i, t, p in rows])


def run(px, s, **kw):
    return ts.simulate(s, px, ts.Config(**kw), CAL[0], CAL[-1])


def test_round_trip_costs_on_flat_price():
    px = flat()
    r = run(px, sig([(25, "AAA", 0)]))
    t = r.trades.iloc[0]
    assert t.exit_reason == "time" and t.hold_days == 20
    assert t.entry_date == CAL[26] and t.exit_date == CAL[45]            # day 1 = entry day, exit close of day 20
    assert t.pnl == pytest.approx(100 * 0.999 / 1.001 - 100)              # about -0.20
    assert t.pnl_gross == pytest.approx(0.0)


def test_gap_through_stop_fills_at_open():
    px = flat()
    for i in range(30, N):
        bar(px, "AAA", i, o=80, h=81, l=79, c=80)                          # opens 20% down on day 5
    r = run(px, sig([(25, "AAA", 0)]))
    t = r.trades.iloc[0]
    assert t.exit_reason == "stop (gap)" and t.exit_px == 80
    assert t.pnl == pytest.approx(100 * (80 * 0.999) / (100 * 1.001) - 100)   # about -20, not -8


def test_intraday_stop_fills_at_stop():
    px = flat()
    bar(px, "AAA", 30, l=90)
    t = run(px, sig([(25, "AAA", 0)])).trades.iloc[0]
    assert t.exit_reason == "stop" and t.exit_px == pytest.approx(92.0)


def test_stop_and_target_same_day_assumes_stop():
    px = flat()
    bar(px, "AAA", 30, h=120, l=90)
    t = run(px, sig([(25, "AAA", 0)])).trades.iloc[0]
    assert t.exit_reason == "stop"


def test_target_not_active_on_day_1_but_stop_is():
    px = flat()
    bar(px, "AAA", 26, h=130)                                              # entry day: target ignored
    bar(px, "AAA", 27, h=117)                                              # day 2: target hit
    t = run(px, sig([(25, "AAA", 0)])).trades.iloc[0]
    assert t.exit_reason == "target" and t.exit_date == CAL[27] and t.exit_px == pytest.approx(116.0)
    px = flat()
    bar(px, "AAA", 26, l=90)
    r = run(px, sig([(25, "AAA", 0)]))
    assert r.trades.iloc[0].hold_days == 1 and r.trades.iloc[0].exit_reason == "stop"
    assert sum(r.events.values()) >= 1                                     # R13 day-trade counter


def test_entry_limit():
    px = flat()
    bar(px, "AAA", 26, o=101.5, h=103, l=101)                              # open under 102 limit: fill at open
    assert run(px, sig([(25, "AAA", 0)])).trades.iloc[0].entry_px == 101.5
    px = flat()
    bar(px, "AAA", 26, o=105, h=106, l=101, c=104)                         # opens above, trades back down
    assert run(px, sig([(25, "AAA", 0)])).trades.iloc[0].entry_px == pytest.approx(102.0)
    px = flat()
    bar(px, "AAA", 26, o=105, h=106, l=104, c=105)                         # never back to the limit
    r = run(px, sig([(25, "AAA", 0)]))
    assert r.trades.empty and r.skips["gapped past limit"] == 1


def test_slots_and_priority():
    tick = [f"T{k}" for k in range(7)]
    px = flat(tick)
    r = run(px, sig([(25, t, -k) for k, t in enumerate(tick)]))           # higher k = higher priority
    assert sorted(r.trades.ticker) == sorted(tick[2:])
    assert r.skips["no free slot (R2)"] == 2


def test_no_duplicates():
    px = flat()
    r = run(px, sig([(25, "AAA", 0), (30, "AAA", 0)]))
    assert len(r.trades) == 1 and r.skips["already held (R9/no duplicates)"] == 1


def test_r10_liquidity():
    px = flat(("AAA", "BBB"))
    px["Volume"]["BBB"] = 5e5
    px["Close"]["AAA"] = 4.0; px["Open"]["AAA"] = 4.0; px["High"]["AAA"] = 4.0; px["Low"]["AAA"] = 4.0
    r = run(px, sig([(25, "AAA", 0), (25, "BBB", 1)]))
    assert r.trades.empty and r.skips["R10 liquidity"] == 2


def test_r11_blackout():
    px = flat()
    earn = {"AAA": np.array([np.datetime64(CAL[28].date())])}             # entry 26: report on day 3 -> blocked
    r = ts.simulate(sig([(25, "AAA", 0)]), px, ts.Config(), CAL[0], CAL[-1], earnings=earn)
    assert r.trades.empty and r.skips["R11 earnings blackout"] == 1
    earn = {"AAA": np.array([np.datetime64(CAL[29].date())])}             # day 4: allowed
    r = ts.simulate(sig([(25, "AAA", 0)]), px, ts.Config(), CAL[0], CAL[-1], earnings=earn)
    assert len(r.trades) == 1


def test_r6_daily_loss_blocks_next_session():
    tick = ["A", "B", "C", "D"]
    px = flat(tick + ["E"])
    for t in tick:                                                         # 4 x -6% close = -$24 on one day
        for i in range(30, N):
            bar(px, t, i, o=100, h=100, l=94, c=94)
    r = run(px, sig([(25, t, 0) for t in tick] + [(30, "E", 0)]))
    assert r.skips["paused (R6)"] == 1 and "E" not in set(r.trades.ticker)


def test_r8_three_losses_blocks_next_session():
    tick = ["A", "B", "C"]
    px = flat(tick + ["E"])
    for k, t in enumerate(tick):
        bar(px, t, 30 + k, l=90)                                           # stopped on days 30, 31, 32 (no R6)
    r = run(px, sig([(25, t, 0) for t in tick] + [(32, "E", 0)]))
    assert r.events["R8 3 losses in a row -> review"] == 1
    assert r.skips["paused (R8)"] == 1


def test_regime_filter():
    px = flat()
    reg = pd.Series("down", index=CAL)
    s = sig([(25, "AAA", 0)])
    assert ts.simulate(s, px, ts.Config(regime_filter=True), CAL[0], CAL[-1], regime=reg).trades.empty
    assert len(ts.simulate(s, px, ts.Config(regime_filter=False), CAL[0], CAL[-1], regime=reg).trades) == 1


def test_atr_exits_cap_and_ratio():
    px = flat()
    for i in range(N):                                                     # daily range 2% -> ATR 2%
        bar(px, "AAA", i, h=101, l=99)
    t = ts.simulate(sig([(25, "AAA", 0)]), px, ts.Config(exits="atr"), CAL[0], CAL[-1]).trades.iloc[0]
    assert t.stop_px == pytest.approx(100 * (1 - 0.04), rel=1e-6)
    assert t.target_px == pytest.approx(100 * (1 + 0.08), rel=1e-6)
    for i in range(N):                                                     # range 10% -> stop capped at 8%
        bar(px, "AAA", i, h=105, l=95)
    t = ts.simulate(sig([(25, "AAA", 0)]), px, ts.Config(exits="atr"), CAL[0], CAL[-1]).trades.iloc[0]
    assert t.stop_px == pytest.approx(92.0) and t.target_px == pytest.approx(140.0)


def test_matched_spy_and_equity():
    px = flat()
    r = run(px, sig([(25, "AAA", 0)]))
    tr = ts.add_matched(r.trades, px)
    assert tr.spy_pnl.iloc[0] == pytest.approx(100 * 0.999 / 1.001 - 100)
    assert r.daily.equity.iloc[-1] == pytest.approx(tr.pnl.sum())


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))


# ---------------------------------------------------------------- strategy exits (S5) and section 6.6

def flags(px, rows):
    """Exit flags True at (day index, ticker) closes."""
    f = pd.DataFrame(False, index=CAL, columns=px["Close"].columns)
    for i, t in rows:
        f.iloc[i, f.columns.get_loc(t)] = True
    return f


def run_x(px, s, fl, **kw):
    return ts.simulate(s, px, ts.Config(**kw), CAL[0], CAL[-1], exit_flags=fl)


def test_strategy_exit_fills_next_open_from_day_2():
    px = flat()
    t = run_x(px, sig([(25, "AAA", 0)]), flags(px, [(26, "AAA")])).trades.iloc[0]   # flag at entry-day close
    assert t.exit_reason == "strategy" and t.exit_date == CAL[27] and t.hold_days == 2
    assert t.exit_at_open and t.exit_px == 100


def test_strategy_flag_before_entry_is_ignored():
    px = flat()
    t = run_x(px, sig([(25, "AAA", 0)]), flags(px, [(25, "AAA")])).trades.iloc[0]   # flag on the signal day
    assert t.exit_reason == "time"


def test_strategy_exit_limit_not_reached_keeps_position():
    px = flat()
    bar(px, "AAA", 28, o=97, h=97.5, l=96.5, c=97)          # opens below the 98 limit and never reaches it
    t = run_x(px, sig([(25, "AAA", 0)]), flags(px, [(27, "AAA")])).trades.iloc[0]
    assert t.exit_reason == "time"


def test_strategy_exit_limit_filled_intraday():
    px = flat()
    bar(px, "AAA", 28, o=97, h=99, l=96.5, c=98.5)
    t = run_x(px, sig([(25, "AAA", 0)]), flags(px, [(27, "AAA")])).trades.iloc[0]
    assert t.exit_reason == "strategy" and t.exit_px == pytest.approx(98.0) and not t.exit_at_open


def test_stop_comes_before_intraday_strategy_fill():
    px = flat()
    bar(px, "AAA", 28, o=97, h=99, l=91, c=95)               # touches both the 98 sell limit and the 92 stop
    t = run_x(px, sig([(25, "AAA", 0)]), flags(px, [(27, "AAA")])).trades.iloc[0]
    assert t.exit_reason == "stop" and t.exit_px == pytest.approx(92.0)


def test_unconditional_spy_benchmark_and_timing_verdict():
    px = flat()
    g, k = 1.001, 1.0005                                       # SPY opens grow 0.1%/day; close = open x 1.0005
    o = 300 * g ** np.arange(N)
    px["Open"]["SPY"], px["Close"]["SPY"] = o, o * k
    px["High"]["SPY"], px["Low"]["SPY"] = o * k, o
    res = ts.simulate(sig([(25, "AAA", 0)]), px, ts.Config(bench_mode="timing"), CAL[0], CAL[-1])
    tr = ts.add_unconditional(res.trades, px, CAL[0], CAL[-1])
    t = tr.iloc[0]                                             # time exit: entry day 26, exit close of day 45
    assert t.uncond_spy_pnl == pytest.approx(100 * (g ** 19 * k * 0.999 / 1.001 - 1))
    assert t.excess_vs_uncond_spy == pytest.approx(t.pnl - t.uncond_spy_pnl)
    m = ts.metrics(res, px)
    assert m["excess vs uncond. SPY avg $ per trade"] == pytest.approx(t.excess_vs_uncond_spy)
    assert "timing benchmark" in ts.verdict(m)
    assert "excess vs uncond. SPY avg $ per trade" not in ts.metrics(run(px, sig([(25, "AAA", 0)])), px)


# ---------------------------------------------------------------- live (paper) mode

def test_live_mode_keeps_positions_open_and_orders_tomorrow():
    px = flat(("AAA", "BBB"))
    s = sig([(N - 4, "AAA", 0), (N - 1, "BBB", 0)])                 # BBB signals on the last bar
    r = ts.simulate(s, px, ts.Config(live=True), CAL[0], CAL[-1])
    assert r.trades.empty                                              # nothing force-closed
    assert [p["ticker"] for p in r.open_positions] == ["AAA"]
    p = r.open_positions[0]
    assert p["entry_date"] == CAL[N - 3] and p["day_n"] == 3
    assert p["stop_px"] == pytest.approx(92.0) and p["target_px"] == pytest.approx(116.0)
    assert [o["ticker"] for o in r.next_orders] == ["BBB"]
    assert r.next_orders[0]["limit"] == pytest.approx(102.0)
    kinds = [(e["kind"], e["ticker"]) for e in r.log]
    assert ("entry", "AAA") in kinds


def test_live_mode_matches_backtest_until_the_last_bar():
    """Same trades as a normal backtest for everything closed before the end of the data."""
    px = flat(("AAA", "BBB"))
    for i in range(30, 35):
        bar(px, "AAA", i, h=101, l=99, c=100.5)
    s = sig([(22, "AAA", 0), (24, "BBB", 0), (45, "AAA", 0)])          # (R10 needs 20 days of volume first)
    a = ts.simulate(s, px, ts.Config(), CAL[0], CAL[-1]).trades
    b = ts.simulate(s, px, ts.Config(live=True), CAL[0], CAL[-1]).trades
    assert len(a) == 3 and len(b) == 2
    a = a[a.exit_reason != "end of data (still open)"]
    pd.testing.assert_frame_equal(a.reset_index(drop=True), b.reset_index(drop=True))


def test_live_mode_reports_strategy_exit_for_tomorrow():
    px = flat()
    flags = pd.DataFrame(False, index=CAL, columns=["AAA", "SPY"])
    flags.iloc[N - 1, 0] = True                                        # bounce flag at the last close
    r = ts.simulate(sig([(N - 5, "AAA", 0)]), px, ts.Config(live=True), CAL[0], CAL[-1], exit_flags=flags)
    assert [e["ticker"] for e in r.next_exits] == ["AAA"]
    assert r.next_exits[0]["limit"] == pytest.approx(98.0)


def test_live_mode_pause_blocks_tomorrows_order():
    px = flat(("AAA", "BBB", "CCC", "DDD"))
    for t in ("AAA", "BBB", "CCC"):                                   # three positions drop 9% on the last day
        bar(px, t, N - 1, l=91, c=91)
    s = sig([(N - 5, "AAA", 0), (N - 5, "BBB", 1), (N - 5, "CCC", 2), (N - 1, "DDD", 0)])
    r = ts.simulate(s, px, ts.Config(live=True), CAL[0], CAL[-1])
    assert r.events["R6 daily loss limit"] == 1
    assert r.next_orders == []
    assert any(e["kind"] == "skip" and e["ticker"] == "DDD" and "R6" in e["detail"] for e in r.log)
