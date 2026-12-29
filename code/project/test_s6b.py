"""Unit tests for round 4 (S6b, routine buyers dropped) on made-up data only.
Run: python3 -I -m pytest code/project/test_s6b.py"""
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import insider  # noqa: E402
import s6_insider_clusters as s6  # noqa: E402
import s6b_opportunistic as s6b  # noqa: E402

T = pd.Timestamp


def row(cik, owner, filed, traded, shares=100, price=10.0, acc=None, sk="1"):
    return {"accession": acc or f"{cik}-{owner}-{filed}-{traded}", "trans_sk": sk, "filing_date": T(filed),
            "trans_date": T(traded), "cik": cik, "issuer": f"Co {cik}", "owner_cik": owner,
            "shares": shares, "price": price}


def march_buyer(cik="1", owner="r", years=(2006, 2007, 2008), month=3, late=None):
    """One purchase on the 10th of `month` in each year, filed 2 days later (or on `late` for the last one)."""
    out = []
    for k, y in enumerate(years):
        traded = f"{y}-{month:02d}-10"
        filed = late if (late and k == len(years) - 1) else f"{y}-{month:02d}-12"
        out.append(row(cik, owner, filed, traded))
    return out


# ---------------------------------------------------------------- routine buyers

def test_same_month_three_years_is_routine_all_next_year():
    df = pd.DataFrame(march_buyer() + [row("1", "r", "2009-03-12", "2009-03-10"), row("1", "r", "2009-10-06", "2009-10-05")])
    rf = s6b.routine_from(df, 3)
    assert rf.iloc[:3].isna().all()                       # 2006-08: not enough history
    assert (rf.iloc[3:] == T("2008-03-12")).all()         # 2009: routine in every month, from the 2008 filing


def test_different_months_are_not_routine():
    df = pd.DataFrame([row("1", "a", "2006-03-12", "2006-03-10"), row("1", "a", "2007-04-12", "2007-04-10"),
                       row("1", "a", "2008-03-12", "2008-03-10"), row("1", "a", "2009-03-12", "2009-03-10")])
    assert s6b.routine_from(df, 3).isna().all()


def test_a_missing_year_breaks_the_pattern():
    df = pd.DataFrame(march_buyer(years=(2006, 2008)) + [row("1", "r", "2009-03-12", "2009-03-10")])
    assert s6b.routine_from(df, 3).isna().all()


def test_two_year_neighbour_is_looser():
    df = pd.DataFrame(march_buyer(years=(2007, 2008)) + [row("1", "r", "2009-05-12", "2009-05-10")])
    assert s6b.routine_from(df, 3).isna().all()
    assert s6b.routine_from(df, 2).iloc[-1] == T("2008-03-12")


def test_late_filing_makes_routine_only_once_filed():
    df = pd.DataFrame(march_buyer(late="2009-06-01") + [row("1", "r", "2009-05-12", "2009-05-10")])
    assert s6b.routine_from(df, 3).iloc[-1] == T("2009-06-01")


def test_routine_is_per_company_and_per_insider():
    df = pd.DataFrame(march_buyer(cik="1", owner="r") +
                      [row("2", "r", "2009-03-12", "2009-03-10"),     # same insider, other company
                       row("1", "x", "2009-03-12", "2009-03-10")])    # other insider, same company
    assert s6b.routine_from(df, 3).iloc[-2:].isna().all()


def test_year_is_the_transaction_year():
    # bought in Dec 2009, filed Jan 2010: classified with 2009's status (routine from 2006-08 Decembers)
    df = pd.DataFrame(march_buyer(month=12) + [row("1", "r", "2010-01-04", "2009-12-30")])
    assert s6b.routine_from(df, 3).iloc[-1] == T("2008-12-12")


# ---------------------------------------------------------------- signals

def test_no_routine_column_reproduces_s6():
    rng = np.random.default_rng(7)
    rows = []
    for k in range(400):
        filed = T("2010-01-01") + pd.Timedelta(days=int(rng.integers(0, 300)))
        traded = filed - pd.Timedelta(days=int(rng.integers(0, 6)))
        rows.append(row(str(rng.integers(1, 15)), f"o{rng.integers(1, 30)}", filed, traded,
                        shares=int(rng.integers(1, 1000)), price=float(rng.uniform(1, 80)), acc=f"A{k}"))
    df = pd.DataFrame(rows)
    a = s6.cluster_signals(df, 2).sort_values(["cik", "filing_date"]).reset_index(drop=True)
    b = s6b.cluster_signals(df, 2).sort_values(["cik", "filing_date"]).reset_index(drop=True)
    assert len(a) > 20
    pd.testing.assert_frame_equal(a, b)


def test_routine_insider_does_not_count():
    hist = march_buyer(cik="5", owner="r")
    now = [row("5", "r", "2009-03-12", "2009-03-10", shares=1000),
           row("5", "a", "2009-03-15", "2009-03-14", shares=50)]
    df = pd.DataFrame(hist + now)
    rf = s6b.routine_from(df, 3)
    assert rf.iloc[3] == T("2008-03-12") and pd.isna(rf.iloc[4])
    s6cl = s6.cluster_signals(df, 2)
    assert (s6cl.filing_date == T("2009-03-15")).any()                                 # S6 sees a cluster
    assert s6b.cluster_signals(df, 2, routine=rf).empty                                 # S6b doesn't


