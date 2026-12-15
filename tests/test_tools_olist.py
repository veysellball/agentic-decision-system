import math

import pytest

from src.db import connect_readonly
from src.tools import olist


@pytest.fixture
def con(olist_db):
    return connect_readonly(olist_db)


def test_monthly_kpis_uses_project3_definitions(con):
    k = olist.monthly_kpis(con, "2017-11", "2017-12").set_index("month")
    row = k.loc["2017-11"]
    assert row["on_time_rate"] == pytest.approx(row["on_time"] / row["delivered"], abs=1e-4)   # not / orders
    assert row["good_review_rate"] == pytest.approx(row["good_orders"] / row["on_time"], abs=1e-4)


def test_decompose_change_adds_up_exactly(con):
    d = olist.decompose_change(con, "2017-11", "2017-12")
    assert sum(d["contributions_log"].values()) == pytest.approx(d["log_change"], abs=1e-3)
    assert d["pct_change"] == pytest.approx(100 * (math.exp(d["log_change"]) - 1), abs=0.1)


def test_month_format_is_validated(con):
    with pytest.raises(ValueError, match="2017-11"):
        olist.monthly_kpis(con, "Nov 2017", "2017-12")


def test_compare_rates_refuses_tiny_groups(con):
    seg = olist.Segment(start_month="2017-11", end_month="2017-11", state="SP", category="bed_bath_table")
    with pytest.raises(ValueError, match="Too few"):
        olist.compare_rates(con, "on_time_rate", seg, seg)


def test_compare_rates_reports_b_minus_a(con):
    a = olist.Segment(start_month="2017-11", end_month="2017-12", state="RJ")
    b = olist.Segment(start_month="2017-11", end_month="2017-12", state="SP")
    r = olist.compare_rates(con, "on_time_rate", a, b)
    assert r["diff_pts"] == pytest.approx(100 * (r["b"]["rate"] - r["a"]["rate"]), abs=0.05)
    assert r["ci95_pts"][0] <= r["diff_pts"] <= r["ci95_pts"][1]


def test_aipw_recovers_the_planted_effect(con):
    r = olist.estimate_late_delivery_effect(con)
    assert r["status"] == "ok"
    assert r["naive_diff_pts"] < r["aipw_att_pts"] < 0          # confounding made the naive gap too big
    assert r["aipw_att_pts"] == pytest.approx(-50, abs=6)       # truth planted in conftest: -0.5


def test_aipw_refuses_small_segments(con):
    r = olist.estimate_late_delivery_effect(con, state="SP", category="does_not_exist")
    assert r["status"] == "insufficient_data"


def test_search_reviews_counts_and_samples(con):
    r = olist.search_reviews(con, ["atraso"], max_score=2)
    assert r["matches"] == 1 and "Atraso" in r["samples"][0]["comment"]
