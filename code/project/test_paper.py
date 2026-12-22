"""
Unit tests for the paper runner's order freeze, restatement and late-order helpers (paper.py, backlog
M1 and M2): offline, hand-built data. Run:  python -m pytest code/project/test_paper.py -q
"""
from __future__ import annotations

import pathlib
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import paper as pp  # noqa: E402

D = pd.bdate_range("2026-12-14", periods=6)          # Mon 14 Dec .. Mon 21 Dec 2026
SEEN = pd.Series([100.0, 101.0, 102.0, 103.0, 104.0], index=D[:5])   # closes as first seen


def q(*vals):
    """Close now / close first seen, one value per day of D."""
    return pd.Series(vals, index=D[:len(vals)], dtype=float)


# ---------------------------------------------------------------- find_rescales (M2)

def test_no_change_finds_nothing():
    assert pp.find_rescales(q(1, 1, 1, 1, 1), SEEN, D[5]) == []


def test_dividend_step_gives_ex_date_factor_and_amount():
    out = pp.find_rescales(q(0.99, 0.99, 0.99, 1, 1), SEEN, D[5])
    assert [x["kind"] for x in out] == [pp.ADJ]
    x = out[0]
    assert x["date"] == D[3] and x["last_before"] == D[2]
    assert x["factor"] == pytest.approx(0.99)
    assert x["dividend"] == pytest.approx(0.01 * 102.0)      # (1 - factor) x close the day before, as first seen


def test_isolated_revision_is_not_a_rescale():
    out = pp.find_rescales(q(1, 1, 1.002, 1, 1), SEEN, D[5])
    assert [(x["kind"], x["date"]) for x in out] == [(pp.REV, D[2])]


def test_revised_last_bar_without_newer_bar():
    out = pp.find_rescales(q(1, 1, 1, 1, 1.002), SEEN, None)
    assert [(x["kind"], x["date"]) for x in out] == [(pp.REV, D[4])]


def test_rescale_of_every_bar_with_no_newer_bar_has_its_ex_date_next():
    out = pp.find_rescales(q(0.995, 0.995, 0.995, 0.995, 0.995), SEEN, None)
    assert [(x["kind"], x["date"]) for x in out] == [(pp.ADJ, None)]
    assert out[0]["dividend"] == pytest.approx(0.005 * 104.0)


def test_rescale_of_every_bar_before_tonights_new_bar():
    out = pp.find_rescales(q(0.995, 0.995, 0.995, 0.995, 0.995), SEEN, D[5])
    assert [(x["kind"], x["date"]) for x in out] == [(pp.ADJ, D[5])]


def test_two_dividends_and_a_split():
    out = pp.find_rescales(q(0.98 * 0.99, 0.99, 0.99, 1, 1), SEEN, D[5])
    assert [(x["kind"], x["date"]) for x in out] == [(pp.ADJ, D[1]), (pp.ADJ, D[3])]
    assert out[0]["factor"] == pytest.approx(0.98) and out[1]["factor"] == pytest.approx(0.99)
    split = pp.find_rescales(q(0.5, 0.5, 1, 1, 1), SEEN, D[5])
    assert split[0]["kind"] == pp.ADJ and np.isnan(split[0]["dividend"])   # not a dividend


def test_dividend_and_a_revised_bar_together():
    out = pp.find_rescales(q(0.99, 0.992, 0.99, 1, 1), SEEN, D[5])     # D[1] revised, D[3] ex-date
    kinds = sorted((x["kind"], x["date"]) for x in out)
    assert kinds == sorted([(pp.REV, D[1]), (pp.ADJ, D[3])])
    # Known limit: a bar revised on the day just before an ex-date reads as two rescales. Only the label in
    # journal/paper/restatements.csv is affected, never the journal itself.
    two = pp.find_rescales(q(0.99, 0.99, 0.995, 1, 1), SEEN, D[5])
    assert [(x["kind"], x["date"]) for x in two] == [(pp.ADJ, D[2]), (pp.ADJ, D[3])]


# ---------------------------------------------------------------- freeze_orders (M2)

COLS = ["trade_id", "placed_after_close", "for_open_of", "ticker", "side", "limit", "outcome"]


def row(tid, placed, ticker, side, limit, outcome, for_open=None, first_seen=None):
    r = {"trade_id": tid, "placed_after_close": placed, "for_open_of": for_open or placed, "ticker": ticker,
         "side": side, "limit": limit, "outcome": outcome}
    if first_seen is not None:
        r["first_seen"] = first_seen
    return r


def explain_div(ticker, recorded, now, dates):
    return (pp.ADJ, "dividend") if now / recorded == pytest.approx(0.99) else (pp.MISMATCH, "unexplained")


def freeze(view, old, prev_last="2026-12-17", bar=None):
    v = pd.DataFrame(view, columns=COLS)
    o = pd.DataFrame(old, columns=COLS + ["first_seen"])
    return pp.freeze_orders(v, o, pd.Timestamp(prev_last), "NOW", explain_div, bar)


def test_freeze_keeps_issued_values_and_explains_a_rescaled_limit():
    old = [row("P-0001", "2026-12-15", "XLP", "buy limit", 100.0, "filled at 98.0000", "2026-12-16", "T1")]
    view = [row("P-0001", "2026-12-15", "XLP", "buy limit", 99.0, "filled at 97.0200", "2026-12-16")]
    log, diffs = freeze(view, old)
    assert log.iloc[0]["limit"] == 100.0 and log.iloc[0]["outcome"] == "filled at 98.0000"
    assert log.iloc[0]["first_seen"] == "T1"
    assert [(d["kind"], d["now"]) for d in diffs] == [(pp.ADJ, "99.0000")]


