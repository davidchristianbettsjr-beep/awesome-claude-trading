"""Unit tests for S3b (industry rotation, round 3) on made-up data. Run: python3 -I -m pytest code/project/test_s3b.py"""
import dataclasses
import pathlib
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import s3b_industry_rotation as s3b  # noqa: E402
import tradesim as ts  # noqa: E402


def make_px(closes: dict, start="2006-01-02", n=None, volume=5e6):
    """px dict on a business-day calendar. closes: ticker -> array (NaN = no data). Adds a flat SPY."""
    n = n or len(next(iter(closes.values())))
    cal = pd.bdate_range(start, periods=n)
    c = pd.DataFrame({t: np.asarray(v, float) for t, v in closes.items()}, index=cal)
    c["SPY"] = 100.0
    o = c.shift(1).fillna(c)
    px = {"Close": c, "Open": o, "High": np.maximum(o, c) * 1.001, "Low": np.minimum(o, c) * 0.999,
          "Volume": pd.DataFrame(volume, index=cal, columns=c.columns).where(c.notna())}
    return px


def test_config_is_rules_v2_v1_exits():
    v = s3b.V2
    assert (v.stake, v.slots, v.hold, v.min_hold) == (50.0, 10, 60, 2)
    assert (v.exits, v.regime_filter, v.cost, v.stop, v.target) == ("fixed", False, 0.001, 0.08, 0.16)
    assert (v.daily_loss, v.total_stop) == (-20.0, -150.0)          # R6, R7 keep their dollar values


def test_backtest_waits_for_rules_v2():
    assert not s3b.rules_v2("# My trading rules\n\n**Status: FINAL v1 (2026-12-09).** Values ...")
    assert s3b.rules_v2("# My trading rules\n\n**Status: v2 (2026-12-21).** v1 (2026-12-09) with ...")


def test_rebalance_calendar_starts_2007_every_21_days():
    cal = pd.bdate_range("2006-06-01", "2008-12-31")
    days = s3b.rebalance_days(cal)
    assert days[0] == pd.Timestamp("2007-01-01")          # first business day of 2007 in this made-up calendar
    pos = cal.get_indexer(days)
    assert set(np.diff(pos)) == {21}


def test_r10_uses_actual_close_times_volume():
    n = 200
    px = make_px({"A": np.full(n, 10.0), "B": np.full(n, 10.0), "C": np.full(n, 10.0)}, volume=1.0)
    px["Volume"]["A"], px["Volume"]["B"], px["Volume"]["C"] = 2.5e6, 1.5e6, 9e6
    rc = px["Close"].drop(columns="SPY").copy()          # actual closes: $10 (A, B), $4.90 (C)
    rc["C"] = 4.9
    px["Close"]["A"] = 6.0                               # adjusted close lower than the actual one: R10 ignores it
    elig, r10 = s3b.eligibility(px, rc, lookback=126)
    assert not r10["A"].iloc[18] and r10["A"].iloc[19]   # needs 20 days of dollar volume; $25M > $20M
    assert not r10["B"].any()                            # $15M a day fails
    assert not r10["C"].any()                            # actual price under $5 fails
    assert not elig["A"].iloc[125] and elig["A"].iloc[126]   # 127 closes of history needed


def test_signals_top3_ties_alphabetical_and_min_six_eligible():
    n, lb = 400, 126
    paths = {}
    growth = {"A": 0.0010, "B": 0.0030, "C": 0.0020, "D": 0.0030, "E": -0.001, "F": 0.0000, "G": 0.0005}
    for t, g in growth.items():
        paths[t] = 50 * np.exp(g * np.arange(n))
    px = make_px(paths, start="2006-03-01", n=n)
    rc = px["Close"].drop(columns="SPY")
    sig, days = s3b.signals(px, rc, lookback=lb)
    d0 = sig.signal_date.min()
    first = sig[sig.signal_date == d0].sort_values("priority")
    assert list(first.ticker) == ["B", "D", "C"]          # B and D tie: alphabetical
    assert (first.n_eligible == 7).all() and first.eligible.iloc[0] == "A,B,C,D,E,F,G"
    # with only 5 funds there are no buys, and the day is counted
    px5 = make_px({t: paths[t] for t in "ABCDE"}, start="2006-03-01", n=n)
    sig5, days5 = s3b.signals(px5, px5["Close"].drop(columns="SPY"), lookback=lb)
    assert sig5.empty and (days5.eligible == 5).all()


