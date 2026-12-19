"""Unit tests for S6 (insider clusters) signal logic on made-up data. Run: python3 -I -m pytest code/project/test_s6.py"""
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import insider  # noqa: E402
import s6_insider_clusters as s6  # noqa: E402


def row(cik, owner, filed, traded, shares=100, price=10.0, acc=None, sk="1"):
    return {"accession": acc or f"{cik}-{owner}-{filed}", "trans_sk": sk, "filing_date": pd.Timestamp(filed),
            "trans_date": pd.Timestamp(traded), "cik": cik, "issuer": f"Co {cik}", "owner_cik": owner,
            "shares": shares, "price": price}


def test_two_insiders_within_30_days_signal_on_second_filing():
    df = pd.DataFrame([row("1", "a", "2020-01-03", "2020-01-02"), row("1", "b", "2020-01-21", "2020-01-20")])
    cl = s6.cluster_signals(df, 2)
    assert list(cl.filing_date) == [pd.Timestamp("2020-01-21")]
    assert cl.n_insiders.iloc[0] == 2 and cl.value.iloc[0] == 2000


def test_gap_over_30_days_no_signal():
    df = pd.DataFrame([row("2", "a", "2020-01-03", "2020-01-02"), row("2", "b", "2020-02-16", "2020-02-15")])
    assert s6.cluster_signals(df, 2).empty


def test_same_insider_twice_is_not_a_cluster():
    df = pd.DataFrame([row("3", "a", "2020-01-03", "2020-01-02"), row("3", "a", "2020-01-10", "2020-01-09")])
    assert s6.cluster_signals(df, 2).empty


def test_joint_filing_counts_owners_but_value_once():
    df = pd.DataFrame([row("4", "a", "2020-03-02", "2020-03-02", acc="J1"),
                       row("4", "b", "2020-03-02", "2020-03-02", acc="J1")])
    cl = s6.cluster_signals(df, 2)
    assert len(cl) == 1 and cl.n_insiders.iloc[0] == 2 and cl.value.iloc[0] == 1000


def test_stale_late_filing_does_not_trigger():
    # b's purchase on 2 Jan is filed on 1 Mar: too old to count on 1 Mar, so no signal that day
    df = pd.DataFrame([row("5", "a", "2020-02-21", "2020-02-20"), row("5", "b", "2020-03-01", "2020-01-02")])
    assert s6.cluster_signals(df, 2).empty


def test_purchase_reported_before_it_happens_is_dropped():
    df = pd.DataFrame([row("6", "a", "2020-01-03", "2020-01-02"), row("6", "b", "2020-01-05", "2020-01-09")])
    assert s6.cluster_signals(df, 2).empty


def test_three_insider_threshold_and_resignal():
    df = pd.DataFrame([row("7", "a", "2020-01-03", "2020-01-02"), row("7", "b", "2020-01-06", "2020-01-06"),
                       row("7", "c", "2020-01-08", "2020-01-07")])
    assert list(s6.cluster_signals(df, 2).filing_date) == [pd.Timestamp("2020-01-06"), pd.Timestamp("2020-01-08")]
    cl3 = s6.cluster_signals(df, 3)
    assert list(cl3.filing_date) == [pd.Timestamp("2020-01-08")] and cl3.n_insiders.iloc[0] == 3


def test_pick_tickers_prefers_recently_used_symbol():
    ct = pd.DataFrame({"cik": ["1", "1", "2"], "ticker": ["GOOGL", "GOOG", "XYZ"], "order": [0, 1, 2]})
    used = pd.DataFrame({"cik": ["1", "1"], "symbol": ["GOOGL", "GOOG"],
                         "first": pd.to_datetime(["2013-01-01", "2016-01-01"]),
                         "last": pd.to_datetime(["2015-12-31", "2026-06-30"])})
    t = s6.pick_tickers(["1", "2", "3"], ct, used)
    assert t == {"1": "GOOG", "2": "XYZ"}


def test_earnings_follow_renames_and_ignore_old_owner_of_ticker():
    used = pd.DataFrame({"cik": ["9", "9"], "symbol": ["FB", "META"],
                         "first": pd.to_datetime(["2013-01-01", "2022-06-10"]),
                         "last": pd.to_datetime(["2022-06-08", "2026-06-30"])})
    hist = pd.DataFrame({"ticker": ["FB", "META", "META"],
                         "date": pd.to_datetime(["2015-01-28", "2023-02-01", "2014-05-01"])})
    e = s6.earnings_by_ticker({"9": "META"}, used, hist)["META"]
    assert list(e) == [np.datetime64("2015-01-28"), np.datetime64("2023-02-01")]


def test_to_signals_moves_holiday_filings_and_orders_priority():
    cal = pd.DatetimeIndex(["2020-04-09", "2020-04-13"])          # 10 Apr 2020 was Good Friday
    cl = pd.DataFrame({"filing_date": pd.to_datetime(["2020-04-10", "2020-04-13", "2020-04-13"]),
                       "cik": ["1", "2", "3"], "n_insiders": [2, 3, 2], "value": [5e5, 1e4, 9e5],
                       "avg_price": [10.0, 20.0, 30.0], "issuer": ["a", "b", "c"]})
    s = s6.to_signals(cl, {"1": "AAA", "2": "BBB"}, cal)
    assert list(s.ticker) == ["BBB", "NOPX-3", "AAA"]               # 3 insiders first, then more dollars
    assert set(s.signal_date) == {pd.Timestamp("2020-04-13")} and list(s.priority) == [0, 1, 2]


def test_clean_symbol():
    assert insider.clean_symbol("nyse: brk.b") == "BRK-B"
    assert insider.clean_symbol("NASDAQ:AAPL") == "AAPL"
    assert insider.clean_symbol("N/A") == "" and insider.clean_symbol("none") == ""
    assert insider.clean_symbol("TOOLONGX") == ""


def test_bad_titles_are_whole_words():
    bad = insider.BAD_TITLE
    assert bad.search("Series A Preferred Stock") and bad.search("Units") and bad.search("8% Senior Notes")
    assert not bad.search("Common Stock (see footnote 1)") and not bad.search("Class A Common Stock")
