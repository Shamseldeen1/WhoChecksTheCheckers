"""Is facts.sql right? We check it on a shop so small that you can do the sums by hand."""
from pathlib import Path

import pytest

from exam import step2_facts as facts

TINY = Path(__file__).parent / "tiny_shop.csv"


@pytest.fixture(scope="module")
def db():
    return facts.build(TINY, {"DACH": ["Germany", "Austria"]})


def test_numbers_match_the_hand_calculation(db):
    q2 = facts.territory_facts(db, "DACH", "Q2 2011")
    # order 1001: 10*2 + 5*4 = 40   (its PLATE row is in the file twice, count it once)
    # order 1002: 20*2 = 40         order 1003: 5*2 = 10
    assert q2["revenue"] == 90
    assert q2["orders"] == 3
    assert q2["units"] == 40
    assert q2["avg_order_value"] == 30
    assert q2["cancelled_orders"] == 1
    assert q2["cancel_rate_pct"] == 25            # 1 cancelled out of 4


def test_an_order_with_two_lines_is_still_one_order(db):
    q2 = facts.territory_facts(db, "DACH", "Q2 2011")
    assert q2["invoice_lines"] == 4               # what a careless count would report
    assert q2["orders"] == 3


def test_free_samples_and_bad_debt_are_left_out(db):
    invoices = {r[0] for r in db.execute("SELECT invoice FROM lines").fetchall()}
    assert "1005" not in invoices and "A1006" not in invoices


def test_revenue_by_country(db):
    assert facts.country_revenue(db, "DACH", "Q2 2011") == {"Germany": 80, "Austria": 10}