def test_universe_twin_by_hand():
    cal = pd.bdate_range("2020-01-01", periods=5)
    o = pd.DataFrame({"A": [10, 10, 10, 10, 10], "B": [20, 20, 20, 20, 20]}, index=cal, dtype=float)
    c = pd.DataFrame({"A": [10, 10, 11, 12, 12], "B": [20, 20, 20, 18, 18]}, index=cal, dtype=float)
    px = {"Open": o, "Close": c}
    tr = pd.DataFrame([{"entry_date": cal[1], "exit_date": cal[3], "exit_at_open": False, "pnl": 5.0,
                        "eligible": "A,B"}])
    out = s3b.universe_twin(tr, px, cost=0.0, stake=50.0)
    # A: 50 x (12/10 - 1) = +10; B: 50 x (18/20 - 1) = -5; average +2.5
    assert out.universe_pnl.iloc[0] == pytest.approx(2.5)
    assert out.excess_vs_universe.iloc[0] == pytest.approx(2.5)


def test_without_best_drops_the_top_contributor():
    tr = pd.DataFrame({"ticker": ["A", "A", "B", "C"], "excess_vs_spy": [3.0, 2.0, -1.0, 1.0]})
    best, tot, rest_mean, n = s3b.without_best(tr)
    assert (best, tot, n) == ("A", 5.0, 2) and rest_mean == pytest.approx(0.0)


def cohort_signals(cal, s0, names=("A", "B", "C"), k=4):
    return pd.DataFrame([{"signal_date": cal[s0 + 21 * j], "ticker": t, "priority": p}
                         for j in range(k) for p, t in enumerate(names)])


def test_day60_exit_keeps_the_next_group_clear_of_the_r8_pause():
    """Why the spec exits at day 60: three losers closing together trigger R8's 1-session pause.
    Exiting at day 60 puts that pause 3 sessions before the next group's entry. At day 63 it
    would land on the entry day and skip the whole group (as happened in S3)."""
    n, s0 = 200, 10
    down = 100 * np.exp(-0.0005 * np.arange(n))           # -3% over 60 days: a loss, never the -8% stop
    px = make_px({"A": down, "B": down, "C": down}, n=n)
    cal = px["Close"].index
    sig = cohort_signals(cal, s0)
    pre = {"r10": pd.DataFrame(True, index=cal, columns=px["Close"].columns), "atr": ts.atr_pct(px)}
    r = ts.simulate(sig, px, s3b.V2, cal[0], cal[-1], _pre=pre)
    first = r.trades[r.trades.entry_date == cal[s0 + 1]]
    assert len(first) == 3 and (first.hold_days == 60).all() and (first.exit_reason == "time").all()
    assert r.events["R8 3 losses in a row -> review"] >= 1
    assert (r.trades.entry_date == cal[s0 + 64]).sum() == 3          # the 4th group is bought
    assert r.skips["already held (R9/no duplicates)"] == 6           # groups 2 and 3 already held
    r63 = ts.simulate(sig, px, dataclasses.replace(s3b.V2, hold=63), cal[0], cal[-1], _pre=pre)
    assert (r63.trades.entry_date == cal[s0 + 64]).sum() == 0 and r63.skips["paused (R8)"] == 3


def test_download_check_stops_on_late_start_or_gap():
    n = 600
    good = np.full(n, 20.0)
    late = good.copy(); late[:400] = np.nan                     # first price in 2007, not 2005-06
    gappy = good.copy(); gappy[300:306] = np.nan                # 6 missing days in a row
    px = make_px({"A": good, "B": late, "C": gappy}, start="2006-01-02", n=n)
    rc = px["Close"].drop(columns="SPY")
    s3b.download_check(px, rc, {"A": s3b.EARLY})
    with pytest.raises(SystemExit, match="B: first price"):
        s3b.download_check(px, rc, {"B": s3b.EARLY})
    with pytest.raises(SystemExit, match="C: a gap of 6"):
        s3b.download_check(px, rc, {"C": s3b.EARLY})


def test_directory_check_reads_names(tmp_path):
    (tmp_path / "nasdaqlisted.txt").write_text(
        "Symbol|Security Name|Market Category|Test Issue|Financial Status|Round Lot Size|ETF|NextShares\n"
        "QQQ|Invesco QQQ Trust|G|N|N|100|Y|N\n")
    (tmp_path / "otherlisted.txt").write_text(
        "ACT Symbol|Security Name|Exchange|CQS Symbol|ETF|Round Lot Size|Test Issue|NASDAQ Symbol\n"
        "XBI|State Street SPDR S&P Biotech ETF|P|XBI|Y|100|N|XBI\n"
        "KRE|SPDR S&P Regional Banking ETF|P|KRE|Y|100|N|KRE\n"
        "SPY|SPDR S&P 500 ETF Trust|P|SPY|Y|100|N|SPY\n"
        "XHB|Some Other Homebuilders ETF|P|XHB|Y|100|N|XHB\n")
    chk = s3b.directory_check(tmp_path)
    assert chk["found"]["XBI"].endswith("Biotech ETF") and "KBE" in chk["missing"]
    assert chk["not_spdr_sp"] == ["XHB"] and list(chk["other_spdr_sp"]) == ["SPY"]