def test_freeze_fills_in_a_pending_outcome_once():
    old = [row("P-0001", "2026-12-17", "XLP", "buy limit", 100.0, "pending", "2026-12-18", "T1")]
    view = [row("P-0001", "2026-12-17", "XLP", "buy limit", 100.0, "filled at 98.5000", "2026-12-18")]
    log, diffs = freeze(view, old)
    assert log.iloc[0]["outcome"] == "filled at 98.5000" and diffs == []
    view2 = [row("P-0001", "2026-12-17", "XLP", "buy limit", 100.0, "not filled (gapped past limit)", "2026-12-18")]
    log2, diffs2 = freeze(view2, log.to_dict("records"))
    assert log2.iloc[0]["outcome"] == "filled at 98.5000"                    # never rewritten
    assert [d["kind"] for d in diffs2] == [pp.MISMATCH]


def test_freeze_keeps_and_settles_an_order_the_rerun_no_longer_makes():
    old = [row("P-0006", "2026-12-17", "EFA", "buy limit", 90.0, "pending", "2026-12-18", "T1")]
    log, diffs = freeze([], old, bar=lambda t, d: (89.0, 89.5, 88.0))
    assert log.iloc[0]["outcome"] == "filled at 89.0000"                       # open at or below the limit
    assert [d["kind"] for d in diffs] == [pp.MISMATCH]
    assert "does not manage" in diffs[0]["cause"]


def test_freeze_reports_but_never_adds_a_hindsight_order():
    view = [row("", "2026-12-16", "XLY", "buy limit", 115.0, "filled at 114.0000", "2026-12-17")]
    log, diffs = freeze(view, [])
    assert log.empty and [d["kind"] for d in diffs] == [pp.MISMATCH]


def test_freeze_adds_tonights_new_orders_with_tonights_stamp():
    view = [row("P-0002", "2026-12-18", "XLV", "buy limit", 180.0, "pending", "2026-12-21")]
    log, diffs = freeze(view, [])
    assert len(log) == 1 and log.iloc[0]["first_seen"] == "NOW" and diffs == []


# ---------------------------------------------------------------- resolve_order

@pytest.mark.parametrize("side,limit,bar,want", [
    ("buy limit", 100.0, (99.0, 101.0, 98.0), "filled at 99.0000"),
    ("buy limit", 100.0, (101.0, 102.0, 99.5), "filled at 100.0000"),
    ("buy limit", 100.0, (101.0, 102.0, 100.5), "not filled (gapped past limit)"),
    ("sell limit (bounce exit)", 100.0, (101.0, 102.0, 99.0), "filled at 101.0000"),
    ("sell limit (bounce exit)", 100.0, (99.0, 100.5, 98.0), "filled at 100.0000"),
    ("sell limit (bounce exit)", 100.0, (98.0, 99.0, 97.0), "not filled (price stayed below the limit); position kept"),
])
def test_resolve_order_follows_the_simulator_fill_rules(side, limit, bar, want):
    assert pp.resolve_order(side, limit, bar) == want
    assert pp.resolve_order(side, limit, None) is None


# ---------------------------------------------------------------- order_timing and labels (M1)

def test_order_timing_marks_orders_first_seen_after_their_open():
    log = pd.DataFrame([
        row("P-0001", "2026-12-15", "XLP", "buy limit", 1, "filled at 1", "2026-12-16", "2026-12-16 19:20 EST"),
        row("P-0002", "2026-12-16", "XLV", "buy limit", 1, "filled at 1", "2026-12-17", "2026-12-16 19:20 EST"),
        row("P-0002", "2026-12-17", "XLV", "sell limit (bounce exit)", 1, "filled at 1", "2026-12-18",
            "2026-12-18 08:00 EST"),
        row("P-0003", "2026-12-17", "XLE", "sell limit (bounce exit)", 1, "not filled (price stayed below the limit); "
            "position kept", "2026-12-18", "2026-12-18 10:00 EST"),
        row("P-0003", "2026-12-15", "XLE", "buy limit", 1, "filled at 1", "2026-12-16", "2026-12-15 19:20 EST"),
    ])
    t = pp.order_timing(log)
    assert t["P-0001"] == {"buy": True, "sell": False}          # computed the evening after its open
    assert t["P-0002"] == {"buy": False, "sell": False}         # 08:00 is before the 09:30 open
    assert t["P-0003"] == {"buy": False, "sell": False}         # a late sell that didn't fill doesn't count
    assert pp.timing_label(t["P-0001"]) == "late buy"
    assert pp.timing_label({"buy": True, "sell": True}) == "late buy and sell"
    assert pp.timing_label(None) == "on time"


def test_cents_adds_up_like_the_journal():
    x = pd.DataFrame({"pnl": [0.004, 0.004, 1.236]})
    assert pp.cents(x) == pytest.approx(1.24)                   # 0.00 + 0.00 + 1.24, not round(1.244) twice
    assert pp.cents(x.iloc[:0]) == 0.0


def test_same_uses_a_relative_tolerance():
    assert pp.same(88.0020, 88.0020 * (1 + 5e-6))
    assert not pp.same(88.0020, 88.0000)                        # Yahoo's revision of XLP's 21 Dec open
