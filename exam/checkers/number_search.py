"""The simplest checker possible, written by us as a baseline.

It asks one question: "does this number appear anywhere in the data?"
A good tool must beat this one.
"""
from exam import step2_facts as facts
from exam.checkers import APPROVED, EVERYTHING, FLAGGED, Answer
from exam.step3_reports import write_number

SCOPE = EVERYTHING


def check(db, claims):
    first = claims[0]
    known = set()
    for quarter in (first.quarter, first.previous):
        row = facts.territory_facts(db, first.territory, quarter)
        for metric in ("revenue", "orders", "units", "avg_order_value", "cancelled_orders"):
            known.add(write_number(metric, row[metric]))
        known |= {write_number("revenue", v)
                  for v in facts.country_revenue(db, first.territory, quarter).values()}
    now = facts.territory_facts(db, first.territory, first.quarter)
    before = facts.territory_facts(db, first.territory, first.previous)
    known.add(write_number("revenue_growth", 100 * (now["revenue"] / before["revenue"] - 1)))
    known.add(write_number("cancel_rate_change", now["cancel_rate_pct"] - before["cancel_rate_pct"]))

    return [Answer(APPROVED, "the number exists in the data") if c.number in known
            else Answer(FLAGGED, "the number is nowhere in the data") for c in claims]
