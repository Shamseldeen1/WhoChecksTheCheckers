"""Is the exam itself fair and correct? Needs the real data: python run.py first."""
import csv
from collections import Counter, defaultdict
from datetime import datetime

import pytest

from exam import step2_facts as facts
from exam import step3_reports as reports
from exam.config import DATA, MIN_GAP, MISTAKES, REPORTS, TERRITORIES

RAW = DATA / "online_retail.csv"
pytestmark = pytest.mark.skipif(not RAW.exists(), reason="run python run.py first")


@pytest.fixture(scope="module")
def key():
    return reports.load_key()


@pytest.fixture(scope="module")
def recount():
    """Every number again, in plain Python, without SQL. Two roads, one answer."""
    territory_of = {c: t for t, countries in TERRITORIES.items() for c in countries}
    seen = set()
    done, cancelled = defaultdict(set), defaultdict(set)
    revenue, units, by_country = defaultdict(float), defaultdict(int), defaultdict(float)
    with open(RAW, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            row = tuple(r.values())
            qty, price = int(r["Quantity"]), float(r["UnitPrice"])
            number = r["InvoiceNo"]
            if row in seen or price <= 0 or not number.lstrip("C").isdigit():
                continue
            seen.add(row)
            is_cancelled = number.startswith("C")
            if is_cancelled != (qty < 0) or r["Country"] not in territory_of:
                continue
            when = datetime.strptime(r["InvoiceDate"], "%m/%d/%Y %H:%M")
            quarter = f"Q{(when.month - 1) // 3 + 1} {when.year}"
            k = (territory_of[r["Country"]], quarter)
            if is_cancelled:
                cancelled[k].add(number)
            else:
                done[k].add(number)
                revenue[k] += qty * price
                units[k] += qty
                by_country[(r["Country"], quarter)] += qty * price
    return done, cancelled, revenue, units, by_country


def test_every_true_number_is_confirmed_without_sql(key, recount):
    done, cancelled, revenue, units, by_country = recount

    def rate(k):
        return 100 * len(cancelled[k]) / (len(cancelled[k]) + len(done[k]))

    for c in key:
        now, before = (c.territory, c.quarter), (c.territory, c.previous)
        value = {
            "revenue": revenue[now], "previous_revenue": revenue[before],
            "orders": len(done[now]), "units": units[now],
            "avg_order_value": revenue[now] / len(done[now]),
            "cancelled_orders": len(cancelled[now]),
            "revenue_growth": 100 * (revenue[now] / revenue[before] - 1),
            "cancel_rate_change": rate(now) - rate(before),
            "country_revenue": by_country[(c.country, c.quarter)],
        }[c.metric]
        assert c.truth.split(" ")[0] == reports.write_number(c.metric, value), c.sentence


def test_revenue_is_rounded_to_pennies():
    """Without rounding, France in Q2 2011 was sometimes 39484.499999 and sometimes 39484.500001,
    so one verdict changed between runs. See the comment in facts.sql."""
    db = facts.build(RAW)
    for table in ("territory_facts", "country_facts"):
        for (revenue,) in db.execute(f"SELECT revenue FROM {table} WHERE revenue IS NOT NULL").fetchall():
            assert revenue == round(revenue, 2), table
    assert facts.country_revenue(db, "France and Benelux", "Q2 2011")["France"] == 39484.5


def test_every_mistake_appears_equally_often(key):
    counts = Counter(c.mistake for c in key if c.is_wrong)
    assert counts == {m: 12 for m in MISTAKES}
    assert len(key) == 180


def test_correct_sentences_are_correct_and_wrong_ones_are_clearly_wrong(key):
    for c in key:
        written = float(c.number.replace(",", ""))
        truth = float(c.truth.split(" ")[0].replace(",", ""))
        if not c.is_wrong:
            assert written == truth
        elif c.mistake == "percent_vs_points":
            assert written == truth and "percentage points" not in c.sentence
        else:
            assert abs(written - truth) >= MIN_GAP * truth * 0.9    # 0.9: rounding of tiny numbers


def test_line_numbers_point_at_the_right_sentence(key):
    for c in key:
        text = (REPORTS / f"{c.report}.md").read_text(encoding="utf-8").splitlines()
        assert text[c.line - 1] == c.sentence