def test_three_insiders_one_routine_counts_two_and_their_dollars():
    hist = march_buyer(cik="6", owner="r")
    now = [row("6", "r", "2009-03-12", "2009-03-10", shares=1000),
           row("6", "a", "2009-03-15", "2009-03-14", shares=50),
           row("6", "b", "2009-03-16", "2009-03-15", shares=20)]
    df = pd.DataFrame(hist + now)
    cl = s6b.cluster_signals(df, 2, routine=s6b.routine_from(df, 3))
    assert list(cl.filing_date) == [T("2009-03-16")]
    assert cl.n_insiders.iloc[0] == 2 and cl.value.iloc[0] == 700


def test_todays_filing_must_be_opportunistic():
    hist = march_buyer(cik="7", owner="r")
    now = [row("7", "a", "2009-03-02", "2009-03-01"), row("7", "b", "2009-03-03", "2009-03-02"),
           row("7", "r", "2009-03-12", "2009-03-10")]
    df = pd.DataFrame(hist + now)
    cl = s6b.cluster_signals(df, 2, routine=s6b.routine_from(df, 3))
    assert list(cl.filing_date) == [T("2009-03-03")]          # no new signal on the routine filing day


def test_priority_by_dollars_vs_by_insiders():
    cal = pd.bdate_range("2010-01-04", periods=10)
    cl = pd.DataFrame({"filing_date": [cal[2], cal[2]], "cik": ["1", "2"], "n_insiders": [5, 2],
                       "value": [10_000.0, 500_000.0], "avg_price": [10.0, 20.0], "issuer": ["A", "B"]})
    tick = {"1": "AAA", "2": "BBB"}
    by_val = s6b.to_signals(cl, tick, cal, "value").set_index("ticker").priority
    by_ins = s6b.to_signals(cl, tick, cal, "insiders").set_index("ticker").priority
    assert by_val["BBB"] == 0 and by_val["AAA"] == 1
    assert by_ins["AAA"] == 0 and by_ins["BBB"] == 1


# ---------------------------------------------------------------- R10 v2, R11, data helpers

def test_r10_v2_dollar_volume_and_price():
    idx = pd.bdate_range("2010-01-04", periods=25)
    close = pd.DataFrame({"BIG": 50.0, "THIN": 50.0, "CHEAP": 4.0, "GAP": 50.0}, index=idx)
    vol = pd.DataFrame({"BIG": 500_000.0, "THIN": 300_000.0, "CHEAP": 10_000_000.0, "GAP": 500_000.0}, index=idx)
    close.loc[idx[10], "GAP"] = np.nan                       # a missing day: 20 full days needed again
    ok = s6b.r10_v2(close, vol)
    assert not ok.iloc[18].any()                             # fewer than 20 days of history
    assert ok.iloc[19]["BIG"] and not ok.iloc[19]["THIN"]    # $25M vs $15M a day
    assert not ok["CHEAP"].any()                             # price not above $5
    assert not ok.iloc[24]["GAP"]                            # the gap is still inside the 20-day window


def test_results_dates_from_8k_items():
    block = {"accessionNumber": ["a1", "a2", "a3", "a4", "a5"],
             "filingDate": ["2010-04-23", "2010-05-01", "2010-07-23", "2010-04-24", "2010-10-22"],
             "reportDate": ["2010-04-22", "2010-04-30", "", "2010-04-22", "2010-10-21"],
             "form": ["8-K", "8-K", "8-K", "8-K/A", "4"],
             "items": ["2.02,9.01", "8.01", "2.02", "2.02", ""]}
    df = insider.parse_submissions(block).assign(cik="9")
    d = insider.results_dates(df)["9"]
    assert list(d.astype(str)) == ["2010-04-22", "2010-04-23", "2010-07-23"]   # event and filing dates, 8-K only


def test_results_dates_does_not_match_other_items():
    block = {"accessionNumber": ["b1"], "filingDate": ["2011-02-01"], "reportDate": ["2011-01-31"],
             "form": ["8-K"], "items": ["5.02,12.02"]}
    assert insider.results_dates(insider.parse_submissions(block).assign(cik="9")) == {}


def test_r11_blocked_uses_the_entry_day_and_two_more():
    cal = pd.bdate_range("2010-04-19", periods=10)           # Mon 19 Apr ..
    sig = pd.DataFrame({"ticker": ["X", "X", "X"], "signal_date": [cal[0], cal[2], cal[3]]})
    earn = {"X": np.array(["2010-04-23"], dtype="datetime64[D]")}             # Fri = cal[4]
    # entry cal[1] (window cal[1..3]): clear; entry cal[3] (cal[3..5]) and cal[4] (cal[4..6]): blocked
    assert list(s6b.r11_blocked(sig, cal, earn)) == [False, True, True]


def test_earnings_by_ticker_matches_by_cik():
    rd = {"1": np.array(["2010-01-05"], dtype="datetime64[D]"), "3": np.array(["2010-02-05"], dtype="datetime64[D]")}
    out = s6b.earnings_by_ticker({"1": "AAA", "2": "BBB"}, rd)
    assert set(out) == {"AAA"} and str(out["AAA"][0]) == "2010-01-05"


def test_quarter_range_filter_keeps_round2_default():
    assert insider.in_range("2013q1") and insider.in_range("2026q3") and not insider.in_range("2012q4")
    assert insider.in_range("2006q1", "2006q1", "2012q4") and not insider.in_range("2013q1", "2006q1", "2012q4")
    assert insider._quarter(pathlib.Path("purchases_2006q1.csv.gz")) == "2006q1"


def test_run_waits_for_rules_v2():
    assert s6b.rules_v2("**Status: v2 (2026-12-21)**") and not s6b.rules_v2("**Status: v1 (2026-12-09)**")
