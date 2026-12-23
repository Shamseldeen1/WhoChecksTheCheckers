"""Adapter for ai-report-verifier: https://github.com/Seba3y7/ai-report-verifier

It reads ONE FIXED KIND OF CSV (orders with region, product, units, price, refunded),
calculates a list of numbers, and checks that each number in the text is on that list.
We give it the orders of the quarter: region = country, refunded = cancelled.
"""
import csv
import sys

from exam.checkers import APPROVED, FLAGGED, Answer, in_dollars
from exam.config import DATA, TOOLS

# compute.py calculates totals, refunds, and revenue per region. It compares months, not
# quarters, so the three claims about the previous quarter are left out.
SCOPE = ["revenue", "orders", "units", "avg_order_value", "cancelled_orders", "country_revenue"]


def orders_csv(db, claim):
    path = DATA / "report_verifier_input.csv"
    rows = db.execute("""
        SELECT o.invoice, strftime(min(l.invoice_time), '%Y-%m-%d'), o.country, 'all products',
               any_value(o.units), any_value(o.value) / any_value(o.units), o.is_cancelled::int
        FROM orders o JOIN lines l USING (invoice, country)
        WHERE o.territory = ? AND o.quarter = ?
        GROUP BY o.invoice, o.country, o.is_cancelled ORDER BY o.invoice""",
        [claim.territory, claim.quarter]).fetchall()
    with open(path, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([("order_id", "order_date", "region", "product", "units",
                                  "unit_price_usd", "refunded"), *rows])
    return path


def check(db, claims):
    folder = str(TOOLS / "ai-report-verifier")
    if folder not in sys.path:
        sys.path.insert(0, folder)
    from report_verifier.compute import compute_metrics, load_dataset
    from report_verifier.verify import verify_report

    metrics = compute_metrics(load_dataset(orders_csv(db, claims[0])))
    answers = []
    for c in claims:
        findings = verify_report(in_dollars(c.sentence), metrics).findings
        bad = [x for x in findings
               if x.kind == "unsupported_number" and x.raw.strip("$%+-") == c.number]
        answers.append(Answer(FLAGGED, bad[0].detail) if bad
                       else Answer(APPROVED, "matches a calculated number"))
    return answers
